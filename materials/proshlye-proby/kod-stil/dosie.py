"""Стиль «Досье»: стол следователя. Фото, карта, чертёж, журнал; из карты вырастает макет города.
blender -b -P dosie.py -- кадр выход.png качество папка_бумаг
кадр: planeta (лампа горит) | gorod | zapravka | starik (лампа погасла, свет от фонарика, свечи и окна)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
KADR, OUT, Q, BUM = ARG[0], ARG[1], float(ARG[2]), ARG[3]
reset(); rng = random.Random(21); sc = bpy.context.scene
LAMPA = KADR == 'planeta'


def list_(img, c, w, rot=0., gloss=False, z=0.):
    """Лист с картинкой: ширина w, высота по пропорции картинки."""
    im = bpy.data.images.load(os.path.join(BUM, img)); h = w * im.size[1] / im.size[0]
    bpy.ops.mesh.primitive_plane_add(size=1, location=(c[0], c[1], .0062 + z)); o = bpy.context.object; o.scale = (w, h, 1); o.rotation_euler.z = rot
    m = bpy.data.materials.new('l_' + img); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.links.new(t.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .22 if gloss else .78; b.inputs['Specular IOR Level'].default_value = .5 if gloss else .25
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9.; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .05
    nt.links.new(n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); o.data.materials.append(m)
    # тонкий картон снизу, чтобы лист отбрасывал тень и имел толщину
    bpy.ops.mesh.primitive_cube_add(size=1, location=(c[0], c[1], .0056 + z)); k = bpy.context.object; k.scale = (w, h, .0011); k.rotation_euler.z = rot; k.data.materials.append(mat('karton', (.7, .68, .62), .8))
    return o, h


# ---- стол: тёмный орех, зелёное сукно
STOL = mat('stol', (.07, .035, .018), .32, bump=.06, bscale=2, var=.35, vscale=.6, coat=.35)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.object; o.scale = (3.2, 2.2, 1); o.data.materials.append(STOL)
SUK = mat('suk', (.035, .075, .055), .85, bump=.4, bscale=300, var=.12, vscale=4.)
D = Set(); D.box((0, .02, .002), (1.05, .72, .004), SUK); D.box((0, .02, .0045), (1.07, .74, .001), mat('kant', (.06, .03, .015), .4))
LAT = mat('latun', (.72, .52, .24), .28, .95, var=.1); CHER = mat('cher', (.02, .02, .022), .5); ST = mat('steklo_z', (.03, .24, .10), .12, sss=0, trans=.0, coat=.6)

# ---- лампа банкира (сзади слева)
lx, ly = -.42, .42
D.cyl((lx, ly, .012), .095, .024, LAT, 40); D.cyl((lx, ly, .2), .009, .36, LAT, 16); D.box((lx, ly - .05, .375), (.02, .14, .014), LAT)
bpy.ops.mesh.primitive_cylinder_add(radius=.075, depth=.34, vertices=48, location=(lx, ly - .1, .4), rotation=(0, math.pi / 2, 0)); sh = bpy.context.object
bpy.ops.mesh.primitive_cube_add(size=1, location=(lx, ly - .1, .4 - .06)); cut = bpy.context.object; cut.scale = (.5, .3, .12)
md = sh.modifiers.new('b', 'BOOLEAN'); md.object = cut; md.operation = 'DIFFERENCE'; bpy.context.view_layer.objects.active = sh; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(cut)
so = sh.modifiers.new('s', 'SOLIDIFY'); so.thickness = .004; sh.data.materials.append(mat('abazhur', (.02, .22, .09), .15, coat=.8)); bpy.ops.object.shade_smooth()
D.cyl((lx, ly - .1, .37), .012, .02, mat('lampochka', (1, .9, .7), emit=60 if LAMPA else 0., ecol=(1, .78, .45)) if LAMPA else mat('lamp_off', (.75, .73, .7), .2), 12)
if LAMPA: svet('AREA', (lx, ly - .1, .355), 3.5, (1, .76, .45), .3, look=(lx, ly - .1, 0), size_y=.1)

# ---- карандаш, лупа
D.cyl((.36, -.3, .006), .0045, .17, mat('karand', (.75, .55, .08), .5), 6, axis='X'); D.cyl((.45, -.3, .006), .0045, .02, mat('grafit', (.15, .12, .1), .5), 6, r2=.0005, axis='X')

if KADR == 'planeta':
    list_('foto_planeta.png', (.02, .06), .40, -.06, gloss=True); list_('kart_minus3.png', (-.22, -.18), .16, .12, z=.002)
    list_('karta.png', (.34, .18), .3, .3, z=-.0005)
    kam = ((.24, -.56, .36), (.0, .06, 0), 50); fok = (.02, .06, 0); fs = 1.8
elif KADR == 'gorod':
    o, h = list_('karta.png', (0, .02), .55, 0.); list_('kart_1sec.png', (-.36, -.24), .16, .2, z=.002)
    # из карты вырастает город: те же кварталы, что на карте, в масштабе 1:730
    k = .55 / 400; S = Set(); OK = mat_okno('okno', 3.2)
    KR = [(.42, .17, .11), (.55, .42, .30), (.36, .33, .30), (.60, .52, .40), (.30, .13, .10), (.46, .46, .43)]
    WALL = [mat(f'wall{i}', c, .85, var=.12, vscale=.5) for i, c in enumerate(KR)]; FR = mat('fr', (.5, .47, .42), .7); RF = mat('rf', (.12, .12, .12), .85); MET = mat('met', (.35, .37, .38), .45, .7)
    X = [-168, -112, -56, 0, 56, 112, 168]; Y = [-94, -38, 26, 82, 138, 194]
    zhiv = lambda x, y: x - .25 * (y - 40) - 6 > 0
    for i in range(1, 5):
        for j in range(0, 4):
            xa, xb, ya, yb = X[i], X[i + 1], Y[j], Y[j + 1]; xc, yc = (xa + xb) / 2, (ya + yb) / 2; W_, H_ = xb - xa - 13, yb - ya - 13
            for sy in (-1, 1):
                x = xc - W_ / 2 + 1
                while x < xc + W_ / 2 - 8:
                    w = min(rng.uniform(11, 17), xc + W_ / 2 - 1 - x)
                    if w < 8: break
                    bx, by = x + w / 2, yc + sy * (H_ / 2 - 6.5); F = rng.randint(3, 9); on = zhiv(bx, by)
                    dom(S, bx, by, w - .6, 11, F, rng.choice(WALL), FR, RF, OK, rng, (lambda s, f, q, on=on: rng.choice((0, 0, .4, .8, 1., 1.3)) if on else 0.), metal=MET)
                    x += w
    c = S.build('gorod'); c.scale = (k, k, k); c.location = (0, .02 - 120 * k, .0063)
    # фонарик лежит справа, светит вдоль карты
    fx, fy = .5, .3; D.cyl((fx, fy, .02), .019, .16, CHER, 24, axis='X'); D.cyl((fx - .1, fy, .026), .026, .05, mat('alum', (.5, .5, .52), .3, .9), 24, axis='X', r2=.02)
    D.cyl((fx - .126, fy, .026), .022, .004, mat('linza', (1, .95, .85), emit=40, ecol=(1, .9, .75)), 24, axis='X')
    svet('SPOT', (fx - .13, fy, .03), 5, (1, .9, .75), .012, look=(-.2, .02, 0), spot=40, blend=.6)
    kam = ((.05, -.66, .3), (.0, .1, .0), 40); fok = (.03, -.05, .02); fs = 3.2
elif KADR == 'zapravka':
    list_('chertezh.png', (-.02, .04), .62, -.04); list_('kart_day3.png', (.17, -.17), .16, -.15, z=.002)
    fx, fy = -.5, -.15; D.cyl((fx, fy, .02), .019, .16, CHER, 24, axis='X', ); D.cyl((fx + .1, fy, .026), .026, .05, mat('alum', (.5, .5, .52), .3, .9), 24, axis='X', r2=.02)
    D.cyl((fx + .126, fy, .026), .022, .004, mat('linza', (1, .95, .85), emit=40, ecol=(1, .9, .75)), 24, axis='X')
    svet('SPOT', (fx + .13, fy, .03), 4, (1, .9, .75), .012, look=(.3, .15, 0), spot=50, blend=.7)
    kam = ((.12, -.72, .55), (.0, .03, 0), 46); fok = (0, .03, 0); fs = 3.
else:
    list_('foto_starik.png', (-.1, .08), .36, .05, gloss=True); list_('zhurnal.png', (.27, .02), .25, -.1, z=.0008); list_('kart_night1.png', (-.25, -.2), .16, -.1, z=.002)
    cx, cy = .05, .32; D.cyl((cx, cy, .05), .028, .1, mat('vosk', (.85, .75, .55), .5, sss=.5), 24)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.007, location=(cx, cy, .108)); f = bpy.context.object; f.scale = (1, 1, 2.2); f.data.materials.append(mat('plam', (1, .6, .2), emit=120, ecol=(1, .48, .13))); f.visible_shadow = False
    svet('POINT', (cx, cy, .12), 1.6, (1, .5, .18), .006)
    kam = ((.12, -.7, .5), (.02, .06, 0), 48); fok = (-.05, .06, 0); fs = 2.6
bevel(D.build('meloch'), .002, 1)
# окно слева: холодный лунный свет на стол
svet('AREA', (-1.6, .6, 1.2), 30 if not LAMPA else 8, (.55, .68, 1.), 1.4, look=(0, 0, 0)); svet('AREA', (.8, -1.4, 1.4), 3, (.6, .7, 1.), 2, look=(0, 0, 0))
mir((.004, .005, .008), 1.)
kamera(kam[0], kam[1], kam[2], focus=fok, fstop=fs)
w = int(1920 * Q); render(OUT, w, int(w * 9 / 16), spp=int(256 * Q) if Q < 1 else 256, exp=.3, glare=.3, thr=1.4)
