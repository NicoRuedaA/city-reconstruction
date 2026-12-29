"""Compara dos imágenes locales en un HTML autónomo sin cambiar la relación de aspecto."""

import argparse
import base64
import hashlib
import html
import json
from pathlib import Path
from string import Template
from uuid import uuid4

from PIL import Image


def check_camera(first, second):
    for k, tolerance in [
        ('lat', 1e-8),
        ('lon', 1e-8),
        ('heading', 0.001),
        ('pitch', 0.001),
        ('fov', 0.001),
        ('heightAboveGround', 0.001),
    ]:
        delta = first[k] - second[k]
        if k == 'heading':
            delta = (delta + 180) % 360 - 180
        if not abs(delta) <= tolerance:
            raise ValueError(f'Cambia la cámara en {k}')
    if first.get('fovAxis', 'vertical') != second.get('fovAxis', 'vertical'):
        raise ValueError('Cambia el eje óptico')


def compare(paths, out, cameras=None):
    if cameras:
        poses = [json.loads(path.read_text()) for path in cameras]
        check_camera(*poses)
    urls = []
    report = []
    for i, path in enumerate(paths):
        with Image.open(path) as image:
            if image.format not in ('JPEG', 'WEBP', 'PNG') or image.getexif().get(274, 1) != 1:
                raise ValueError('Usa PNG, WebP o JPEG con orientación normalizada')
            w, h = image.size
            if cameras:
                view = poses[i]['viewport']
                if (w, h) != (view['width'], view['height']):
                    raise ValueError('La ficha no coincide con su imagen')
            if i and w * report[0]['height'] != h * report[0]['width']:
                raise ValueError('Los encuadres tienen proporciones distintas')
            mime = Image.MIME[image.format]
            image.load()
        raw = path.read_bytes()
        urls.append('data:' + mime + ';base64,' + base64.b64encode(raw).decode())
        report.append(
            {'name': path.name, 'sha256': hashlib.sha256(raw).hexdigest(), 'width': w, 'height': h}
        )
    status = 'Fichas compatibles' if cameras else 'Sin verificar la cámara'
    template = Template(Path(__file__).with_name('comparar.html').read_text())
    content = template.substitute(
        imageA=urls[0],
        imageB=urls[1],
        labelA=html.escape(paths[0].name),
        labelB=html.escape(paths[1].name),
        status=status,
    )
    out.mkdir(parents=True, exist_ok=True)
    dest = out / (uuid4().hex[:12] + '.html')
    dest.write_text(content, encoding='utf-8')
    dest.with_suffix('.json').write_text(
        json.dumps({'images': report, 'camera': status}, indent=2) + '\n'
    )
    return dest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('images', type=Path, nargs=2)
    parser.add_argument('--camaras', type=Path, nargs=2)
    args = parser.parse_args()
    print(compare(args.images, Path('data/comparaciones'), args.camaras))
