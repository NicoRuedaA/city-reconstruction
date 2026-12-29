"""Una pasada por cada LAZ para todas las partes completas de un dossier."""

import argparse
import json
from pathlib import Path

import numpy as np
from dossier import ROOT, Site, save
from medir import CREDIT, crop, sources, stats
from shapely import STRtree, contains_xy, transform
from shapely.geometry import shape


def measure_parts(parts, cloud):
    x, y, h, cl = cloud
    from shapely import points

    tree = STRtree(points(x, y))
    rows = {}
    for code, part in parts.items():
        area = part.buffer(6)
        indices = tree.query(area)

        def select(poly, category, indices=indices):
            idx = indices[cl[indices] == category]
            return h[idx[contains_xy(poly, x[idx], y[idx])]]

        ground = select(area.difference(part.buffer(1)), 2)
        roof = select(part.buffer(-0.5), 6)
        item = {'ground': stats(ground), 'roof': {'n': len(roof)}}
        if len(ground) >= 20:
            item['roof'] = stats(roof - np.median(ground))
        if min(len(ground), len(roof)) < 20:
            item['review'] = 'faltan puntos'
        elif item['ground']['p95'] - item['ground']['p10'] > 0.5:
            item['review'] = 'revisar desnivel'
        rows[code] = item
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--cache', type=Path, default=ROOT / 'data/lidar/laz')
    parser.add_argument('--plan', action='store_true')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--indice', type=Path)
    mode.add_argument('--cnig', action='store_true')
    args = parser.parse_args()
    args.muestra = False
    spec = json.loads((args.folder / 'manifest.json').read_text())['zone']
    # Las partes del dossier están en X este y Z sur. El extractor espera X este e Y norte.
    parts = {
        k: transform(shape(v), lambda xy: xy * [1, -1])
        for k, v in json.loads((args.folder / 'partes.json').read_text()).items()
    }
    if not parts:
        raise ValueError('Ninguna parte con margen suficiente')
    r = spec['radius'] * 0.97
    site = Site(
        dict(spec, projection='local', yaw=0, parts={'zona': [[-r, -r], [r, -r], [r, r], [-r, r]]})
    )
    tiles = list(site.tiles())
    if args.plan:
        print(json.dumps(tiles, indent=2))
        return
    files = sources(site, args, tiles)
    rows = measure_parts(parts, crop(site, files))
    save(
        args.folder / 'alturas.json',
        {'source': CREDIT, 'files': [p.name for p in files.values()], 'parts': rows},
    )
    print(
        len(rows),
        'partes ·',
        sum('p50' in p['roof'] for p in rows.values()),
        'con percentiles ·',
        sum('review' in p for p in rows.values()),
        'marcadas para revisión',
    )


if __name__ == '__main__':
    main()
