import bpy
import math
import json
import os
import shutil
import tempfile
from mathutils import Matrix
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'public', 'models', 'slava-2414')
TEXTURE_DIR = tempfile.mkdtemp(prefix='slava2414_textures_')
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

def make_dial_texture():
    size = 2048
    im = Image.new('RGB', (size, size), (232, 231, 218))
    d = ImageDraw.Draw(im)
    c = size / 2
    for i in range(60):
        a = i * math.tau / 60 - math.pi/2
        outer = 925
        inner = 855 if i % 5 == 0 else 885
        width = 8 if i % 5 == 0 else 3
        d.line([(c+inner*math.cos(a), c+inner*math.sin(a)), (c+outer*math.cos(a), c+outer*math.sin(a))], fill=(38,42,40), width=width)
    font_num = text_font(FONT_SERIF, 170)
    for n in range(1, 13):
        a = n * math.tau / 12 - math.pi/2
        x, y = c + 690*math.cos(a), c + 690*math.sin(a)
        centered_text(d, (x, y), str(n), font_num, (28,32,30))
    centered_text(d, (c, 610), 'СЛАВА', text_font(FONT_SERIF, 86), (35,40,37))
    centered_text(d, (c, 1320), '21 КАМЕНЬ', text_font(FONT_SANS, 34), (45,49,45))
    centered_text(d, (c, 1790), 'СДЕЛАНО В РОССИИ', text_font(FONT_SANS, 29), (45,49,45))
    d.rectangle((1515, 949, 1695, 1099), fill=(30,34,31))
    path = os.path.join(TEXTURE_DIR, 'dial.png')
    im.save(path)
    return path

def make_date_texture():
    size = 2048
    im = Image.new('RGB', (size, size), (235,234,222))
    c = size/2
    font = text_font(FONT_SANS, 68)
    values = list(range(26,32)) + list(range(1,26))
    window_angle = math.pi/2
    for i, value in enumerate(values):
        a = i * math.tau/31
        x, y = c + 630*math.sin(a), c - 630*math.cos(a)
        # Each numeral is pre-oriented so it is upright when it reaches the 3 o'clock window.
        centered_rotated_text(im, (x,y), str(value), font, (25,29,27), math.degrees(window_angle-a))
    path = os.path.join(TEXTURE_DIR, 'date.png')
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

PARTS = {}
GROUP_RU = {
    'case':'Платины и мосты', 'winding':'Завод и барабаны', 'train':'Колёсная система',
    'escapement':'Анкерный узел', 'balance':'Баланс и спираль',
    'calendar':'Мгновенный календарь', 'hands':'Циферблат и стрелки'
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
        'src':'Slava-2414/'+key,'ru':ru,'desc':desc,'material':mat,'group':group,'groupRu':GROUP_RU[group],
        'motion':motion or {'type':'static'},'tris':len(obj.data.loop_triangles),
        'size':[maxs[0]-mins[0],maxs[2]-mins[2],maxs[1]-mins[1]],
        'explodeRank':rank,'center':[x*S,z*S,-y*S],'axis':[0,1,0]
    }
    return obj

# --- Main plate and two barrels feeding a summing pinion ---
# Coordinates are millimetres in the movement plane. These five arbors define
# the fast-side layout; the seconds arbor is genuinely coaxial with the hands.
SECONDS=(0.0,0.0)
ESCAPE=(3.9,-0.8)
PALLET=(3.9,-4.6)
BALANCE=(6.6,-4.6)
CENTER_WHEEL=(-3.7,4.6)
INTERMEDIATE=(-3.6,0.5)
BARRELS=[(-4.65,7.15),(3.85,7.55)]
main_plate=disc('main_plate',0,0,0,12,0.85,'plate',128)
boolean_cut(main_plate,disc('seconds_arbor_bore',0,0,0,0.18,1.4,'dark',48))
for x,y in BARRELS:
    boolean_cut(main_plate,disc('barrel_arbor_bore',x,y,0,0.30,1.4,'dark',40))
for x,y in (ESCAPE,PALLET,BALANCE,CENTER_WHEEL,INTERMEDIATE,(-0.3,6.25),(7.1,4.8),(-0.25,9.8),(7.75,2.15)):
    boolean_cut(main_plate,disc('blind_jewel_seat',x,y,0.47,0.31,0.24,'dark',40))
# Dial-side wheel arbors and lever pivots pass through the plate into the calendar bridge.
for x,y in ((-3.25,-1.1),(-5.9,0.25),(-3.45,-0.65),(-5.5,0.7),(-8.35,2.8)):
    boolean_cut(main_plate,disc('dial_side_arbor_bore',x,y,0,0.17,1.4,'dark',40))
register(main_plate,'main_plate','Основная платина 24 мм','Несущая платина с отверстиями секундной, барабанных и стрелочных осей, посадочными местами камней и опорами рычагов календаря. Диаметр 24 мм; посадочные размеры реконструированы.','plate','case',(0,0,0),0,edge=0.08)
for i,(x,y) in enumerate(BARRELS,1):
    barrel_bottom=disc(f'barrel_{i}_bottom',x,y,0.34,4.45,0.12,'steel',96)
    boolean_cut(barrel_bottom,disc(f'barrel_{i}_arbor_clearance',x,y,0.34,0.29,0.5,'dark',40))
    drum=join(f'barrel_{i}_drum',[ring(f'barrel_{i}_wall',x,y,0.95,4.45,4.12,1.35,'steel',96),barrel_bottom])
    register(drum,f'barrel_{i}_drum',f'Заводной барабан {i}','Полый корпус с дном и внутренней S-образной пружиной. Оба барабана передают усилие на общий суммирующий триб.','steel','winding',(x,y,0.95),1.2,{'type':'spin','rate':0.02})
    register(spiral(f'barrel_{i}_spring',x,y,0.96,0.55,3.82,4.5,'blued',0.055),f'barrel_{i}_spring',f'Заводная пружина {i}','S-образная пружина внутри барабана. Наружный конец связан с барабаном, внутренний — с осью; деформация в демонстрации не моделируется.','blued','winding',(x,y,0.96),1.0)
    register(disc(f'barrel_{i}_arbor',x,y,1.20,0.25,2.50,'steel',48),f'barrel_{i}_arbor',f'Ось барабана {i}','Ось удерживается платиной и мостом. В рабочем ходе корпус барабана вращается вокруг неё; ось показана неподвижной.','steel','winding',(x,y,1.20),2.0)
    register(gear(f'barrel_{i}_gear',x,y,1.85,4.25,0.32,'steel',64,False),f'barrel_{i}_gear',f'Колесо барабана {i}','Зубчатый венец передаёт усилие пружины на общий суммирующий триб. Оба венца демонстрационно вращаются согласованно.','steel','winding',(x,y,1.85),2.2,{'type':'spin','rate':0.02})
barrel_bridge=[(-10.4,5.0),(-10.7,8.1),(-7.4,11.2),(-3.0,11.8),(0.0,10.8),(3.3,11.7),(7.4,10.4),(10.3,7.7),(10.4,5.3),(8.0,5.6),(5.2,4.5),(1.0,5.0),(-2.0,4.5),(-5.8,4.6),(-8.0,5.4)]
barrel_bridge_obj=extrude('barrel_bridge',barrel_bridge,2.20,2.52,'plate')
for x,y in BARRELS:
    boolean_cut(barrel_bridge_obj,disc('barrel_upper_bore',x,y,2.36,0.30,0.8,'dark',40))
boolean_cut(barrel_bridge_obj,disc('winding_transfer_upper_bore',-0.25,9.8,2.36,0.17,0.8,'dark',40))
register(barrel_bridge_obj,'barrel_bridge','Мост двух барабанов','Мост расположен над барабанными венцами и удерживает верхние концы двух осей и ось заводного передаточного колеса, не пересекая корпуса и пружины.','plate','case',(0,8,2.36),3.1,edge=0.07)
register(gear('winding_transfer',-0.25,9.8,2.02,1.55,0.34,'steel',30,False),'winding_transfer','Заводное передаточное колесо','Передаёт движение между двумя барабанами при заводе и в рабочей кинематической цепи.','steel','winding',(-0.25,9.8,2.02),3.5,{'type':'spin','rate':-0.12})
register(disc('winding_transfer_staff',-0.25,9.8,1.46,0.10,2.10,'steel',40),'winding_transfer_staff','Ось заводного передаточного колеса','Ось вращается в нижней опоре платины и верхнем отверстии моста барабанов; колесо закреплено на оси.','steel','winding',(-0.25,9.8,1.46),2.9,{'type':'spin','rate':-0.12})
register(gear('summing_pinion',-0.3,6.25,2.0,1.4,0.42,'steel',24,False),'summing_pinion','Суммирующий триб','Характерный для 2414 элемент, объединяющий усилия двух барабанов и передающий их в колёсную систему. Установлен на рубиновых камнях.','steel','winding',(-0.3,6.25,2.0),3.7,{'type':'spin','rate':0.18})
register(gear('transfer_wheel',7.1,4.8,1.8,1.75,0.3,'steel',34,False),'transfer_wheel','Передаточное колесо','Передаёт движение от барабанной группы к трибу центрального колеса.','steel','train',(7.1,4.8,1.8),2.7,{'type':'spin','rate':-0.3})
register(gear('winding_pinion_right',7.75,2.15,1.9,1.65,0.36,'steel',28,False),'winding_pinion_right','Заводной триб','Элемент механизма завода пружины и перевода стрелок.','steel','winding',(7.75,2.15,1.9),3.0,{'type':'spin','rate':0.4})
register(disc('winding_pinion_right_staff',7.75,2.15,1.46,0.10,2.10,'steel',40),'winding_pinion_right_staff','Ось-штифт заводного триба','Неподвижная ось запрессована в платину; заводной триб вращается на ней. Верхний выступ служит заплечиком, отдельного моста этот узел не имеет.','steel','winding',(7.75,2.15,1.46),2.9)

# --- Going train, coaxial central seconds and Swiss lever escapement ---
cx,cy=CENTER_WHEEL
ix,iy=INTERMEDIATE
sx,sy=SECONDS
ex,ey=ESCAPE
px,py=PALLET
bx,by=BALANCE
register(gear('center_wheel',cx,cy,1.35,3.45,0.24,'brass',60),'center_wheel','Ведущее колесо ангренажа с трибом','Передаёт движение на триб промежуточного колеса. Положение и размер реконструированы по компоновке быстрой стороны 2414.','brass','train',(cx,cy,1.35),2.2,{'type':'spin','rate':0.2})
intermediate=join('intermediate_wheel',[gear('intermediate_wheel_gear',ix,iy,1.60,2.95,0.22,'brass',60),ring('intermediate_pinion',ix,iy,1.35,0.65,0.12,0.30,'steel',tooth=10,root=0.54)])
register(intermediate,'intermediate_wheel','Промежуточное колесо с двумя трибами','Колесо ведёт триб центральной секундной оси; собственный триб принимает движение от ведущего колеса.','brass','train',(ix,iy,1.50),2.5,{'type':'spin','rate':-1.2})
seconds=join('seconds_wheel',[gear('seconds_wheel_gear',sx,sy,1.45,3.60,0.20,'brass',60),ring('seconds_arbor_pinion',sx,sy,1.60,0.68,0.15,0.28,'steel',tooth=12,root=0.57)])
register(seconds,'seconds_wheel','Центральное секундное колесо','Колесо на 60 зубьев расположено соосно стрелкам. Оно ведёт шестизубый триб анкерного колеса и вращается со скоростью 6°/с.','brass','train',(sx,sy,1.45),2.8,{'type':'spin','rate':6.0})
register(disc('seconds_staff',sx,sy,-0.43,0.105,6.02,'steel',48),'seconds_staff','Длинная секундная ось','Непрерывная ось соединяет центральное секундное колесо с секундной стрелкой и проходит через отверстия платины и полого минутного триба.','steel','train',(sx,sy,-0.43),2.9,{'type':'spin','rate':6.0})
register(escape_wheel('escape_wheel',ex,ey,2.08),'escape_wheel','Анкерное колесо — 15 зубьев','Стальное колесо с 15 зубьями и шестизубым трибом. Делает полушаг 12° на каждом из пяти полуколебаний в секунду.','steel','escapement',(ex,ey,2.08),3.2,{'type':'step','stepDeg':-12.0,'stepsPerSec':5.0})
register(disc('escape_staff',ex,ey,1.50,0.09,2.16,'steel',40),'escape_staff','Ось анкерного колеса','Ось объединяет анкерное колесо и его триб; нижняя цапфа стоит в платине, верхняя — в малом мосте ангренажа.','steel','escapement',(ex,ey,1.50),3.1,{'type':'step','stepDeg':-12.0,'stepsPerSec':5.0})
for key,label,(x,y),rate in [
    ('center_staff','Ось ведущего колеса',CENTER_WHEEL,0.2),
    ('intermediate_staff','Ось промежуточного колеса',INTERMEDIATE,-1.2),
    ('summing_staff','Ось суммирующего триба',(-0.3,6.25),0.18),
    ('transfer_staff','Ось передаточного колеса',(7.1,4.8),-0.3),
]:
    register(disc(key,x,y,1.46,0.10,2.10,'steel',40),key,label,'Цапфы оси находятся в нижнем камне платины и верхнем камне большого моста ангренажа.','steel','train',(x,y,1.46),2.9,{'type':'spin','rate':rate})
train_poly=[(-9.8,3.2),(-9.4,0.0),(-6.8,-1.2),(-4.6,-1.4),(-2.0,-0.5),(0.8,1.4),(4.8,3.2),(8.2,3.8),(8.4,5.0),(5.5,5.5),(2.0,4.5),(-0.3,6.8),(-3.6,6.3),(-6.3,5.5),(-8.5,4.5)]
train_bridge=extrude('train_bridge',train_poly,2.15,2.55,'plate')
for x,y in (CENTER_WHEEL,INTERMEDIATE,(-0.3,6.25),(7.1,4.8)):
    boolean_cut(train_bridge,disc('train_jewel_bore',x,y,2.35,0.18,0.8,'dark',40))
register(train_bridge,'train_bridge','Большой мост ангренажа','Фигурный мост удерживает верхние опоры ведущего и промежуточного колёс, суммирующего триба и передаточного колеса. Заводной триб расположен вне этого моста и вращается на отдельном штифте платины.','plate','case',(-1.0,2.4,2.35),4.0,edge=0.07)
small_bridge_poly=[(-1.1,0.9),(-0.5,1.35),(0.4,1.0),(1.2,0.45),(3.2,0.2),(4.8,0.0),(5.1,-0.65),(4.7,-1.35),(3.8,-1.55),(2.4,-1.0),(1.0,-0.55),(-0.4,-0.55),(-1.1,-0.1)]
central_bridge=extrude('central_bridge',small_bridge_poly,2.40,2.70,'plate')
for x,y in (SECONDS,ESCAPE):
    boolean_cut(central_bridge,disc('fast_train_jewel_bore',x,y,2.55,0.18,0.8,'dark',40))
register(central_bridge,'central_bridge','Малый мост ангренажа','Отдельный мост верхних опор центрального секундного и анкерного колёс. Ось анкерной вилки в этот мост не входит.','plate','case',(1.9,-0.2,2.55),4.2,edge=0.06)
for i,(x,y) in enumerate([(-0.72,0.88),(4.65,-0.30)],1):
    register(screw(f'fast_bridge_screw_{i}',x,y,2.84,0.30,0.35*i),f'fast_bridge_screw_{i}',f'Винт малого моста {i}','Крепит малый мост секундного и анкерного колёс к платине.','blued','case',(x,y,2.84),6.8)

# Lever geometry is built around the real pallet arbor at PALLET.
def lever_link(name,a,b,width=0.26,z=2.08,depth=0.18,mat='steel'):
    ax,ay=a; vx,vy=b
    length=math.hypot(vx-ax,vy-ay)
    return box(name,px+(ax+vx)/2,py+(ay+vy)/2,z,length,width,depth,mat,math.atan2(vy-ay,vx-ax))

fork_motion={'type':'osc','ampDeg':-5.0,'freqHz':2.5,'shape':'square'}
fork_parts=[disc('pallet_hub',px,py,2.08,0.36,0.22,'steel',48),
            lever_link('fork_tail',(0.15,0),(2.20,0),0.26),
            lever_link('entry_arm',(0.0,0.12),(-1.05,2.55),0.28),
            lever_link('exit_arm',(0.0,0.12),(1.05,2.55),0.28)]
for side in (-1,1):
    fork_parts.append(lever_link('fork_horn',(2.12,side*0.23),(2.72,side*0.23),0.12))
fork_parts.append(disc('guard_pin',px+2.34,py,1.84,0.05,0.20,'steel',24))
pallet_fork=join('pallet_fork',fork_parts)
register(pallet_fork,'pallet_fork','Анкерная вилка с рожками','Стальная Т-образная вилка качается на собственной оси. Две паллеты работают с анкерным колесом, рожки — с эллипсом двойного ролика, предохранительный штифт — с малым роликом.','steel','escapement',(px,py,2.08),4.4,fork_motion,edge=0.025)
for key,label,sign in [('entry_pallet','Входная паллета',-1),('exit_pallet','Выходная паллета',1)]:
    stone=box(key,px+sign*1.05,py+2.55,2.08,0.48,0.20,0.20,'ruby',sign*0.35)
    register(stone,key,label,'Рубиновая паллета запрессована в плечо вилки. Рабочая грань расположена на окружности зубьев анкерного колеса; размер и угол реконструированы.','ruby','escapement',(px,py,2.08),4.42,fork_motion,edge=0.018)
register(disc('pallet_staff',px,py,1.40,0.095,1.96,'steel',40),'pallet_staff','Ось анкерной вилки','Ось запрессована в ступицу вилки. Нижняя цапфа вращается в камне платины, верхняя — в камне отдельного анкерного моста.','steel','escapement',(px,py,1.40),4.38,fork_motion)
limit_pins=[]
for side in (-1,1):
    limit_pins.append(disc('banking_pin',px+1.45,py+side*0.35,1.35,0.09,1.85,'steel',28))
register(join('pallet_limit_pins',limit_pins),'pallet_limit_pins','Ограничители качания вилки','Два неподвижных банкинговых штифта в платине ограничивают поворот вилки примерно до ±5° и не дают паллетам уйти из рабочей зоны.','steel','escapement',(px+1.45,py,1.35),0.4)
pallet_bridge_poly=[(-0.55,-1.65),(0.15,-1.75),(0.55,-1.25),(0.38,-0.45),(0.60,-0.25),(0.60,0.25),(0.38,0.45),(0.55,1.25),(0.15,1.75),(-0.55,1.65),(-0.60,0.75),(-0.35,0.35),(-0.35,-0.35),(-0.60,-0.75)]
pallet_bridge=extrude('pallet_bridge',[(px+x,py+y) for x,y in pallet_bridge_poly],2.22,2.38,'plate')
boolean_cut(pallet_bridge,disc('pallet_upper_bore',px,py,2.30,0.17,0.8,'dark',40))
register(pallet_bridge,'pallet_bridge','Анкерный мост','Отдельный мост с центральным отверстием и верхним рубиновым камнем оси вилки. Два винта крепят его к платине; анкерное колесо он не поддерживает.','plate','case',(px,py,2.30),4.6,edge=0.04)
for i,side in enumerate((-1,1),1):
    x,y=px,py+side*1.35
    register(screw(f'pallet_bridge_screw_{i}',x,y,2.53,0.30,0.4*i),f'pallet_bridge_screw_{i}',f'Винт анкерного моста {i}','Один из двух винтов, фиксирующих анкерный мост на платине.','blued','case',(x,y,2.53),7.0)

# --- Balance, double roller, hairspring and shock protection ---
balance_items=[ring('balance_rim',bx,by,2.90,3.5,3.15,0.28,'steel',96),disc('balance_hub',bx,by,2.90,0.5,0.42,'steel')]
for i in range(3):
    a=i*math.tau/3
    balance_items.append(box('balance_spoke',bx+1.55*math.cos(a),by+1.55*math.sin(a),2.90,3.0,0.28,0.2,'steel',a))
balance_motion={'type':'osc','ampDeg':-240.0,'freqHz':2.5,'shape':'sine'}
register(join('balance_wheel',balance_items),'balance_wheel','Баланс без винтов','Трёхспицевой баланс позднего варианта 2414. Полная частота 2,5 Гц соответствует 18 000 полуколебаниям в час; амплитуда демонстрации ±240°.','steel','balance',(bx,by,2.90),5.0,balance_motion)
register(disc('balance_staff',bx,by,2.17,0.10,3.50,'steel',48),'balance_staff','Ось баланса','Ось стоит между нижней и верхней противоударными опорами. Двойной ролик и колесо баланса закреплены на ней.','steel','balance',(bx,by,2.17),5.1,balance_motion)
large_roller=disc('large_roller',bx,by,2.30,0.48,0.12,'steel',56)
safety_roller=disc('safety_roller',bx,by,1.89,0.33,0.12,'steel',48)
boolean_cut(safety_roller,box('safety_crescent',bx-0.31,by,1.89,0.25,0.28,0.4,'dark'))
register(join('double_roller',[large_roller,safety_roller]),'double_roller','Двойной ролик баланса','Большой ролик несёт эллипс и расположен выше рожков; малый предохранительный ролик ниже вилки имеет вырез для прохода её предохранительного штифта.','steel','balance',(bx,by,2.10),5.15,balance_motion)
register(disc('impulse_jewel',bx-0.34,by,2.15,0.085,0.34,'ruby',32),'impulse_jewel','Эллипс — импульсный камень','Рубиновый эллипс соединён с большим роликом и входит между рожками вилки около положения равновесия, получает импульс и переводит спуск на следующий полушаг.','ruby','balance',(bx,by,2.15),5.18,balance_motion)
register(spiral('hairspring',bx,by,3.20,0.55,2.65,5.5,'blued'),'hairspring','Спираль баланса','Тонкая спираль возвращает баланс к положению равновесия. Дыхание спирали синхронизировано с частотой 2,5 Гц.','blued','balance',(bx,by,3.20),5.4,{'type':'breathe','amp':0.028,'freqHz':2.5})
balance_bridge=[(4.7,-2.4),(7.4,-2.0),(9.8,-3.2),(10.0,-4.6),(8.7,-5.5),(7.2,-5.2),(6.2,-4.2),(4.9,-3.6)]
balance_bridge_obj=extrude('balance_bridge',balance_bridge,3.55,3.88,'plate')
boolean_cut(balance_bridge_obj,disc('balance_upper_bore',bx,by,3.72,0.17,0.8,'dark',40))
boolean_cut(balance_bridge_obj,disc('regulator_pivot_bore',bx-0.8,by+0.55,3.72,0.11,0.8,'dark',32))
register(balance_bridge_obj,'balance_bridge','Мост баланса','Мост верхней опоры баланса с регулировочным градусником и противоударным устройством.','plate','balance',(7.1,-3.7,3.72),6.0,edge=0.07)
register(ring('shock_setting',bx,by,3.94,0.78,0.30,0.18,'steel',64),'shock_setting','Противоударная опора баланса','Накладной камень и пружинная опора защищают тонкие цапфы оси баланса от ударных нагрузок.','steel','balance',(bx,by,3.94),6.2)
register(box('regulator',bx-0.8,by+0.55,4.02,1.9,0.22,0.12,'steel',-0.35),'regulator','Градусник регулировки','Рычаг регулировки эффективной длины спирали и среднего хода часов.','steel','balance',(bx-0.8,by+0.55,4.02),6.3)
register(disc('regulator_pivot',bx-0.8,by+0.55,3.88,0.08,0.50,'steel',32),'regulator_pivot','Ось градусника','Неподвижный штифт в мосте баланса задаёт ось поворота регулировочного рычага.','steel','balance',(bx-0.8,by+0.55,3.88),6.25)

# --- Winding and setting works, crown and stem ---
clutch=gear('clutch_wheel',0,0,0,1.3,0.42,'steel',20,False)
clutch.data.transform(Matrix.Rotation(math.pi/2,4,'Y'))
clutch.data.transform(Matrix.Translation((8.65*S,0,0)))
register(clutch,'clutch_wheel','Кулачковая муфта','Муфта соосна заводному валу и коронке. Рычажная система переводит её между режимами завода и установки стрелок; переключение в демонстрации не анимировано.','steel','winding',(8.65,0,0),2.2)
register(box('setting_lever',7.5,-0.4,0.15,4.0,0.65,0.22,'steel',0.35),'setting_lever','Переводной рычаг ремонтуара','Рычажная система переводит кулачковую муфту между режимами завода и установки времени.','steel','winding',(7.5,-0.4,0.15),1.4,edge=0.04)
register(disc('setting_lever_pivot',7.0,-0.4,0.47,0.10,0.70,'steel',32),'setting_lever_pivot','Ось переводного рычага','Неподвижный штифт крепит переводной рычаг к платине и задаёт центр его поворота при выборе режима ремонтуара.','steel','winding',(7.0,-0.4,0.47),1.45)
register(spiral('setting_spring',7.2,-1.0,0.4,0.2,1.3,1.25,'blued',0.05),'setting_spring','Пружина фиксатора ремонтуара','Фиксирует положения переводного рычага и возвращает элементы ремонтуара.','blued','winding',(7.2,-1.0,0.4),1.6)
stem=disc('winding_stem',0,0,0,0.38,8.0,'steel',48)
stem.data.transform(Matrix.Rotation(math.pi/2,4,'Y'))
stem.data.transform(Matrix.Translation((12.0*S,0,0)))
register(stem,'winding_stem','Заводной вал','Вал связывает коронку с кулачковой муфтой и механизмом перевода стрелок.','steel','winding',(12,0,0),1.0)
crown=gear('crown',0,0,0,1.4,1.3,'steel',28,False)
crown.data.transform(Matrix.Rotation(math.pi/2,4,'Y'))
crown.data.transform(Matrix.Translation((16.0*S,0,0)))
register(crown,'crown','Заводная коронка','Рифлёная коронка ручного завода и перевода стрелок калибра 2414.','steel','winding',(16,0,0),1.0)

# --- Motion works and instantaneous calendar on the dial side ---
cannon_pinion=hollow_gear('cannon_pinion',0,0,-1.1,2.1,0.36,'brass',42,0.18)
register(cannon_pinion,'cannon_pinion','Полый минутный триб с фрикционным колесом','Кольцевая ступица и спицы оставляют свободным центральное отверстие для независимой секундной оси. Фрикционное соединение позволяет переводить стрелки.','brass','train',(0,0,-1.1),-2.0,{'type':'spin','rate':0.1})
hour_wheel=join('hour_wheel',[hollow_gear('hour_motion_wheel',0,0,-1.45,2.8,0.22,'brass',48,0.18),ring('hour_calendar_tier',0,0,-1.90,1.20,0.18,0.24,'brass',tooth=24,root=1.02)])
register(hour_wheel,'hour_wheel','Двухъярусное часовое колесо','Нижний ярус работает с вексельным колесом, верхний — с командным колесом календаря. Полая ступица соосна минутному трибу и не касается секундной оси.','brass','train',(0,0,-1.45),-2.4,{'type':'spin','rate':0.0083333333})
register(gear('minute_wheel',-3.25,-1.1,-1.35,2.3,0.25,'brass',40),'minute_wheel','Вексельное колесо','Связывает минутный триб с часовым колесом и обеспечивает передаточное отношение стрелочного механизма.','brass','train',(-3.25,-1.1,-1.35),-2.6,{'type':'spin','rate':-0.0333333333})
register(disc('minute_staff',-3.25,-1.1,-1.10,0.10,2.55,'steel',40),'minute_staff','Ось вексельного колеса','Ось проходит от опоры платины до отверстия в мосте календаря и вращается вместе с вексельным колесом.','steel','train',(-3.25,-1.1,-1.10),-2.55,{'type':'spin','rate':-0.0333333333})
register(gear('setting_wheel',-5.9,0.25,-1.25,1.45,0.25,'steel',26,False),'setting_wheel','Переводное колесо','Передаёт движение от ремонтуара к минутному трибу при установке времени.','steel','winding',(-5.9,0.25,-1.25),-2.2,{'type':'spin','rate':0.05})
register(disc('setting_wheel_staff',-5.9,0.25,-1.10,0.10,2.55,'steel',40),'setting_wheel_staff','Ось переводного колеса','Ось установлена между платиной и мостом календаря; переводное колесо закреплено на ней.','steel','winding',(-5.9,0.25,-1.10),-2.15,{'type':'spin','rate':0.05})
register(ring('hour_spring',0,0,-1.72,0.85,0.35,0.12,'steel',64),'hour_spring','Пружинная шайба часового колеса','Создаёт осевое усилие, исключая свободное вращение стрелок и потерю зацепления вексельного колеса.','steel','train',(0,0,-1.72),-2.8)
register(gear('daily_wheel',-3.45,-0.65,-1.9,2.35,0.2,'brass',48),'daily_wheel','Командное колесо календаря','Верхний ярус часового колеса ведёт командное колесо с отношением 2:1: один оборот за сутки в направлении, противоположном часовому колесу.','brass','calendar',(-3.45,-0.65,-1.9),-3.2,{'type':'spin','rate':-0.0041666667})
register(disc('calendar_cam',-3.45,-0.65,-2.15,1.1,0.22,'steel',64),'calendar_cam','Переводной кулачок календаря','Кулачок командного колеса поворачивает переключатель и срывается с него в момент мгновенной смены даты.','steel','calendar',(-3.45,-0.65,-2.15),-3.5,{'type':'spin','rate':-0.0041666667})
register(disc('daily_staff',-3.45,-0.65,-1.10,0.10,2.65,'steel',40),'daily_staff','Общая ось командного колеса и кулачка','Одна ось соединяет командное колесо и переводной кулачок календаря; концы оси входят в платину и мост календаря.','steel','calendar',(-3.45,-0.65,-1.10),-3.35,{'type':'spin','rate':-0.0041666667})
register(extrude('date_switch',[(-6.4,1.0),(-5.6,2.2),(-4.7,2.0),(-4.9,0.8),(-3.8,0.1),(-4.4,-0.5),(-5.5,0.0)],-2.0,-1.78,'steel'),'date_switch','Переключатель даты с собачкой','При срыве с кулачка переключатель под действием пружины продвигает числовое кольцо ровно на один зуб.','steel','calendar',(-5.0,0.8,-1.9),-3.7,edge=0.04)
register(disc('date_switch_pivot',-5.5,0.7,-1.10,0.10,2.55,'steel',40),'date_switch_pivot','Ось переключателя даты','Неподвижный штифт между платиной и мостом календаря задаёт центр качания переключателя.','steel','calendar',(-5.5,0.7,-1.10),-3.65)
register(spiral('date_switch_spring',-6.2,1.4,-1.8,0.15,1.0,1.3,'blued',0.045),'date_switch_spring','Пружина переключателя','Возвращает переключатель в исходное положение и обеспечивает мгновенное переключение числового кольца.','blued','calendar',(-6.2,1.4,-1.8),-3.9)
register(ring('date_disc',0,0,-2.05,11.4,6.2,0.13,'date',128,inner_tooth=31,inner_root=6.34),'date_disc','Числовое кольцо календаря','Диск с 31 внутренним зубом и числами месяца. Отдельной оси нет: кольцо центрируется по окружности платины и поворачивается на одно деление при срабатывании календаря.','date','calendar',(0,0,-2.05),-4.4,{'type':'date'})
add_planar_uv(bpy.data.objects['date_disc'],0,0,12)
register(extrude('date_jumper',[(-9.7,2.8),(-8.8,3.5),(-8.0,3.1),(-8.5,2.3),(-9.2,2.1)],-2.0,-1.75,'steel'),'date_jumper','Фиксатор числового кольца','Фиксатор удерживает каждое из 31 положений календарного диска и не даёт ему самопроизвольно поворачиваться.','steel','calendar',(-8.8,2.8,-1.88),-4.0,edge=0.035)
register(disc('date_jumper_pivot',-8.35,2.8,-1.10,0.10,2.55,'steel',40),'date_jumper_pivot','Ось фиксатора дат','Неподвижный штифт между платиной и мостом календаря задаёт центр поворота фиксатора числового кольца.','steel','calendar',(-8.35,2.8,-1.10),-3.95)
register(box('jumper_spring',-9.3,4.0,-1.8,2.2,0.16,0.1,'blued',0.4),'jumper_spring','Пружина фиксатора дат','Прижимает фиксатор к внутренним зубьям числового кольца.','blued','calendar',(-9.3,4.0,-1.8),-4.1)
calendar_poly=[(-7.0,6.8),(-2.5,8.7),(5.5,8.4),(9.7,4.4),(9.2,-3.6),(5.6,-7.3),(1.8,-7.8),(-1.6,-5.0),(-4.0,-4.2),(-7.5,-1.8),(-8.6,2.4)]
calendar_bridge=extrude('calendar_bridge',calendar_poly,-2.45,-2.18,'plate')
boolean_cut(calendar_bridge,box('calendar_date_window',7.4,0,-2.3,2.35,1.65,1.0,'dark'))
boolean_cut(calendar_bridge,disc('calendar_seconds_bore',0,0,-2.3,0.18,1.0,'dark',40))
for x,y in ((-3.25,-1.1),(-5.9,0.25),(-3.45,-0.65),(-5.5,0.7),(-8.35,2.8)):
    boolean_cut(calendar_bridge,disc('calendar_arbor_bore',x,y,-2.3,0.17,1.0,'dark',40))
register(calendar_bridge,'calendar_bridge','Мост календаря','Фигурный мост на стороне циферблата. Удерживает оси вексельного, переводного и командного колёс, а также неподвижные оси переключателя и фиксатора дат.','plate','calendar',(1.0,1.0,-2.3),-5.0,edge=0.08)

# --- Dial, three central hands and visible fasteners ---
dial=disc('dial',0,0,-2.8,12,0.22,'dial',128)
boolean_cut(dial,box('date_window_cut',7.4,0,-2.8,2.1,1.45,1.0,'dark'))
boolean_cut(dial,disc('center_cut',0,0,-2.8,0.62,1.0,'dark',48))
add_planar_uv(dial,0,0,12)
register(dial,'dial','Циферблат с окном даты','Белый циферблат с центральными стрелками и окном числа месяца на отметке «3». Вариант оформления взят из фоторепортажа разборки 2414.','dial','hands',(0,0,-2.8),-6.0)

def hand(name,length,width,z,angle,mat='hands'):
    pts=[(-0.7,-width*0.45),(length*0.72,-width*0.32),(length,0),(length*0.72,width*0.32),(-0.7,width*0.45),(-1.1,0)]
    ca,sa=math.cos(angle),math.sin(angle)
    return extrude(name,[(x*ca-y*sa,x*sa+y*ca) for x,y in pts],z-0.055,z+0.055,mat)
register(hand('hour_hand',5.0,0.75,-3.05,math.radians(125)),'hour_hand','Часовая стрелка','Центральная часовая стрелка на втулке часового колеса.','hands','hands',(0,0,-3.05),-6.5,{'type':'spin','rate':0.0083333333})
register(hand('minute_hand',8.2,0.48,-3.22,math.radians(55)),'minute_hand','Минутная стрелка','Центральная минутная стрелка на пружинном минутном трибе.','hands','hands',(0,0,-3.22),-6.8,{'type':'spin','rate':0.1})
register(hand('second_hand',9.3,0.13,-3.38,math.radians(215)),'second_hand','Центральная секундная стрелка','Закреплена на длинной оси секундного колеса, проходящей через футор минутного триба.','hands','hands',(0,0,-3.38),-7.0,{'type':'spin','rate':6.0})

screw_positions=[(-9.6,6.0,2.65,0.4),(-8.2,-1.4,2.75,-0.3),(-4.5,-5.8,2.65,0.9),(-2.3,-9.0,2.62,-0.5),(7.7,3.6,2.85,0.2),(9.2,-2.5,3.0,1.2),(-7.7,9.0,2.0,0.1),(6.8,9.0,2.0,-0.8),(0.0,7.4,2.55,0.6)]
for i,(x,y,z,a) in enumerate(screw_positions,1):
    register(screw(f'screw_{i:02d}',x,y,z,0.46,a),f'screw_{i:02d}',f'Винт моста {i:02d}','Синий стальной крепёжный винт с прямым шлицем; положение соответствует характерной компоновке мостов 2414.','blued','case',(x,y,z),7.0 if i<7 else 3.8)

# Functional jewel count: 12 train bearings + 2 pallet-arbor bearings
# + 4 balance hole/cap jewels + 2 pallet stones + 1 impulse jewel = 21.
train_jewel_positions=[]
for x,y,upper in [
    (ex,ey,2.58),(sx,sy,2.58),(ix,iy,2.42),(cx,cy,2.42),
    (-0.3,6.25,2.42),(7.1,4.8,2.42),
]:
    train_jewel_positions.extend([(x,y,0.48),(x,y,upper)])
train_jewels=[]
for i,(x,y,z) in enumerate(train_jewel_positions):
    train_jewels.append(ring(f'train_jewel_{i+1:02d}',x,y,z,0.28,0.11,0.16,'ruby',40))
register(join('ruby_bearings',train_jewels),'ruby_bearings','12 камней колёсной системы','Шесть пар опорных камней: секундная и анкерная оси, промежуточное и ведущее колёса, суммирующий триб и передаточное колесо. Вместе с камнями вилки и баланса это 18 опорных камней.','ruby','case',(0,0,1.4),3.9)
pallet_jewels=[ring('pallet_lower_jewel',px,py,0.48,0.28,0.105,0.16,'ruby',40),ring('pallet_upper_jewel',px,py,2.30,0.28,0.105,0.16,'ruby',40)]
register(join('pallet_jewels',pallet_jewels),'pallet_jewels','Два камня оси анкерной вилки','Нижний сквозной камень запрессован в платину, верхний — в анкерный мост. Внутренние отверстия соосны цапфам вилки.','ruby','escapement',(px,py,1.55),4.0)
balance_jewels=[
    ring('balance_lower_hole',bx,by,0.48,0.28,0.11,0.16,'ruby',40),
    disc('balance_lower_cap',bx,by,0.34,0.22,0.06,'ruby',40),
    ring('balance_upper_hole',bx,by,3.90,0.28,0.11,0.16,'ruby',40),
    disc('balance_upper_cap',bx,by,4.02,0.22,0.06,'ruby',40),
]
register(join('balance_jewels',balance_jewels),'balance_jewels','Четыре камня опор баланса','Два сквозных и два накладных камня образуют нижнюю и верхнюю противоударные опоры оси баланса.','ruby','balance',(bx,by,2.0),6.1)

# Add shallow dark recesses on the base plate for visual depth; they remain part of the plate.
recesses=[]
for i,(x,y,r) in enumerate([(-7.8,5.0,1.1),(7.8,5.0,1.1),(-7.0,-6.0,0.8),(7.0,-7.0,1.0),(0,8.5,0.65)]):
    recesses.append(disc('recess',x,y,0.44,r,0.035,'dark',48))
plate_details=join('plate_recesses',recesses)
register(plate_details,'plate_recesses','Технологические углубления платины','Гнёзда и технологические углубления платины под оси, крепления и элементы механизма.','dark','case',(0,0,0.45),0.2)

# Export and metadata.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'model.glb'),export_format='GLB',export_apply=True,export_yup=True,export_materials='EXPORT')
meta={
    'meta':{
        'title':'Слава 2414 — визуальная реконструкция по фотографиям',
        'caliber':'Slava 2414','diameterMm':24.0,'heightMm':'3.2, 3.8 или 4.1 в зависимости от модификации',
        'jewels':21,'frequencyBph':18000,'frequencyHz':2.5,'barrels':2,'dateTeeth':31,
        'displayScale':S,'units':'мм × 4.2 для экранного масштаба',
        'parts':len(PARTS),'totalTris':sum(p['tris'] for p in PARTS.values()),
        'accuracy':'Габарит, узлы и компоновка реконструированы по фотографиям и кинематической схеме. Не CAD для изготовления и не ремонтная размерная цепочка.',
        'kinematics':'Секундная ось 6°/с; анкерное колесо 15 зубьев, полушаг 12° пять раз в секунду; баланс и вилка 2,5 Гц. Паллеты запирают колесо поочерёдно, эллипс контактирует с вилкой при разблокировке. Остальные демонстрационные скорости не являются заводской размерной цепочкой.',
        'jewelAccounting':'12 камней колёс + 2 камня оси вилки + 4 камня опор баланса + 2 паллеты + 1 эллипс = 21.',
        'rotationAxes':16,'leverPivots':4,
        'axisAccounting':'16 осей вращения: две барабанные, заводное передаточное колесо, суммирующий и передаточный трибы, заводной триб, ведущее, промежуточное, секундное и анкерное колёса, вилка, баланс, заводной вал, вексельное, переводное и командное колёса. Четыре неподвижные оси рычагов: переводной рычаг, градусник, переключатель и фиксатор дат. Минутный триб и часовое колесо имеют центральные трубки; числовое кольцо отдельной оси не имеет.',
        'sources':['https://17jewels.info/movements/s/slava/slava-2414/','https://mysku.club/blog/diy/81961.html','http://book-online.com.ua/read.php?book=1096&page=12','https://chasogolik.ru/slava-2414/','https://www.elremont.ru/clock/clock_rem6.php']
    },'parts':PARTS}
with open(os.path.join(ROOT,'src','i18n','slava2414_parts_en.json'),'r',encoding='utf-8') as f:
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
with open(os.path.join(OUT,'parts.json'),'w',encoding='utf-8') as f:
    json.dump(meta,f,ensure_ascii=False,indent=2)
shutil.rmtree(TEXTURE_DIR, ignore_errors=True)
print('SLAVA_2414_PARTS',len(PARTS),'TRIS',meta['meta']['totalTris'])
print('EXPORTED',os.path.join(OUT,'model.glb'))
