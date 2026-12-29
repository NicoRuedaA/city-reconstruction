"""Entradas sintéticas. La suite no contacta a los proveedores."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image
from shapely import LineString, Point, box

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools/zones'))
from alturas import measure_parts
from comparar import check_camera, compare
from dossier import Site, commons, frontages, parts, urls


class ZonesTest(unittest.TestCase):
    def test_catastro_hole(self):
        xml = b"""<FeatureCollection><BuildingPart><localId>A_part1</localId>
        <Surface srsName="urn:ogc:def:crs:EPSG::25830"><PolygonPatch>
        <exterior><posList>0 0 10 0 10 10 0 10 0 0</posList></exterior>
        <interior><posList>4 4 6 4 6 6 4 6 4 4</posList></interior>
        </PolygonPatch></Surface></BuildingPart></FeatureCollection>"""
        polygon = parts(xml, 25830)['A_part1']
        self.assertEqual(polygon.area, 96)
        with self.assertRaisesRegex(ValueError, 'CRS'):
            parts(xml, 25831)
        site = Site(
            {
                'id': 'test',
                'lat': 39,
                'lon': -2,
                'epsg': 25830,
                'yaw': 0,
                'projection': 'local',
                'parts': {
                    'a': {
                        'outer': list(polygon.exterior.coords),
                        'holes': [list(polygon.interiors[0].coords)],
                    }
                },
            }
        )
        self.assertFalse(site.parts['a'].contains(Point(5, 5)))

    def test_bad_wfs(self):
        with self.assertRaisesRegex(ValueError, 'parámetro'):
            parts(
                '<ExceptionReport><ExceptionText>parámetro inválido</ExceptionText></ExceptionReport>',
                25830,
            )

    def test_frontage_side_and_candidates(self):
        axis = LineString([(0, 0), (0, 40)])
        rows = frontages(
            {'a': box(6, 5, 21, 15), 'b': box(-20, 25, -5, 35)},
            axis,
            [('uno', Point(5, 7)), ('dos', Point(19, 15))],
        )
        self.assertEqual([r['side'] for r in rows], ['izquierda', 'derecha'])
        self.assertEqual(rows[0]['meters'], 10)
        self.assertEqual(rows[0]['candidates'], [{'name': 'uno', 'distance': 1}])

    def test_two_roof_heights_and_no_ground(self):
        cloud = np.array(
            [
                [x, y, z, cls]
                for x, y, z, cls in ((3, 2, 15, 6), (15, 2, 21, 6), (1, -3, 10, 2), (16, -3, 12, 2))
                for _ in range(25)
            ]
        ).T
        result = measure_parts(
            {'a': box(0, 0, 6, 6), 'b': box(12, 0, 18, 6), 'c': box(40, 40, 44, 44)}, cloud
        )
        self.assertEqual(result['a']['roof']['p50'], 5)
        self.assertEqual(result['b']['roof']['p50'], 9)
        self.assertNotIn('p50', result['c']['roof'])
        self.assertIn('review', result['c'])

    def test_radius_and_licence(self):
        with self.assertRaises(ValueError):
            urls({'lon': -1.855, 'lat': 39, 'epsg': 25830, 'radius': 2000})
        info = {
            'thumburl': 'https://upload.wikimedia.org/p.jpg',
            'descriptionurl': 'URL',
            'extmetadata': {'Artist': {'value': 'autor'}, 'LicenseShortName': {'value': 'CC BY 4.0'}},
        }
        data = {'query': {'pages': {'1': {'title': 'Calle', 'pageid': 1, 'imageinfo': [info]}}}}
        self.assertEqual(len(list(commons(data))), 1)
        info['extmetadata']['LicenseShortName']['value'] = 'CC BY-NC 4.0'
        self.assertFalse(list(commons(data)))

    def test_comparison(self):
        pose = {'lat': 39, 'lon': -2, 'heading': 0, 'pitch': 0, 'fov': 55, 'heightAboveGround': 1.7}
        check_camera(pose, {**pose, 'heading': 360})
        with self.assertRaisesRegex(ValueError, 'fov'):
            check_camera(pose, {**pose, 'fov': 53})
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            a, b = folder / 'a.png', folder / 'b.png'
            Image.new('RGB', (16, 9), 'red').save(a)
            Image.new('RGB', (32, 18), 'blue').save(b)
            result = compare([a, b], folder)
            self.assertEqual(result.read_text().count('data:image/png;base64,'), 2)
            self.assertEqual(
                json.loads(result.with_suffix('.json').read_text())['images'][1]['width'], 32
            )
            Image.new('RGB', (16, 10)).save(b)
            with self.assertRaisesRegex(ValueError, 'proporciones'):
                compare([a, b], folder)
