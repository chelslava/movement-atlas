import bpy
import math
import json
import os
import shutil
import tempfile
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'public', 'models', 'slava-2428')
TEXTURE_DIR = tempfile.mkdtemp(prefix='slava2428_textures_')
os.makedirs(OUT, exist_ok=True)
S = 4.2  # display units per actual millimetre; proportions remain 1:1
DIAMETER = 24.0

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

material('plate', (0.57, 0.59, 0.56), 0.9, 0.38)
material('steel', (0.48, 0.53, 0.51), 0.94, 0.3)
material('brass', (0.61, 0.43, 0.16), 0.9, 0.32)
material('gold', (0.69, 0.48, 0.16), 0.91, 0.28)
material('blued', (0.025, 0.06, 0.085), 0.86, 0.24)
material('ruby', (0.48, 0.015, 0.075), 0.25, 0.18)
material('dark', (0.012, 0.018, 0.016), 0.35, 0.45)
material('hands', (0.018, 0.025, 0.028), 0.8, 0.25)

FONT_SERIF = os.path.join(ROOT, 'public', 'fonts', 'NotoSerif-Bold.ttf')
FONT_SANS = os.path.join(ROOT, 'public', 'fonts', 'NotoSans-Regular.ttf')

def text_font(path, size):
    return ImageFont.truetype(path, size)

def centered_text(draw, xy, text, font, fill):
    box = draw.textbbox((0, 0), text, font=font)
    draw.text((xy[0] - (box[2]-box[0])/2, xy[1] - (box[3]-box[1])/2 - box[1]), text, font=font, fill=fill)

def centered_rotated_text(image, xy, text, font, fill, angle_deg):
    """Print a numeral in its local orientation on the calendar ring."""
    box = font.getbbox(text)
    pad = 12
    tile = Image.new('RGBA', (box[2]-box[0]+2*pad, box[3]-box[1]+2*pad), (0,0,0,0))
    draw = ImageDraw.Draw(tile)
    draw.text((pad-box[0],pad-box[1]), text, font=font, fill=fill)
    tile = tile.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)
    image.paste(tile, (round(xy[0]-tile.width/2), round(xy[1]-tile.height/2)), tile)


DIAL_R = 12.55
DATE_OUTER = 12.15
DAY_UV_R = 8.2
WINDOW_ALPHA = math.radians(-4.0)
DAY_TEXT_R = 5.85
DATE_TEXT_R = 9.55
DAY_DISC_R = 7.90
DAY_NAMES = ['ВСК', 'ПНД', 'ВТР', 'СРД', 'ЧТВ', 'ПТН', 'СБТ']

def fit_font(path, text, max_w_px, max_h_px, start_size):
    size = int(start_size)
    while size > 12:
        font = ImageFont.truetype(path, size)
        b = font.getbbox(text)
        if b[2] - b[0] <= max_w_px and b[3] - b[1] <= max_h_px:
            return font
        size -= 2
    return font

def make_dial_texture():
    size = 2048
    scale = size / (2 * DIAL_R)
    c = size / 2
    im = Image.new('RGB', (size, size), (234, 231, 211))
    d = ImageDraw.Draw(im)
    for r_mm, w_px in ((11.75, 7), (12.38, 5)):
        rr = r_mm * scale
        d.ellipse((c - rr, c - rr, c + rr, c + rr), outline=(42, 46, 42), width=w_px)
    for m in range(60):
        alpha = -math.pi / 2 + m * math.tau / 60
        r_outer = 12.32 * scale
        r_inner = (11.58 if m % 5 == 0 else 11.94) * scale
        d.line([(c + r_inner * math.cos(alpha), c + r_inner * math.sin(alpha)),
                (c + r_outer * math.cos(alpha), c + r_outer * math.sin(alpha))],
               fill=(38, 42, 38), width=7 if m % 5 == 0 else 3)
    font_num = ImageFont.truetype(FONT_SERIF, 190)
    for h in range(1, 13):
        if h == 3:
            continue
        alpha = -math.pi / 2 + h * (math.tau / 12)
        r_mm = 8.05
        centered_text(d, (c + r_mm * scale * math.cos(alpha), c + r_mm * scale * math.sin(alpha)),
                      str(h), font_num, (28, 32, 29))
    font_24 = ImageFont.truetype(FONT_SANS, 43)
    for n in range(13, 25):
        h = n - 12
        alpha = -math.pi / 2 + h * (math.tau / 12)
        r_mm = 11.12
        centered_text(d, (c + r_mm * scale * math.cos(alpha), c + r_mm * scale * math.sin(alpha)),
                      str(n), font_24, (45, 49, 45))
    centered_text(d, (c, c - 3.25 * scale), 'СЛАВА', ImageFont.truetype(FONT_SERIF, 86), (38, 42, 38))
    centered_text(d, (c, c + 3.35 * scale), '21 КАМЕНЬ', ImageFont.truetype(FONT_SANS, 40), (45, 49, 45))
    path = os.path.join(TEXTURE_DIR, 'dial.png')
    im.save(path)
    return path

def make_date_texture():
    size = 2048
    scale = size / (2 * DATE_OUTER)
    c = size / 2
    im = Image.new('RGB', (size, size), (240, 239, 233))
    d = ImageDraw.Draw(im)
    r_gold_outer = 8.58 * scale
    r_gold_inner = 6.9 * scale
    d.ellipse((c - r_gold_outer, c - r_gold_outer, c + r_gold_outer, c + r_gold_outer), fill=(201, 170, 83))
    d.ellipse((c - r_gold_inner, c - r_gold_inner, c + r_gold_inner, c + r_gold_inner), fill=(240, 239, 233))
    font = fit_font(FONT_SANS, '28', 1.42 * scale, 1.02 * scale, 120)
    step = math.tau / 31
    for i in range(31):
        alpha = WINDOW_ALPHA + i * step
        x_mm = DATE_TEXT_R * math.cos(alpha)
        y_mm = DATE_TEXT_R * math.sin(alpha)
        centered_rotated_text(im, (c + x_mm * scale, c + y_mm * scale), str(i + 1), font, (24, 28, 26), -math.degrees(alpha))
    path = os.path.join(TEXTURE_DIR, 'date.png')
    im.save(path)
    return path

def make_day_texture():
    size = 2048
    scale = size / (2 * DAY_UV_R)
    c = size / 2
    im = Image.new('RGB', (size, size), (229, 230, 224))
    d = ImageDraw.Draw(im)
    rr = 7.55 * scale
    d.ellipse((c - rr, c - rr, c + rr, c + rr), outline=(188, 190, 182), width=5)
    font = fit_font(FONT_SERIF, 'ПНД', 2.35 * scale, 1.12 * scale, 125)
    step = math.tau / 7
    for i, label in enumerate(DAY_NAMES):
        alpha = WINDOW_ALPHA + i * step
        x_mm = DAY_TEXT_R * math.cos(alpha)
        y_mm = DAY_TEXT_R * math.sin(alpha)
        color = (188, 42, 38) if i == 0 else (28, 32, 29)
        centered_rotated_text(im, (c + x_mm * scale, c + y_mm * scale), label, font, color, -math.degrees(alpha))
    path = os.path.join(TEXTURE_DIR, 'day.png')
    im.save(path)
    return path

def image_material(name, path):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (0.85,0.84,0.78,1)
    mat.use_nodes = True
    mat.use_backface_culling = False
    nodes = mat.node_tree.nodes
    bsdf = nodes.get('Principled BSDF')
    tex = nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(path)
    tex.image.pack()
    mat.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.62
    MATS[name] = mat
    return mat

image_material('dial', make_dial_texture())
image_material('date', make_date_texture())
image_material('day', make_day_texture())

PARTS = {}
GROUP_RU = {
    'case':'Платины и мосты', 'winding':'Завод и барабаны', 'train':'Колёсная система',
    'escapement':'Анкерный узел', 'balance':'Баланс и спираль',
    'calendar':'Календарь дня и даты', 'hands':'Циферблат и стрелки'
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

def extrude(name, points, z0, z1, mat):
    verts = [(x*S,y*S,z0*S) for x,y in points] + [(x*S,y*S,z1*S) for x,y in points]
    n = len(points)
    faces = [tuple(reversed(range(n))), tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh_object(name, verts, faces, mat)

def circle_points(cx,cy,r,n=64,start=0):
    return [(cx+r*math.cos(start+i*math.tau/n),cy+r*math.sin(start+i*math.tau/n)) for i in range(n)]

def disc(name,cx,cy,z,r,depth,mat,n=64):
    return extrude(name,circle_points(cx,cy,r,n),z-depth/2,z+depth/2,mat)

def ring(name,cx,cy,z,ro,ri,depth,mat,n=96,tooth=0,root=0,inner_tooth=0,inner_root=0):
    count = tooth*4 if tooth else inner_tooth*4 if inner_tooth else n
    verts=[]
    for zval in (z-depth/2,z+depth/2):
        for inner in (False,True):
            for i in range(count):
                a=i*math.tau/count
                if inner:
                    r=ri if not inner_tooth or i%4 in (1,2) else inner_root
                elif tooth:
                    r=ro if i%4 in (1,2) else root
                else:
                    r=ro
                verts.append(((cx+r*math.cos(a))*S,(cy+r*math.sin(a))*S,zval*S))
    faces=[]
    for i in range(count):
        j=(i+1)%count
        faces += [(i,j,count+j,count+i),
                  (2*count+i,3*count+i,3*count+j,2*count+j),
                  (i,2*count+i,2*count+j,j),
                  (count+i,count+j,3*count+j,3*count+i)]
    return mesh_object(name,verts,faces,mat)

def box(name,cx,cy,z,w,h,depth,mat,angle=0):
    pts=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]
    ca,sa=math.cos(angle),math.sin(angle)
    return extrude(name,[(cx+x*ca-y*sa,cy+x*sa+y*ca) for x,y in pts],z-depth/2,z+depth/2,mat)

def join(name,objects):
    if len(objects)==1:
        objects[0].name=name
        return objects[0]
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects: obj.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.object.join()
    obj=bpy.context.object
    obj.name=name
    return obj

def gear(name,cx,cy,z,r,depth,mat,teeth=48,spokes=True):
    root=r*0.91
    inner=r*0.64 if spokes else r*0.2
    items=[ring(name+'_rim',cx,cy,z,r,inner,depth,mat,tooth=teeth,root=root)]
    if spokes:
        items.append(disc(name+'_hub',cx,cy,z,r*0.22,depth*1.15,mat,48))
        for i in range(5):
            a=i*math.tau/5
            length=inner*0.92
            items.append(box(name+'_spoke',cx+math.cos(a)*length/2,cy+math.sin(a)*length/2,z,length,r*0.1,depth*0.72,mat,a))
    return join(name,items)

def hollow_gear(name,cx,cy,z,r,depth,mat,teeth,bore):
    inner=r*0.64
    items=[ring(name+'_rim',cx,cy,z,r,inner,depth,mat,tooth=teeth,root=r*0.91),
           ring(name+'_hub',cx,cy,z,r*0.22,bore,depth*1.15,mat,48)]
    for i in range(5):
        a=i*math.tau/5
        start=bore*1.15
        length=inner-start
        items.append(box(name+'_spoke',cx+math.cos(a)*(start+length/2),cy+math.sin(a)*(start+length/2),z,length,r*0.1,depth*0.72,mat,a))
    return join(name,items)

def escape_wheel(name,cx,cy,z,r=1.65):
    """Fifteen club-tooth steel escape wheel with a six-leaf driving pinion."""
    items=[ring(name+'_rim',cx,cy,z,r,r*0.66,0.14,'steel',tooth=15,root=r*0.80)]
    items.append(disc(name+'_hub',cx,cy,z,0.28,0.20,'steel',48))
    for i in range(5):
        a=i*math.tau/5
        items.append(box(name+'_spoke',cx+0.66*math.cos(a),cy+0.66*math.sin(a),z,1.12,0.12,0.11,'steel',a))
    # The pinion meshes with the 60-tooth central seconds wheel at another height.
    items.append(ring(name+'_pinion',cx,cy,1.45,0.36,0.10,0.30,'steel',tooth=6,root=0.29))
    return join(name,items)

def spiral(name,cx,cy,z,r0,r1,turns,mat,tube=0.035):
    curve=bpy.data.curves.new(name,'CURVE')
    curve.dimensions='3D'
    curve.bevel_depth=tube*S
    curve.bevel_resolution=2
    spline=curve.splines.new('POLY')
    count=int(turns*90)
    spline.points.add(count-1)
    for i,p in enumerate(spline.points):
        a=i/(count-1)*turns*math.tau
        r=r0+(r1-r0)*i/(count-1)
        p.co=((cx+r*math.cos(a))*S,(cy+r*math.sin(a))*S,z*S,1)
    obj=bpy.data.objects.new(name,curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(MATS[mat])
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.convert(target='MESH')
    return bpy.context.object

def screw(name,cx,cy,z,r=0.48,angle=0):
    return join(name,[disc(name+'_head',cx,cy,z,r,0.24,'blued',48),
                      box(name+'_slot',cx,cy,z+0.125,r*1.35,0.09,0.025,'dark',angle)])

def add_planar_uv(obj,cx,cy,r):
    uv=obj.data.uv_layers.new(name='Planar')
    for poly in obj.data.polygons:
        for li in poly.loop_indices:
            v=obj.data.vertices[obj.data.loops[li].vertex_index].co
            uv.data[li].uv=((v.x/S-cx)/(2*r)+0.5,0.5-(v.y/S-cy)/(2*r))

def boolean_cut(obj,cutter):
    bpy.context.view_layer.objects.active=obj
    mod=obj.modifiers.new('Precision cut','BOOLEAN')
    mod.operation='DIFFERENCE'
    mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)

def bevel(obj,width=0.06):
    mod=obj.modifiers.new('Edge radius','BEVEL')
    mod.width=width*S
    mod.segments=2
    bpy.context.view_layer.objects.active=obj
    bpy.ops.object.modifier_apply(modifier=mod.name)

def register(obj,key,ru,desc,mat,group,center,rank,motion=None,edge=0):
    if edge: bevel(obj,edge)
    obj.name=key
    obj.data.calc_loop_triangles()
    coords=[v.co for v in obj.data.vertices]
    mins=[min(v[i] for v in coords) for i in range(3)]
    maxs=[max(v[i] for v in coords) for i in range(3)]
    x,y,z=center
    PARTS[key]={
        'src':'Slava-2428/'+key,'ru':ru,'desc':desc,'material':mat,'group':group,'groupRu':GROUP_RU[group],
        'motion':motion or {'type':'static'},'tris':len(obj.data.loop_triangles),
        'size':[maxs[0]-mins[0],maxs[2]-mins[2],maxs[1]-mins[1]],
        'explodeRank':rank,'center':[x*S,z*S,-y*S],'axis':[0,1,0]
    }
    return obj

# --- Constants and layout verified against 2428 teardown references ---
SECONDS = (0.0, 0.0)
ESCAPE = (3.9, -0.8)
PALLET = (3.9, -4.6)
BALANCE = (6.8, -4.3)
CENTER_WHEEL = (-3.7, 4.3)
INTERMEDIATE = (-3.6, 0.4)
FOURTH = (0.7, 4.4)
SUMMING = (-0.3, 6.1)
TRANSFER_POS = (7.1, 4.8)
BARRELS = [(-4.65, 7.1), (3.85, 7.45)]
DAY_STEP_DEG = 360.0 / 7.0

def bar_between(name, a, b, width, z, depth, mat):
    ax, ay = a
    bx_, by_ = b
    length = math.hypot(bx_ - ax, by_ - ay)
    return box(name, (ax + bx_) / 2, (ay + by_) / 2, z, length, width, depth, mat, math.atan2(by_ - ay, bx_ - ax))


def machined_bridge(name, pieces, z, bores, screw_holes):
    base = pieces[0]
    bpy.context.view_layer.objects.active = base
    for extra in pieces[1:]:
        mod = base.modifiers.new('Bridge union', 'BOOLEAN')
        mod.operation = 'UNION'
        mod.solver = 'EXACT'
        mod.object = extra
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(extra, do_unlink=True)
    base.name = name
    for x, y, r in bores:
        boolean_cut(base, disc(name + '_bore', x, y, z, r, 2.0, 'dark', 40))
    for x, y, r in screw_holes:
        boolean_cut(base, disc(name + '_shole', x, y, z, r, 2.0, 'dark', 32))
    return base

def arc_strip(name, cx, cy, r_inner, r_outer, deg_start, deg_end, z, depth, mat, steps=64):
    angles = [math.radians(deg_start + (deg_end - deg_start) * i / steps) for i in range(steps + 1)]
    outer = [(cx + r_outer * math.cos(a), cy + r_outer * math.sin(a)) for a in angles]
    inner = [(cx + r_inner * math.cos(a), cy + r_inner * math.sin(a)) for a in reversed(angles)]
    return extrude(name, outer + inner, z - depth / 2, z + depth / 2, mat)


# --- Main plate (24.9 mm nude) and outer quick-set housing ring (32.0 mm) ---
main_plate = disc('main_plate', 0, 0, 0, 12.45, 1.08, 'plate', 160)
boolean_cut(main_plate, disc('seconds_bore', 0, 0, 0, 0.20, 2.0, 'dark', 48))
for x, y in BARRELS:
    boolean_cut(main_plate, disc('barrel_bore', x, y, 0, 0.30, 2.0, 'dark', 40))
plate_holes = [ESCAPE, PALLET, BALANCE, CENTER_WHEEL, INTERMEDIATE, FOURTH, SUMMING, TRANSFER_POS,
               (-3.25, -1.1), (-5.9, 0.25), (-3.45, -0.65), (-5.7, -1.6), (-3.45, -0.65),
               (-8.4, 3.2), (-6.2, 5.4)]
for i, (x, y) in enumerate(plate_holes):
    boolean_cut(main_plate, disc(f'plate_bore_{i}', x, y, 0, 0.16, 2.0, 'dark', 32))
# Stem channel on the crown side.
boolean_cut(main_plate, box('stem_channel', 11.9, 0, 0.35, 1.8, 0.95, 0.7, 'dark'))
# Machined outer rim tool cutouts characteristic of 2428 plates.
for i in range(8):
    a = math.radians(18 + i * 45)
    cutter = box(f'rim_cut_{i}', 12.55 * math.cos(a), 12.55 * math.sin(a), 0.25, 1.3, 0.75, 0.7, 'dark', a)
    boolean_cut(main_plate, cutter)
register(main_plate, 'main_plate', 'Основная платина 24,9 мм',
         'Несущая платина калибра с утолщённым фрезерованным буртом, отверстиями осей и баночными нишами. Установочный диаметр самой платины около 24,9 мм; внешний габарит увеличивается отдельным кольцом пушера.',
         'plate', 'case', (0, 0, 0), 0, edge=0.05)

quick_ring = ring('quickset_ring_body', 0, 0, -0.35, 16.0, 12.58, 1.25, 'steel', 160)
for i in range(10):
    a = math.radians(10 + i * 36)
    cutter = box(f'quick_notch_{i}', 16.05 * math.cos(a), 16.05 * math.sin(a), -0.35, 1.35, 0.85, 1.8, 'dark', a)
    boolean_cut(quick_ring, cutter)
boolean_cut(quick_ring, box('quick_stem_notch', 15.7, 0, -0.35, 1.5, 1.25, 2.0, 'dark'))
PUSHER_ANGLE = math.radians(225)
pu, pv = math.cos(PUSHER_ANGLE), math.sin(PUSHER_ANGLE)
boolean_cut(quick_ring, box('pusher_slot', 15.6 * pu, 15.6 * pv, -0.35, 1.8, 1.65, 2.0, 'dark', PUSHER_ANGLE))
for i in range(2):
    a = PUSHER_ANGLE + math.radians(38 + i * 284)
    boolean_cut(quick_ring, disc(f'quick_mount_bore_{i}', 13.9 * math.cos(a), 13.9 * math.sin(a), -0.35, 0.17, 2.0, 'dark', 32))
register(quick_ring, 'quickset_ring', 'Корпус-кольцо ручного перевода числа',
         'Съёмное наружное кольцо устройства ручного перевода даты диаметром около 32 мм. Благодаря ему механизм с платиной 24,9 мм занимает в корпусе габарит около 32 мм — отсюда расхождения размеров в описаниях 2428.',
         'steel', 'case', (0, 0, -0.35), -1.3, edge=0.04)
for i in range(2):
    a = PUSHER_ANGLE + math.radians(38 + i * 284)
    x, y = 13.9 * math.cos(a), 13.9 * math.sin(a)
    register(screw(f'quickset_screw_{i+1}', x, y, -1.08, 0.32, 0.4 * i), f'quickset_screw_{i+1}', f'Винт крепления кольца {i+1}',
             'Крепит внешнее кольцо ручного перевода числа к платине механизма.', 'blued', 'case', (x, y, -1.08), -1.2, edge=0.015)

# --- Two barrels, summing pinion and unjewelled barrel bridge ---
for i, (x, y) in enumerate(BARRELS, 1):
    bottom = disc(f'barrel_{i}_bottom', x, y, 0.42, 4.35, 0.12, 'steel', 96)
    boolean_cut(bottom, disc(f'barrel_{i}_arbor_hole', x, y, 0.42, 0.29, 0.5, 'dark', 40))
    drum = join(f'barrel_{i}_drum', [ring(f'barrel_{i}_wall', x, y, 1.02, 4.35, 4.02, 1.35, 'steel', 96), bottom])
    register(drum, f'barrel_{i}_drum', f'Заводной барабан {i}',
             'Полый корпус с дном и S-образной пружиной. Два одинаковых барабана заводятся параллельно и работают на общую передачу калибра.',
             'steel', 'winding', (x, y, 1.02), 1.2, {'type': 'spin', 'rate': 0.02})
    register(spiral(f'barrel_{i}_spring', x, y, 1.03, 0.55, 3.72, 4.4, 'blued', 0.052),
             f'barrel_{i}_spring', f'Заводная пружина {i}',
             'Короткая S-образная пружина внутри барабана. Внешний конец связан с корпусом барабана, внутренний — с осью; упругая деформация в демонстрации не моделируется.',
             'blued', 'winding', (x, y, 1.03), 1.0)
    register(disc(f'barrel_{i}_arbor', x, y, 1.28, 0.25, 2.55, 'steel', 48),
             f'barrel_{i}_arbor', f'Ось барабана {i}',
             'Стальная ось барабана. Опоры самого барабана сидят непосредственно в платине и мосте барабанов без рубиновых колец — известное слабое место 2428.',
             'steel', 'winding', (x, y, 1.28), 2.0)
    register(gear(f'barrel_{i}_gear', x, y, 1.92, 4.15, 0.30, 'steel', 64, False),
             f'barrel_{i}_gear', f'Колесо барабана {i}',
             'Зубчатый венец барабана передаёт усилие в заводную передачу; оба венца в демонстрации вращаются согласованно.',
             'steel', 'winding', (x, y, 1.92), 2.2, {'type': 'spin', 'rate': 0.02})

barrel_pieces = [
    disc('bb_lobe1', BARRELS[0][0], BARRELS[0][1], 2.42, 2.75, 0.32, 'plate', 64),
    disc('bb_lobe2', BARRELS[1][0], BARRELS[1][1], 2.42, 2.75, 0.32, 'plate', 64),
    bar_between('bb_spine', BARRELS[0], BARRELS[1], 3.0, 2.42, 0.32, 'plate'),
    disc('bb_winding_lobe', -0.2, 9.8, 2.42, 1.35, 0.32, 'plate', 48),
    bar_between('bb_w_neck1', BARRELS[0], (-0.2, 9.8), 1.9, 2.42, 0.32, 'plate'),
    bar_between('bb_w_neck2', BARRELS[1], (-0.2, 9.8), 1.9, 2.42, 0.32, 'plate'),
]
BARREL_SCREWS = [(-9.5, 6.3), (0.2, 11.2), (9.6, 6.8)]
for i, (x, y) in enumerate(BARREL_SCREWS):
    near_b = BARRELS[0] if i == 0 else (BARRELS[1] if i == 2 else (-0.2, 9.8))
    barrel_pieces.append(disc(f'bb_ear{i}', x, y, 2.42, 1.0, 0.32, 'plate', 48))
    barrel_pieces.append(bar_between(f'bb_ear_neck{i}', near_b, (x, y), 1.35, 2.42, 0.32, 'plate'))
barrel_bridge_obj = machined_bridge('barrel_bridge', barrel_pieces,
    2.42,
    [(BARRELS[0][0], BARRELS[0][1], 0.30), (BARRELS[1][0], BARRELS[1][1], 0.30), (-0.2, 9.8, 0.17)],
    [(x, y, 0.15) for x, y in BARREL_SCREWS])
register(barrel_bridge_obj, 'barrel_bridge', 'Мост барабанов без камней',
         'Общий фигурный мост двух барабанов с округлыми опорными лобами и тремя ушками крепления. В отличие от мостов ангренажа, здесь нет ни рубиновых камней, ни твёрдосплавных вставок: гнёзда осей барабанов выполнены прямо в металле моста.',
         'plate', 'case', (0, 8.0, 2.42), 3.1, edge=0.05)
for i, (x, y) in enumerate(BARREL_SCREWS, 1):
    register(screw(f'barrel_bridge_screw_{i}', x, y, 2.72, 0.34, 0.3 * i), f'barrel_bridge_screw_{i}', f'Винт моста барабанов {i}',
             'Один из трёх крепёжных винтов общего моста барабанов.', 'blued', 'case', (x, y, 2.72), 4.1, edge=0.015)
register(gear('winding_transfer', -0.2, 9.8, 2.12, 1.55, 0.32, 'steel', 30, False),
         'winding_transfer', 'Заводное передаточное колесо',
         'Передаёт вращение между барабанами при заводе пружин от короны.', 'steel', 'winding', (-0.2, 9.8, 2.12), 3.5,
         {'type': 'spin', 'rate': -0.12})
register(disc('winding_transfer_staff', -0.2, 9.8, 1.55, 0.10, 2.15, 'steel', 40),
         'winding_transfer_staff', 'Ось заводного передаточного колеса',
         'Стальная ось заводного передаточного колеса между платиной и мостом барабанов.', 'steel', 'winding', (-0.2, 9.8, 1.55), 2.9,
         {'type': 'spin', 'rate': -0.12})
register(gear('summing_pinion', SUMMING[0], SUMMING[1], 2.02, 1.38, 0.40, 'steel', 24, False),
         'summing_pinion', 'Суммирующий триб',
         'Суммирующий триб размещён между гнёздами барабанов под большим мостом ангренажа и объединяет работу двух пружинных двигателей.',
         'steel', 'winding', (SUMMING[0], SUMMING[1], 2.02), 3.7, {'type': 'spin', 'rate': 0.18})
register(disc('summing_staff', SUMMING[0], SUMMING[1], 1.50, 0.10, 2.10, 'steel', 40),
         'summing_staff', 'Ось суммирующего триба',
         'Ось суммирующего триба опирается в камни платины и большого моста ангренажа.', 'steel', 'train', (SUMMING[0], SUMMING[1], 1.50), 2.9,
         {'type': 'spin', 'rate': 0.18})
register(gear('transfer_wheel', TRANSFER_POS[0], TRANSFER_POS[1], 1.85, 1.72, 0.30, 'steel', 34, False),
         'transfer_wheel', 'Передаточное колесо двигателя',
         'Связывает колёсную систему пружинного двигателя с заводной передачей.', 'steel', 'winding', (TRANSFER_POS[0], TRANSFER_POS[1], 1.85), 2.7,
         {'type': 'spin', 'rate': -0.3})
register(disc('transfer_staff', TRANSFER_POS[0], TRANSFER_POS[1], 1.50, 0.10, 2.10, 'steel', 40),
         'transfer_staff', 'Ось передаточного колеса',
         'Ось передаточного колеса в нижнем камне платины и верхнем камне моста ангренажа.', 'steel', 'train', (TRANSFER_POS[0], TRANSFER_POS[1], 1.50), 2.9,
         {'type': 'spin', 'rate': -0.3})

# Crown wheel assembly with bushing and three-slot left-hand screw.
CROWN_WHEEL_POS = (7.65, 2.45)
register(gear('crown_wheel', CROWN_WHEEL_POS[0], CROWN_WHEEL_POS[1], 2.42, 2.05, 0.34, 'steel', 40, False),
         'crown_wheel', 'Заводное колесо',
         'Крупное заводное колесо над мостом барабанов, принимающее усилие от заводного триба короны.', 'steel', 'winding',
         (CROWN_WHEEL_POS[0], CROWN_WHEEL_POS[1], 2.42), 3.3, {'type': 'spin', 'rate': 0.4})
register(ring('crown_wheel_bushing', CROWN_WHEEL_POS[0], CROWN_WHEEL_POS[1], 2.42, 0.48, 0.16, 0.44, 'brass', 48),
         'crown_wheel_bushing', 'Втулка заводного колеса',
         'Разборная втулка между заводным колесом и осью; снижает износ трущихся поверхностей.', 'brass', 'winding',
         (CROWN_WHEEL_POS[0], CROWN_WHEEL_POS[1], 2.42), 3.35, {'type': 'spin', 'rate': 0.4})
left_screw_parts = [disc('left_screw_head', CROWN_WHEEL_POS[0], CROWN_WHEEL_POS[1], 2.72, 0.56, 0.22, 'blued', 48)]
for i in range(3):
    a = i * math.tau / 3
    left_screw_parts.append(box('left_slot', CROWN_WHEEL_POS[0] + 0.12 * math.cos(a), CROWN_WHEEL_POS[1] + 0.12 * math.sin(a),
                                2.84, 0.48, 0.06, 0.03, 'dark', a))
register(join('crown_wheel_screw', left_screw_parts), 'crown_wheel_screw', 'Винт заводного колеса (левая резьба)',
         'Крепёжный винт с левой резьбой, обозначенный тремя прорезями-шлицами в головке — характерная деталь заводного узла Славы.',
         'blued', 'winding', (CROWN_WHEEL_POS[0], CROWN_WHEEL_POS[1], 2.72), 3.7)

register(gear('winding_pinion', 8.1, 0.45, 1.35, 1.28, 0.36, 'steel', 24, False),
         'winding_pinion', 'Заводной триб',
         'Передаёт усилие от короны и заводного вала в заводную колёсную систему двигателя.', 'steel', 'winding', (8.1, 0.45, 1.35), 2.5,
         {'type': 'spin', 'rate': 0.4})
register(disc('winding_pinion_staff', 8.1, 0.45, 1.05, 0.10, 1.85, 'steel', 40),
         'winding_pinion_staff', 'Ось-штифт заводного триба',
         'Ось заводного триба с заплечиком, опирающаяся в платину и боковую опору.', 'steel', 'winding', (8.1, 0.45, 1.05), 2.4)

# --- Gear train, separate second/escape bridge, offset-horn pallet fork ---
cx, cy = CENTER_WHEEL
ix, iy = INTERMEDIATE
fx_, fy_ = FOURTH
sx, sy = SECONDS
ex, ey = ESCAPE
px, py = PALLET
bx, by = BALANCE

center_obj = join('center_wheel', [gear('center_gear', cx, cy, 1.38, 3.25, 0.22, 'brass', 60),
                                   ring('center_pinion', cx, cy, 1.66, 0.62, 0.12, 0.28, 'steel', tooth=10, root=0.52)])
register(center_obj, 'center_wheel', 'Смещённое центральное колесо',
         'Смещённое от оси стрелок центральное колесо ангренажа с трибом. Компоновка 2428 использует промежуточную передачу к центральной секундной стрелке.',
         'brass', 'train', (cx, cy, 1.50), 2.2, {'type': 'spin', 'rate': 0.2})
third_obj = join('third_wheel', [gear('third_gear', ix, iy, 1.58, 2.75, 0.22, 'brass', 56),
                                 ring('third_pinion', ix, iy, 1.32, 0.58, 0.12, 0.28, 'steel', tooth=10, root=0.48)])
register(third_obj, 'third_wheel', 'Третье колесо ангренажа',
         'Промежуточное колесо ангренажа: принимает движение от смещённого центрального колеса и передаёт его на следующую ступень.',
         'brass', 'train', (ix, iy, 1.45), 2.5, {'type': 'spin', 'rate': -1.1})
fourth_obj = join('fourth_wheel', [gear('fourth_gear', fx_, fy_, 1.48, 2.55, 0.22, 'brass', 52),
                                   ring('fourth_pinion', fx_, fy_, 1.22, 0.52, 0.10, 0.26, 'steel', tooth=10, root=0.43)])
register(fourth_obj, 'fourth_wheel', 'Четвёртое колесо ангренажа',
         'Четвёртое колесо привода: работает с секундной передачей и передаёт вращение в сторону анкерного колеса.',
         'brass', 'train', (fx_, fy_, 1.35), 2.7, {'type': 'spin', 'rate': 1.8})
seconds_gear = join('seconds_wheel', [hollow_gear('seconds_gear', sx, sy, 1.50, 3.45, 0.20, 'brass', 60, 0.22),
                                      ring('seconds_pinion', sx, sy, 1.70, 0.62, 0.20, 0.26, 'steel', tooth=12, root=0.52)])
register(seconds_gear, 'seconds_wheel', 'Колесо центральной секундной стрелки',
         'Полое секундное колесо соосно центральным стрелкам, вращается со скоростью 6°/с и оставляет свободной длинную секундную ось.',
         'brass', 'train', (sx, sy, 1.55), 2.8, {'type': 'spin', 'rate': 6.0})
register(disc('seconds_staff', sx, sy, -0.42, 0.095, 6.05, 'steel', 48),
         'seconds_staff', 'Длинная секундная ось',
         'Непрерывная ось соединяет секундное колесо со стрелкой и проходит сквозь отверстия платины и полого минутного триба.',
         'steel', 'train', (sx, sy, -0.42), 2.9, {'type': 'spin', 'rate': 6.0})
for key, label, pos, rate in [
    ('center_staff', 'Ось центрального колеса', CENTER_WHEEL, 0.2),
    ('third_staff', 'Ось третьего колеса', INTERMEDIATE, -1.1),
    ('fourth_staff', 'Ось четвёртого колеса', FOURTH, 1.8),
]:
    register(disc(key, pos[0], pos[1], 1.50, 0.095, 2.05, 'steel', 40), key, label,
             'Ось колеса ангренажа с цапфами в опорах платины и моста ангренажа.', 'steel', 'train', (pos[0], pos[1], 1.50), 2.85,
             {'type': 'spin', 'rate': rate})

escape_obj = escape_wheel('escape_wheel', ex, ey, 2.08)
register(escape_obj, 'escape_wheel', 'Анкерное колесо — 15 зубьев',
         'Стальное анкерное колесо с 15 зубьями и трибом. Делает полушаг 12° на каждом из пяти полуколебаний в секунду.',
         'steel', 'escapement', (ex, ey, 2.08), 3.2, {'type': 'step', 'stepDeg': -12.0, 'stepsPerSec': 5.0})
register(disc('escape_staff', ex, ey, 1.50, 0.09, 2.16, 'steel', 40),
         'escape_staff', 'Ось анкерного колеса',
         'Ось анкерного колеса между платиной и отдельным мостом секундного и анкерного колёс.', 'steel', 'escapement', (ex, ey, 1.50), 3.1,
         {'type': 'step', 'stepDeg': -12.0, 'stepsPerSec': 5.0})

TRAIN_BEARINGS = [CENTER_WHEEL, INTERMEDIATE, FOURTH, SUMMING]
train_pieces = [disc(f'tb_lobe{i}', x, y, 2.39, 1.38, 0.34, 'plate', 56) for i, (x, y) in enumerate(TRAIN_BEARINGS)]
train_pieces += [
    bar_between('tb_link1', CENTER_WHEEL, INTERMEDIATE, 1.45, 2.39, 0.34, 'plate'),
    bar_between('tb_link2', CENTER_WHEEL, SUMMING, 1.4, 2.39, 0.34, 'plate'),
    bar_between('tb_link3', SUMMING, FOURTH, 1.3, 2.39, 0.34, 'plate'),
]
TRAIN_SCREWS = [(-6.35, 2.45), (3.55, 3.35)]
for i, (x, y) in enumerate(TRAIN_SCREWS):
    near_t = INTERMEDIATE if i == 0 else FOURTH
    train_pieces.append(disc(f'tb_ear{i}', x, y, 2.39, 0.88, 0.34, 'plate', 48))
    train_pieces.append(bar_between(f'tb_ear_neck{i}', near_t, (x, y), 1.15, 2.39, 0.34, 'plate'))
train_bridge_obj = machined_bridge('train_bridge', train_pieces,
    2.39,
    [(x, y, 0.21) for x, y in TRAIN_BEARINGS], [(x, y, 0.15) for x, y in TRAIN_SCREWS])
register(train_bridge_obj, 'train_bridge', 'Большой мост ангренажа (4 камня)',
         'Скульптурный мост ангренажа с четырьмя округлыми каменными лобами и ажурными перемычками: держит верхние опоры трёх колёс передачи и суммирующего триба. Между перемычками открыто видны зубчатые колёса. Крепится двумя винтами.',
         'plate', 'case', (-0.6, 3.6, 2.39), 4.0, edge=0.05)
for i, (x, y) in enumerate(TRAIN_SCREWS, 1):
    register(screw(f'train_bridge_screw_{i}', x, y, 2.71, 0.32, 0.5 * i), f'train_bridge_screw_{i}', f'Винт большого моста ангренажа {i}',
             'Крепит большой мост ангренажа на четыре камня к платине.', 'blued', 'case', (x, y, 2.71), 4.3, edge=0.015)

central_pieces = [
    disc('cb_sec_lobe', SECONDS[0], SECONDS[1], 2.58, 1.42, 0.34, 'plate', 56),
    disc('cb_esc_lobe', ESCAPE[0], ESCAPE[1], 2.58, 1.42, 0.34, 'plate', 56),
    bar_between('cb_spine', SECONDS, ESCAPE, 1.3, 2.58, 0.34, 'plate'),
]
FAST_SCREWS = [(-0.95, 0.95), (5.15, -0.4)]
for i, (x, y) in enumerate(FAST_SCREWS):
    near_f = SECONDS if i == 0 else ESCAPE
    central_pieces.append(disc(f'cb_ear{i}', x, y, 2.58, 0.85, 0.34, 'plate', 44))
    central_pieces.append(bar_between(f'cb_ear_neck{i}', near_f, (x, y), 1.05, 2.58, 0.34, 'plate'))
central_bridge_obj = machined_bridge('central_bridge', central_pieces,
    2.58,
    [(SECONDS[0], SECONDS[1], 0.21), (ESCAPE[0], ESCAPE[1], 0.21)], [(x, y, 0.14) for x, y in FAST_SCREWS])
register(central_bridge_obj, 'central_bridge', 'Мост секундного и анкерного колёс',
         'Отдельный двухлобый мост накрывает опоры секундного и анкерного колёс, оставляя открытую середину. Ось анкерной вилки сюда не входит — у вилки собственный мост.',
         'plate', 'case', (1.9, -0.4, 2.58), 4.2, edge=0.05)
for i, (x, y) in enumerate(FAST_SCREWS, 1):
    register(screw(f'fast_bridge_screw_{i}', x, y, 2.90, 0.29, 0.4 * i), f'fast_bridge_screw_{i}', f'Винт моста секундного колеса {i}',
             'Один из двух винтов крепления отдельного моста секундного и анкерного колёс.', 'blued', 'case', (x, y, 2.90), 4.4, edge=0.015)
# Pallet fork of 2428: asymmetrical body with laterally displaced horns and spear.
escape_dir = math.atan2(ey - py, ex - px)
bal_dir = math.atan2(by - py, bx - px)
entry_dir = escape_dir + 0.38
exit_dir = escape_dir - 0.38
stone_r = 2.22
entry_pt = (px + stone_r * math.cos(entry_dir), py + stone_r * math.sin(entry_dir))
exit_pt = (px + stone_r * math.cos(exit_dir), py + stone_r * math.sin(exit_dir))
horn_len = 2.55
horn_base = (px + horn_len * math.cos(bal_dir), py + horn_len * math.sin(bal_dir))
horn_nx, horn_ny = -math.sin(bal_dir), math.cos(bal_dir)
fork_parts = [disc('fork_hub', px, py, 2.08, 0.36, 0.22, 'steel', 48),
              bar_between('fork_entry_arm', (px, py), entry_pt, 0.28, 2.08, 0.18, 'steel'),
              bar_between('fork_exit_arm', (px, py), exit_pt, 0.28, 2.08, 0.18, 'steel'),
              bar_between('fork_tail_offset', (px, py), horn_base, 0.25, 2.08, 0.18, 'steel')]
for side in (-1, 1):
    a = (horn_base[0] - 0.15 * math.cos(bal_dir) + side * 0.14 * horn_nx, horn_base[1] - 0.15 * math.sin(bal_dir) + side * 0.14 * horn_ny)
    b = (horn_base[0] + 0.58 * math.cos(bal_dir) + side * 0.24 * horn_nx, horn_base[1] + 0.58 * math.sin(bal_dir) + side * 0.24 * horn_ny)
    fork_parts.append(bar_between('offset_horn', a, b, 0.13, 2.08, 0.16, 'steel'))
fork_parts.append(disc('offset_guard_pin', horn_base[0] + 0.42 * math.cos(bal_dir), horn_base[1] + 0.42 * math.sin(bal_dir), 1.85, 0.05, 0.22, 'steel', 24))
fork_motion = {'type': 'osc', 'ampDeg': -5.0, 'freqHz': 2.5, 'shape': 'square'}
register(join('pallet_fork', fork_parts), 'pallet_fork', 'Анкерная вилка со смещёнными рожками',
         'Асимметричная стальная вилка 2428: рожки и копьё смещены в сторону от классической прямой оси, чтобы уплотнить компоновку. Две паллеты по очереди запирают анкерное колесо, рожки работают с эллипсом двойного ролика.',
         'steel', 'escapement', (px, py, 2.08), 4.4, fork_motion, edge=0.02)
for key, label, pt, angle in [('entry_pallet', 'Входная паллета', entry_pt, entry_dir + 0.4),
                              ('exit_pallet', 'Выходная паллета', exit_pt, exit_dir - 0.4)]:
    stone = box(key, pt[0], pt[1], 2.08, 0.46, 0.20, 0.20, 'ruby', angle)
    register(stone, key, label, 'Рубиновая паллета, закреплённая в плече вилки 2428; рабочая грань взаимодействует с зубьями анкерного колеса.',
             'ruby', 'escapement', (px, py, 2.08), 4.42, fork_motion, edge=0.015)
register(disc('pallet_staff', px, py, 1.40, 0.095, 1.98, 'steel', 40),
         'pallet_staff', 'Ось анкерной вилки',
         'Ось вилки вращается в камне платины и камне собственного моста анкерной вилки.', 'steel', 'escapement', (px, py, 1.40), 4.38, fork_motion)
limit_pins = [disc('bank_pin', px + 1.4 * math.cos(bal_dir) + s * 0.34 * horn_nx, py + 1.4 * math.sin(bal_dir) + s * 0.34 * horn_ny, 1.35, 0.09, 1.85, 'steel', 28)
              for s in (-1, 1)]
register(join('pallet_limit_pins', limit_pins), 'pallet_limit_pins', 'Банкинговые штифты вилки',
         'Два стальных ограничительных штифта в платине ограничивают амплитуду качания анкерной вилки.', 'steel', 'escapement',
         (px + 1.4 * math.cos(bal_dir), py + 1.4 * math.sin(bal_dir), 1.35), 0.5)

PB_SCREWS = [(px - 1.45, py - 1.05), (px - 1.2, py + 1.0)]
pb_pieces = [disc('pb_lobe', px, py, 2.31, 1.08, 0.18, 'plate', 48)]
for i, (x, y) in enumerate(PB_SCREWS):
    pb_pieces.append(disc(f'pb_ear{i}', x, y, 2.31, 0.70, 0.18, 'plate', 40))
    pb_pieces.append(bar_between(f'pb_neck{i}', (px, py), (x, y), 0.85, 2.31, 0.18, 'plate'))
pallet_bridge_obj = machined_bridge('pallet_bridge', pb_pieces, 2.31, [(px, py, 0.20)], [(x, y, 0.13) for x, y in PB_SCREWS])
register(pallet_bridge_obj, 'pallet_bridge', 'Мост анкерной вилки',
         'Отдельный лучевидный мост с рубиновым камнем верхней опоры оси вилки; крепится двумя винтами на собственных ушках и не поддерживает анкерное колесо.',
         'plate', 'case', (px - 0.4, py - 0.1, 2.31), 4.6, edge=0.035)
for i, (x, y) in enumerate(PB_SCREWS, 1):
    register(screw(f'pallet_bridge_screw_{i}', x, y, 2.54, 0.27, 0.4 * i), f'pallet_bridge_screw_{i}', f'Винт моста вилки {i}',
             'Крепёжный винт отдельного моста анкерной вилки.', 'blued', 'case', (x, y, 2.54), 4.8, edge=0.015)
# --- Balance, removable shock bushing with U-clip, regulator lock ---
balance_motion = {'type': 'osc', 'ampDeg': -240.0, 'freqHz': 2.5, 'shape': 'sine'}
balance_items = [ring('balance_rim', bx, by, 2.92, 3.45, 3.10, 0.28, 'brass', 96), disc('balance_hub', bx, by, 2.92, 0.5, 0.42, 'brass')]
for i in range(3):
    a = i * math.tau / 3
    balance_items.append(box('balance_spoke', bx + 1.55 * math.cos(a), by + 1.55 * math.sin(a), 2.92, 3.0, 0.28, 0.2, 'brass', a))
register(join('balance_wheel', balance_items), 'balance_wheel', 'Баланс без винтов',
         'Трёхспицевый баланс большого диаметра. Полная частота 2,5 Гц соответствует 18 000 полуколебаний в час (период 0,4 с); амплитуда демонстрации ±240°.',
         'brass', 'balance', (bx, by, 2.92), 5.0, balance_motion)
register(disc('balance_staff', bx, by, 2.18, 0.10, 3.50, 'steel', 48), 'balance_staff', 'Ось баланса',
         'Ось баланса между нижней и верхней противоударными опорами. Тонкие цапфы при поперечных ударах — известное уязвимое место калибра.',
         'steel', 'balance', (bx, by, 2.18), 5.1, balance_motion)
large_roller = disc('large_roller', bx, by, 2.30, 0.48, 0.12, 'steel', 56)
safety_roller = disc('safety_roller', bx, by, 1.89, 0.33, 0.12, 'steel', 48)
boolean_cut(safety_roller, box('safety_notch', bx - 0.31, by, 1.89, 0.25, 0.28, 0.4, 'dark'))
register(join('double_roller', [large_roller, safety_roller]), 'double_roller', 'Двойной ролик баланса',
         'Большой и предохранительный ролики на оси баланса; вырез малого ролика работает с предохранительным штифтом вилки.',
         'steel', 'balance', (bx, by, 2.10), 5.15, balance_motion)
register(disc('impulse_jewel', bx - 0.34, by, 2.15, 0.085, 0.34, 'ruby', 32),
         'impulse_jewel', 'Эллипс — импульсный камень',
         'Рубиновый эллипс на большом ролике входит между смещёнными рожками вилки и сообщает ей импульс.',
         'ruby', 'balance', (bx, by, 2.15), 5.18, balance_motion)
register(spiral('hairspring', bx, by, 3.20, 0.55, 2.65, 5.5, 'blued'),
         'hairspring', 'Спираль баланса', 'Тонкая спираль возвращает баланс к равновесию; дыхание синхронизировано с частотой 2,5 Гц.',
         'blued', 'balance', (bx, by, 3.20), 5.4, {'type': 'breathe', 'amp': 0.028, 'freqHz': 2.5})

BC_SCREW_POS = (bx + 3.55, by - 2.05)
balance_cock_pieces = [
    disc('bc_head', bx, by, 3.72, 1.28, 0.32, 'plate', 64),
    bar_between('bc_neck', (bx, by), BC_SCREW_POS, 1.35, 3.72, 0.32, 'plate'),
    disc('bc_foot', BC_SCREW_POS[0], BC_SCREW_POS[1], 3.72, 1.05, 0.32, 'plate', 56),
]
balance_cock = machined_bridge('balance_bridge', balance_cock_pieces,
    3.72, [(bx, by, 0.18)], [(BC_SCREW_POS[0], BC_SCREW_POS[1], 0.15)])
REG_PIV = (bx - 0.85, by + 0.55)
register(balance_cock, 'balance_bridge', 'Мост баланса',
         'Ажурный мост верхней опоры баланса с округлой головкой и вытянутым хвостом на винте. Несёт подвижный бушон противоударного устройства, градусник и замок градусника.',
         'plate', 'balance', (bx + 1.5, by - 0.8, 3.72), 6.0, edge=0.05)
register(screw('balance_bridge_screw', BC_SCREW_POS[0], BC_SCREW_POS[1], 4.02, 0.34, 0.25),
         'balance_bridge_screw', 'Винт моста баланса',
         'Крепит хвост моста баланса к платине; бушон противоударного устройства при этом остаётся съёмным.',
         'blued', 'balance', (BC_SCREW_POS[0], BC_SCREW_POS[1], 4.02), 6.15, edge=0.015)
register(ring('shock_setting', bx, by, 3.96, 0.76, 0.32, 0.18, 'steel', 64),
         'shock_setting', 'Подвижный бушон баланса',
         'Съёмная колонка (бушон) противоударного устройства. В 2428 она фиксируется съёмной U-образной пружиной для быстрой замены.',
         'steel', 'balance', (bx, by, 3.96), 6.2)
# Three-point star spring inside shock setting.
star_parts = []
for i in range(3):
    a = i * math.tau / 3 + 0.25
    star_parts.append(box('star_ray', bx + 0.28 * math.cos(a), by + 0.28 * math.sin(a), 4.09, 0.62, 0.11, 0.07, 'steel', a))
star_parts.append(disc('star_center', bx, by, 4.09, 0.18, 0.08, 'ruby', 32))
register(join('shock_star_spring', star_parts), 'shock_star_spring', 'Звёздчатая пружина бушона',
         'Трёхлучевая «звёздочка» и накладной камень внутри бушона. Короткие лучи звёздочки делают противоударную защиту жёсткой.',
         'steel', 'balance', (bx, by, 4.09), 6.25)
# U-shaped external retainer spring wrapping around the shock setting.
u_clip_outer = arc_strip('u_clip_arc', bx, by, 0.80, 0.96, 20, 250, 4.06, 0.08, 'steel', 36)
u_arm1 = bar_between('u_clip_arm1', (bx + 0.88 * math.cos(math.radians(20)), by + 0.88 * math.sin(math.radians(20))),
                     (bx + 1.25 * math.cos(math.radians(5)), by + 1.25 * math.sin(math.radians(5))), 0.14, 4.06, 0.08, 'steel')
u_arm2 = bar_between('u_clip_arm2', (bx + 0.88 * math.cos(math.radians(250)), by + 0.88 * math.sin(math.radians(250))),
                     (bx + 1.2 * math.cos(math.radians(268)), by + 1.2 * math.sin(math.radians(268))), 0.14, 4.06, 0.08, 'steel')
register(join('shock_retainer', [u_clip_outer, u_arm1, u_arm2]), 'shock_retainer', 'U-образная пружина бушона',
         'Характерная для 2428 U-образная пружинная скоба, удерживающая бушон противоударного устройства на мосте баланса и позволяющая быстро его снять.',
         'steel', 'balance', (bx, by, 4.06), 6.35, edge=0.015)
reg_bar = bar_between('regulator_arm', REG_PIV, (bx - 0.25, by + 1.95), 0.24, 4.04, 0.12, 'steel')
reg_eye = ring('regulator_eye', REG_PIV[0], REG_PIV[1], 4.04, 0.24, 0.10, 0.12, 'steel', 32)
register(join('regulator', [reg_bar, reg_eye]), 'regulator', 'Градусник регулировки',
         'Рычаг регулировки эффективной длины волосковой спирали и суточного хода часов.', 'steel', 'balance',
         (REG_PIV[0], REG_PIV[1], 4.04), 6.3)
lock_obj = disc('reg_lock_disc', bx - 1.45, by + 0.95, 4.12, 0.30, 0.12, 'blued', 32)
register(lock_obj, 'regulator_lock', 'Замок градусника',
         'Поворотная фиксация градусника: после установки волоска замок поворачивают примерно на 90°.', 'blued', 'balance',
         (bx - 1.45, by + 0.95, 4.12), 6.38)
register(disc('regulator_pivot', REG_PIV[0], REG_PIV[1], 3.92, 0.08, 0.48, 'steel', 32),
         'regulator_pivot', 'Ось градусника', 'Неподвижный штифт поворота градусника в мосте баланса.', 'steel', 'balance',
         (REG_PIV[0], REG_PIV[1], 3.92), 6.25)

# --- Keyless works (stem, crown, clutch, R-spring, cover) ---
clutch = gear('clutch_wheel', 0, 0, 0, 1.28, 0.40, 'steel', 20, False)
clutch.data.transform(Matrix.Rotation(math.pi / 2, 4, 'Y'))
clutch.data.transform(Matrix.Translation((8.85 * S, 0.45 * S, 0.45 * S)))
register(clutch, 'clutch_wheel', 'Кулачковая муфта («бочонок»)',
         'Кулачковая муфта на заводном валу переключается между заводом пружины и установкой времени.', 'steel', 'winding',
         (8.85, 0.45, 0.45), 2.2)
set_lever = join('setting_lever', [bar_between('sl_arm1', (7.9, 0.2), (6.3, -0.8), 0.52, 0.15, 0.20, 'steel'),
                                    bar_between('sl_arm2', (6.3, -0.8), (5.3, -0.2), 0.45, 0.15, 0.20, 'steel'),
                                    disc('sl_boss', 7.9, 0.2, 0.15, 0.38, 0.22, 'steel', 32)])
register(set_lever, 'setting_lever', 'Переводной рычаг ремонтуара',
         'Переводной рычаг («бочонок») сдвигает кулачковую муфту при вытягивании заводной головки.', 'steel', 'winding', (6.6, -0.4, 0.15), 1.4, edge=0.04)
register(disc('setting_lever_pivot', 7.4, -0.6, 0.48, 0.10, 0.72, 'steel', 32),
         'setting_lever_pivot', 'Ось переводного рычага', 'Неподвижный штифт крепления переводного рычага к платине.',
         'steel', 'winding', (7.4, -0.6, 0.48), 1.45)
# R-shaped spring + spring cover seen in 2428 keyless work photos.
r_spring = join('setting_spring', [bar_between('rs_bar', (6.9, -1.4), (8.5, -1.9), 0.16, 0.38, 0.10, 'blued'),
                                    bar_between('rs_curve', (8.5, -1.9), (8.9, -0.7), 0.16, 0.38, 0.10, 'blued'),
                                    box('rs_foot', 6.8, -1.35, 0.38, 0.35, 0.30, 0.10, 'blued', 0.3)])
register(r_spring, 'setting_spring', 'R-образная пружина ремонтуара',
         'Характерная R-образная пружина ремонтуара 2428, возвращающая рычаги и фиксирующая положение кулачковой муфты.',
         'blued', 'winding', (7.8, -1.3, 0.38), 1.6)
cover_poly = [(6.6, -2.2), (8.9, -2.4), (9.6, -1.2), (8.8, -0.4), (7.0, -0.6)]
cover = extrude('setting_spring_cover', cover_poly, 0.50, 0.68, 'plate')
boolean_cut(cover, disc('cover_hole1', 7.1, -1.5, 0.59, 0.15, 0.6, 'dark', 24))
boolean_cut(cover, disc('cover_hole2', 8.8, -1.7, 0.59, 0.15, 0.6, 'dark', 24))
register(cover, 'setting_spring_cover', 'Пружинная крышка ремонтуара',
         'Съёмная пружинная крышка, фиксирующая элементы завода и перевода стрелок на медленной стороне платины.',
         'plate', 'winding', (8.1, -1.4, 0.59), 1.8, edge=0.03)
stem = disc('winding_stem_body', 0, 0, 0, 0.34, 8.4, 'steel', 48)
stem.data.transform(Matrix.Rotation(math.pi / 2, 4, 'Y'))
stem.data.transform(Matrix.Translation((12.2 * S, 0.45 * S, 0.45 * S)))
register(stem, 'winding_stem', 'Заводной вал',
         'Связывает наружную коронку с кулачковой муфтой и механизмом завода и перевода стрелок.', 'steel', 'winding',
         (12.2, 0.45, 0.45), 1.0)
crown = gear('crown_body', 0, 0, 0, 1.42, 1.3, 'steel', 28, False)
crown.data.transform(Matrix.Rotation(math.pi / 2, 4, 'Y'))
crown.data.transform(Matrix.Translation((16.9 * S, 0.45 * S, 0.45 * S)))
register(crown, 'crown', 'Заводная коронка',
         'Рифлёная коронка ручного завода: первое положение — завод пружины, второе — установка времени и смена дня недели.',
         'steel', 'winding', (16.9, 0.45, 0.45), 1.0)

# --- Motion works with friction-spring cannon pinion and own minute-wheel bridge ---
cannon = join('cannon_pinion', [hollow_gear('cannon_teeth', 0, 0, -0.95, 2.05, 0.34, 'brass', 42, 0.22),
                                ring('cannon_tube', 0, 0, -1.25, 0.50, 0.20, 0.75, 'brass', 48)])
register(cannon, 'cannon_pinion', 'Полый минутный триб',
         'Минутный триб со ступицей-трубкой. В 2428 вместо простого прикуса на его проточку надета пружинная фрикционная шайба — надёжнее при частой ручной установке календаря.',
         'brass', 'train', (0, 0, -1.05), -2.0, {'type': 'spin', 'rate': 0.1})
friction_ring = join('friction_spring_wheel', [ring('friction_outer', 0, 0, -1.52, 1.42, 0.55, 0.12, 'blued', 72),
                                               ring('friction_inner', 0, 0, -1.52, 0.62, 0.50, 0.12, 'steel', 48)])
register(friction_ring, 'friction_spring_wheel', 'Фрикционное пружинное кольцо триба',
         'Специальное пружинное колесо на проточке минутного триба 2428 работает фрикционной муфтой при ручной установке стрелок и даты.',
         'blued', 'train', (0, 0, -1.52), -2.1, {'type': 'spin', 'rate': 0.1})
hour_wheel_obj = join('hour_wheel', [hollow_gear('hour_lower_tier', 0, 0, -1.70, 2.45, 0.20, 'brass', 48, 0.54),
                                     hollow_gear('hour_calendar_tier', 0, 0, -1.94, 1.55, 0.20, 'brass', 24, 0.54)])
register(hour_wheel_obj, 'hour_wheel', 'Двухъярусное часовое колесо',
         'Два яруса часового колеса выполняют пересчёт из 12 часов в суточный 24-часовой цикл календаря и ведут командное колесо календаря.',
         'brass', 'train', (0, 0, -1.82), -2.4, {'type': 'spin', 'rate': 0.0083333333})
MINUTE_W = (-3.25, -1.1)
register(gear('minute_wheel', MINUTE_W[0], MINUTE_W[1], -1.25, 2.05, 0.24, 'brass', 40),
         'minute_wheel', 'Вексельное колесо',
         'Вексельное колесо связывает минутный триб с часовым колесом и передаточным колесом ремонтуара.',
         'brass', 'train', (MINUTE_W[0], MINUTE_W[1], -1.25), -2.6, {'type': 'spin', 'rate': -0.0333333333})
register(disc('minute_staff', MINUTE_W[0], MINUTE_W[1], -1.15, 0.10, 2.2, 'steel', 40),
         'minute_staff', 'Ось вексельного колеса', 'Ось вексельного колеса между платиной и собственным мостом вексельного колеса.',
         'steel', 'train', (MINUTE_W[0], MINUTE_W[1], -1.15), -2.55, {'type': 'spin', 'rate': -0.0333333333})
SETTING_W = (-5.55, 0.45)
register(gear('setting_wheel', SETTING_W[0], SETTING_W[1], -1.20, 1.42, 0.24, 'steel', 26, False),
         'setting_wheel', 'Переводное колесо ремонтуара',
         'Купольное сверху переводное колесо передаёт вращение от короны на вексельное колесо при установке времени.',
         'steel', 'winding', (SETTING_W[0], SETTING_W[1], -1.20), -2.2, {'type': 'spin', 'rate': 0.05})
register(disc('setting_wheel_staff', SETTING_W[0], SETTING_W[1], -1.1, 0.10, 2.2, 'steel', 40),
         'setting_wheel_staff', 'Ось переводного колеса', 'Ось малого переводного колеса ремонтуара.', 'steel', 'winding',
         (SETTING_W[0], SETTING_W[1], -1.1), -2.15, {'type': 'spin', 'rate': 0.05})
register(ring('hour_spring', 0, 0, -2.04, 0.86, 0.52, 0.10, 'steel', 64),
         'hour_spring', 'Пружинная шайба часового колеса',
         'Создаёт осевое фрикционное усилие, исключающее произвольное смещение стрелок.', 'steel', 'train', (0, 0, -2.04), -2.8)
# Dedicated small bridge over minute wheel (explicitly removed separately on 2428).
mw_bridge_poly = [(MINUTE_W[0] - 2.5, MINUTE_W[1] - 1.2), (MINUTE_W[0] - 1.4, MINUTE_W[1] - 2.2),
                  (MINUTE_W[0] + 0.8, MINUTE_W[1] - 1.9), (MINUTE_W[0] + 1.6, MINUTE_W[1] - 0.5),
                  (MINUTE_W[0] + 0.8, MINUTE_W[1] + 0.8), (MINUTE_W[0] - 1.2, MINUTE_W[1] + 0.9)]
mw_bridge = extrude('minute_wheel_bridge', mw_bridge_poly, -1.62, -1.42, 'plate')
boolean_cut(mw_bridge, disc('mw_bridge_hole', MINUTE_W[0], MINUTE_W[1], -1.52, 0.16, 0.6, 'dark', 32))
boolean_cut(mw_bridge, disc('mw_screw_hole', MINUTE_W[0] - 1.55, MINUTE_W[1] - 0.5, -1.52, 0.15, 0.6, 'dark', 28))
register(mw_bridge, 'minute_wheel_bridge', 'Мост вексельного колеса',
         'Отдельный небольшой мост накрывает вексельное колесо и снимается самостоятельно при разборке календарной и переводной системы.',
         'plate', 'case', (MINUTE_W[0] - 0.4, MINUTE_W[1] - 0.5, -1.52), -2.75, edge=0.035)
register(screw('minute_wheel_bridge_screw', MINUTE_W[0] - 1.55, MINUTE_W[1] - 0.5, -1.72, 0.28, 0.2),
         'minute_wheel_bridge_screw', 'Винт моста вексельного колеса', 'Крепит отдельный мост вексельного колеса.', 'blued', 'case',
         (MINUTE_W[0] - 1.55, MINUTE_W[1] - 0.5, -1.72), -2.85)

# --- Command wheel with eccentric cam and weekday finger ---
# Place command arbor so its finger initially sits in a valley of the 7-tooth star at center (0,0).
STAR_VALLEY_ANGLE = 2 * math.pi / 7
CMD_D = 4.65
CMD_ANGLE = STAR_VALLEY_ANGLE + math.pi
CMD = (CMD_D * math.cos(CMD_ANGLE), CMD_D * math.sin(CMD_ANGLE))
CMD_R = 2.55
FINGER_ORBIT = 2.60
command_spin = {'type': 'spin', 'rate': -0.0041666667}
cmd_gear = gear('command_gear', CMD[0], CMD[1], -1.78, CMD_R, 0.24, 'brass', 48, True)
# Lower plate-facing date cam eccentric offset from command arbor.
cam_lobe = disc('date_cam_eccentric', CMD[0] + 0.48, CMD[1] - 0.35, -1.56, 1.05, 0.24, 'steel', 64)
command_obj = join('calendar_command_wheel', [cmd_gear, cam_lobe, ring('command_hub', CMD[0], CMD[1], -1.78, 0.42, 0.12, 0.30, 'steel', 48)])
register(command_obj, 'calendar_command_wheel', 'Командное колесо календаря',
         'Колесо суточного цикла. Со стороны платины на нём эксцентрик завода рычага числа, а с обращённой к дискам стороны — палец перевода дня недели.',
         'brass', 'calendar', (CMD[0], CMD[1], -1.72), -3.05, command_spin)
register(disc('command_wheel_screw', CMD[0], CMD[1], -1.40, 0.32, 0.14, 'blued', 36),
         'command_wheel_screw', 'Винт командного колеса',
         'Крепит командное колесо календаря на оси суточной передачи.', 'blued', 'calendar', (CMD[0], CMD[1], -1.40), -3.05)

fx = CMD[0] + FINGER_ORBIT * math.cos(STAR_VALLEY_ANGLE)
fy = CMD[1] + FINGER_ORBIT * math.sin(STAR_VALLEY_ANGLE)
finger_pin = disc('day_finger_pin', fx, fy, -2.42, 0.13, 1.10, 'steel', 32)
finger_base = disc('day_finger_base', CMD[0] + 2.32 * math.cos(STAR_VALLEY_ANGLE), CMD[1] + 2.32 * math.sin(STAR_VALLEY_ANGLE), -1.94, 0.28, 0.12, 'steel', 32)
finger_bridge = bar_between('day_finger_arm', (CMD[0], CMD[1]), (fx, fy), 0.24, -1.94, 0.12, 'steel')
register(join('day_finger', [finger_pin, finger_base, finger_bridge]), 'day_finger', 'Палец перевода дня недели',
         'Палец на верхней стороне командного колеса входит в пазы семизубого колеса на обороте диска недели и проворачивает его плавно — без мгновенного скачка.',
         'steel', 'calendar', (CMD[0], CMD[1], -2.42), -3.12, command_spin)

# Date advancing lever, rocking pawl and pivots.
LEVER_PIV = (-5.45, -1.85)
PAWL_ANGLE = math.radians(172)
PAWL_TIP = (7.96 * math.cos(PAWL_ANGLE), 7.96 * math.sin(PAWL_ANGLE))
lever_tail = (CMD[0] + 1.25, CMD[1] - 0.95)
lever_mid = (-6.1, -2.6)
date_lever_obj = join('date_advancing_lever', [
    bar_between('dl_arm', (LEVER_PIV[0], LEVER_PIV[1]), lever_mid, 0.52, -2.30, 0.16, 'steel'),
    bar_between('dl_pawl_arm', lever_mid, (PAWL_TIP[0] + 0.35, PAWL_TIP[1] - 0.2), 0.30, -2.30, 0.16, 'steel'),
    bar_between('dl_tail', (LEVER_PIV[0], LEVER_PIV[1]), lever_tail, 0.38, -2.30, 0.16, 'steel'),
    ring('dl_eye', LEVER_PIV[0], LEVER_PIV[1], -2.30, 0.40, 0.15, 0.16, 'steel', 32),
])
register(date_lever_obj, 'date_advancing_lever', 'Рычаг перевода числа',
         'Фигурный рычаг с лекальным профилем под эксцентрик командного колеса, углублением под клюв накопительной пружины и плечом толкателя. Заводится плавно и срывается в момент смены даты.',
         'steel', 'calendar', (LEVER_PIV[0], LEVER_PIV[1], -2.30), -3.18, edge=0.03)
pawl_obj = join('advancing_pawl', [
    bar_between('pawl_beak', (PAWL_TIP[0] + 0.55, PAWL_TIP[1] - 0.35), PAWL_TIP, 0.20, -2.28, 0.14, 'steel'),
    disc('pawl_pin', PAWL_TIP[0] + 0.55, PAWL_TIP[1] - 0.35, -2.26, 0.12, 0.20, 'steel', 24),
])
register(pawl_obj, 'advancing_pawl', 'Собачка-толкатель числового диска',
         'Упругая собачка входит между внутренними зубьями числового кольца: на холостом ходу она проседает, а при срыве переводит диск ровно на один зуб.',
         'steel', 'calendar', (LEVER_PIV[0], LEVER_PIV[1], -2.28), -3.18)
register(disc('date_lever_pivot', LEVER_PIV[0], LEVER_PIV[1], -1.45, 0.11, 2.10, 'steel', 32),
         'date_lever_pivot', 'Ось рычага перевода числа',
         'Неподвижный штифт, вокруг которого качается рычаг перевода числа при накоплении усилия и срабатывании календаря.',
         'steel', 'calendar', (LEVER_PIV[0], LEVER_PIV[1], -1.45), -3.10)

storage_arc = arc_strip('storage_arc', 0, 0, 6.95, 7.17, 188, 252, -2.46, 0.10, 'blued', 40)
storage_beak = bar_between('storage_beak', (6.95 * math.cos(math.radians(188)), 6.95 * math.sin(math.radians(188))),
                           (-5.45, -2.75), 0.22, -2.46, 0.11, 'blued')
storage_foot = box('storage_foot', 6.95 * math.cos(math.radians(252)), 6.95 * math.sin(math.radians(252)), -2.46, 0.6, 0.45, 0.12, 'blued', math.radians(252))
register(join('storage_spring', [storage_arc, storage_beak, storage_foot]), 'storage_spring', 'Накопительная пружина календаря',
         'Накопительная (запоминающая) пружина календаря числа. Изогнутым клювом она упирается в углубление рычага и при срыве сообщает ему энергию для мгновенного перевода даты.',
         'blued', 'calendar', (-2.5, -5.6, -2.46), -3.22)
register(screw('storage_spring_screw', -2.15, -6.6, -2.60, 0.28, 0.2),
         'storage_spring_screw', 'Винт накопительной пружины',
         'Фиксирует хвост накопительной пружины на календарной стороне платины. Форму клюва пружины при сборке не изменяют.',
         'blued', 'calendar', (-2.15, -6.6, -2.60), -3.24)

# --- C-shaped jumper plate with open window sector, two jumper levers and V-spring ---
jumper_plate_obj = arc_strip('jumper_plate_arc', 0, 0, 8.10, 12.05, 38, 332, -2.72, 0.16, 'steel', 96)
# Three mounting ears around the C-plate.
ears = []
for deg in (68, 185, 285):
    a = math.radians(deg)
    ears.append(bar_between('jumper_ear', (10.8 * math.cos(a), 10.8 * math.sin(a)), (12.15 * math.cos(a), 12.15 * math.sin(a)), 1.35, -2.72, 0.16, 'steel'))
jumper_plate_full = join('jumper_plate', [jumper_plate_obj] + ears)
jumper_plate_obj = jumper_plate_full
JUMPER_SCREW_ANGLES = (68, 185, 285)
register(jumper_plate_obj, 'jumper_plate', 'Плато фиксирующих рычагов',
         'C-образное плато с большим центральным окном и фрезерованными нишами под рычаги и пружины. Закрепляется тремя винтами; открытый сектор совмещён с двойным календарным окном циферблата.',
         'steel', 'calendar', (0, 0, -2.72), -4.55, edge=0.03)
screw_objs = []
for i, deg in enumerate(JUMPER_SCREW_ANGLES, 1):
    a = math.radians(deg)
    screw_objs.append(screw(f'jumper_screw_{i}', 11.4 * math.cos(a), 11.4 * math.sin(a), -2.90, 0.29, 0.3 * i))
register(join('jumper_plate_screws', screw_objs), 'jumper_plate_screws', 'Винты плато фиксаторов (3 шт.)',
         'Три винта крепления плато фиксирующих рычагов к платине.', 'blued', 'calendar', (0, 0, -2.90), -4.55)

# Separate jumper levers on the plate side.
dj_piv = (11.0 * math.cos(math.radians(152)), 11.0 * math.sin(math.radians(152)))
dj_tip = (7.85 * math.cos(math.radians(150)), 7.85 * math.sin(math.radians(150)))
date_jumper_obj = join('date_jumper_lever', [bar_between('dj_arm', dj_piv, dj_tip, 0.34, -2.86, 0.10, 'steel'),
                                             disc('dj_eye', dj_piv[0], dj_piv[1], -2.86, 0.30, 0.10, 'steel', 28)])
register(date_jumper_obj, 'date_jumper_lever', 'Фиксатор числового диска',
         'Рычаг-фиксатор удерживает числовой диск в положении окна и не даёт ему проворачиваться между переключениями. Легко выпадает при снятии плато.',
         'steel', 'calendar', (dj_piv[0], dj_piv[1], -2.86), -4.60)
wj_piv = (11.2 * math.cos(math.radians(112)), 11.2 * math.sin(math.radians(112)))
wj_tip = (7.98 * math.cos(math.radians(118)), 7.98 * math.sin(math.radians(118)))
weekday_jumper_obj = join('day_jumper_lever', [bar_between('wj_arm', wj_piv, wj_tip, 0.30, -2.94, 0.08, 'steel'),
                                               bar_between('wj_nose', wj_tip, (7.88 * math.cos(math.radians(122)), 7.88 * math.sin(math.radians(122))), 0.22, -2.94, 0.08, 'steel')])
register(weekday_jumper_obj, 'day_jumper_lever', 'Фиксатор диска недели',
         'Пружинный рычаг удерживает шкалу дней недели между семью положениями; при снятии диска фиксатор осторожно отводят тонким инструментом.',
         'steel', 'calendar', (wj_piv[0], wj_piv[1], -2.94), -4.62)
v_spring = join('jumper_spring', [
    bar_between('vs_arm1', (-8.6, 5.1), (-9.4, 3.7), 0.12, -2.88, 0.08, 'blued'),
    bar_between('vs_arm2', (-9.4, 3.7), (-7.6, 2.8), 0.12, -2.88, 0.08, 'blued'),
])
register(v_spring, 'jumper_spring', 'V-образная пружина фиксаторов',
         'Отдельная изогнутая пружина в пазу плато прижимает фиксирующие рычаги к календарным дискам.', 'blued', 'calendar',
         (-8.7, 3.8, -2.88), -4.62)

# Date ring (31 internal teeth) and weekday disc + 7-tooth rear star wheel.
date_ring_obj = ring('date_ring', 0, 0, -2.30, DATE_OUTER, 7.75, 0.22, 'date', 124, inner_tooth=31, inner_root=8.2)
add_planar_uv(date_ring_obj, 0, 0, DATE_OUTER)
register(date_ring_obj, 'date_disc', 'Диск чисел месяца',
         'Латунное числовое кольцо с 31 внутренним зубом и арабскими числами на белой шкале. Переключается мгновенно скачком на 1/31 оборота.',
         'date', 'calendar', (0, 0, -2.30), -3.85, {'type': 'date'})

day_disc_obj = ring('day_disc_mesh', 0, 0, -3.12, DAY_DISC_R, 0.62, 0.16, 'day', 128)
boolean_cut(day_disc_obj, disc('day_tech_hole_1', 2.1, 0, -3.12, 0.30, 0.5, 'dark', 24))
boolean_cut(day_disc_obj, disc('day_tech_hole_2', -2.1, 0, -3.12, 0.30, 0.5, 'dark', 24))
add_planar_uv(day_disc_obj, 0, 0, DAY_UV_R)
register(day_disc_obj, 'day_disc', 'Диск дней недели',
         'Круглый диск с семью сокращениями дней недели (ВСК выделено красным) и двумя технологическими отверстиями. Сидит соосно над числовым кольцом и под циферблатом; смена показания немгновенная.',
         'day', 'calendar', (0, 0, -3.12), -5.35, {'type': 'day'})

star_wheel_obj = join('day_star_wheel', [ring('star_outer', 0, 0, -2.86, 2.20, 0.72, 0.20, 'brass', tooth=7, root=1.65),
                                         ring('star_hub', 0, 0, -2.86, 0.82, 0.62, 0.22, 'brass', 36)])
register(star_wheel_obj, 'day_star_wheel', 'Семизубое колесо на обороте диска недели',
         'Небольшое переводное колесо ровно с семью зубьями на обратной стороне диска недели. С ним работает палец командного колеса, задавая семь недельных позиций.',
         'brass', 'calendar', (0, 0, -2.86), -5.0, {'type': 'day'})
register(ring('day_disc_washer', 0, 0, -3.28, 1.05, 0.56, 0.09, 'brass', 64),
         'day_disc_washer', 'Пружинная шайба диска недели',
         'Латунная пружинная шайба удерживает диск дней недели на центральной ступице.', 'brass', 'calendar',
         (0, 0, -3.28), -5.65)

# --- External manual quick-set mechanism: input lever, crescent pusher, return spring, button ---
pa = PUSHER_ANGLE
qx, qy = math.cos(pa), math.sin(pa)
in_piv = (13.5 * qx, 13.5 * qy)
in_end = (10.2 * qx, 10.2 * qy)
input_lever_obj = join('quickset_input_lever', [bar_between('qi_arm', in_piv, in_end, 0.58, -1.28, 0.22, 'steel'),
                                                ring('qi_eye', in_piv[0], in_piv[1], -1.28, 0.46, 0.16, 0.22, 'steel', 32)])
register(input_lever_obj, 'quickset_input_lever', 'Входной рычаг кнопки даты',
         'Первый рычаг отдельного механизма ручного перевода числа: принимает нажатие наружной кнопки пушера.', 'steel', 'calendar',
         (in_piv[0], in_piv[1], -1.28), -2.0, edge=0.03)
# Crescent lever engages internal date lever zone through plate groove.
cres_start = (11.6 * qx, 11.6 * qy)
cres_mid = (9.6 * qx - 0.8, 9.6 * qy + 1.4)
cres_end = (-7.2, -3.2)
crescent_obj = join('quickset_crescent_lever', [
    bar_between('qc_1', cres_start, cres_mid, 0.62, -1.42, 0.20, 'steel'),
    bar_between('qc_2', cres_mid, (cres_end[0] + 1.4, cres_end[1] - 0.6), 0.48, -1.42, 0.20, 'steel'),
    bar_between('qc_nose', (cres_end[0] + 1.4, cres_end[1] - 0.6), cres_end, 0.28, -1.42, 0.20, 'steel'),
    disc('qc_boss', cres_start[0], cres_start[1], -1.42, 0.42, 0.22, 'steel', 32),
])
register(crescent_obj, 'quickset_crescent_lever', 'Серповидный переводной рычаг пушера',
         'Серповидный толкатель внешнего устройства входит в специальную проточку платины и при нажатии пушера передаёт усилие на рычаг перевода числа, взводя накопительную пружину.',
         'steel', 'calendar', (cres_mid[0], cres_mid[1], -1.42), -2.15, edge=0.03)
qs_arc = arc_strip('qs_spring_arc', 0, 0, 13.05, 13.27, 185, 242, -1.72, 0.10, 'blued', 32)
register(qs_arc, 'quickset_spring', 'Пружина механизма пушера',
         'Возвратная пружина отдельного устройства ручного перевода числа возвращает рычаги после отпускания кнопки.',
         'steel', 'calendar', (13.16 * math.cos(math.radians(212)), 13.16 * math.sin(math.radians(212)), -1.72), -1.85)

pusher_start = Vector((15.2 * qx, 15.2 * qy, -0.35 * S))
pusher_end = Vector((17.35 * qx, 17.35 * qy, -0.35 * S))
# Build pusher cylinder aligned with radial direction in Blender XY.
def cylinder_between_mm(name, a, b, r, mat, n=40):
    ax, ay = a[0] * S, a[1] * S
    az = a[2] * S
    bx_, by_ = b[0] * S, b[1] * S
    bz = b[2] * S
    direction = Vector((bx_ - ax, by_ - ay, bz - az))
    length = direction.length
    bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r * S, depth=length, location=((ax + bx_) / 2, (ay + by_) / 2, (az + bz) / 2))
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = direction.to_track_quat('Z', 'Y')
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    obj.data.materials.append(MATS[mat])
    return obj

pusher_btn = cylinder_between_mm('pusher_cap', (15.45 * qx, 15.45 * qy, -0.35), (17.95 * qx, 17.95 * qy, -0.35), 0.84, 'steel')
pusher_collar = cylinder_between_mm('pusher_collar', (14.95 * qx, 14.95 * qy, -0.35), (15.55 * qx, 15.55 * qy, -0.35), 0.56, 'steel')
register(join('date_pusher', [pusher_btn, pusher_collar]), 'date_pusher', 'Кнопка перевода числа (пушер)',
         'Наружная кнопка на боковой стороне корпуса (в отличие от короны ручного завода). Короткое нажатие взводит накопительную пружину, а отпускание вызывает мгновенную смену числа месяца.',
         'steel', 'calendar', (16.2 * qx, 16.2 * qy, -0.35), -2.4, edge=0.03)

# --- Ruby jewel groups: 21 functional jewels in this 21-jewel variant ---
# Twelve bearing jewels on clean plate/bridge bearing surfaces.
train_jewel_objs = []
for x, y in (CENTER_WHEEL, INTERMEDIATE, FOURTH, SUMMING):
    train_jewel_objs.append(ring('train_j_low', x, y, 0.62, 0.26, 0.11, 0.14, 'ruby', 36))
    train_jewel_objs.append(ring('train_j_high', x, y, 2.66, 0.25, 0.11, 0.14, 'ruby', 36))
for x, y in (SECONDS, ESCAPE):
    train_jewel_objs.append(ring('fast_j_low', x, y, 0.62, 0.26, 0.11, 0.14, 'ruby', 36))
    train_jewel_objs.append(ring('fast_j_high', x, y, 2.85, 0.25, 0.11, 0.14, 'ruby', 36))
register(join('ruby_bearings', train_jewel_objs), 'ruby_bearings', '12 камней колёсной системы',
         'Шесть пар рубиновых опор колёсной передачи и анкерного колеса. Вместе с камнями оси вилки, камнями баланса, двумя паллетами и эллипсом образуют 21 рабочий камень выбранной модификации.',
         'ruby', 'case', (0, 0, 1.5), 3.9)
pallet_jewel_objs = [ring('pallet_j_low', px, py, 0.62, 0.27, 0.11, 0.14, 'ruby', 36),
                     ring('pallet_j_high', px, py, 2.50, 0.27, 0.11, 0.14, 'ruby', 36)]
register(join('pallet_jewels', pallet_jewel_objs), 'pallet_jewels', 'Два камня оси анкерной вилки',
         'Нижняя и верхняя опорные камни оси вилки (паллеты из рубина и импульсный камень учитываются отдельными деталями).', 'ruby', 'escapement', (px, py, 1.5), 4.0)
balance_jewel_objs = [ring('bj_low', bx, by, 0.62, 0.27, 0.11, 0.14, 'ruby', 36),
                      disc('bj_low_cap', bx, by, -0.62, 0.20, 0.12, 'ruby', 32),
                      ring('bj_upper', bx, by, 3.96, 0.25, 0.11, 0.14, 'ruby', 36),
                      disc('bj_high_cap', bx, by, 4.22, 0.20, 0.08, 'ruby', 32)]
register(join('balance_jewels', balance_jewel_objs), 'balance_jewels', 'Четыре камня опор баланса',
         'Два сквозных и два накладных камня образуют противоударные опоры оси баланса. На калибрах 2428 существуют исполнения с 17, 21 и 26 указанными камнями; ранние версии имели также нефункциональные камни направления диска даты, не входящие в это число.',
         'ruby', 'balance', (bx, by, 2.0), 6.1)

# Recessed pockets on the bare plate for machining realism.
recess_objs = []
for i, (x, y, r) in enumerate([(-7.8, -5.2, 1.0), (8.5, -5.4, 0.85), (-9.2, 0.8, 0.75), (2.2, -8.6, 0.8), (8.9, 7.6, 0.7)]):
    recess_objs.append(disc(f'recess_{i}', x, y, -0.46, r, 0.06, 'dark', 40))
register(join('plate_recesses', recess_objs), 'plate_recesses', 'Фрезерованные ниши платины',
         'Технологические углубления, баночные места и посадочные углубления платины под осями и календарными деталями.', 'dark', 'case', (0, 0, -0.46), 0.2)

# --- Dial with combined weekday + date aperture and three hands ---
wx_day, wy_day = DAY_TEXT_R * math.cos(WINDOW_ALPHA), DAY_TEXT_R * math.sin(WINDOW_ALPHA)
wx_date, wy_date = DATE_TEXT_R * math.cos(WINDOW_ALPHA), DATE_TEXT_R * math.sin(WINDOW_ALPHA)
dial_obj = disc('dial_blank', 0, 0, -3.56, DIAL_R, 0.24, 'dial', 160)
boolean_cut(dial_obj, box('weekday_window_cut', wx_day, wy_day, -3.56, 3.0, 2.0, 1.0, 'dark', WINDOW_ALPHA))
boolean_cut(dial_obj, box('date_window_cut', wx_date, wy_date, -3.56, 1.85, 2.0, 1.0, 'dark', WINDOW_ALPHA))
boolean_cut(dial_obj, disc('dial_center_cut', 0, 0, -3.56, 0.62, 1.0, 'dark', 48))
add_planar_uv(dial_obj, 0, 0, DIAL_R)
register(dial_obj, 'dial', 'Циферблат с общим окном дня недели и числа',
         'Кремовый циферблат с двумя окнами рядом между 2 и 3 часами: слева аббревиатура дня недели, справа число месяца. Вокруг основных цифр — внешняя шкала 24 часов, как у сфотографированного экземпляра 2428.',
         'dial', 'hands', (0, 0, -3.56), -6.3)

def hand(name, length, width, z, angle, mat='hands'):
    pts = [(-0.7, -width * 0.45), (length * 0.72, -width * 0.32), (length, 0), (length * 0.72, width * 0.32), (-0.7, width * 0.45), (-1.1, 0)]
    ca, sa = math.cos(angle), math.sin(angle)
    return extrude(name, [(x * ca - y * sa, x * sa + y * ca) for x, y in pts], z - 0.055, z + 0.055, mat)
register(hand('hour_hand', 5.5, 0.75, -3.82, math.radians(-150)), 'hour_hand', 'Часовая стрелка',
         'Центральная часовая стрелка на трубке часового колеса.', 'hands', 'hands', (0, 0, -3.82), -6.6, {'type': 'spin', 'rate': 0.0083333333})
register(hand('minute_hand', 8.4, 0.48, -3.96, math.radians(-30)), 'minute_hand', 'Минутная стрелка',
         'Центральная минутная стрелка на пружинном фрикционном минутном трибе.', 'hands', 'hands', (0, 0, -3.96), -6.8, {'type': 'spin', 'rate': 0.1})
register(hand('second_hand', 9.8, 0.13, -4.10, math.radians(-95)), 'second_hand', 'Центральная секундная стрелка',
         'Тонкая секундная стрелка на длинной центральной оси, проходящей сквозь полый минутный триб.', 'hands', 'hands', (0, 0, -4.10), -7.0, {'type': 'spin', 'rate': 6.0})

# --- Export and bilingual metadata ---
bpy.ops.object.select_all(action='SELECT')

with open(os.path.join(ROOT, 'src', 'i18n', 'slava2428_parts_en.json'), 'r', encoding='utf-8') as f:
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

bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'model.glb'), export_format='GLB', export_apply=True, export_yup=True, export_materials='EXPORT', export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=6)

meta = {
    'meta': {
        'title': 'Слава 2428 — визуальная реконструкция по фотографиям',
        'titleEn': 'Slava 2428 — visual reconstruction from photographs',
        'caliber': 'Slava 2428',
        'diameterMm': 32.0,
        'basePlateDiameterMm': 24.9,
        'heightMm': '4,8–4,85',
        'jewels': 21,
        'jewelVariants': '17, 21, 25 или 26 указанных камней в разных исполнениях; выбран вариант на 21 рабочий камень',
        'frequencyBph': 18000,
        'frequencyHz': 2.5,
        'barrels': 2,
        'dateTeeth': 31,
        'dayTeeth': 7,
        'dayChangeMinutes': 40,
        'displayScale': S,
        'units': 'мм × 4,2 для экранного масштаба; осевые зазоры визуально увеличены для читаемости',
        'parts': len(PARTS),
        'totalTris': sum(p['tris'] for p in PARTS.values()),
        'accuracy': 'Реконструкция по фоторазборам и техническим описаниям калибра 2428, а не заводской CAD. Основа платины около 24,9 мм, внешнее кольцо ручного перевода числа расширяет габарит до ~32 мм. Осевая толщина узлов визуально увеличена. Учтены отсутствие камней в мосте барабанов и отсутствие нефункциональных опорных камней числового диска поздних версий.',
        'kinematics': 'Баланс и вилка 2,5 Гц (18 000 полуколебаний/ч, период 0,4 с), анкерное колесо полушагом 12° пять раз в секунду. Число переключается мгновенно на 1/31 круга от кнопки или эксцентрика с накопительной пружиной; день недели меняется плавно (в реальном механизме около 40 минут, в кнопке «День +1» переход сжат до 1,4 с).',
        'jewelAccounting': 'Выбран документированный вариант на 21 камне: 12 камней колёсной передачи и анкерного колеса + 2 камня оси вилки + 4 камня опор баланса = 18 камней в опорах + 2 рубиновые паллеты + 1 импульсный эллипс = 21. Нефункциональные направляющие камни числового диска ранних версий сюда не входят.',
        'rotationAxes': 20,
        'sources': [
            'https://mysku.club/blog/diy/80035.html',
            'https://mysku.club/blog/diy/83690.html',
            'https://chronometrica.ru/movement-slava-2428-26/',
            'https://www.watchuseek.com/threads/slava-2428-pictorial-tear-down-heavy-pic-content.225636/',
            'https://slava.su/image/instructions/Passport-Slava-all.pdf',
            'https://w221419j.narod.ru/Uhr8.htm',
            'https://ranfft.org/caliber/9690-Slava-2428'
        ]
    },
    'parts': PARTS
}
with open(os.path.join(OUT, 'parts.json'), 'w', encoding='utf-8') as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)
shutil.rmtree(TEXTURE_DIR, ignore_errors=True)
print('SLAVA_2428_PARTS', len(PARTS), 'TRIS', meta['meta']['totalTris'])
print('EXPORTED', os.path.join(OUT, 'model.glb'))
