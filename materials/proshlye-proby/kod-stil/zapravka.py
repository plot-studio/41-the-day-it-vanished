"""Заправка в разрезе: топливо под ногами, а насос электрический. Вид: maket | kino."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
VID, OUT = ARG[0], ARG[1]; Q = float(ARG[2]); MK = VID == 'maket'
reset(); rng = random.Random(9); sc = bpy.context.scene
BET = mat('bet', (.36, .345, .31), .85, bump=.35, bscale=6, var=.16, vscale=.8); ASF = mat('asf', (.065, .066, .07), .9, bump=.6, bscale=30, var=.25, vscale=.7); SHEB = mat('sheb', (.25, .22, .18), .95, bump=1., bscale=16, var=.35, vscale=6)
ZEM = mat('zem', (.15, .082, .042), .97, bump=1., bscale=5, var=.35, vscale=1.6); ZEM2 = mat('zem2', (.105, .058, .032), .97, bump=1., bscale=4, var=.35, vscale=1.1)
BEL = mat('bel', (.72, .70, .65), .5, var=.06); KRA = mat('kra', (.52, .035, .02), .38, var=.1, coat=.3); MET = mat('met', (.45, .46, .47), .35, .85, var=.15); CHER = mat('cher', (.02, .02, .022), .5); STK = mat('stk', (.015, .02, .025), .06); BAK = mat('bak', (.30, .33, .34), .5, .6, var=.25, vscale=3)
TOP = mat('top' + ('!' if STIL == 'rentgen' else ''), (.30, .075, .006), .05, trans=.35, emit=.10 if MK else .10, ecol=(1, .26, .015) if STIL != 'rentgen' else (1, .06, .03)); # топливо темнеет ко дну
nt = TOP.node_tree; geo = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -4.1; mr.inputs['From Max'].default_value = -2.1; mr.inputs['To Min'].default_value = .012; mr.inputs['To Max'].default_value = .30
nt.links.new(geo.outputs['Position'], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs['Value']); nt.links.new(mr.outputs[0], nt.nodes['Principled BSDF'].inputs['Emission Strength'])
TRAVA = mat('trava', (.09, .14, .04), .95, bump=1., bscale=12, var=.4, vscale=1.5); LIST = mat('list', (.07, .13, .035), .9, bump=1., bscale=14, var=.45, vscale=1.2); STV = mat('stv', (.12, .07, .04), .9)
S = Set(); D = Set(); W = 19.; G = 11.
TL, TR, TZ, TX = 8.6, 1.45, -2.75, .6                      # бак: длина, радиус, глубина, центр

def kapsula(r, L, name):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=L, vertices=96, location=(TX, 0, TZ), rotation=(0, math.pi / 2, 0)); a = bpy.context.object; a.name = name
    b = a.modifiers.new('b', 'BEVEL'); b.width = r * .5; b.segments = 10; b.limit_method = 'ANGLE'; b.angle_limit = 1.; bpy.ops.object.modifier_apply(modifier='b'); bpy.ops.object.shade_smooth_by_angle(angle=.7); return a
def korob(c, d, m=None, name='k'):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.scale = d; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.name = name
    if m: o.data.materials.append(m)
    return o
def bul(o, other, op):
    m = o.modifiers.new('x', 'BOOLEAN'); m.object = other; m.operation = op; m.solver = 'EXACT'; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='x'); return o
nar = kapsula(TR + .07, TL + .14, 'nar'); sloi = []
for z0, z1, m in ((-.22, 0, ASF), (-.62, -.22, SHEB), (-2.6, -.62, ZEM), (-5.2, -2.6, ZEM2)):
    o = korob((0, G / 2, (z0 + z1) / 2), (W, G, z1 - z0), m); bul(o, nar, 'DIFFERENCE') if z0 < TZ + TR + .1 else None
vn = kapsula(TR, TL, 'vn'); pered = korob((0, -10, -3), (40, 20, 12)); obol = kapsula(TR + .07, TL + .14, 'obol'); bul(obol, vn, 'DIFFERENCE'); bul(obol, pered, 'DIFFERENCE'); obol.data.materials.clear(); obol.data.materials.append(BAK); obol.data.polygons.foreach_set('material_index', [0] * len(obol.data.polygons))
ur = TZ + .62; zid = korob((TX, 2.0, (ur - 6) / 2 ), (20, 3.96, ur + 6), None); topl = kapsula(TR - .01, TL - .02, 'topl'); bul(topl, zid, 'INTERSECT'); topl.data.materials.clear(); topl.data.materials.append(TOP); topl.data.polygons.foreach_set('material_index', [0] * len(topl.data.polygons))
for o in (nar, vn, pered, zid): bpy.data.objects.remove(o)
for _ in range(90):                                        # камни в земле на срезе
    x, z = rng.uniform(-W / 2 + .2, W / 2 - .2), rng.uniform(-5.0, -.8)
    if abs(x - TX) < TL / 2 + .35 and abs(z - TZ) < TR + .35: continue
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rng.uniform(.05, .2), location=(x, .02, z)); o = bpy.context.object; o.scale = (1, .5, rng.uniform(.5, .9)); o.rotation_euler = (0, rng.uniform(0, 3), 0); o.data.materials.append(SHEB); bpy.ops.object.shade_smooth()
# трубы от бака к колонкам
KX = (-2.9, 3.9); KRA_ = KRA
if STIL == 'rentgen': KRA = mat('trb!', (.32, .035, .02), .4)   # в «Рентгене» путь топлива — цвета топлива
D.cyl((TX - 2.2, .55, (TZ + TR) / 2 + .02), .28, abs(TZ + TR) + .2, BAK, 28)
for x in KX:
    D.cyl((x, .0, -.60), .075, 1.0, KRA, 18); D.cyl(((x + TX - 2.2) / 2, .0, -1.1), .075, abs(x - TX + 2.2) + .15, KRA, 18, axis='X')
D.cyl((TX - 2.2, .0, (TZ - TR + .45 - 1.1) / 2), .075, abs(TZ - TR + .45 + 1.1), KRA, 18)
if STIL == 'rentgen':                     # кабель к насосам: ток пропал, жила тёмная
    ZH0 = mat('zhila0!', (.05, .055, .07), .6)
    for x in KX: truba([(x - .35, 1.0, .3), (x - .35, .5, .0), (x - .35, 0., -.2), (x - .35, 0., -.42)], .045, ZH0, 'kabel')
    truba([(KX[0] - .35, 0., -.42), (2., 0., -.42), (W / 2 - .01, 0., -.42)], .045, ZH0, 'kabel')
KRA = KRA_
# островки и колонки
for n, x in enumerate(KX):
    S.box((x, 1.15, .08), (2.6, 1.15, .16), BET); S.box((x, 1.15, .92), (.86, .58, 1.5), BEL); S.box((x, 1.15, 1.76), (.92, .62, .24), KRA); S.box((x, .855, 1.28), (.6, .02, .42), STK); S.box((x, .85, .62), (.7, .02, .62), KRA)
    for s in (-1, 1):
        S.box((x + s * .47, 1.15, 1.12), (.08, .2, .34), CHER); truba([(x + s * .52, 1.15, 1.0), (x + s * .86, 1.0, .42), (x + s * .78, .9, .34), (x + s * .62, .95, .9), (x + s * .5, 1.07, 1.3)], .022, CHER)
# навес
for x in KX: S.box((x, 3.6, 2.2), (.34, .34, 4.4), BEL)
S.box((.5, 3.3, 4.65), (12.6, 5.4, .62), BEL); S.box((.5, .585, 4.43), (12.64, .03, .16), KRA); S.box((.5, 3.3, 4.32), (12.2, 5., .05), MET)
for x in (-4, -1, 2, 5):
    for y in (2, 4.4): D.box((x, y, 4.285), (1., .5, .03), mat('plaf', (.5, .5, .48), .3))
bpy.ops.object.text_add(location=(.5, .56, 4.545), rotation=(math.pi / 2, 0, 0)); t = bpy.context.object; t.data.body = 'GAS'; t.data.size = .42; t.data.extrude = .015; t.data.align_x = 'CENTER'; t.data.font = bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kollazh', 'fonts', 'Montserrat.ttf')); t.data.materials.append(BEL); t.location = (-4.4, .58, 4.57); t.data.size = .46; t.data.offset = .02; t.data.materials.clear(); t.data.materials.append(KRA)
# магазинчик
S.box((.5, 8.9, 1.6), (10, 3.4, 3.2), BET); S.box((.5, 8.9, 3.3), (10.4, 3.8, .25), KRA); S.box((-.9, 7.18, 1.45), (6.2, .05, 2.1), STK); S.box((4, 7.18, 1.2), (1.3, .05, 2.4), STK)
for k in range(5): S.box((-4.0 + k * 1.55, 7.13, 1.45), (.07, .07, 2.15), BEL)
S.box((-.9, 7.13, .4), (6.3, .07, .08), BEL); S.box((-.9, 7.13, 2.5), (6.3, .07, .08), BEL)
# стойка с ценами: табло погасло
S.box((-8., 2.6, 2.1), (.22, .22, 4.2), MET); S.box((-8., 2.5, 4.4), (1.9, .3, 2.2), KRA); S.box((-8., 2.33, 4.15), (1.6, .03, 1.5), STK)
# машина у колонки, вторая брошена; человек с канистрой
def avto(x, y, rot, c):
    R = Matrix.Rotation(rot, 3, 'Z'); C = Vector((x, y, 0)); kuz = mat('kuz' + c[0], c[1], .25, coat=.8, var=.04)
    bpy.ops.mesh.primitive_cube_add(size=1, location=C + Vector((0, 0, .62))); o = bpy.context.object; o.scale = (4.3, 1.75, .62); o.rotation_euler.z = rot; bpy.ops.object.transform_apply(location=False, rotation=False); bevel(o, .16, 5); o.data.materials.append(kuz); bpy.ops.object.shade_smooth_by_angle(angle=.9)
    import bmesh; me = bpy.data.meshes.new('kab'); b = bmesh.new(); V = [b.verts.new(p) for p in ((-1.55, -.78, .9), (.85, -.78, .9), (.85, .78, .9), (-1.55, .78, .9), (-1.05, -.62, 1.46), (.2, -.62, 1.46), (.2, .62, 1.46), (-1.05, .62, 1.46))]
    for f in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)): b.faces.new([V[k] for k in f])
    b.to_mesh(me); o = bpy.data.objects.new('kab', me); sc.collection.objects.link(o); o.location = C; o.rotation_euler.z = rot; me.materials.append(STK); bevel(o, .07, 3)
    K = Set(); K.box(C + R @ Vector((-.42, 0, 1.47)), (1.22, 1.22, .05), kuz, rot)
    for a in (-.42,): K.box(C + R @ Vector((a, 0, 1.18)), (.09, 1.49, .56), kuz, rot)
    for a in (-1.35, 1.35):
        for s in (-.82, .82): q = C + R @ Vector((a, s, .34)); K.cyl(q, .34, .24, CHER, 28, axis='Y'); K.cyl(q + Vector((0, math.copysign(.02, s), 0)), .2, .24, MET, 20, axis='Y')
    for s in (-.58, .58): K.box(C + R @ Vector((2.14, s, .70)), (.05, .36, .17), BEL, rot); K.box(C + R @ Vector((-2.14, s, .74)), (.05, .34, .15), KRA, rot)
    K.box(C + R @ Vector((0, -.885, .72)), (3.7, .02, .035), CHER, rot); bevel(K.build('avtod'), .02, 2)
avto(.5, 3.4 if not MK else 4.4, 0, ('a', (.07, .17, .24)))
if MK: avto(6.6, 5.2, math.pi, ('b', (.45, .36, .2)))
M = [mat('kur', (.50, .30, .05), .9, bump=.5, bscale=60, var=.12), mat('sht', (.05, .07, .11), .9, var=.12), mat('kozh', (.62, .36, .25), .5, sss=.2), mat('shap', (.35, .04, .03), .95, bump=.8, bscale=70), mat('bot', (.05, .03, .02), .5)]
chelovek(-.85, 1.0, math.radians(-155 if not MK else -70), M, kanistra=mat('kan', (.45, .05, .02), .4, coat=.3))
if MK: chelovek(6.1, 2.3, math.radians(170), [mat('kur2', (.10, .16, .28), .9, bump=.5, bscale=60), M[1], M[2], mat('shap2', (.12, .12, .12), .95), M[4]], ruka=True)
# трава по краям, куст
S.box((W / 2 - .6, G / 2 + 1, .06), (1.2, G - 2, .12), TRAVA); S.box((-W / 2 + .6, G / 2 + 2.6, .06), (1.2, G - 5.2, .12), TRAVA)
for x, y, h in ((W / 2 - .7, 8, 4.2), (W / 2 - .6, 4.4, 2.6), (-W / 2 + .8, 8.6, 4.8), (-W / 2 + .7, 6, 2.2)): derevo(x, y, h, LIST, STV, rng, tonko=True)
for x in (-6, 6.8): D.box((x, 4.6, .006), (.12, 4.5, .012), BEL)
bevel(S.build('krup'), .025, 2); bevel(D.build('melk'), .006, 1)
if MK:
    FAN = [mat('fan0', (.52, .35, .2), .55, var=.15, vscale=2), mat('fan1', (.32, .19, .10), .6, var=.15, vscale=2)]; K = Set()
    for k in range(4): K.box((0, G / 2, -5.32 - k * .24), (W + .7, G + .7, .24), FAN[k % 2])
    bevel(K.build('osn'), .03, 2); STOL = mat('stol', (.07, .042, .027), .36, bump=.1, bscale=1.2, var=.3, vscale=.12, coat=.2)
    bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, -6.28)); bpy.context.object.data.materials.append(STOL)
    svet('AREA', (-13, -10, 17), 5200, (1., .84, .64) if STIL != 'rentgen' else (.96, .97, 1.), 5, look=(0, 3, 0)); svet('AREA', (18, 4, 11), 1500, (.5, .68, 1.), 7, look=(0, 3, 0)); svet('AREA', (0, 26, 14), 2600, (.55, .70, 1.), 9, look=(0, 4, 1)); svet('AREA', (1, -13, -1.5), 420, (1, .85, .7), 6, look=(.6, 0, -2.8)).visible_glossy = False
    mir((.016, .019, .026), 1.); kamera((-9.6, -23., 7.4), (-.1, 1.4, .18), 45, focus=(-.9, .9, .5), fstop=.10)
else:
    # земля вокруг, туман, фонарик в руке
    svet('AREA', (4, 34, 10), 1300, (.36, .52, 1.), 26, look=(0, 4, 1)); svet('AREA', (-16, 10, 9), 420, (.4, .56, 1.), 8, look=(0, 3, 1)); svet('AREA', (1, -9, -2.7), 170, (1, .7, .45), 5, look=(.6, 0, -2.8)).visible_glossy = False
    p = (-1.18, .95, 1.08); o = svet('SPOT', p, 1500, (1, .86, .64), .02, look=(-3.0, .95, 1.15), spot=34, blend=.35)
    FN = mat('fn', (1, .9, .7), emit=90, ecol=(1, .84, .6)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.035, location=p); bpy.context.object.data.materials.append(FN); bpy.context.object.visible_shadow = False
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, G + 60, -.01)); o = bpy.context.object; o.scale = (300, 120, 1); o.data.materials.append(ASF)
    Z = Set(); Z.box((-60 - W / 2, 5, -2.6), (120, 10, 5.2), ZEM); Z.box((60 + W / 2, 5, -2.6), (120, 10, 5.2), ZEM); Z.box((-60 - W / 2, 5.01, -.1), (120, 10, .22), ASF); Z.box((60 + W / 2, 5.01, -.1), (120, 10, .22), ASF); Z.build('z')
    tuman(((0, 20, 5), (90, 60, 10)), .006, (.8, .88, 1.)); mir((.006, .009, .018), 1.)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(120, 420, 260), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.scale = (1600, 900, 1); m = bpy.data.materials.new('nebo'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(ARG[3]); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = .42; u = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], u.inputs[0]); o.data.materials.append(m)
    kamera((-4.2, -10.6, .55), (-.2, 2, -.42), 28, focus=(-.95, 1.05, 1.), fstop=1.2)
w = int(1920 * Q); render(OUT, w, int(w * 9 / 16), spp=int(320 * Q) if Q < 1 else 320, exp=.5 if MK else .7, glare=.35)
