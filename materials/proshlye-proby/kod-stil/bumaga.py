"""Бумажный театр: слои вырезанной бумаги, свет идёт сквозь прорези. Кадр: volna | noch | starik | zapravka."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
KADR, OUT = ARG[0], ARG[1]; Q = float(ARG[2]); reset(); rng = random.Random(21); sc = bpy.context.scene

def bumaga(name, col, proz=.35):
    """Плотная бумага: волокна, неровность листа, немного просвечивает."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = .92; b.inputs['Specular IOR Level'].default_value = .15
    tc = N.new('ShaderNodeTexCoord'); a = N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = 38; a.inputs['Detail'].default_value = 8; c = N.new('ShaderNodeTexNoise'); c.inputs['Scale'].default_value = 1.1
    for q in (a, c): L.new(tc.outputs['Object'], q.inputs['Vector'])
    ad = N.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 5.; L.new(c.outputs[0], ad.inputs[0]); L.new(a.outputs[0], ad.inputs[2])
    bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .35; bu.inputs['Distance'].default_value = .02; L.new(ad.outputs[0], bu.inputs['Height']); L.new(bu.outputs[0], b.inputs['Normal'])
    t = N.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value = (*[min(1, k * 1.6 + .05) for k in col], 1); mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = proz
    L.new(b.outputs[0], mx.inputs[1]); L.new(t.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0]); return m

def list_(name, konturi, y, m, tolsh=.022):
    """Лист с прорезями: первый контур — край, вложенные — дыры."""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = tolsh / 2; c.bevel_depth = .003; c.resolution_u = 2
    for k in konturi:
        s = c.splines.new('POLY'); s.points.add(len(k) - 1); s.use_cyclic_u = True
        for p, q in zip(s.points, k): p.co = (q[0], q[1], 0, 1)
    o = bpy.data.objects.new(name, c); sc.collection.objects.link(o); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, y, 0); c.materials.append(m); return o

pr = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
krug = lambda x, z, r, n=20, sx=1.: [(x + r * sx * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
def siyanie(x0, z0, x1, z1, y, sila, col=(1, .50, .17)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, y, (z0 + z1) / 2), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.scale = (x1 - x0, z1 - z0, 1)
    o.data.materials.append(mat(f'si{sila:.3f}{col[0]:.2f}{col[1]:.2f}{col[2]:.2f}', col, emit=sila, ecol=col)); return o
def ploskij(objs, y, m, k=.02):
    """Объёмную фигуру сплющиваем в вырезку: силуэт остаётся точным."""
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); w = o.matrix_world.copy()
        for v in me.vertices: p = w @ v.co; v.co = (p.x, y + (p.y) * k, p.z)
        me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('use_smooth', [False] * len(me.polygons)); n = bpy.data.objects.new('pl', me); sc.collection.objects.link(n); bpy.data.objects.remove(o)

SIN = [(.012, .022, .060), (.020, .036, .090), (.034, .060, .135), (.055, .095, .19), (.085, .14, .25), (.12, .19, .32)]
def okna(x, z0, w, h, kol, et, vw, vh, bylo=None):
    R = []
    for e in range(et):
        for k in range(kol): a = x + w * (k + .5) / kol; b = z0 + h * (e + .62) / (et + .4); R.append((e, k, pr(a - vw / 2, b - vh / 2, a + vw / 2, b + vh / 2)))
    return R

if KADR in ('volna', 'noch'):
    gr = lambda x, i: x > -.35 + .34 * (i - 2.5)
    for i in range(6):                                      # 0 — ближний слой
        y = i * .62; base = -3.2 + i * .26; m = bumaga(f's{i}', SIN[i] if KADR == 'noch' else [c * 1.25 for c in SIN[i]]); x = -8.6 - rng.random(); kont = [(-11, -5), (-11, base), (x, base)]; dyr = []; lam = []
        while x < 9:
            w = rng.uniform(.75, 1.45) * (1.2 - .06 * i); h = rng.uniform(.9, 2.6) + i * .34 + (.0 if i else -.5); hero = KADR == 'noch' and i == 2 and -1.7 < x < -.2 and not any(d == 'h' for d in dyr)
            if hero: w, h = 2.1, 4.35; dyr.append('h')
            z = base + h; kont += [(x, z)]
            k = rng.random()
            if hero or k < .3: kont += [(x + w * .62, z), (x + w * .62, z + .1), (x + w * .64, z + .1), (x + w * .64, z + (1.05 if hero else .5)), (x + w * .655, z + (1.05 if hero else .5)), (x + w * .655, z + .1), (x + w * .8, z + .1), (x + w * .8, z)]
            elif k < .55: kont += [(x + w * .2, z), (x + w * .2, z + .16), (x + w * .16, z + .16), (x + w * .16, z + .42), (x + w * .31, z + .54), (x + w * .46, z + .42), (x + w * .46, z + .16), (x + w * .42, z + .16), (x + w * .42, z)]
            elif k < .7: kont += [(x + w * .5, z + .34)]
            kont += [(x + w, z)]
            et = max(2, int(h / .40)); kol = max(2, int(w / .34))
            for e, q, c in okna(x, base, w, h, kol, et, .135, .2):
                a = c[0][0]; bylo = gr(a, i) and rng.random() < .8 if KADR == 'volna' else (hero and e == et - 1 and q == kol - 2)
                if bylo: dyr.append(c); lam.append((c, rng.uniform(1.2, 4.2) if KADR == 'volna' else 9.))
                elif KADR == 'noch' or not gr(a, i): dyr.append(c)
            d = rng.choice((0, 0, .05, .3))
            if d: kont += [(x + w, base + .1), (x + w + d, base + .1)]
            x += w + d
        kont += [(x, base), (11, base), (11, -5)]; list_(f'l{i}', [kont] + [d for d in dyr if d != 'h'], y, m)
        o = list_(f'f{i}', [kont], y + .12, bumaga(f't{i}', [c * .35 for c in SIN[max(0, i - 1)]], .1))   # тёмная подложка за окнами
        for c, s_ in lam: siyanie(c[0][0] - .04, c[0][1] - .04, c[2][0] + .04, c[2][1] + .04, y + .05, round(s_, 1), (1, rng.choice((.44, .52, .60)), .17))
    # задник: небо из бумаги, звёзды — проколы
    Y = 4.6
    if KADR == 'noch':
        D = []; tries = 0; t = math.radians(57)
        while len(D) < 4200 and tries < 160000:
            tries += 1; x, z = rng.uniform(-8.6, 8.6), rng.uniform(-2.2, 6.6); v = (x - .6) * math.sin(t) - (z - 2.4) * math.cos(t); p = math.exp(-(v / .95) ** 2) + .07; pyl = math.exp(-((v - .12 + .28 * math.sin(x * 1.7 + z)) / .2) ** 2)
            if rng.random() > p * (1 - .85 * pyl): continue
            r = min(.05, .0075 * rng.paretovariate(2.3))
            if all((x - a) ** 2 + (z - b) ** 2 > (r + c + .012) ** 2 for a, b, c in D[-900:]): D.append((x, z, r))
        list_('nebo', [pr(-11, -5, 11, 8.5)], Y, bumaga('neb', (.030, .046, .125), .05)); P = Set(); zv = [mat(f'zv{i}', (1, 1, 1), emit=e, ecol=c) for i, (e, c) in enumerate(((1.7, (.86, .92, 1.)), (2.6, (1., .92, .78)), (4.2, (.9, .95, 1.))))]
        for a, b, c in D: P.face([(p[0], Y - .016, p[1]) for p in krug(a, b, c, 7 if c < .02 else 12)], zv[2 if c > .03 else rng.choice((0, 0, 1))])
        P.build('prokoly')
        svet('AREA', (-6, -7, 8), 760, (.45, .6, 1), 5, look=(0, 2, 0)); svet('AREA', (0, 1.5, 8), 420, (.4, .55, 1), 6, look=(0, 3.4, 0)); svet('POINT', (-.2, -.5, -2.6), 14, (1, .42, .14), .3)
        kamera((0, -11.2, .7), (0, 1.5, .98), 42, focus=(0, 1.2, 1), fstop=.35)
    else:
        list_('nebo', [pr(-11, -5, 11, 8)], Y, bumaga('neb', (.10, .15, .30), .5)); svet('AREA', (4.5, Y + .9, 1.), 900, (1, .55, .3), 5, look=(4, 0, 0)); svet('AREA', (5, 1.2, 4.6), 240, (1, .6, .34), 4, look=(3, 2, -1))
        svet('AREA', (-5, -7, 7), 620, (.45, .6, 1), 5, look=(0, 2, 0)); kamera((0, -11.2, .5), (0, 1.5, -.25), 46, focus=(0, .6, 0), fstop=.35)
elif KADR == 'starik':
    T = [bumaga(f't{i}', c, p) for i, (c, p) in enumerate([((.016, .02, .045), .1), ((.05, .035, .05), .2), ((.17, .07, .045), .3), ((.36, .16, .07), .4), ((.10, .12, .17), .4), ((.028, .045, .12), .5)])]
    r = [pr(-9, -5, 9, 7), [(-4.6, -2.25), (4.6, -2.25), (4.6, 2.5), (4.4, 2.75), (-4.4, 2.75), (-4.6, 2.5)]]; list_('ramka', r, -1.2, T[0], .05)
    for k, (d, c) in enumerate(((.22, T[1]), (.42, T[2]))): list_(f'ram{k}', [pr(-9, -5, 9, 7), pr(-4.6 + d, -2.25 + d * .5, 4.6 - d, 2.75 - d)], -.85 + k * .4, c, .04)
    list_('stena', [pr(-9, -5, 9, 7), pr(-3.35, -.35, -2.12, 1.75), pr(-2.02, -.35, -.79, 1.75)], 1.3, T[3]); D = []
    for _ in range(420):
        x, z, q = rng.uniform(-3.6, -.5), rng.uniform(-.6, 2), min(.035, .009 * rng.paretovariate(2)); D.append((x, z, q)) if all((x - a) ** 2 + (z - b) ** 2 > (q + c + .012) ** 2 for a, b, c in D) else 0
    list_('nebo', [pr(-9, -5, 9, 7)] + [krug(a, b, c, 8) for a, b, c in D], 2.5, T[5]); siyanie(-6, -3, 3, 4, 3.1, 4, (.82, .88, 1.))
    g = [(-6, -2)]; x = -4.2
    while x < .4: w = rng.uniform(.3, .6); h = rng.uniform(-.1, .5); g += [(x, h), (x + w, h)]; x += w
    list_('gor', [g + [(1, -2)]], 2.1, T[0]); list_('pol', [pr(-9, -5, 9, -1.62)], .9, T[1]); list_('pol2', [pr(-9, -5, 9, -1.85)], -.1, T[0])
    for x, z, w, h in ((.4, .95, .62, .8), (1.35, 1.2, .5, .42), (1.35, .6, .5, .5)): list_('foto', [pr(x - w / 2, z - h / 2, x + w / 2, z + h / 2), pr(x - w / 2 + .07, z - h / 2 + .07, x + w / 2 - .07, z + h / 2 - .07)], 1.2, T[2])
    # старик и всё, что у него на столе
    list_('stol', [[(.35, -.42), (3.9, -.42), (3.9, -.56), (3.75, -.56), (3.7, -2.2), (3.55, -2.2), (3.5, -.56), (.75, -.56), (.7, -2.2), (.55, -2.2), (.5, -.56), (.35, -.56)]], .35, T[0])
    X, Z, K = 1.9, -.42, 1.; list_('rac', [[(X, Z), (X + 1.55, Z), (X + 1.55, Z + .92), (X + 1.5, Z + .98), (X + .05, Z + .98), (X, Z + .92)], pr(X + .12, Z + .46, X + .98, Z + .84), krug(X + 1.27, Z + .3, .12), krug(X + 1.27, Z + .66, .12)] + [pr(X + .12 + k * .125, Z + .12, X + .18 + k * .125, Z + .34) for k in range(7)], .28, T[0])
    siyanie(X + .06, Z + .4, X + 1.04, Z + .9, .42, 5.5, (1, .5, .14)); siyanie(X + 1.1, Z + .12, X + 1.44, Z + .82, .42, 1.2, (1, .4, .1)); siyanie(X + .08, Z + .08, X + 1.04, Z + .38, .42, .8, (1, .4, .1))
    for k in range(9): list_('del', [pr(X + .2 + k * .085, Z + .5, X + .212 + k * .085, Z + (.66 if k % 2 else .74))], .30, T[0], .01)
    list_('ant', [[(X + 1.3, Z + .9), (X + 1.33, Z + .9), (X + 1.75, 2.9), (X + 1.72, 2.9)]], .3, T[0]); list_('sve', [pr(1.15, -.42, 1.37, .02)], .3, bumaga('vosk', (.6, .4, .2), .6)); list_('plam', [[(1.26, .06), (1.32, .14), (1.31, .22), (1.26, .37), (1.21, .22), (1.2, .14)]], .3, mat('plam', (1, .6, .2), emit=26, ecol=(1, .5, .14)))
    svet('POINT', (1.26, .0, .28), 46, (1, .5, .18), .1); svet('POINT', (2.5, -.15, .3), 22, (1, .45, .13), .2); n0 = set(sc.objects); s = 2.15; sx, sy = -.98, 0.
    q = lambda x, z, r, y=0: (sx + x * s, y, -1.72 + z * s, r * s); M = T[0]
    slit('tors', [[q(-.06, .57, .165), q(-.01, .80, .165), q(.08, 1.02, .15)], [q(.06, 1.08, .085), q(.22, .86, .06), q(.42, .97, .05), q(.47, 1.09, .042)], [q(.07, 1.15, .07)]], M, .02, 5); slit('nogi', [[q(-.06, .55, .165), q(.36, .56, .088), q(.40, .30, .068), q(.39, .11, .062)], [q(.39, .055, .055), q(.53, .045, .046)]], M, .02, 5)
    slit('gol', [[q(.10, 1.17, .055), q(.14, 1.24, .055)], [q(.145, 1.355, .096), q(.175, 1.33, .088)], [q(.2, 1.27, .06), q(.215, 1.25, .045)], [q(.255, 1.345, .012), q(.278, 1.322, .016)], [q(.235, 1.283, .034)], [q(.255, 1.30, .02)]], M, .009, 3); slit('kep', [[q(.12, 1.412, .098), q(.2, 1.408, .085)], [q(.25, 1.398, .02), q(.315, 1.382, .013)]], M, .009, 3)
    slit('mik', [[q(.46, 1.13, .038)], [q(.465, 1.15, .026), q(.425, 1.255, .036)]], M, .01, 3); bpy.context.view_layer.update(); ploskij([o for o in sc.objects if o not in n0], .12, bumaga('chel', (.016, .018, .036), .06))
    list_('stul', [[(-1.58, -.62), (-1.5, -.62), (-1.46, -.72), (-.45, -.72), (-.45, -.82), (-.5, -.82), (-.48, -2.2), (-.58, -2.2), (-.62, -.82), (-1.42, -.82), (-1.5, -2.2), (-1.62, -2.2), (-1.60, -.7), (-1.80, .62), (-1.66, .64)]], .2, T[1])
    svet('AREA', (-3, -6, 4), 130, (.5, .62, 1), 4, look=(0, 0, 0)); kamera((0, -9.6, .35), (0, 1, .2), 41, focus=(0, .15, 0), fstop=.4)
else:
    C = lambda n, c, p=.25: bumaga(n, c, p); bet, zem, zem2, chr_, kra, bel, syn = C('b', (.30, .29, .30)), C('z', (.20, .085, .035)), C('z2', (.12, .05, .025)), C('c', (.018, .022, .045), .06), C('k', (.50, .045, .025), .3), C('w', (.62, .56, .46), .4), C('s', (.10, .17, .30), .5)
    list_('nebo', [pr(-11, -5, 11, 8)], 4.2, syn); svet('AREA', (0, 4.9, 1.5), 900, (1, .62, .36), 7, look=(0, 0, .5)); g = [(-11, 0)]; x = -9.
    while x < 9: w = rng.uniform(.5, 1.1); h = rng.uniform(.8, 2.2); g += [(x, h), (x + w, h)]; x += w
    list_('gorod', [g + [(11, 0)]], 3.3, C('g', (.07, .11, .20), .4))
    for a, r, y in ((-6.6, 1.1, 2.5), (6.9, 1.25, 2.6), (5.6, .8, 2.2)):
        k = [(a + r * (1 + .09 * math.sin(9 * t) + .05 * math.sin(17 * t + a)) * math.cos(t), 1.75 + r * (1.12 + .08 * math.sin(7 * t)) * math.sin(t)) for t in [2 * math.pi * j / 90 for j in range(90)]]; list_('der', [k], y, C('l', (.05, .13, .085), .4)); list_('stv', [pr(a - .07, 0, a + .07, 1.3)], y + .1, chr_)
    list_('mag', [pr(-2.9, 0, 3.4, 1.95), pr(-2.5, .35, -.2, 1.5), pr(0, .35, 1.9, 1.5), pr(2.2, 0, 3., 1.6)], 1.9, bet); list_('magk', [pr(-3.1, 1.9, 3.6, 2.15)], 1.8, kra); list_('magt', [pr(-2.9, 0, 3.4, 1.9)], 2.05, chr_)
    list_('nav', [pr(-4.6, 3.05, 4.9, 3.62)], .5, bel); list_('navk', [pr(-4.6, 3.0, 4.9, 3.14)], .42, kra)
    for x in (-2.7, 3.1): list_('st', [pr(x - .11, 0, x + .11, 3.05)], 1., bel)
    list_('cen', [pr(-6.3, 2., -5.1, 3.6), pr(-6.15, 2.15, -5.25, 3.15)], .5, kra); list_('cen2', [pr(-5.78, 0, -5.62, 2.1)], .6, bet); list_('cen3', [pr(-6.2, 2.1, -5.2, 3.2)], .6, chr_)
    list_('avto', [[(.1, .28), (.1, .62), (.25, .72), (.8, .78), (1.15, 1.18), (2., 1.18), (2.4, .78), (2.95, .70), (3.05, .55), (3.05, .28)], [(.98, .80), (1.23, 1.1), (1.55, 1.1), (1.55, .80)], [(1.63, .80), (1.63, 1.1), (1.95, 1.1), (2.24, .80)]], 1.1, C('a', (.06, .20, .27), .3))
    for x in (.75, 2.42): list_('kol', [krug(x, .28, .27, 28), krug(x, .28, .12, 20)], 1., chr_)
    for x in (-2.2, 3.9):
        list_('kl', [pr(x - .34, .12, x + .34, 1.55), pr(x - .22, .95, x + .22, 1.28)], .3, bel); list_('klk', [pr(x - .38, 1.5, x + .38, 1.74)], .25, kra); list_('klk2', [pr(x - .24, .25, x + .24, .78)], .25, kra); list_('klt', [pr(x - .3, .9, x + .3, 1.35)], .36, chr_); list_('ost', [pr(x - .9, 0, x + .9, .13)], .22, bet)
        t = [(x + .34 + .36 * math.sin(k / 12 * math.pi), 1.3 - 1.0 * k / 12) for k in range(13)]; list_('shl', [t + [(a - .05, b) for a, b in reversed(t)]], .3, chr_)
    # земля: слои асфальта, щебня и грунта, в них бак
    def bak(d, r=.62, x0=-2.9, x1=3.7, z0=-3.0, z1=-1.1):
        x0, x1, z0, z1, r = x0 + d, x1 - d, z0 + d, z1 - d, r - d; return [(cx + r * math.cos(a + t), cz + r * math.sin(a + t)) for cx, cz, a in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, math.pi / 2), (x0 + r, z0 + r, math.pi), (x1 - r, z0 + r, 1.5 * math.pi)) for t in [math.pi / 2 * k / 9 for k in range(10)]]
    list_('asf', [pr(-11, -.16, 11, .02)], -.05, chr_); list_('sh', [pr(-11, -.42, 11, -.14)], .0, bet)
    v = lambda z, a: [(x * .5, z + a * math.sin(x * 1.3) + a * .5 * math.sin(x * 2.9)) for x in range(-22, 23)]
    list_('z1', [[(-11, -.4)] + v(-1.5, .08) + [(11, -.4)]], .04, zem) if False else None
    list_('z', [pr(-11, -5, 11, -.38), bak(0)], .05, zem); list_('z2', [[(-11, -5)] + v(-3.25, .1) + [(11, -5)]], -.05, zem2); list_('bk', [bak(-.02), bak(.09)], .0, bet); list_('zad', [pr(-3.4, -3.3, 4.2, -.8)], .75, chr_)
    for k, (dz, yy, c) in enumerate(((0., .5, (.75, .22, .02)), (-.28, .34, (.55, .13, .012)), (-.6, .2, (.34, .07, .01)))):
        u = -1.5 + dz; list_(f'top{k}', [[(-2.83, u)] + [p for p in bak(.07) if p[1] < u] + [(3.63, u)]], yy, C(f'to{k}', c, .65))
    siyanie(-2.85, -2.95, 3.65, -1.55, .68, .7, (1, .36, .04))
    for q in (pr(-2.24, -.86, -2.16, .12), pr(3.86, -.86, 3.94, .12), pr(-2.24, -.94, 3.94, -.86), pr(-1.04, -2.75, -.96, -.88)): list_('tr', [q], -.02, kra)
    n0 = set(sc.objects); chelovek(-.75, 0, 0, [chr_] * 5, h=1.72); K = Set(); K.box((-.42, 0, .55), (.40, .1, .48), chr_); K.box((-.42, 0, .85), (.24, .05, .04), chr_); K.box((-.53, 0, .81), (.04, .05, .08), chr_); K.box((-.31, 0, .81), (.04, .05, .08), chr_); K.build('kan')
    bpy.context.view_layer.update(); ob = [o for o in sc.objects if o not in n0]; kn = [o for o in ob if o.name.startswith('kan')]; ploskij([o for o in ob if o not in kn], .12, C('ch', (.022, .026, .05), .06)); ploskij(kn, .08, kra)
    svet('AREA', (-5, -7, 7), 760, (1., .86, .7), 4, look=(0, 0, 0)); svet('AREA', (6, -6, 3), 160, (.5, .65, 1), 4, look=(0, 0, -1)); kamera((-.3, -13.4, .7), (-.3, 1, .32), 42, focus=(0, .1, 0), fstop=.4)
mir((.012, .015, .028), 1.)
w = int(1920 * Q); render(OUT, w, int(w * 9 / 16), spp=int(320 * Q) if Q < 1 else 320, exp={'noch': .5, 'starik': .35}.get(KADR, .25), glare=.4)
