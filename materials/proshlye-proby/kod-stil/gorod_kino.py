"""Тот же город в натуральную величину, с воздуха и с крыши. Кадр: volna | noch."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
REZH, OUT, Q, NEBO = ARG[0], ARG[1], float(ARG[2]), ARG[3]
reset(); rng = random.Random(5); sc = bpy.context.scene
KR = [(.16, .07, .05), (.20, .16, .12), (.14, .13, .125), (.23, .20, .16), (.11, .06, .05), (.10, .12, .14), (.19, .18, .17)]
WALL = [mat(f'wall{i}', c, .88, bump=.3, bscale=3, var=.25, vscale=.12) for i, c in enumerate(KR)]; FR = [mat('fr0', (.26, .24, .21), .75, var=.1), mat('fr1', (.07, .07, .07), .6), mat('fr2', (.18, .17, .16), .75)]
ROOF = [mat('roof0', (.045, .046, .05), .9, bump=.5, bscale=2, var=.35, vscale=.15), mat('roof1', (.075, .07, .065), .9, bump=.5, bscale=2, var=.3, vscale=.15)]; MET = mat('met', (.2, .21, .22), .5, .6, var=.2)
ASF = mat('asf', (.03, .031, .034), .6, bump=.3, bscale=2, var=.3, vscale=.06); OK = mat_okno('okno', 5.5); LAMP = mat('lamp', (1, .7, .4), emit=90, ecol=(1, .56, .25)); FARA = mat('fara', (1, 1, .9), emit=60, ecol=(1, .9, .72)); STOP = mat('stop', (.6, 0, 0), emit=30, ecol=(1, .03, .01)); KRN = mat('krn', (1, 0, 0), emit=60, ecol=(1, .02, .01))
def shablon(on, k):
    S = Set(); r = random.Random(k); F = int(r.triangular(4, 17, 7)); w, d = r.uniform(14, 24), r.uniform(13, 20); bw = r.choice((2.9, 3.3, 3.8)); gl = r.random()
    l = (lambda s, e, q: r.choice((0, 0, 0, 0, .15, .3, .5, .8, 1.2, 1.7))) if on else (lambda *a: 0.)
    dom(S, 0, 0, w, d, F, r.choice(WALL), r.choice(FR), r.choice(ROOF), OK, r, l, bw=bw, ww=bw * (.42 if gl < .75 else .72), wh=1.6, metal=MET); o = S.build(f'sh{on}{k}'); sc.collection.objects.unlink(o); return o.data, w, d, F * 3
N = 26; SH = {on: [shablon(on, k) for k in range(N)] for on in (0, 1)}
if REZH == 'volna': est = lambda x, y: x + y * .10 > 22 + 24 * math.sin(y * .012)
else: est = lambda x, y: False
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 1500, 0)); o = bpy.context.object; o.scale = (6000, 4000, 1); o.data.materials.append(ASF)
D = Set(); BX, BY = 58, 52; n = 0
for i in range(-19, 20):
    for j in range(-2, 34):
        xc, yc = i * BX, j * BY
        if abs(xc) > 130 + (yc + 150) * .62: continue
        on = est(xc, yc)
        for sx in (-.5, .5):
            for sy in (-1, 0, 1) if rng.random() < .5 else (-.6, .6):
                x, y = xc + sx * 23 + rng.uniform(-.8, .8), yc + sy * 14.5 + rng.uniform(-.8, .8); on2 = est(x, y); me, w, d, h = rng.choice(SH[1 if on2 else 0])
                if REZH == 'noch' and h > 27 and yc < 420: me, w, d, h = min(rng.sample(SH[0], 6), key=lambda q: q[3])
                if REZH == 'noch' and abs(x + 8) < 46 and y < 62: continue
                o = bpy.data.objects.new('d', me); o.location = (x, y, 0); o.scale = (min(1, 22 / w), min(1, (14 if abs(sy) != .6 else 19) / d), 1); o.rotation_euler.z = rng.choice((0, math.pi)); sc.collection.objects.link(o); n += 1
                if on2 and h > 42: D.box((x, y, h + 6), (.7, .7, .7), KRN)
        if on and yc < 1150:                                # улицы светятся фонарями и машинами
            for k in range(-2, 3):
                D.box((xc - BX / 2 + 5, yc + k * 11, 7), (1., .5, .25), LAMP); D.box((xc + k * 12, yc - BY / 2 + 4, 7), (.5, 1., .25), LAMP)
            if yc < 620: svet('AREA', (xc - BX / 2 + 2, yc, 9), 2600, (1, .56, .25), 4, look=(xc - BX / 2 + 2, yc, 0), size_y=BY * .8).visible_camera = False; svet('AREA', (xc, yc - BY / 2 + 2, 9), 2600, (1, .56, .25), BX * .8, look=(xc, yc - BY / 2 + 2, 0), size_y=4).visible_camera = False
        for _ in range(3 if REZH == 'volna' else 0):
            s = rng.choice((-1, 1)); y = yc + rng.uniform(-25, 25); x = xc - BX / 2 + s * 2; D.box((x - .6, y, .7), (.35, .2, .2), FARA if s < 0 else STOP); D.box((x + .6, y, .7), (.35, .2, .2), FARA if s < 0 else STOP)
print('domov', n)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 5200, 2100), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.scale = (12800, 7200, 1); m = bpy.data.materials.new('nebo'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(NEBO)
e = nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = .75 if REZH == 'noch' else .35; u = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], u.inputs[0]); o.data.materials.append(m)
if REZH == 'noch':                                           # дом старика и крыша, с которой смотрим
    nt = OK.node_tree; cr = [q for q in nt.nodes if q.type == 'VALTORGB'][0].color_ramp.elements
    for q in cr: q.color = (1, .52, .2, 1)
    H = Set(); r = random.Random(3); T = dom(H, -8, 62, 30, 14, 9, WALL[0], FR[0], ROOF[0], OK, r, lambda s, f, k: 2.2 if (s, f, k) == (0, 8, 5) else 0., bw=3.6, ww=1.5, wh=1.7, metal=MET)
    H.cyl((-2, 60, T + 5), .08, 10, MET, 6)
    for a in range(3): c, s = math.cos(a * 2.1) * 2.4, math.sin(a * 2.1) * 2.4; H.box((-2 + c / 2, 60 + s / 2, T + 9.6), (2.4, .08, .08), MET, rot=a * 2.1)
    H.box((0, -3, 12), (60, 12, 24), ROOF[0]); H.box((0, 3.2, 24.5), (60, .5, 1.), FR[2]); H.cyl((7.2, 1.2, 26.4), 1.5, 3., MET, 26); H.cyl((7.2, 1.2, 28.5), 1.65, 1.2, MET, 26, r2=.05)
    for a in (-1, 1):
        for b in (-1, 1): H.box((7.2 + a, 1.2 + b, 24.5), (.16, .16, 1.9), MET)
    bevel(H.build('hero'), .04, 1)
    M = [mat('kur', (.035, .03, .03), .95, bump=.5, bscale=60), mat('sht', (.03, .035, .05), .9), mat('kozh', (.3, .18, .13), .6), mat('shap', (.05, .045, .04), .95), mat('bot', (.02, .015, .01), .6)]
    for x, rt in ((-4.3, 1.35), (-3.7, 1.75)): chelovek(x, 1.6, rt, M, z=24.0, palto=True, h=1.8 if x < -4 else 1.62)
    svet('AREA', (-60, 160, 150), 150000, (.42, .58, 1.), 60, look=(0, 60, 10)).visible_camera = False; svet('AREA', (30, -40, 70), 9000, (.42, .58, 1.), 30, look=(0, 40, 15)); svet('POINT', (6, 40, 2), 2600, (1, .42, .13), 1.).visible_glossy = False; svet('POINT', (-34, 44, 2), 1500, (1, .42, .13), 1.).visible_glossy = False
    mir((.004, .007, .016), 1.); kamera((-1.6, -4.4, 25.15), (-5.6, 40, 38.5), 24, focus=(-5, 60, 25), fstop=4)
else:
    svet('AREA', (-700, 300, 900), 8.5e6, (.42, .58, 1.), 500, look=(0, 300, 0)); tuman(((0, 1100, 70), (4000, 2700, 160)), .0004, (.62, .74, 1)); mir((.005, .008, .017), 1.); kamera((-10, -175, 118), (18, 260, 12), 34)
w = int(1920 * Q); render(OUT, w, int(w * 9 / 16), spp=int(320 * Q) if Q < 1 else 320, exp=.6 if REZH == 'noch' else .45, glare=.45)
