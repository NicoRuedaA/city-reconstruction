"""Puerta de Hierros. Añade --r6 tras la ficha para cargar la malla de Albacete.
blender -b --factory-startup --python-exit-code 1 -P examples/feria/puerta.py -- examples/feria/frontal.json
"""
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

# Coordenadas del manifiesto del juego en metros. Yaw de objeto en radianes.
PIVOT = (-1205.9, -263.2)
YAW = 1.438
# Eje local X, anchura y altura del rectángulo libre en cada acceso, de sur a norte.
PASOS = [(-14.615, 2.92, 3.88), (-8.165, 1.10, 4.20), (0, 4.52, 5.90),
         (8.33, 1.32, 4.12), (14.89, 2.92, 3.88)]


def camara(ficha):
    # Misma proyección equirectangular que tools/lib.mjs en Albacete.
    m = 6378137 * math.pi / 180
    x = (ficha['lon'] + 1.8544) * m * math.cos(math.radians(38.9946))
    z = (38.9946 - ficha['lat']) * m
    dx, dz = x - PIVOT[0], z - PIVOT[1]
    if not 1 < math.hypot(dx, dz) < 200:
        raise ValueError('Usa una cámara de la Puerta de Hierros, entre 1 y 200 m del centro.')
    # Del mundo al edificio y de Y arriba a Z arriba (Blender).
    def local(e, s, altura):
        c, t = math.cos(YAW), math.sin(YAW)
        return Vector((e*c - s*t, -e*t - s*c, altura))

    h, p = map(math.radians, [ficha['heading'], ficha['pitch']])
    if not (-90 < ficha['pitch'] < 90 and 1 < ficha['fov'] < 179 and 0 < ficha['heightAboveGround'] <= 50):
        raise ValueError('Revisa la inclinación, el campo vertical y la altura.')
    pos = local(dx, dz, ficha['heightAboveGround'])
    direccion = local(math.sin(h)*math.cos(p), -math.cos(h)*math.cos(p), math.sin(p))
    bpy.ops.object.camera_add(location=pos)
    obj = bpy.context.object
    obj.rotation_euler = direccion.to_track_quat('-Z', 'Y').to_euler()
    obj.data.sensor_fit = 'VERTICAL'
    obj.data.lens = obj.data.sensor_height / (2 * math.tan(math.radians(ficha['fov']) / 2))
    escena = bpy.context.scene
    escena.camera = obj
    w, h = ficha['viewport']['width'], ficha['viewport']['height']
    if not all(isinstance(n, int) and 16 <= n <= 8192 for n in (w, h)):
        raise ValueError('El ancho y el alto deben estar entre 16 y 8192 px.')
    escena.render.resolution_x, escena.render.resolution_y = w, h
    escena.render.resolution_percentage = 100
    print(f'Cámara X={x:.2f} Z={z:.2f} · distancia al centro {math.hypot(dx,dz):.2f} m')


def material(nombre, color):
    mat = bpy.data.materials.new(nombre)
    mat.diffuse_color = (*color, 1)
    if not mat.node_tree:
        mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = mat.diffuse_color
    bsdf.inputs['Roughness'].default_value = 0.79
    return mat


def prisma(nombre, perfil, fondo, mat, y=0):
    """Extrusión de un contorno X/altura antihorario a lo largo del fondo."""
    n = len(perfil)
    vertices = [(x, v, z) for v in (y-fondo/2, y+fondo/2) for x, z in perfil]
    caras = [tuple(range(n)), tuple(reversed(range(n, 2*n)))]
    for i in range(n):
        j = (i+1) % n
        caras.append((i, i+n, j+n, j))
    malla = bpy.data.meshes.new(nombre)
    malla.from_pydata(vertices, [], caras)
    malla.update()
    obj = bpy.data.objects.new(nombre, malla)
    bpy.context.collection.objects.link(obj)
    malla.materials.append(mat)
    return obj


def caja(nombre, x, ancho, fondo, base, alto, mat, y=0):
    a, b = x-ancho/2, x+ancho/2
    return prisma(nombre, [(a, base), (b, base), (b, alto), (a, alto)], fondo, mat, y)


def pabellon(x, ancho, fondo, alero, cima, radio, arranque):
    # Dejar todo el túnel vacío. El perfil recorre el intradós de izquierda a derecha.
    a, b = x-ancho/2, x+ancho/2
    borde = [(a, 0), (x-radio, 0)]
    for i in range(25):
        t = math.pi * (1-i/24)
        borde.append((x+radio*math.cos(t), arranque+radio*math.sin(t)))
    borde += [(x+radio, 0), (b, 0), (b, alero), (a, alero)]
    prisma('Pabellón', borde, fondo, ladrillo)
    for lado in (-1, 1):
        for k in (-1, 1):
            u = x + k*(ancho/2-0.64)
            caja('Pilastra', u, 0.68, 0.26, 0, alero-0.42, ladrillo, lado*fondo/2)
            caja('Basa', u, 0.98, 0.45, 0, 0.82, piedra, lado*fondo/2)
        for i in range(23):
            inicio, fin = math.pi*(i+0.02)/23, math.pi*(i+0.98)/23
            dovela = [(x+r*math.cos(t), arranque+r*math.sin(t))
                      for r, t in [(radio, inicio), (radio+0.43, inicio),
                                   (radio+0.43, fin), (radio, fin)]]
            prisma('Dovela', dovela, 0.18, arco, lado*fondo/2)
    caja('Cornisa', x, ancho+0.4, fondo+0.4, alero-0.68, alero-0.34, arco)
    caja('Alero', x, ancho+1.15, fondo+1.15, alero-0.34, alero, piedra)
    # Tejado a cuatro aguas, con una pequeña terraza.
    vertices = [(x+i*w/2, j*d/2, z) for w, d, z in
                [(ancho+1.36, fondo+1.36, alero), (ancho*0.52, fondo*0.46, cima)]
                for i, j in [(-1,-1), (1,-1), (1,1), (-1,1)]]
    malla = bpy.data.meshes.new('Tejado')
    malla.from_pydata(vertices, [], [(0,3,2,1), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)])
    bpy.context.collection.objects.link(bpy.data.objects.new('Tejado', malla))
    malla.materials.append(teja)


def construir():
    pabellon(0, 12.4, 10.1, 11.68, 14.45, 3.1, 5.65)
    pabellon(PASOS[0][0], 8.90, 8.8, 8.65, 10.25, 2.18, 3.92)
    pabellon(PASOS[4][0], 8.90, 8.8, 8.65, 10.20, 2.18, 3.92)
    for x, luz, _ in (PASOS[1], PASOS[3]):
        lado = -1 if x < 0 else 1
        borde = abs(PASOS[0 if lado < 0 else 4][0])-4.45
        centro, ancho = lado*(6.2+borde)/2, borde-6.2
        caja('Unión', centro, ancho, 5.9, 5.15, 5.85, piedra)
        caja('Cubierta baja', centro, ancho, 6.4, 5.85, 6.96, teja)
        for k in (-1, 1):
            for y in (-2.55, 2.55):
                u = x + k*(luz/2+0.47)
                caja('Pilar', u, 0.54, 0.54, 0, 5.15, piedra, y)
                caja('Capitel', u, 0.84, 0.84, 4.72, 5.15, piedra, y)
    caja('Ático', 0, 5.5, 4.8, 13.65, 16.65, ladrillo)
    caja('Moldura', 0, 6.26, 5.3, 16.45, 16.86, piedra)
    prisma('Frontón', [(-3.3, 16.86), (3.3, 16.86), (0, 18.03)], 5.4, piedra)
    prisma('Tímpano', [(-2.39, 17), (2.39, 17), (0, 17.82)], 5.45, ladrillo)
    caja('Aguja', 0, 0.07, 0.07, 18, 21.52, hierro)


def verificar():
    bpy.context.view_layer.update()
    escena = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()
    for x, luz, altura in PASOS:
        for u in (x-luz/2, x, x+luz/2):
            for z in (0.1, 1.7, altura-0.01):
                hit = escena.ray_cast(deps, Vector((u,-10,z)), Vector((0,1,0)), distance=20)[0]
                if hit:
                    raise RuntimeError(f'Paso obstruido en X={u}, altura={z}')
    print('5 pasos · 45 rayos libres en la malla')


def iluminar():
    escena = bpy.context.scene
    escena.render.engine = 'CYCLES'
    escena.cycles.samples = 8
    escena.cycles.use_denoising = True
    escena.cycles.max_bounces = 3
    escena.world = bpy.data.worlds.new('Cielo')
    if not escena.world.node_tree:
        escena.world.use_nodes = True
    fondo = escena.world.node_tree.nodes.get('Background')
    fondo.inputs['Color'].default_value = (0.4, 0.65, 1.0, 1)
    fondo.inputs['Strength'].default_value = 0.78
    escena.view_settings.view_transform = 'AgX'
    escena.view_settings.look = 'AgX - Medium High Contrast'
    bpy.ops.object.light_add(type='SUN', location=(10,-18,30))
    sol = bpy.context.object
    sol.rotation_euler = Vector((-0.45,0.65,-0.83)).to_track_quat('-Z','Y').to_euler()
    sol.data.energy = 3.7
    sol.data.angle = 0.09
    sol.data.color = (1,0.88,0.74)
    bpy.ops.mesh.primitive_plane_add(size=2000)
    bpy.context.object.name = 'Suelo de estudio'
    bpy.context.object.data.materials.append(material('Suelo', (0.49,0.46,0.42)))


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    r6 = '--r6' in args
    if r6:
        args.remove('--r6')
    ruta = Path(args[0]) if args else Path(__file__).with_name('frontal.json')
    salida = Path(__file__).resolve().parents[2] / 'data' / 'feria' / ruta.stem
    if r6:
        salida = salida / 'r6'
    salida.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    camara(json.loads(ruta.read_text(encoding='utf-8')))
    if r6:
        modelo = Path(__file__).resolve().parent / 'models' / 'puerta.glb'
        bpy.ops.import_scene.gltf(filepath=str(modelo))
    else:
        ladrillo = material('Ladrillo', (0.60,0.32,0.19))
        arco = material('Rosca', (0.72,0.43,0.28))
        piedra = material('Piedra', (0.86,0.78,0.61))
        teja = material('Teja', (0.39,0.12,0.055))
        hierro = material('Hierro', (0.07,0.06,0.06))
        construir()
    verificar()
    if not r6:
        bpy.ops.export_scene.gltf(filepath=str(salida/'puerta.glb'), export_format='GLB', export_yup=True)
    iluminar()
    bpy.context.scene.render.filepath = str(salida/'vista.png')
    bpy.ops.wm.save_as_mainfile(filepath=str(salida/'puerta.blend'))
    bpy.ops.render.render(write_still=True)
