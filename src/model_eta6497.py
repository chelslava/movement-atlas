import bpy
import math
import json
import os
import shutil
import tempfile
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'public', 'models', 'eta-6497')
TEXTURE_DIR = tempfile.mkdtemp(prefix='eta6497_textures_')
os.makedirs(OUT, exist_ok=True)
S = 3.6  # display units per millimetre; proportions remain 1:1
DIAMETER = 36.6

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for data in list(bpy.data.materials):
    bpy.data.materials.remove(data)

MATS = {}


def material(name, color, metallic=0.0, roughness=0.35):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = roughness
    mat.use_backface_culling = False
    MATS[name] = mat
    return mat


material('plate', (0.62, 0.63, 0.61), 0.9, 0.36)
material('bridge', (0.62, 0.65, 0.62), 0.88, 0.3)
material('steel', (0.52, 0.56, 0.55), 0.94, 0.26)
material('brass', (0.72, 0.53, 0.2), 0.9, 0.3)
material('gold', (0.78, 0.56, 0.19), 0.91, 0.26)
material('blued', (0.035, 0.09, 0.2), 0.85, 0.22)
material('ruby', (0.62, 0.02, 0.1), 0.25, 0.16)
material('dark', (0.02, 0.025, 0.024), 0.35, 0.45)
material('hands', (0.025, 0.035, 0.04), 0.8, 0.24)
material('dial', (0.94, 0.92, 0.87), 0.05, 0.6)

FONT_SERIF = os.path.join(ROOT, 'public', 'fonts', 'NotoSerif-Bold.ttf')
FONT_SANS = os.path.join(ROOT, 'public', 'fonts', 'NotoSans-Regular.ttf')

DIAL_R = 17.65
SUB_R = 4.95
SUB_POS = (-9.016, 0.0)  # small seconds arbor in Blender XY (9 o'clock on dial, crown at 3)


def centered_text(draw, xy, text, font, fill):
    box = draw.textbbox((0, 0), text, font=font)
    draw.text((xy[0] - (box[2] - box[0]) / 2, xy[1] - (box[3] - box[1]) / 2 - box[1]), text, font=font, fill=fill)


def make_dial_texture():
    size = 2048
    scale = size / (2 * DIAL_R)
    c = size / 2
    im = Image.new('RGB', (size, size), (239, 236, 226))
    d = ImageDraw.Draw(im)
    # Outer railway minute track and ring.
    for r_mm, w_px in ((16.95, 6), (15.95, 4), (16.45, 2)):
        rr = r_mm * scale
        d.ellipse((c - rr, c - rr, c + rr, c + rr), outline=(36, 40, 40), width=w_px)
    for m in range(60):
        # Clockwise on dial: bx = r*sin(a), by = -r*cos(a); PIL x = c + bx*s, y = c + by*s.
        a = m * math.tau / 60
        r_out = 16.9 * scale
        r_in = (15.95 if m % 5 == 0 else 16.38) * scale
        d.line([(c + r_in * math.sin(a), c - r_in * math.cos(a)),
                (c + r_out * math.sin(a), c - r_out * math.cos(a))],
               fill=(32, 36, 36), width=6 if m % 5 == 0 else 3)
    font_num = ImageFont.truetype(FONT_SERIF, 205)
    for h in range(1, 13):
        if h == 9:
            continue  # numeral 9 is replaced by the small-seconds subdial
        a = h * math.tau / 12
        r_mm = 13.75
        centered_text(d, (c + r_mm * scale * math.sin(a), c - r_mm * scale * math.cos(a)),
                      str(h), font_num, (26, 30, 30))

    # Small-seconds subdial centred on fourth wheel arbor (-9.016, 0) mm.
    sx = c + SUB_POS[0] * scale
    sy = c + SUB_POS[1] * scale
    sr = SUB_R * scale
    d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(232, 229, 218), outline=(70, 74, 72), width=4)
    sr2 = (SUB_R - 0.45) * scale
    d.ellipse((sx - sr2, sy - sr2, sx + sr2, sy + sr2), outline=(80, 84, 80), width=3)
    for m in range(60):
        a = m * math.tau / 60
        r1 = (SUB_R - 1.15 if m % 5 == 0 else SUB_R - 0.72) * scale
        r2 = (SUB_R - 0.46) * scale
        d.line([(sx + r1 * math.sin(a), sy - r1 * math.cos(a)),
                (sx + r2 * math.sin(a), sy - r2 * math.cos(a))],
               fill=(35, 38, 38), width=5 if m % 5 == 0 else 2)
    font_sub = ImageFont.truetype(FONT_SANS, 54)
    for label, a_deg in (('60', 0), ('15', 90), ('30', 180), ('45', 270)):
        a = math.radians(a_deg)
        rr = (SUB_R - 1.85) * scale
        centered_text(d, (sx + rr * math.sin(a), sy - rr * math.cos(a)), label, font_sub, (40, 44, 42))

    centered_text(d, (c + 1.8 * scale, c - 4.3 * scale), 'UNITAS', ImageFont.truetype(FONT_SERIF, 92), (38, 42, 40))
    centered_text(d, (c + 1.8 * scale, c + 4.3 * scale), '17 JEWELS', ImageFont.truetype(FONT_SANS, 42), (52, 56, 52))
    centered_text(d, (c + 1.8 * scale, c + 5.3 * scale), '6497', ImageFont.truetype(FONT_SANS, 38), (62, 66, 62))
    path = os.path.join(TEXTURE_DIR, 'dial.png')
    im.save(path)
    return path


PARTS = {}
GROUP_RU = {
    'case': 'Платины и мосты',
    'winding': 'Завод и ремонтуар',
    'train': 'Колёсная система',
    'escapement': 'Анкерный узел',
    'balance': 'Баланс и спираль',
    'hands': 'Циферблат и стрелки',
}


def mesh_object(name, verts, faces, mat):
    mesh = bpy.data.meshes.new(name + '_mesh')
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    if mat:
        obj.data.materials.append(MATS[mat] if isinstance(mat, str) else mat)
    return obj


def clean_transform(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return obj


def extrude(name, points, z0, z1, mat):
    verts = [(x * S, y * S, z0 * S) for x, y in points] + [(x * S, y * S, z1 * S) for x, y in points]
    n = len(points)
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return mesh_object(name, verts, faces, mat)


def circle_points(cx, cy, r, n=64, start=0):
    return [(cx + r * math.cos(start + i * math.tau / n), cy + r * math.sin(start + i * math.tau / n)) for i in range(n)]


def disc(name, cx, cy, z, r, depth, mat, n=64):
    return extrude(name, circle_points(cx, cy, r, n), z - depth / 2, z + depth / 2, mat)


def ring(name, cx, cy, z, ro, ri, depth, mat, n=96, tooth=0, root=0):
    count = tooth * 6 if tooth else n
    verts = []
    for zval in (z - depth / 2, z + depth / 2):
        for inner in (False, True):
            for i in range(count):
                a = i * math.tau / count
                if inner:
                    r = ri
                elif tooth:
                    # Trapezoidal tooth land with narrow tip and wider root.
                    phase = i % 6
                    r = root if phase in (0, 1, 5) else ro
                else:
                    r = ro
                verts.append(((cx + r * math.cos(a)) * S, (cy + r * math.sin(a)) * S, zval * S))
    faces = []
    for i in range(count):
        j = (i + 1) % count
        faces += [(i, count + i, count + j, j),
                  (2 * count + i, 2 * count + j, 3 * count + j, 3 * count + i),
                  (i, j, 2 * count + j, 2 * count + i),
                  (count + i, 3 * count + i, 3 * count + j, count + j)]
    return mesh_object(name, verts, faces, mat)


def gear(name, cx, cy, z, pitch_r, depth, teeth, mat, bore=0.16, spokes=5, module=None, hub_ratio=0.24):
    module = module if module is not None else (2 * pitch_r / teeth)
    tip_r = pitch_r + 0.95 * module
    root_r = pitch_r - 1.15 * module
    inner = max(root_r * 0.7, pitch_r * 0.66)
    items = [ring(name + '_rim', cx, cy, z, tip_r, inner, depth, mat, tooth=teeth, root=root_r)]
    items.append(ring(name + '_hub', cx, cy, z, pitch_r * hub_ratio, bore, depth * 1.25, mat, 40))
    if spokes and inner > pitch_r * hub_ratio * 1.25:
        for i in range(spokes):
            a = i * math.tau / spokes
            start = pitch_r * hub_ratio * 0.85
            length = inner - start + 0.12
            mid = start + length / 2
            items.append(box(name + '_spoke', cx + math.cos(a) * mid, cy + math.sin(a) * mid, z,
                             length, max(0.22, pitch_r * 0.085), depth * 0.86, mat, a))
    return join(name, items)


def box(name, cx, cy, z, w, h, depth, mat, angle=0):
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    ca, sa = math.cos(angle), math.sin(angle)
    return extrude(name, [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts],
                   z - depth / 2, z + depth / 2, mat)


def bar_between(name, a, b, width, z, depth, mat):
    ax, ay = a
    bx, by = b
    length = math.hypot(bx - ax, by - ay)
    return box(name, (ax + bx) / 2, (ay + by) / 2, z, length, width, depth, mat,
               math.atan2(by - ay, bx - ax))


def join(name, objects):
    objects = [clean_transform(o) for o in objects]
    if len(objects) == 1:
        objects[0].name = name
        return objects[0]
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    obj = bpy.context.object
    clean_transform(obj)
    obj.name = name
    return obj


def boolean_cut(obj, cutter):
    clean_transform(cutter)
    clean_transform(obj)
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new('Cut', 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.solver = 'EXACT'
    mod.object = cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def boolean_union(base, extras):
    clean_transform(base)
    for extra in extras:
        clean_transform(extra)
        bpy.ops.object.select_all(action='DESELECT')
        base.select_set(True)
        bpy.context.view_layer.objects.active = base
        mod = base.modifiers.new('Union', 'BOOLEAN')
        mod.operation = 'UNION'
        mod.solver = 'EXACT'
        mod.object = extra
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(extra, do_unlink=True)
    return base


def bevel(obj, width=0.04):
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new('Edge radius', 'BEVEL')
    mod.width = width * S
    mod.segments = 2
    mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(35)
    try:
        bpy.ops.object.modifier_apply(modifier=mod.name)
    except Exception:
        obj.modifiers.remove(mod)


def cylinder_between(name, a, b, r, mat, n=40, r2=None):
    ax, ay, az = a[0] * S, a[1] * S, a[2] * S
    bx, by, bz = b[0] * S, b[1] * S, b[2] * S
    direction = Vector((bx - ax, by - ay, bz - az))
    length = direction.length
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r * S, depth=length,
                                            location=((ax + bx) / 2, (ay + by) / 2, (az + bz) / 2))
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r * S, radius2=r2 * S, depth=length,
                                        location=((ax + bx) / 2, (ay + by) / 2, (az + bz) / 2))
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = direction.to_track_quat('Z', 'Y')
    clean_transform(obj)
    obj.data.materials.append(MATS[mat])
    return obj


def pinion_x(name, cx, cy, z, radius, length, leaves, mat):
    # Pinion whose axis is along Blender X (stem axis). Build along Z then rotate onto X.
    obj = ring(name, 0, 0, 0, radius, radius * 0.42, length, mat, tooth=leaves, root=radius * 0.8, n=48)
    obj.rotation_mode = 'XYZ'
    obj.rotation_euler = (0, math.pi / 2, 0)
    obj.location = (cx * S, cy * S, z * S)
    return clean_transform(obj)


def screw(name, cx, cy, z, r=0.55, angle=0, mat='steel'):
    head = disc(name + '_head', cx, cy, z, r, 0.26, mat, 40)
    slot = box(name + '_slot', cx, cy, z + 0.135, r * 1.5, 0.13, 0.03, 'dark', angle)
    return join(name, [head, slot])


def arc_strip(name, cx, cy, r_inner, r_outer, deg_start, deg_end, z, depth, mat, steps=48):
    angles = [math.radians(deg_start + (deg_end - deg_start) * i / steps) for i in range(steps + 1)]
    outer = [(cx + r_outer * math.cos(a), cy + r_outer * math.sin(a)) for a in angles]
    inner = [(cx + r_inner * math.cos(a), cy + r_inner * math.sin(a)) for a in reversed(angles)]
    return extrude(name, outer + inner, z - depth / 2, z + depth / 2, mat)


def spiral(name, cx, cy, z, r0, r1, turns, mat, tube=0.035, strip_h=0.24):
    curve = bpy.data.curves.new(name, 'CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = tube * S
    curve.bevel_resolution = 1
    spline = curve.splines.new('POLY')
    count = int(turns * 64)
    spline.points.add(count - 1)
    for i, p in enumerate(spline.points):
        a = i / (count - 1) * turns * math.tau
        r = r0 + (r1 - r0) * i / (count - 1)
        p.co = ((cx + r * math.cos(a)) * S, (cy + r * math.sin(a)) * S, z * S, 1)
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(MATS[mat])
    clean_transform(obj)
    bpy.ops.object.convert(target='MESH')
    clean_transform(obj)
    return obj


def spiral_ribbon(name, cx, cy, z, r0, r1, turns, mat, width=0.085, height=0.85):
    # Flat ribbon spiral for mainspring (rectangular cross-section strip).
    n = int(turns * 80)
    verts = []
    for i in range(n + 1):
        t = i / n
        a = t * turns * math.tau
        r = r0 + (r1 - r0) * t
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        verts += [((x - width / 2) * S, y * S, (z - height / 2) * S),
                  ((x + width / 2) * S, y * S, (z - height / 2) * S),
                  ((x + width / 2) * S, y * S, (z + height / 2) * S),
                  ((x - width / 2) * S, y * S, (z + height / 2) * S)]
    faces = []
    for i in range(n):
        a0, a1 = i * 4, (i + 1) * 4
        for k in range(4):
            kn = (k + 1) % 4
            faces.append((a0 + k, a1 + k, a1 + kn, a0 + kn))
    return mesh_object(name, verts, faces, mat)


def add_planar_uv(obj, cx, cy, r):
    uv = obj.data.uv_layers.new(name='Planar')
    for poly in obj.data.polygons:
        for li in poly.loop_indices:
            v = obj.data.vertices[obj.data.loops[li].vertex_index].co
            uv.data[li].uv = ((v.x / S - cx) / (2 * r) + 0.5, 0.5 - (v.y / S - cy) / (2 * r))


def register(obj, key, ru, desc, mat, group, center, rank, motion=None, edge=0):
    if edge:
        bevel(obj, edge)
    clean_transform(obj)
    obj.name = key
    obj.data.calc_loop_triangles()
    coords = [v.co for v in obj.data.vertices]
    mins = [min(v[i] for v in coords) for i in range(3)]
    maxs = [max(v[i] for v in coords) for i in range(3)]
    x, y, z = center
    PARTS[key] = {
        'src': 'ETA-6497/' + key, 'ru': ru, 'desc': desc, 'material': mat, 'group': group, 'groupRu': GROUP_RU[group],
        'motion': motion or {'type': 'static'}, 'tris': len(obj.data.loop_triangles),
        'size': [maxs[0] - mins[0], maxs[2] - mins[2], maxs[1] - mins[1]],
        'explodeRank': rank, 'center': [x * S, z * S, -y * S], 'axis': [0, 1, 0],
    }
    return obj


# --- Exact planar coordinates in mm (Blender XY) from ETA CT 6497-1 orthographic drawings ---
# Derived by rotating pendant orientation (stem at 12) by 90 deg clockwise to wristwatch orientation (crown at 3, +bx).
CENTER = (0.0, 0.0)
BARREL = (3.953, 7.363)
THIRD = (-5.530, 2.088)
FOURTH = (-9.016, 0.0)      # seconds wheel (small seconds at 9 on dial, opposite crown)
ESCAPE = (-9.395, -3.870)
PALLET = (-7.021, -5.993)
BALANCE = (-3.777, -8.897)
CROWN_WHEEL_POS = (9.807, 0.0)

# Screw centres verified to 0.01 mm against main-plate threaded holes.
BB_SCREWS = [(-6.862, 10.294), (12.755, 6.027), (10.116, -7.037)]
TB_SCREWS = [(-11.304, 7.231), (-12.773, -6.334)]
PB_SCREWS = [(-4.269, -8.108), (-9.776, -8.108)]
BC_SCREW = (-4.15, -16.1)

# Derived gear modules and pitch radii so every train pair meshes at the exact measured centre distance.
d_ct = math.hypot(THIRD[0] - CENTER[0], THIRD[1] - CENTER[1])
d_tf = math.hypot(FOURTH[0] - THIRD[0], FOURTH[1] - THIRD[1])
d_fe = math.hypot(ESCAPE[0] - FOURTH[0], ESCAPE[1] - FOURTH[1])
M1 = d_ct / 45.0     # centre 80T / third pinion 10L
M2 = d_tf / 34.0     # third 60T / fourth pinion 8L
M3 = d_fe / 38.5     # fourth (seconds) 70T / escape pinion 7L

SPIN_CENTER = {'type': 'spin', 'rate': 0.1}
SPIN_THIRD = {'type': 'spin', 'rate': -0.8}
SPIN_FOURTH = {'type': 'spin', 'rate': 6.0}
STEP_ESCAPE = {'type': 'step', 'stepDeg': -12.0, 'stepsPerSec': 5.0}
OSC_PALLET = {'type': 'osc', 'ampDeg': 5.5, 'freqHz': 2.5, 'shape': 'square'}
OSC_BALANCE = {'type': 'osc', 'ampDeg': -240.0, 'freqHz': 2.5, 'shape': 'sine'}

# --- Main plate 1 (36.6 mm diameter, jewelled mainplate) ---
mp = disc('main_plate', 0, 0, -0.15, 18.3, 1.3, 'plate', 200)
boolean_cut(mp, disc('mp_center_bore', 0, 0, -0.15, 0.42, 3.0, 'dark', 32))
boolean_cut(mp, disc('mp_barrel_bore', BARREL[0], BARREL[1], -0.15, 0.44, 3.0, 'dark', 32))
for i, (px, py) in enumerate([THIRD, FOURTH, ESCAPE, PALLET, BALANCE]):
    boolean_cut(mp, disc(f'mp_train_bore_{i}', px, py, -0.15, 0.22, 3.0, 'dark', 28))
# Stem channel slot through main plate on the crown side (by = 0, +bx).
boolean_cut(mp, box('mp_stem_slot', 15.1, 0, -0.15, 7.6, 2.45, 2.2, 'dark', 0))
boolean_cut(mp, disc('mp_subsec_clearance', FOURTH[0], FOURTH[1], -0.15, 0.24, 3.0, 'dark', 28))
# Machined circular barrel well on bridge side and peripheral case-screw holes from factory drawing.
boolean_cut(mp, ring('mp_barrel_recess_cut', BARREL[0], BARREL[1], 0.48, 9.15, 8.75, 0.12, 'dark', 96))
for i, (xp, yd) in enumerate([(-14.427, 3.782), (-13.195, 6.157), (-11.805, 9.834), (-9.456, 9.808),
                              (10.195, -8.771), (13.195, -5.278), (14.778, -0.616), (-1.936, -14.955),
                              (-3.973, 14.826), (9.237, 11.964)]):
    hx, hy = -yd, -xp
    boolean_cut(mp, disc(f'mp_rim_hole_{i}', hx, hy, -0.15, 0.42, 3.0, 'dark', 28))
# Small perlage-style machined sinks for visual texture.
for i, (hx, hy, hr) in enumerate([(11.8, 8.8, 1.6), (14.4, 4.8, 1.4), (14.8, -4.2, 1.3), (-12.8, 5.2, 1.2),
                                  (7.8, 12.6, 1.4), (1.5, 15.2, 1.3), (-4.8, 15.0, 1.2), (12.6, -11.5, 1.2)]):
    boolean_cut(mp, disc(f'mp_sink_{i}', hx, hy, 0.48, hr, 0.08, 'dark', 48))
register(mp, 'main_plate', 'Основная платина Ø36,6 мм',
         'Несущая латунная платина калибра ETA/Unitas 6497-1 диаметром 16,5 линии (36,6 мм). В её банках расположены нижние камни колёсной системы, заводного барабана, анкерной вилки и противоударной опоры баланса, а с торца прорезан канал заводного штока. Координаты осей взяты из официального бюллетеня ETA CT 6497-1.',
         'plate', 'case', (0, 0, -0.15), 0, edge=0.05)

# Case clamps and dial fasteners on main plate rim.
clamp_objs = []
for i, ang in enumerate((28, 152)):
    a = math.radians(ang)
    cx, cy = 16.9 * math.cos(a), 16.9 * math.sin(a)
    clamp_objs.append(box(f'clamp_{i}', cx, cy, 0.62, 2.6, 1.5, 0.35, 'steel', a + math.pi / 2))
    clamp_objs.append(cylinder_between(f'clamp_screw_{i}', (cx - 0.8 * math.cos(a), cy - 0.8 * math.sin(a), 0.5),
                                       (cx + 0.8 * math.cos(a), cy + 0.8 * math.sin(a), 0.5), 0.5, 'steel', 28))
register(join('case_clamps', clamp_objs), 'case_clamps', 'Прижимы корпуса',
         'Пара фиксаторов на периметре платины, удерживающих механизм внутри часового корпуса.',
         'steel', 'case', (0, 0, 0.62), 0.25)

df_objs = []
for i, (dx, dy) in enumerate([(15.3, 5.4), (15.3, -5.4)]):
    df_objs.append(disc(f'df_tab_{i}', dx, dy, -1.02, 1.25, 0.22, 'steel', 36))
    df_objs.append(screw(f'df_screw_{i}', dx, dy, -1.18, 0.45, 0.4 * i, 'steel'))
register(join('dial_fasteners', df_objs), 'dial_fasteners', 'Держатели циферблата (поз. 1-2)',
         'Винтовые держатели циферблата (позиция 1-2 по каталогу ETA), прижимающие лапки циферблата к платине.',
         'steel', 'case', (15.3, 0, -1.05), -0.9)

# --- Parametric bridges anchored on exact jewel bores and screw holes ---
# Barrel bridge 18: covers centre wheel jewel (0,0), barrel bore and crown wheel seat (9.807, 0).
bb_z = 3.25
bb = disc('bb_base', 4.6, 7.2, bb_z, 6.6, 0.6, 'bridge', 96)
bb_parts = [bar_between('bb_arm1', (4.6, 7.2), BB_SCREWS[0], 4.4, bb_z, 0.6, 'bridge'),
            bar_between('bb_arm2', (4.6, 7.2), BB_SCREWS[1], 4.2, bb_z, 0.6, 'bridge'),
            bar_between('bb_arm3', (0, 0), CROWN_WHEEL_POS, 4.8, bb_z, 0.6, 'bridge'),
            bar_between('bb_arm4', CROWN_WHEEL_POS, BB_SCREWS[2], 4.0, bb_z, 0.6, 'bridge'),
            bar_between('bb_arm5', (0, 0), (4.6, 7.2), 5.2, bb_z, 0.6, 'bridge'),
            disc('bb_center_lobe', 0, 0, bb_z, 3.5, 0.6, 'bridge', 64),
            disc('bb_crown_lobe', CROWN_WHEEL_POS[0], CROWN_WHEEL_POS[1], bb_z, 3.1, 0.6, 'bridge', 64)]
for i, (sx, sy) in enumerate(BB_SCREWS):
    bb_parts.append(disc(f'bb_ear_{i}', sx, sy, bb_z, 2.1, 0.6, 'bridge', 48))
bb = boolean_union(bb, bb_parts)
boolean_cut(bb, disc('bb_barrel_hole', BARREL[0], BARREL[1], bb_z, 0.92, 2.0, 'dark', 40))
boolean_cut(bb, disc('bb_center_hole', 0, 0, bb_z, 0.88, 2.0, 'dark', 40))
boolean_cut(bb, disc('bb_crown_boss_hole', CROWN_WHEEL_POS[0], CROWN_WHEEL_POS[1], bb_z, 0.65, 2.0, 'dark', 32))
for i, (sx, sy) in enumerate(BB_SCREWS):
    boolean_cut(bb, disc(f'bb_shole_{i}', sx, sy, bb_z, 0.52, 2.0, 'dark', 32))
register(bb, 'barrel_bridge', 'Мост барабана с камнем центрального колеса (поз. 18)',
         'Мост барабана (Pos 18): удерживает верхнюю опору заводного барабана и верхний рубиновый камень центрального колеса на трёх цилиндрических винтах. На нём крепятся храповое и коронное колёса с кликом; гравировка оригинала «SEVENTEEN 17 JEWELS» располагается на его скошенном плече.',
         'bridge', 'case', (3.4, 3.4, bb_z), 1.65, edge=0.07)

# Train bridge 16: 3 ruby bearings at third, fourth and escape positions, 2 screws.
tb_z = 2.55
tb = disc('tb_core', -7.8, -0.6, tb_z, 4.2, 0.6, 'bridge', 72)
tb_parts = [bar_between('tb_b1', THIRD, FOURTH, 3.6, tb_z, 0.6, 'bridge'),
            bar_between('tb_b2', FOURTH, ESCAPE, 3.5, tb_z, 0.6, 'bridge'),
            bar_between('tb_b3', THIRD, TB_SCREWS[0], 3.5, tb_z, 0.6, 'bridge'),
            bar_between('tb_b4', ESCAPE, TB_SCREWS[1], 3.4, tb_z, 0.6, 'bridge'),
            bar_between('tb_b5', TB_SCREWS[0], TB_SCREWS[1], 3.0, tb_z, 0.6, 'bridge')]
for i, (jx, jy) in enumerate((THIRD, FOURTH, ESCAPE)):
    tb_parts.append(disc(f'tb_jlobe_{i}', jx, jy, tb_z, 2.05, 0.6, 'bridge', 48))
for i, (sx, sy) in enumerate(TB_SCREWS):
    tb_parts.append(disc(f'tb_sear_{i}', sx, sy, tb_z, 1.85, 0.6, 'bridge', 48))
tb = boolean_union(tb, tb_parts)
for i, (jx, jy) in enumerate((THIRD, FOURTH, ESCAPE)):
    boolean_cut(tb, disc(f'tb_jbore_{i}', jx, jy, tb_z, 0.58, 2.0, 'dark', 36))
for i, (sx, sy) in enumerate(TB_SCREWS):
    boolean_cut(tb, disc(f'tb_shole_{i}', sx, sy, tb_z, 0.46, 2.0, 'dark', 32))
register(tb, 'train_bridge', 'Мост колёсной передачи на три камня (поз. 16)',
         'Отдельный мост колёсной передачи (Pos 16) накрывает третье колесо, четвёртое (секундное) колесо и анкерное колесо; несёт три рубиновых подшипника и крепится двумя винтами. На калибре 6497 центральное колесо сидит не на нём, а в мосту барабана — отличительная особенность платформы Unitas.',
         'bridge', 'case', (-8.0, 0.2, tb_z), 1.35, edge=0.065)

# Pallet bridge 26: single ruby bore over pallet pivot and two symmetric screws.
pb_z = 3.18
pb = disc('pb_pivot_lobe', PALLET[0], PALLET[1], pb_z, 1.75, 0.5, 'bridge', 56)
pb_parts = [bar_between('pb_b1', PALLET, PB_SCREWS[0], 2.2, pb_z, 0.5, 'bridge'),
            bar_between('pb_b2', PALLET, PB_SCREWS[1], 2.2, pb_z, 0.5, 'bridge'),
            disc('pb_ear_0', PB_SCREWS[0][0], PB_SCREWS[0][1], pb_z, 1.55, 0.5, 'bridge', 44),
            disc('pb_ear_1', PB_SCREWS[1][0], PB_SCREWS[1][1], pb_z, 1.55, 0.5, 'bridge', 44)]
pb = boolean_union(pb, pb_parts)
boolean_cut(pb, disc('pb_jbore', PALLET[0], PALLET[1], pb_z, 0.42, 2.0, 'dark', 32))
boolean_cut(pb, box('pb_window', PALLET[0], -7.65, pb_z, 1.7, 1.0, 2.0, 'dark', 0))
for i, (sx, sy) in enumerate(PB_SCREWS):
    boolean_cut(pb, disc(f'pb_shole_{i}', sx, sy, pb_z, 0.42, 2.0, 'dark', 28))
register(pb, 'pallet_bridge', 'Мост анкерной вилки (поз. 26)',
         'Отдельный мост анкерной вилки (Pos 26) с верхним камнем оси вилки и характерным окном под плечами. Закреплён на двух винтах (Pos 906) независимо от моста баланса, что позволяет снимать вилку и баланс по отдельности.',
         'bridge', 'case', (-7.0, -8.0, pb_z), 2.35, edge=0.05)

# Balance cock 28-1 with ETACHRON regulator carrier and foot near the rim.
bc_z = 4.12
bc = disc('bc_foot', BC_SCREW[0], BC_SCREW[1], bc_z, 1.7, 0.54, 'bridge', 56)
bc_parts = [bar_between('bc_arm1', (-4.05, -14.9), (-3.9, -12.8), 2.7, bc_z, 0.54, 'bridge'),
            bar_between('bc_arm2', (-3.9, -12.8), BALANCE, 3.4, bc_z, 0.54, 'bridge'),
            disc('bc_head', BALANCE[0], BALANCE[1], bc_z, 2.85, 0.54, 'bridge', 64),
            bar_between('bc_stud_tab', BALANCE, (-6.6, -7.7), 2.1, bc_z, 0.54, 'bridge'),
            disc('bc_stud_lobe', -6.6, -7.7, bc_z, 1.35, 0.54, 'bridge', 40)]
bc = boolean_union(bc, bc_parts)
boolean_cut(bc, disc('bc_shock_bore', BALANCE[0], BALANCE[1], bc_z, 1.42, 2.0, 'dark', 48))
boolean_cut(bc, disc('bc_foot_hole', BC_SCREW[0], BC_SCREW[1], bc_z, 0.5, 2.0, 'dark', 32))
register(bc, 'balance_cock', 'Мост баланса (балансовая коковая опора, поз. 28-1)',
         'Мост баланса (Pos 28-1) на одном винте у края платины поддерживает верхнюю противоударную опору Incabloc, держатель питона ETACHRON и градусник. Форма моста и положения отверстий повторяют заводскую схему; плечо слегка упрощено параметрически.',
         'bridge', 'case', (-4.0, -12.8, bc_z), 4.25, edge=0.05)

# Bridge screw groups (separate selectable parts, sitting inside bores).
register(join('barrel_bridge_screws', [screw(f'bbs_{i}', x, y, bb_z + 0.44, 0.92, 0.5 * i, 'blued')
                                       for i, (x, y) in enumerate(BB_SCREWS)]),
         'barrel_bridge_screws', 'Три винта моста барабана',
         'Три цилиндрических винта (Pos 902) крепления моста барабана к платине; точные координаты отверстий взяты из чертежа ETA. Головки показаны синими для читаемости на сатиновом мосту.',
         'blued', 'case', (3.8, 3.0, bb_z + 0.44), 1.85)

register(join('train_bridge_screws', [screw(f'tbs_{i}', x, y, tb_z + 0.44, 0.86, 0.7 * i, 'blued')
                                      for i, (x, y) in enumerate(TB_SCREWS)]),
         'train_bridge_screws', 'Два винта моста колёсной передачи',
         'Пара цилиндрических винтов крепления моста колёсной передачи (по спецификации ETA на Pos 16 приходится 2 винта Pos 902).',
         'blued', 'case', (-12.0, 0.45, tb_z + 0.44), 1.55)

register(join('pallet_bridge_screws', [screw(f'pbs_{i}', x, y, pb_z + 0.37, 0.78, 0.3 * i, 'blued')
                                       for i, (x, y) in enumerate(PB_SCREWS)]),
         'pallet_bridge_screws', 'Два винта моста вилки (поз. 906)',
         'Два винта (Pos 906), фиксирующие мост анкерной вилки на платине.',
         'blued', 'case', (-7.02, -8.108, pb_z + 0.37), 2.5)

register(screw('balance_cock_screw', BC_SCREW[0], BC_SCREW[1], bc_z + 0.4, 0.88, 0.2, 'blued'),
         'balance_cock_screw', 'Винт моста баланса (поз. 902)',
         'Единственный винт крепления моста баланса к платине (по ETA — один винт Pos 902 на позицию 28).',
         'blued', 'case', (BC_SCREW[0], BC_SCREW[1], bc_z + 0.4), 4.4)

# --- Barrel, mainspring and barrel arbor ---
bar_z = 1.48
drum = ring('barrel_teeth', BARREL[0], BARREL[1], bar_z, 7.65, 6.9, 1.3, 'brass', tooth=90, root=7.3)
drum_bottom = disc('barrel_bottom', BARREL[0], BARREL[1], bar_z - 0.62, 7.15, 0.12, 'brass', 96)
boolean_cut(drum_bottom, disc('barrel_bot_hole', BARREL[0], BARREL[1], bar_z - 0.62, 0.5, 0.5, 'dark', 32))
# Open centre window on barrel cover to glimpse mainspring, like display reconstructions.
drum_cover = ring('barrel_cover_ring', BARREL[0], BARREL[1], bar_z + 0.63, 7.1, 5.6, 0.12, 'brass', 96)
register(join('barrel_drum', [drum, drum_bottom, drum_cover]), 'barrel_drum', 'Заводной барабан с зубчатым венцом (поз. 17)',
         'Полый заводной барабан (Pos 17) диаметром около 15,3 мм с внешним зубчатым венцом. Вращается вокруг неподвижной при работе оси и через боковые зубья вращает центральный триб; запас хода калибра 6497-1 составляет около 46 часов.',
         'brass', 'winding', (BARREL[0], BARREL[1], bar_z), 0.65, {'type': 'spin', 'rate': -0.011})

ms = spiral_ribbon('mainspring', BARREL[0], BARREL[1], bar_z, 1.05, 6.55, 6.5, 'blued', width=0.11, height=0.92)
register(ms, 'mainspring', 'Заводная пружина (внутри барабана)',
         'Витая стальная пружина внутри барабана: один конец закреплён за крюк барабана, другой — за вал барабана. Показана в разрезе скрываемой крышки для наглядности; её масштаб витков иллюстративный.',
         'blued', 'winding', (BARREL[0], BARREL[1], bar_z), 0.55, {'type': 'breathe', 'amp': 0.025, 'freqHz': 0.4})

bar_arbor = join('barrel_arbor', [
    disc('ba_core', BARREL[0], BARREL[1], bar_z + 0.2, 0.46, 2.2, 'steel', 40),
    box('ba_square', BARREL[0], BARREL[1], bar_z + 1.18, 0.78, 0.78, 0.45, 'steel', 0.4),
])
register(bar_arbor, 'barrel_arbor', 'Вал барабана с квадратом под храповое колесо',
         'Ось заводного барабана: проходит через отверстия платины и моста барабана и несёт квадрат под храповое колесо. Во время работы часов вал удерживается храповиком от обратного вращения, а пружина раскручивает барабан.',
         'steel', 'winding', (BARREL[0], BARREL[1], bar_z + 0.2), 0.85)

# --- Ratchet wheel, crown wheel, click and click spring on barrel bridge ---
rw_z = 3.82
rw = gear('ratchet_wheel', BARREL[0], BARREL[1], rw_z, 5.05, 0.32, 68, 'steel', bore=0.28, spokes=0)
# Skeletonized ratchet cutouts like Swiss ratchet wheels: cut 4 crescent/round holes.
for i in range(4):
    a = i * math.tau / 4 + 0.4
    hx = BARREL[0] + 3.2 * math.cos(a)
    hy = BARREL[1] + 3.2 * math.sin(a)
    boolean_cut(rw, disc(f'rw_hole_{i}', hx, hy, rw_z, 1.05, 1.0, 'dark', 32))
register(rw, 'ratchet_wheel', 'Храповое (заводное) колесо (поз. 23)',
         'Большое стальное храповое колесо сидит на квадрате вала барабана над мостом барабана. При вращении заводной головки коронное колесо вращает его в сторону натяжения пружины, а клик удерживает от самопроизвольной размотки.',
         'steel', 'winding', (BARREL[0], BARREL[1], rw_z), 2.85, {'type': 'spin', 'rate': 0.04})

register(screw('ratchet_wheel_screw', BARREL[0], BARREL[1], rw_z + 0.28, 1.05, 0.5, 'blued'),
         'ratchet_wheel_screw', 'Винт храпового колеса (поз. 905)',
         'Крупный винт (Pos 905) на оси барабана, прижимающий храповое колесо к квадрату вала.',
         'blued', 'winding', (BARREL[0], BARREL[1], rw_z + 0.28), 3.05)

cw_z = 3.78
cw = gear('crown_wheel', CROWN_WHEEL_POS[0], CROWN_WHEEL_POS[1], cw_z, 3.9, 0.32, 46, 'steel', bore=0.5, spokes=0, module=0.16)
for i in range(5):
    a = i * math.tau / 5
    hx = CROWN_WHEEL_POS[0] + 2.3 * math.cos(a)
    hy = CROWN_WHEEL_POS[1] + 2.3 * math.sin(a)
    boolean_cut(cw, disc(f'cw_hole_{i}', hx, hy, cw_z, 0.68, 1.0, 'dark', 24))
register(cw, 'crown_wheel', 'Коронное колесо (поз. 20)',
         'Коронное колесо (Pos 20) передаёт вращение от заводного триба на штоке к храповому колесу. Устанавливается на своём плече моста барабана под отдельным винтом с левой резьбой — на что обращает внимание документация ETA.',
         'steel', 'winding', (CROWN_WHEEL_POS[0], CROWN_WHEEL_POS[1], cw_z), 2.85, {'type': 'spin', 'rate': -0.25})

register(ring('crown_wheel_ring', CROWN_WHEEL_POS[0], CROWN_WHEEL_POS[1], cw_z - 0.26, 1.35, 0.62, 0.16, 'steel', 48),
         'crown_wheel_ring', 'Кольцо коронного колеса (поз. 19)',
         'Опорное кольцо (Pos 19) под коронным колесом: служит промежуточной опорой и осевой шайбой между мостом барабана и втулкой колеса.',
         'steel', 'winding', (CROWN_WHEEL_POS[0], CROWN_WHEEL_POS[1], cw_z - 0.26), 2.7)

register(screw('crown_wheel_screw', CROWN_WHEEL_POS[0], CROWN_WHEEL_POS[1], cw_z + 0.26, 0.95, 1.1, 'blued'),
         'crown_wheel_screw', 'Винт коронного колеса с левой резьбой (поз. 903)',
         'Винт (Pos 903) с левой резьбой: для снятия коронного колеса его отвинчивают по часовой стрелке, как указано в руководствах по разборке 6497.',
         'blued', 'winding', (CROWN_WHEEL_POS[0], CROWN_WHEEL_POS[1], cw_z + 0.26), 3.05)

# Click pawl engaging ratchet perimeter on the bridge, with C-shaped click spring and screw.
click_ang = math.radians(118)
ct_x = BARREL[0] + 5.15 * math.cos(click_ang)
ct_y = BARREL[1] + 5.15 * math.sin(click_ang)
click_piv = (ct_x - 1.7, ct_y + 0.9)
click = join('click', [
    bar_between('click_beak', click_piv, (ct_x, ct_y), 1.05, rw_z, 0.26, 'steel'),
    disc('click_boss', click_piv[0], click_piv[1], rw_z, 0.95, 0.26, 'steel', 36),
    box('click_beak_tip', ct_x + 0.3, ct_y - 0.2, rw_z, 1.1, 0.6, 0.26, 'steel', 0.6),
])
register(click, 'click', 'Клик (собачка) (поз. 22)',
         'Заходит зубом в храповое колесо и пропускает его только в направлении завода пружины. При оттягивании клика через спусковой крючок пружина разблокируется для аккуратной размотки (спуск завода).',
         'steel', 'winding', (click_piv[0], click_piv[1], rw_z), 2.88)

cs = arc_strip('click_spring', click_piv[0] + 0.4, click_piv[1] - 0.2, 1.55, 1.82, -40, 135, rw_z, 0.14, 'blued', 40)
register(cs, 'click_spring', 'Пружина клика (поз. 21)',
         'Плоская изогнутая пружина (Pos 21), поджимающая клик к венцу храпового колеса и удерживающая его в зацеплении.',
         'blued', 'winding', (click_piv[0] + 0.4, click_piv[1] - 0.2, rw_z), 2.82)

register(screw('click_screw', click_piv[0], click_piv[1], rw_z + 0.2, 0.7, 0.9, 'steel'),
         'click_screw', 'Винт клика (поз. 904)',
         'Винт (Pos 904) крепления клика на мосту барабана вокруг собственной оси.',
         'steel', 'winding', (click_piv[0], click_piv[1], rw_z + 0.2), 3.02)

# --- Horizontal winding stem and crown (axis along Blender X, by = 0) ---
stem_z = -0.15
stem_main = cylinder_between('stem_shaft', (10.2, 0, stem_z), (24.6, 0, stem_z), 0.48, 'steel', 36)
stem_square = box('stem_square', 15.8, 0, stem_z, 3.6, 0.78, 0.78, 'steel')
stem_groove = cylinder_between('stem_neck', (12.2, 0, stem_z), (14.5, 0, stem_z), 0.36, 'steel', 32)
register(join('winding_stem', [stem_main, stem_square, stem_groove]), 'winding_stem', 'Заводной шток (поз. 5)',
         'Стальной заводной шток (Pos 5), проходящий через канал платины параллельно плоскости механизма в позиции 3 часа. Имеет заводное и второе (перевод стрелок) положения; в базовой позиции закреплён неподвижно, так как ось движения в движке вертикальна.',
         'steel', 'winding', (17.4, 0, stem_z), -0.7)

crown_parts = [cylinder_between('crown_body', (24.0, 0, stem_z), (27.2, 0, stem_z), 3.35, 'steel', 64)]
# Knurling ridges around crown rim.
for i in range(28):
    a = i * math.tau / 28
    yy, zz = 3.34 * math.cos(a), stem_z + 3.34 * math.sin(a)
    crown_parts.append(cylinder_between(f'crown_knurl_{i}', (24.1, yy, zz), (27.1, yy, zz), 0.15, 'steel', 12))
crown_parts.append(cylinder_between('crown_cap', (27.1, 0, stem_z), (27.35, 0, stem_z), 2.95, 'steel', 56))
register(join('crown', crown_parts), 'crown', 'Заводная головка (корона)',
         'Наружная рифлёная заводная головка на конце штока. В карманном исполнении Lépine шток находится на оси 12 часов; на наручных часах и в нашем виде циферблата корона расположена на 3 часах.',
         'steel', 'winding', (25.7, 0, stem_z), -0.5)

register(pinion_x('winding_pinion', 13.55, 0, stem_z, 0.96, 1.15, 12, 'steel'),
         'winding_pinion', 'Заводной триб (поз. 3)',
         'Ведущий заводной триб на штоке в прорези платины. При положении короны «завод» через зацепление с коронным колесом вращает храповик и натягивает пружину.',
         'steel', 'winding', (13.55, 0, stem_z), -0.85)

sliding_p = pinion_x('sliding_pinion', 11.85, 0, stem_z, 1.04, 1.25, 10, 'steel')
register(join('sliding_pinion', [sliding_p]), 'sliding_pinion', 'Скользящий триб / муфта (поз. 4)',
         'Скользящий триб (поз. 4) перемещается вдоль штока под действием вилки коромысла: в первом положении передаёт вращение коронному/заводному узлу, во втором (вытянутой короне) включает перевод стрелок через колёсную цепочку ремонтуара.',
         'steel', 'winding', (11.85, 0, stem_z), -0.95)

# --- Keyless works on dial side of main plate (bz around -1.1 .. -1.7) ---
# Positions chosen on dial side so setting wheels 8/9, minute wheel 10 and hour wheel 29 mesh cleanly.
SET_W2 = (11.52, -0.25)
SET_W1 = (9.32, 1.20)
MINUTE_W = (5.70, 3.80)

sl_lev_piv = (10.6, 5.6)
sl_lev = join('setting_lever', [
    bar_between('sl_arm1', sl_lev_piv, (13.6, 2.0), 1.15, -1.45, 0.22, 'steel'),
    bar_between('sl_arm2', sl_lev_piv, (7.6, 8.4), 1.0, -1.45, 0.22, 'steel'),
    disc('sl_piv_disc', sl_lev_piv[0], sl_lev_piv[1], -1.45, 1.05, 0.22, 'steel', 36),
    disc('sl_finger', 13.6, 2.0, -1.45, 0.62, 0.22, 'steel', 28),
])
register(sl_lev, 'setting_lever', 'Рычаг переключения / тирета (поз. 2)',
         'Первый рычаг механизма перевода стрелок на циферблатной стороне платины (Pos 2, ставится по сборочной схеме ETA сразу после платины). Передаёт вытягивание штока на коромысло и фиксируется специальным винтом Pos 900.',
         'steel', 'winding', (sl_lev_piv[0], sl_lev_piv[1], -1.45), -1.45)

register(screw('setting_lever_screw', sl_lev_piv[0], sl_lev_piv[1], -1.26, 0.78, 0.2, 'steel'),
         'setting_lever_screw', 'Специальный винт рычага (поз. 900)',
         'Специальный винт Pos 900 крепления рычага переключения к платине. По инструкции ETA при извлечении штока его отпускают не более чем на два оборота, удерживая рычаг поджатым.',
         'steel', 'winding', (sl_lev_piv[0], sl_lev_piv[1], -1.26), -1.32)

yoke_piv = (14.2, -4.6)
yoke = join('yoke', [
    disc('yoke_piv', yoke_piv[0], yoke_piv[1], -1.12, 1.05, 0.2, 'steel', 36),
    bar_between('yoke_arm1', yoke_piv, (12.9, -1.4), 0.85, -1.12, 0.2, 'steel'),
    bar_between('yoke_fork1', (12.9, -1.4), (10.9, -1.4), 0.55, -1.05, 0.24, 'steel'),
    bar_between('yoke_fork2', (12.9, 1.4), (10.9, 1.4), 0.55, -1.05, 0.24, 'steel'),
    bar_between('yoke_link', (12.9, -1.4), (12.9, 1.4), 0.55, -1.05, 0.24, 'steel'),
])
register(yoke, 'yoke', 'Коромысло муфты (поз. 6)',
         'Рычаг-коромысло (Pos 6) с U-образной вилкой, охватывающей канавку скользящего триба. Под действием рычага переключения поворачивается вокруг своей оси и сдвигает муфту вдоль штока.',
         'steel', 'winding', (13.2, -2.4, -1.1), -1.2)

ysp = join('yoke_spring', [
    bar_between('ys_leg1', (15.4, -3.6), (14.4, -1.4), 0.24, -1.26, 0.14, 'blued'),
    bar_between('ys_leg2', (14.4, -1.4), (13.4, -3.1), 0.24, -1.26, 0.14, 'blued'),
])
register(ysp, 'yoke_spring', 'Пружина коромысла (поз. 7)',
         'Проволочная V-образная пружина (Pos 7), удерживающая коромысло в одном из двух устойчивых положений — завод или перевод стрелок.',
         'blued', 'winding', (14.4, -2.5, -1.26), -1.26)

for key, pos, rate, nm_ru, desc in [
    ('setting_wheel_1', SET_W1, 0.08, 'Переводное колесо (поз. 8)',
     'Малое колесо промежуточной передачи (Pos 8) на циферблатной стороне: по каталогу ETA позиции 8 и 9 — взаимозаменяемые идентичные колёса. Передают вращение от скользящего триба к минутному колесу.'),
    ('setting_wheel_2', SET_W2, -0.1, 'Промежуточное переводное колесо (поз. 9)',
     'Второе вексельное/переводное колесо (Pos 9, идентично позиции 8). Вместе с поз. 8 замыкает цепочку от муфты штока к минутному колесу при вытянутой для перевода стрелок головке.'),
]:
    sw = gear(key, pos[0], pos[1], -1.2, 1.1, 0.2, 16, 'steel', bore=0.14, spokes=0, module=0.13)
    register(sw, key, nm_ru, desc, 'steel', 'winding', (pos[0], pos[1], -1.2), -1.62, {'type': 'spin', 'rate': rate})

# Minute wheel with four lightening holes (as drawn for Pos 10 in the ETA catalogue).
mw = gear('minute_wheel', MINUTE_W[0], MINUTE_W[1], -1.2, 2.85, 0.22, 36, 'steel', bore=0.18, spokes=0, module=0.16)
for i in range(4):
    a = i * math.pi / 2 + 0.4
    boolean_cut(mw, disc(f'mw_hole_{i}', MINUTE_W[0] + 1.85 * math.cos(a), MINUTE_W[1] + 1.85 * math.sin(a), -1.2, 0.52, 1.0, 'dark', 24))
register(mw, 'minute_wheel', 'Минутное колесо в сборе (поз. 10)',
         'Ступенчатое минутное колесо (Pos 10, поставляется собранным) с характерными четырьмя круглыми отверстиями. Зацепляется с часовым колесом на центральной оси и переводными колёсами ремонтуара; обеспечивает пересчёт 12:1 к часовому колесу.',
         'steel', 'winding', (MINUTE_W[0], MINUTE_W[1], -1.2), -1.78, {'type': 'spin', 'rate': -0.0333333333})

register(disc('minute_wheel_post', MINUTE_W[0], MINUTE_W[1], -0.95, 0.24, 1.1, 'steel', 24),
         'minute_wheel_post', 'Штифт минутного колеса',
         'Неподвижная ось-штифт на платине, на которой вращается минутное колесо.',
         'steel', 'winding', (MINUTE_W[0], MINUTE_W[1], -0.95), -1.1)

# Setting lever jumper 11 with pointed tail and its screw 901.
jumper_pts = [(8.0, 5.6), (10.2, 5.0), (12.6, 6.0), (14.6, 8.4), (14.1, 9.2), (11.6, 8.4), (9.6, 9.2), (7.8, 8.2), (7.2, 6.6)]
jumper = extrude('setting_lever_jumper', jumper_pts, -1.75, -1.53, 'steel')
boolean_cut(jumper, disc('jumper_hole', 8.9, 6.8, -1.64, 0.42, 1.0, 'dark', 28))
register(jumper, 'setting_lever_jumper', 'Фиксатор рычага переключения (поз. 11)',
         'Пружинная пластина-фиксатор (Pos 11, «sautoir de tirette») с длинным хвостом, удерживающая рычаг переключения и шток в выбранной позиции. Устанавливается последним в группе механизма перевода стрелок под потайной винт Pos 901.',
         'steel', 'winding', (10.6, 7.2, -1.64), -1.95)

register(screw('jumper_screw', 8.9, 6.8, -1.49, 0.62, 0.6, 'steel'),
         'jumper_screw', 'Винт фиксатора рычага (поз. 901)',
         'Потайной винт Pos 901, крепящий фиксатор рычага к платине.',
         'steel', 'winding', (8.9, 6.8, -1.49), -2.08)

# --- Going train: centre, third, fourth (seconds) and escape wheels with exact tooth counts ---
# Centre wheel 80 teeth (Pos 15) + pinion meshing with barrel teeth.
cw_ring = gear('center_wheel_gear', CENTER[0], CENTER[1], 1.25, 40 * M1, 0.18, 80, 'brass', bore=0.26, spokes=5, module=M1)
cp_pinion = ring('center_pinion', CENTER[0], CENTER[1], 1.48, 6 * M1 + 0.1, 0.26, 0.5, 'steel', tooth=12, root=6 * M1 - 0.12)
c_staff = disc('center_staff', CENTER[0], CENTER[1], 1.0, 0.3, 4.4, 'steel', 32)
register(join('center_wheel', [cw_ring, cp_pinion, c_staff]), 'center_wheel', 'Центральное колесо (80 зубьев) и вал (поз. 15)',
         'Центральное колесо (Pos 15) с 80 зубьями, на котором сидит минутная передача. Получает энергию от зубьев барабана через центральный триб и совершает один оборот в час (0,1°/с). Верхняя опора — рубин в мосту барабана, нижняя — в платине.',
         'brass', 'train', (CENTER[0], CENTER[1], 1.25), 1.0, SPIN_CENTER)

# Third wheel 60 teeth + 10-leaf pinion (Pos 13).
tw_gear = gear('third_wheel_gear', THIRD[0], THIRD[1], 1.85, 30 * M2, 0.17, 60, 'brass', bore=0.14, spokes=5, module=M2)
tp_pinion = ring('third_pinion', THIRD[0], THIRD[1], 1.25, 5 * M2 + 0.08, 0.13, 0.42, 'steel', tooth=10, root=5 * M2 - 0.1)
t_staff = disc('third_staff', THIRD[0], THIRD[1], 1.25, 0.16, 2.5, 'steel', 24)
register(join('third_wheel', [tw_gear, tp_pinion, t_staff]), 'third_wheel', 'Третье колесо (60 зубьев) с трибом на 10 лопастей (поз. 13)',
         'Третье колесо передачи (Pos 13, в швейцарской номенклатуре также промежуточное): венец на 60 зубьев входит в зацепление с трибом секундного колеса (8 лопастей), а его триб на 10 лопастей принимает усилие от центрального колеса (80/10 = 8). Полный оборот — каждые 7,5 минуты.',
         'brass', 'train', (THIRD[0], THIRD[1], 1.55), 1.06, SPIN_THIRD)

# Fourth / seconds wheel 70 teeth + 8-leaf pinion + long lower pivot carrying small seconds hand (Pos 14).
fw_gear = gear('fourth_wheel_gear', FOURTH[0], FOURTH[1], 1.25, 35 * M3, 0.16, 70, 'brass', bore=0.12, spokes=5, module=M3)
fp_pinion = ring('fourth_pinion', FOURTH[0], FOURTH[1], 1.85, 4 * M3 + 0.07, 0.11, 0.4, 'steel', tooth=8, root=4 * M3 - 0.08)
f_staff = cylinder_between('fourth_long_pivot', (FOURTH[0], FOURTH[1], -1.9), (FOURTH[0], FOURTH[1], 2.3), 0.12, 'steel', 24)
register(join('fourth_wheel', [fw_gear, fp_pinion, f_staff]), 'fourth_wheel', 'Секундное (четвёртое) колесо на 70 зубьев с длинной осью (поз. 14)',
         'Четвёртое колесо — «секундное колесо» (Pos 14, Roue de seconde) с трибом на 8 лопастей и венцом на 70 зубьев. Делает ровно один оборот в минуту (6°/с): его длинный нижний хвостовик проходит сквозь платину и несёт малую секундную стрелку на вспомогательной шкале на 9 часах у калибра 6497. В калибре 6498 это колесо расположено иначе — малая секунда на 6 часах.',
         'brass', 'train', (FOURTH[0], FOURTH[1], 1.25), 1.12, SPIN_FOURTH)

# Escape wheel with 15 club teeth and 7-leaf pinion (Pos 12).
ew_parts = [ring('escape_rim', ESCAPE[0], ESCAPE[1], 1.95, 1.62, 1.28, 0.13, 'steel', n=60)]
ew_parts.append(disc('escape_hub', ESCAPE[0], ESCAPE[1], 1.95, 0.38, 0.2, 'steel', 28))
for i in range(4):
    a = i * math.pi / 2
    ew_parts.append(bar_between(f'escape_spoke_{i}', (ESCAPE[0], ESCAPE[1]),
                                (ESCAPE[0] + 1.45 * math.cos(a), ESCAPE[1] + 1.45 * math.sin(a)), 0.16, 1.95, 0.12, 'steel'))
# 15 club-shaped escape teeth with hooked impulse tip.
for i in range(15):
    a = i * math.tau / 15
    r0, r1 = 1.48, 2.52
    ux, uy = math.cos(a), math.sin(a)
    tx, ty = -uy, ux
    pts = [
        (ESCAPE[0] + r0 * ux - 0.05 * tx, ESCAPE[1] + r0 * uy - 0.05 * ty),
        (ESCAPE[0] + r1 * ux - 0.06 * tx, ESCAPE[1] + r1 * uy - 0.06 * ty),
        (ESCAPE[0] + (r1 + 0.12) * ux + 0.24 * tx, ESCAPE[1] + (r1 + 0.12) * uy + 0.24 * ty),
        (ESCAPE[0] + (r1 - 0.18) * ux + 0.26 * tx, ESCAPE[1] + (r1 - 0.18) * uy + 0.26 * ty),
        (ESCAPE[0] + (r0 + 0.15) * ux + 0.08 * tx, ESCAPE[1] + (r0 + 0.15) * uy + 0.08 * ty),
    ]
    ew_parts.append(extrude(f'club_tooth_{i}', pts, 1.88, 2.02, 'steel'))
ew_parts.append(ring('escape_pinion', ESCAPE[0], ESCAPE[1], 1.25, 3.5 * M3 + 0.06, 0.1, 0.42, 'steel', tooth=7, root=3.5 * M3 - 0.07))
ew_parts.append(disc('escape_staff', ESCAPE[0], ESCAPE[1], 1.35, 0.11, 2.3, 'steel', 24))
register(join('escape_wheel', ew_parts), 'escape_wheel', 'Анкерное колесо на 15 зубьев с трибом (поз. 12)',
         'Стальное анкерное колесо (Pos 12) с 15 клубообразными зубьями и трибом на 7 лопастей. При частоте баланса 2,5 Гц (18 000 полуколебаний в час) колесо делает пять полушагов по 12° в секунду и совершает полный оборот ровно за 6 секунд.',
         'steel', 'train', (ESCAPE[0], ESCAPE[1], 1.85), 1.18, STEP_ESCAPE)

# --- Swiss lever escapement: pallet fork, stones, staff, banking pins, bridge & jewels ---
ang_p_from_e = math.atan2(PALLET[1] - ESCAPE[1], PALLET[0] - ESCAPE[0])
R_STONE = 2.46
ENTRY_POS = (ESCAPE[0] + R_STONE * math.cos(ang_p_from_e + math.radians(30)),
             ESCAPE[1] + R_STONE * math.sin(ang_p_from_e + math.radians(30)))
EXIT_POS = (ESCAPE[0] + R_STONE * math.cos(ang_p_from_e - math.radians(30)),
            ESCAPE[1] + R_STONE * math.sin(ang_p_from_e - math.radians(30)))

# Direction from pallet pivot toward balance for lever shaft and horns.
dx_pb, dy_pb = BALANCE[0] - PALLET[0], BALANCE[1] - PALLET[1]
L_pb = math.hypot(dx_pb, dy_pb)
ux_pb, uy_pb = dx_pb / L_pb, dy_pb / L_pb
fork_end = (PALLET[0] + 3.32 * ux_pb, PALLET[1] + 3.32 * uy_pb)
perp_x, perp_y = -uy_pb, ux_pb

fork = join('pallet_fork', [
    disc('fork_boss', PALLET[0], PALLET[1], 1.95, 0.58, 0.2, 'steel', 36),
    bar_between('fork_arm_entry', PALLET, ENTRY_POS, 0.38, 1.95, 0.18, 'steel'),
    bar_between('fork_arm_exit', PALLET, EXIT_POS, 0.38, 1.95, 0.18, 'steel'),
    bar_between('fork_shaft', PALLET, (PALLET[0] + 2.95 * ux_pb, PALLET[1] + 2.95 * uy_pb), 0.3, 1.95, 0.18, 'steel'),
    # Two horns straddling the impulse jewel at balance roller.
    bar_between('horn_left', (fork_end[0] - 0.22 * perp_x, fork_end[1] - 0.22 * perp_y),
                (fork_end[0] + 0.28 * ux_pb - 0.3 * perp_x, fork_end[1] + 0.28 * uy_pb - 0.3 * perp_y), 0.16, 1.95, 0.18, 'steel'),
    bar_between('horn_right', (fork_end[0] + 0.22 * perp_x, fork_end[1] + 0.22 * perp_y),
                (fork_end[0] + 0.28 * ux_pb + 0.3 * perp_x, fork_end[1] + 0.28 * uy_pb + 0.3 * perp_y), 0.16, 1.95, 0.18, 'steel'),
    # Guard pin below horns.
    disc('guard_pin', fork_end[0] + 0.3 * ux_pb, fork_end[1] + 0.3 * uy_pb, 1.76, 0.07, 0.24, 'steel', 16),
])
register(fork, 'pallet_fork', 'Анкерная вилка с рожками и предохранительным штифтом (поз. 25)',
         'Качающаяся стальная вилка (Pos 25) со швейцарским прямым анкерным спуском: рожки взаимодействуют с импульсным камнем двойного ролика баланса, а предохранительный штифт работает с малым роликом. Совершает колебания с частотой 2,5 Гц в такт балансу. Ось колебания в модели совпадает с осью вилки на чертеже ETA.',
         'steel', 'escapement', (PALLET[0], PALLET[1], 1.95), 1.85, OSC_PALLET)

for key, spos, nm, desc in [
    ('entry_pallet', ENTRY_POS, 'Входная паллета (рубиновый камень)',
     'Входной рубиновый камень вилки: запирает зуб анкерного колеса и подаёт импульс энергии при разблокировке. Закреплён на плече вилки и качается вместе с ней вокруг оси вилки.'),
    ('exit_pallet', EXIT_POS, 'Выходная паллета (рубиновый камень)',
     'Выходной рубиновый камень вилки: поочерёдно со входной паллетой удерживает анкерное колесо между импульсами. Разнесение паллет соответствует углу спана около 60° (2,5 зуба анкерного колеса).'),
]:
    # Orient stone bar tangentially to escape wheel rim.
    tang_ang = math.atan2(spos[1] - ESCAPE[1], spos[0] - ESCAPE[0]) + math.pi / 2
    st_obj = box(key, spos[0], spos[1], 1.95, 0.88, 0.32, 0.3, 'ruby', tang_ang)
    register(st_obj, key, nm, desc, 'ruby', 'escapement', (PALLET[0], PALLET[1], 1.95), 1.92, OSC_PALLET, edge=0.03)

register(disc('pallet_staff', PALLET[0], PALLET[1], 1.72, 0.15, 2.6, 'steel', 24),
         'pallet_staff', 'Ось анкерной вилки',
         'Стальная ось вилки, нижний конец которой вращается в камне платины, а верхний — в рубине моста вилки.',
         'steel', 'escapement', (PALLET[0], PALLET[1], 1.72), 1.75, OSC_PALLET)

bp1 = (PALLET[0] + 1.45 * ux_pb + 0.52 * perp_x, PALLET[1] + 1.45 * uy_pb + 0.52 * perp_y)
bp2 = (PALLET[0] + 1.45 * ux_pb - 0.52 * perp_x, PALLET[1] + 1.45 * uy_pb - 0.52 * perp_y)
register(join('pallet_banking_pins', [disc('bp1', bp1[0], bp1[1], 1.65, 0.13, 0.9, 'brass', 20),
                                      disc('bp2', bp2[0], bp2[1], 1.65, 0.13, 0.9, 'brass', 20)]),
         'pallet_banking_pins', 'Банкинговые штифты ограничения хода вилки',
         'Два латунных штифта по сторонам плеча вилки: ограничивают угол размаха анкерной вилки и задают фазу запирания паллет на зубьях анкерного колеса.',
         'brass', 'escapement', (PALLET[0], PALLET[1], 1.65), 1.6)

# --- Balance wheel, staff, double roller, impulse jewel, hairspring, balance cock fittings ---
BAL_Z = 2.55
bw_items = [ring('balance_rim', BALANCE[0], BALANCE[1], BAL_Z, 6.6, 5.85, 0.46, 'gold', 120)]
bw_items.append(ring('balance_hub', BALANCE[0], BALANCE[1], BAL_Z, 0.82, 0.26, 0.52, 'steel', 48))
for i in range(3):
    a = i * math.tau / 3 + 0.3
    length = 5.85 - 0.6
    mid = 0.6 + length / 2
    bw_items.append(box(f'balance_spoke_{i}', BALANCE[0] + math.cos(a) * mid, BALANCE[1] + math.sin(a) * mid,
                        BAL_Z, length, 0.42, 0.34, 'gold', a))
# Timing screws around balance rim (traditional screwed balance character).
for i in range(16):
    a = i * math.tau / 16 + 0.1
    sx = BALANCE[0] + 6.62 * math.cos(a)
    sy = BALANCE[1] + 6.62 * math.sin(a)
    bw_items.append(cylinder_between(f'timing_screw_{i}', (sx - 0.32 * math.cos(a), sy - 0.32 * math.sin(a), BAL_Z),
                                     (sx + 0.26 * math.cos(a), sy + 0.26 * math.sin(a), BAL_Z), 0.22, 'brass', 20))
register(join('balance_wheel', bw_items), 'balance_wheel', 'Балансовое колесо с регулировочными винтами (поз. 27)',
         'Крупное балансовое колесо (Pos 27) диаметром около 13,2 мм с тремя спицами и винтами балансировки/коррекции по ободу. Осциллирует с частотой 2,5 Гц (период 0,4 с, 18 000 полуколебаний в час) с амплитудой, увеличенной для наглядности.',
         'gold', 'balance', (BALANCE[0], BALANCE[1], BAL_Z), 3.05, OSC_BALANCE)

b_staff = join('balance_staff', [
    cylinder_between('bs_lower', (BALANCE[0], BALANCE[1], -0.55), (BALANCE[0], BALANCE[1], 2.5), 0.15, 'steel', 28),
    cylinder_between('bs_upper', (BALANCE[0], BALANCE[1], 2.5), (BALANCE[0], BALANCE[1], 4.4), 0.12, 'steel', 24),
    disc('bs_collet', BALANCE[0], BALANCE[1], 3.2, 0.42, 0.22, 'steel', 28),
])
register(b_staff, 'balance_staff', 'Ось баланса с шпоночным сиденьем спирали',
         'Стальная ось баланса с утолщёнными цапфами в опорах и посадкой для колетки спирали. Вместе с балансовым колесом совершает крутильные колебания в двух противоударных рубиновых опорах.',
         'steel', 'balance', (BALANCE[0], BALANCE[1], 1.9), 3.0, OSC_BALANCE)

dr = join('double_roller', [
    disc('roller_table', BALANCE[0], BALANCE[1], 2.02, 1.22, 0.16, 'steel', 48),
    disc('safety_roller', BALANCE[0], BALANCE[1], 1.82, 0.92, 0.12, 'steel', 40),
])
register(dr, 'double_roller', 'Двойной ролик баланса (большой и предохранительный)',
         'Двухъярусный ролик на оси баланса: большой столик несёт импульсный камень и взаимодействует с рожками вилки, малый — с предохранительным штифтом для защиты от неправильного прохода вилки при ударе.',
         'steel', 'balance', (BALANCE[0], BALANCE[1], 1.95), 2.85, OSC_BALANCE)

# Ruby impulse pin on roller table, on the line between balance and pallet pivot.
imp_r = 1.06
IMP_POS = (BALANCE[0] - ux_pb * imp_r, BALANCE[1] - uy_pb * imp_r)
register(disc('impulse_jewel', IMP_POS[0], IMP_POS[1], 1.94, 0.14, 0.32, 'ruby', 24),
         'impulse_jewel', 'Импульсный рубиновый камень (эллипс ролика)',
         'Цилиндрический рубиновый импульсный камень на ролике баланса — один из 17 камней калибра. При каждом проходе баланса через нейтральную зону входит между рожками анкерной вилки и передаёт/принимает импульс энергии. Ось качания совпадает с осью баланса.',
         'ruby', 'balance', (BALANCE[0], BALANCE[1], 1.94), 2.9, OSC_BALANCE)

# Hairspring with ~11 turns and stud at outer coil.
hs = spiral('hairspring', BALANCE[0], BALANCE[1], 3.18, 0.52, 2.65, 10.5, 'blued', tube=0.026)
register(hs, 'hairspring', 'Волосяная (спиральная) пружина баланса',
         'Тонкая плоская спиральная пружина с внешним закреплением в держателе питона (студе) и внутренним — на колетке оси баланса. В модели показана цветной сталисто-синей для читаемости и совершает дыхательные деформации в такт с балансом; крутильный момент её деформации определяет период колебаний баланса.',
         'blued', 'balance', (BALANCE[0], BALANCE[1], 3.18), 3.4, {'type': 'breathe', 'amp': 0.03, 'freqHz': 2.5})

stud_ang = 0.9
stud_pos = (BALANCE[0] + 2.68 * math.cos(stud_ang), BALANCE[1] + 2.68 * math.sin(stud_ang))
register(box('hairspring_stud', stud_pos[0], stud_pos[1], 3.25, 0.42, 0.42, 0.6, 'brass', stud_ang),
         'hairspring_stud', 'Питон (штифт закрепления спирали)',
         'Латунный штифт внешнего закрепления волосяной спирали, фиксируемый в держателе питона ETACHRON (поз. 28-2) на мосту баланса.',
         'brass', 'balance', (stud_pos[0], stud_pos[1], 3.25), 3.5)

# ETACHRON stud support and regulator index arms on balance cock.
reg = join('regulator_index', [
    arc_strip('stud_support_ring', BALANCE[0], BALANCE[1], 2.05, 2.38, -40, 130, 4.52, 0.2, 'steel', 40),
    bar_between('index_arm_a', (BALANCE[0] + 2.0 * math.cos(0.4), BALANCE[1] + 2.0 * math.sin(0.4)),
                (BALANCE[0] + 3.1 * math.cos(0.4), BALANCE[1] + 3.1 * math.sin(0.4)), 0.42, 4.5, 0.22, 'steel'),
    bar_between('index_arm_b', (BALANCE[0] + 2.0 * math.cos(1.5), BALANCE[1] + 2.0 * math.sin(1.5)),
                (BALANCE[0] + 3.0 * math.cos(1.5), BALANCE[1] + 3.0 * math.sin(1.5)), 0.36, 4.5, 0.22, 'steel'),
    # Stud support carrier ring (Pos 28-2) on tab.
    ring('stud_carrier', -6.6, -7.7, 4.44, 0.95, 0.5, 0.22, 'steel', 36),
])
register(reg, 'regulator_index', 'Держатель питона ETACHRON и градусник (поз. 28-2…28-4)',
         'Узел точной регулировки хода калибра 6497-1: кольцо-держатель питона ETACHRON (поз. 28-2) позволяет смещать точку закрепления спирали без снятия баланса, а пара указателей-ракеток (поз. 28-3 и 28-4) меняет эффективную длину спирали для регулировки «быстро/медленно».',
         'steel', 'balance', (BALANCE[0], BALANCE[1], 4.5), 4.65)

# Incabloc shock settings (top on balance cock, bottom in main plate).
def incabloc_ring_set(name, z, mat_outer='steel'):
    return join(name, [
        ring(name + '_housing', BALANCE[0], BALANCE[1], z, 1.38, 0.95, 0.24, mat_outer, 56),
        ring(name + '_chaton', BALANCE[0], BALANCE[1], z + 0.1, 0.86, 0.36, 0.16, 'gold', 44),
        arc_strip(name + '_lyre', BALANCE[0], BALANCE[1], 1.06, 1.28, 20, 320, z + 0.2, 0.08, 'gold', 44),
    ])

register(incabloc_ring_set('incabloc_top', 4.5), 'incabloc_top', 'Верхняя противоударная опора баланса Incabloc',
         'Оправа амортизатора верхней цапфы баланса (поз. 28-5) с характерной Г-образной/лировидной пружинкой и чашечкой камня: при ударе камень смещается и отпружинивает назад, не давая тонкой цапфе сломаться.',
         'steel', 'balance', (BALANCE[0], BALANCE[1], 4.5), 4.75)

register(incabloc_ring_set('incabloc_bottom', -0.86), 'incabloc_bottom', 'Нижняя противоударная опора баланса (поз. 1-1)',
         'Встроенная в платину нижняя ударопрочная опора баланса (поз. 1-1, Incabloc с буртиком). Вместе с верхней опорой защищает цапфы баланса при падениях часов.',
         'steel', 'balance', (BALANCE[0], BALANCE[1], -0.86), -0.5)

# --- Ruby bearings accounting: exact 17 functional jewels ---
# 8 train jewels (4 in main plate + 4 in bridges: 3 on train bridge + 1 centre on barrel bridge).
j_tp = []
for x, y in (CENTER, THIRD, FOURTH, ESCAPE):
    j_tp.append(ring('j_tp_ring', x, y, 0.56, 0.68, 0.18, 0.14, 'ruby', 36))
    j_tp.append(disc('j_tp_cap', x, y, 0.52, 0.26, 0.08, 'ruby', 24))
register(join('train_jewels_plate', j_tp), 'train_jewels_plate', 'Четыре нижних камня колёсной передачи',
         'Четыре рубиновые подшипниковые вставки в платине под осями центрального, третьего, секундного и анкерного колёс. Каждая удерживает цапфу колеса с минимальным трением и отдаёт вертикальную ось для демонстрации.',
         'ruby', 'case', (-3.8, 1.0, 0.56), 0.65)

j_tb = [ring('j_center_upper', CENTER[0], CENTER[1], bb_z + 0.3, 0.78, 0.22, 0.16, 'ruby', 40),
        ring('j_center_chaton', CENTER[0], CENTER[1], bb_z + 0.27, 1.02, 0.76, 0.12, 'gold', 48)]
for i, (x, y) in enumerate((THIRD, FOURTH, ESCAPE)):
    j_tb.append(ring(f'j_tb_ring_{i}', x, y, tb_z + 0.3, 0.68, 0.16, 0.15, 'ruby', 40))
    j_tb.append(ring(f'j_tb_chaton_{i}', x, y, tb_z + 0.27, 0.94, 0.67, 0.12, 'gold', 44))
register(join('train_jewels_bridge', j_tb), 'train_jewels_bridge', 'Четыре верхних камня колёсной передачи (1 на мосту барабана + 3 на мосту передачи)',
         'Верхние рубиновые опоры четырёх колёс передачи: камень центрального колеса установлен в мосту барабана, а камни третьего, секундного и анкерного колёс — в отдельном мосте колёсной передачи (поз. 16). Вместе с камнями в платине образуют 8 камней колёсной системы.',
         'ruby', 'case', (-4.5, 0.5, 2.9), 2.25)

j_pal = [ring('pj_low', PALLET[0], PALLET[1], 0.56, 0.5, 0.13, 0.14, 'ruby', 32),
         ring('pj_high', PALLET[0], PALLET[1], pb_z + 0.25, 0.46, 0.12, 0.14, 'ruby', 32)]
register(join('pallet_jewels', j_pal), 'pallet_jewels', 'Два камня оси анкерной вилки',
         'Нижний и верхний рубиновые подшипники оси вилки — в платине и в отдельном мосту вилки. Вместе с паллетами и импульсным камнем образуют рубиновую часть анкерного узла.',
         'ruby', 'case', (PALLET[0], PALLET[1], 1.5), 2.45)

# 4 balance shock jewels: two hole jewels and two cap jewels inside Incabloc settings.
j_bal = [
    ring('bj_hole_top', BALANCE[0], BALANCE[1], 4.6, 0.38, 0.13, 0.1, 'ruby', 32),
    disc('bj_cap_top', BALANCE[0], BALANCE[1], 4.68, 0.32, 0.06, 'ruby', 32),
    ring('bj_hole_bot', BALANCE[0], BALANCE[1], -0.92, 0.38, 0.13, 0.1, 'ruby', 32),
    disc('bj_cap_bot', BALANCE[0], BALANCE[1], -0.99, 0.32, 0.06, 'ruby', 32),
]
register(join('balance_jewels', j_bal), 'balance_jewels', 'Четыре камня противоударных опор баланса',
         'В каждой из двух опор Incabloc по два рубина: сквозной отверстный камень (опора цапфы) и плоский накладной камень-подпятник (упор при осевом смещении). Вместе — 4 камня баланса. Учёт камней модели: 8 камней передачи + 2 камня вилки + 4 камня баланса + 2 рубиновые паллеты + 1 импульсный камень ролика = ровно 17 рабочих камней. Старые версии Unitas без амортизаторов комплектовались 15 камнями.',
         'ruby', 'balance', (BALANCE[0], BALANCE[1], 1.9), 4.85)

# --- Motion works on dial side: hour wheel 29 and driver cannon pinion 24 ---
hw = gear('hour_wheel', CENTER[0], CENTER[1], -1.2, 3.2, 0.2, 36, 'brass', bore=0.58, spokes=0, module=0.17)
hw_tube = ring('hour_wheel_tube', CENTER[0], CENTER[1], -1.45, 0.82, 0.56, 1.1, 'brass', 40)
register(join('hour_wheel', [hw, hw_tube]), 'hour_wheel', 'Часовое колесо (поз. 29)',
         'Часовое колесо с центральной трубкой (Pos 29), свободно надетой на втулку минутного триба. Вращается со скоростью один оборот за 12 часов (0,00833°/с) через минутное колесо с пересчётом 12:1 и несёт часовую стрелку. Снятие циферблатной группы начинается именно с часового колеса и ведущего минутного триба.',
         'brass', 'train', (CENTER[0], CENTER[1], -1.35), -1.35, {'type': 'spin', 'rate': 0.0083333333})

cp = join('cannon_pinion', [
    ring('cp_tube', CENTER[0], CENTER[1], -1.55, 0.52, 0.31, 1.5, 'steel', 40),
    gear('cp_collar', CENTER[0], CENTER[1], -1.55, 1.05, 0.18, 20, 'steel', bore=0.32, spokes=0, module=0.1),
])
register(cp, 'cannon_pinion', 'Ведущий минутный триб / трубка (поз. 24)',
         'Ведущий минутный триб с трубкой (Pos 24, «chaussée entraîneuse» — приводной минутный триб), насаживаемый с фрикционным натягом на продолжение оси центрального колеса со стороны циферблата. Передаёт минутное вращение на минутную стрелку и через минутное колесо — на часовое колесо.',
         'steel', 'train', (CENTER[0], CENTER[1], -1.55), -1.55, {'type': 'spin', 'rate': 0.1})

# --- Dial and three hands ---
dial_tex = make_dial_texture()
dial_mat = bpy.data.materials.new('dial_textured')
dial_mat.use_nodes = True
bsdf = dial_mat.node_tree.nodes.get('Principled BSDF')
tex_node = dial_mat.node_tree.nodes.new('ShaderNodeTexImage')
tex_node.image = bpy.data.images.load(dial_tex)
bsdf.inputs['Base Color'].default_value = (1, 1, 1, 1)
dial_mat.node_tree.links.new(tex_node.outputs['Color'], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.58
bsdf.inputs['Metallic'].default_value = 0.05

dial_obj = disc('dial_blank', 0, 0, -2.15, DIAL_R, 0.26, dial_mat, 180)
boolean_cut(dial_obj, disc('dial_center_hole', 0, 0, -2.15, 0.42, 1.0, 'dark', 40))
boolean_cut(dial_obj, disc('dial_seconds_hole', SUB_POS[0], SUB_POS[1], -2.15, 0.24, 1.0, 'dark', 32))
add_planar_uv(dial_obj, 0, 0, DIAL_R)
# Attach textured material to top face only via material slots: keep texture on whole disc top.
dial_obj.data.materials.clear()
dial_obj.data.materials.append(dial_mat)
register(dial_obj, 'dial', 'Циферблат со шкалой малой секунды на 9 часов',
         'Светлый классический циферблат с арабскими цифрами, железнодорожной минутной дорожкой и дополнительной секундной шкалой на 9 часах — строго над осью секундного колеса. Для калибра 6497 (по традиции Lépine в наручной посадке) характерно расположение малой секунды на 9 часах напротив заводной головки на 3 часах; у родственного 6498 малая секунда находится на 6 часах.',
         'dial', 'hands', (0, 0, -2.15), -3.45)

def hand(name, length, tail, width, z, angle, mat='hands'):
    pts = [(-tail, -width * 0.42), (length * 0.75, -width * 0.3), (length, 0), (length * 0.75, width * 0.3),
           (-tail, width * 0.42), (-tail - 0.45, 0)]
    ca, sa = math.cos(angle), math.sin(angle)
    return extrude(name, [(x * ca - y * sa, x * sa + y * ca) for x, y in pts], z - 0.05, z + 0.05, mat)

# Classic ~10:10 pose in Blender XY: 12 o'clock at -by, 3 o'clock (crown) at +bx.
register(hand('hour_hand', 9.2, 1.5, 0.95, -2.38, math.radians(-146)), 'hour_hand', 'Часовая стрелка',
         'Часовая стрелка на трубке часового колеса; показана в классическом положении около 10:10 вместе с минутной стрелкой и делает один оборот за 12 часов.',
         'hands', 'hands', (0, 0, -2.38), -3.7, {'type': 'spin', 'rate': 0.0083333333})

register(hand('minute_hand', 13.0, 1.7, 0.68, -2.52, math.radians(-28)), 'minute_hand', 'Минутная стрелка',
         'Минутная стрелка на ведущем минутном трибе, совершает один оборот в час (0,1°/с), синхронно с центральным колесом.',
         'hands', 'hands', (0, 0, -2.52), -3.85, {'type': 'spin', 'rate': 0.1})

sec_hand_obj = join('small_seconds_hand', [
    hand('ssh_blade', 4.35, 1.05, 0.26, -2.36, math.radians(-90)),
    ring('ssh_boss', 0, 0, -2.36, 0.42, 0.13, 0.12, 'hands', 32),
])
# Move geometry from origin to fourth wheel XY so its local mesh sits at (-9.016, 0).
for v in sec_hand_obj.data.vertices:
    v.co.x += SUB_POS[0] * S
    v.co.y += SUB_POS[1] * S
sec_hand_obj.data.update()
register(sec_hand_obj, 'small_seconds_hand', 'Секундная стрелка малой секунды',
         'Тонкая стрелка на длинном нижнем хвостовике секундного колеса над вспомогательной шкалой на 9 часах. Поворачивается синхронно с секундным колесом — один оборот в минуту (6°/с); при 18 000 п/ч в реальном механизме движение подчёркнуто дискретными полушагами 5 раз в секунду.',
         'hands', 'hands', (SUB_POS[0], SUB_POS[1], -2.36), -4.0, {'type': 'spin', 'rate': 6.0})

# --- Bilingual metadata and export ---
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

with open(os.path.join(ROOT, 'src', 'i18n', 'eta6497_parts_en.json'), 'r', encoding='utf-8') as f:
    EN_PARTS = json.load(f)
if set(EN_PARTS['parts']) != set(PARTS):
    raise ValueError(f'English translation keys do not match parts: {sorted(set(PARTS) ^ set(EN_PARTS["parts"]))}')
for key, part in list(PARTS.items()):
    tr = EN_PARTS['parts'][key]
    merged = {}
    for field, value in part.items():
        merged[field] = value
        if field == 'ru':
            merged['en'] = tr['en']
        elif field == 'desc':
            merged['descEn'] = tr['descEn']
        elif field == 'groupRu':
            merged['groupEn'] = EN_PARTS['groups'][part['group']]
    PARTS[key] = merged

bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'model.glb'), export_format='GLB', export_apply=True,
                          export_yup=True, export_materials='EXPORT',
                          export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6)

meta = {
    'meta': {
        'title': 'ETA/Unitas 6497-1 — параметрическая реконструкция по бюллетеню ETA CT 6497-1',
        'titleEn': 'ETA/Unitas 6497-1 — parametric reconstruction from the ETA CT 6497-1 technical bulletin',
        'caliber': 'ETA 6497-1 (Unitas 6497)',
        'diameterMm': 36.6,
        'heightMm': 4.5,
        'lignes': '16½',
        'jewels': 17,
        'jewelVariants': '17 рабочих камней в современном исполнении 6497-1; исторические версии Unitas с 15 камнями без полного амортизационного комплекта',
        'frequencyBph': 18000,
        'frequencyHz': 2.5,
        'beatStepDeg': 12,
        'powerReserveHours': 46,
        'barrels': 1,
        'toothCounts': 'центральное колесо 80 / триб третьего 10; венец третьего 60 / триб секундного 8; венец секундного 70 / триб анкерного 7; анкерное колесо 15 клубообразных зубьев (передаточные модули m1≈0,131 мм, m2≈0,120 мм, m3≈0,101 мм по точным межосевым расстояниям)',
        'layout': 'Корона на 3 часах, малая секунда на 9 часах (6497); у 6498 малая секунда на 6 часах, секундное колесо с другой стороны третьего, иное положение храпового/коронного колёс и клика',
        'displayScale': S,
        'units': 'мм × 3,6 для экранного масштаба; осевые зазоры и толщины узлов визуально увеличены для читаемости',
        'parts': len(PARTS),
        'totalTris': sum(p['tris'] for p in PARTS.values()),
        'accuracy': 'Планарные координаты осей (барабан, центр, третье, секундное, анкерное, вилка, баланс, коронное колесо), отверстия винтов мостов, передаточные числа и спецификация камней/колёс восстановлены по официальному векторному бюллетеню ETA CT 6497-1 FDE 482160 09. Чужая 3D-геометрия не использовалась: мосты построены параметрическими объединениями с точными посадками, их внешние фаски и канавки упрощены. Вертикальные уровни колёс и рычагов ремонтуара распределены для чистой бесстолкновительной демонстрации.',
        'kinematics': 'Баланс, вилка и камни вилки осциллируют с частотой 2,5 Гц (18 000 п/ч). Анкерное колесо делает шаг -12° пять раз в секунду (оборот за 6 с), секундное колесо и стрелка малой секунды — 6°/с (оборот за 60 с), центральное колесо и минутная стрелка — 0,1°/с (оборот за час), часовое колесо и часовая стрелка — 1/12 часового темпа. Передаточные отношения колёсной системы соответствуют точным зубьям (80:10, 60:8, 70:7 = 600:1 между центром и анкером). Скорости барабана и заводных колёс на мосту барабана демонстрационные.',
        'jewelAccounting': 'Ровно 17 функциональных рубинов: 4 нижних камня передачи в платине + 4 верхних камня передачи (1 центрального в мосте барабана, 3 на мосту передачи) + 2 камня оси вилки + 4 камня опор баланса Incabloc (2 отверстных и 2 накладных) + 2 рубиновые паллеты + 1 импульсный камень ролика = 17.',
        'sources': [
            'https://www.om-mechanics.com/brochures/ETA%206497-1.pdf',
            'https://www.watch-wiki.net/doku.php?id=eta_6497',
            'https://wiki.grail-watch.com/index.php/ETA_6497',
            'http://horology-student.org/movements/modern-eta-and-clones/unitas-eta-6497-6498/',
            'https://www.awci.com/wp-content/uploads/ht/2006/2006-09-web.pdf',
            'https://caseandcaliber.com/eta-6497-disassembly/',
            'https://monochrome-watches.com/history-eta-unitas-6497-and-6498-hand-wound-lepine-savonette-movements-technical-guide/'
        ],
    },
    'parts': PARTS,
}
with open(os.path.join(OUT, 'parts.json'), 'w', encoding='utf-8') as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)
shutil.rmtree(TEXTURE_DIR, ignore_errors=True)
print('ETA_6497_PARTS', len(PARTS), 'TRIS', meta['meta']['totalTris'])
print('EXPORTED', os.path.join(OUT, 'model.glb'))
