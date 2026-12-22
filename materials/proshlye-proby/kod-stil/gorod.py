"""Город «Исчезло»: одна и та же раскладка для всех стилей. Режим света: volna | noch | final | vse."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import numpy as np

REZH = ARG[0]; OUT = ARG[1]; Q = float(ARG[2]) if len(ARG) > 2 else 1.
reset(); rng = random.Random(11)

# ---- материалы: крашеный картон и пластик макета
KR = [(.42, .17, .11), (.55, .42, .30), (.36, .33, .30), (.60, .52, .40), (.30, .13, .10), (.26, .30, .33), (.50, .30, .18), (.46, .46, .43)]
WALL = [mat(f'wall{i}', c, .85, bump=.25, bscale=9, var=.16, vscale=.5) for i, c in enumerate(KR)]
FR = [mat('fr0', (.62, .58, .50), .7, var=.08), mat('fr1', (.16, .15, .14), .6, var=.1), mat('fr2', (.45, .43, .40), .75, var=.1)]
ROOF = [mat('roof0', (.10, .10, .105), .9, bump=.4, bscale=4, var=.25, vscale=.4), mat('roof1', (.19, .17, .15), .9, bump=.4, bscale=4, var=.2, vscale=.4), mat('roof2', (.24, .10, .07), .85, bump=.3, bscale=6, var=.2)]
MET = mat('met', (.35, .37, .38), .45, .7, var=.2)
ASF = mat('asf', (.055, .056, .06), .88, bump=.35, bscale=5, var=.25, vscale=.15); TROT = mat('trot', (.30, .29, .27), .85, bump=.25, bscale=6, var=.12, vscale=.3)
TRAVA = mat('trava', (.07, .12, .035), .95, bump=1., bscale=7, var=.4, vscale=.35); LIST = mat('list', (.06, .12, .03), .9, bump=1., bscale=14, var=.45, vscale=1.2); STV = mat('stv', (.12, .07, .04), .9)
BEL = mat('bel', (.75, .74, .70), .8); OK = mat_okno('okno', 2.6)
TYRE = mat('tyre', (.02, .02, .02), .8); STK = mat('stk', (.02, .025, .03), .08)
CAR = [mat(f'car{i}', c, .28, coat=.6) for i, c in enumerate([(.5, .03, .02), (.05, .12, .3), (.6, .58, .52), (.05, .05, .055), (.55, .33, .04), (.08, .22, .15)])]
LAMP1 = mat('lamp1', (1, .8, .5), emit=45, ecol=(1, .55, .22)); LAMP0 = mat('lamp0', (.3, .28, .25), .3)
FARA = mat('fara', (1, 1, .9), emit=22, ecol=(1, .85, .6)); STOP = mat('stop', (.6, .02, .01), emit=9, ecol=(1, .04, .01)); FARA0 = mat('fara0', (.5, .5, .48), .2)
OGON = mat('ogon', (1, .4, .05), emit=60, ecol=(1, .32, .05)); KRASN = mat('krasn', (1, .05, .02), emit=14, ecol=(1, .03, .01)); KRASN0 = mat('krasn0', (.4, .03, .02), .5)
VODA = mat('voda', (.008, .02, .028), .06, bump=.18, bscale=1.6); BETON = mat('beton', (.36, .35, .33), .85, bump=.3, bscale=5, var=.18, vscale=.25)

S = Set(); D = Set()                       # D — мелочь без фаски
granica = lambda x, y: x - .25 * (y - 40) - 6     # волна темноты идёт слева направо
def zhiv(x, y):                            # есть ли ток в этой точке
    return {'volna': granica(x, y) > 0, 'noch': False, 'final': True, 'vse': True}[REZH]

HERO = (-31., -6.); TEMN = (74., 178.)      # дом старика; дом с тёмным окном
def svetl(x, y, hero=False, temn=False):
    z = zhiv(x, y); fl = {}
    def f(s, e, k):
        if hero and REZH == 'noch': return 2.6 if (s == 0 and e == 8 and k == 3) else 0.
        if not z or temn: return 0.
        if REZH == 'final':                # одна лампа на квартиру: каждое второе-третье окно, ровно
            return rng.uniform(.6, 1.3) if rng.random() < .42 else 0.
        if REZH == 'volna' and granica(x, y) < 16 and rng.random() < .55: return 0.
        return rng.choice((0, 0, 0, .25, .5, .8, 1., 1.3, .9, 1.6))
    return f

# ---- земля, улицы
X = [-168, -112, -56, 0, 56, 112, 168]; XC = [(a + b) / 2 for a, b in zip(X, X[1:])]; Y = [-94, -38, 26, 82, 138, 194]; YC = [(a + b) / 2 for a, b in zip(Y, Y[1:])]
S.box((0, 50, -.2), (352, 300, .4), ASF)
for xc in XC:
    for yc, a, b in zip(YC, Y, Y[1:]):
        S.box((xc, yc, .12), (43, b - a - 13, .24), TROT)
for x in X:
    for y in np.arange(-94, 196, 5.):
        if all(abs(y - q) > 8 for q in Y): D.box((x, y, .012), (.22, 2.4, .012), BEL)
for y in Y:
    for x in np.arange(-172, 173, 5.):
        if all(abs(x - q) > 8 for q in X): D.box((x, y, .012), (2.4, .22, .012), BEL)
for x in X:
    for y in Y:
        for k in range(-4, 5):
            D.box((x + k * 1.25, y - 8.2, .013), (.6, 2.6, .013), BEL); D.box((x - 8.2, y + k * 1.25, .013), (2.6, .6, .013), BEL)

# ---- дома
DERE = []; tops = {}
def kvartal(xc, yc, W, H, far):
    """Дома по краям квартала, внутри двор."""
    if rng.random() < .12 and far < .7: # сквер
        D.box((xc, yc, .3), (W - 2, H - 2, .2), TRAVA)
        for _ in range(11): DERE.append((xc + rng.uniform(-.42, .42) * W, yc + rng.uniform(-.4, .4) * H, rng.uniform(5.5, 9)))
        return
    D.box((xc, yc, .28), (W * .5, H * .4, .14), TRAVA)
    for _ in range(3): DERE.append((xc + rng.uniform(-.18, .18) * W, yc + rng.uniform(-.14, .14) * H, rng.uniform(5, 8)))
    for sy in (-1, 1):
        x = xc - W / 2 + 1
        while x < xc + W / 2 - 8:
            w = min(rng.uniform(11, 19), xc + W / 2 - 1 - x); d = rng.uniform(10.5, 13)
            if w < 8: break
            F = int(rng.triangular(3, 8 + 4 * far, 4 + 2 * far)); bx, by = x + w / 2, yc + sy * (H / 2 - d / 2 - 1)
            dom(S, bx, by, w - .5, d, F, rng.choice(WALL), rng.choice(FR), rng.choice(ROOF), OK, rng, svetl(bx, by), metal=MET, ww=rng.choice((1.2, 1.4, 1.7)), bw=rng.choice((2.8, 3.1, 3.4)))
            x += w
for i, xc in enumerate(XC):
    for j, yc in enumerate(YC):
        if (i, j) == (2, 1): continue
        if (i, j) == (2, 0): continue           # двор перед домом старика
        if (i, j) == (4, 4): continue
        kvartal(xc, yc, 43, Y[j + 1] - Y[j] - 13, j / 4)
# дом старика: девять этажей, кирпич
hx, hy = HERO; tops['hero'] = dom(S, hx, hy + 8, 26, 13, 9, WALL[0], FR[0], ROOF[0], OK, rng, svetl(hx, hy, hero=True), metal=MET, bw=3.7, ww=1.6, wh=1.75)
dom(S, hx + 1, hy - 12 + 34, 30, 10, 5, WALL[3], FR[2], ROOF[1], OK, rng, svetl(hx, hy + 30), metal=MET)
D.box((hx + 2, -15.5, .3), (40, 17, .12), TRAVA); D.box((hx, -16, .37), (4, 18, .04), TROT)
for a, b, h in ((-15, -19, 8), (-9, -12, 6), (12, -20, 9), (18, -12, 7), (8, -11, 5.5)): DERE.append((hx + a, b, h))
# антенна старика на крыше
T = tops['hero']; D.cyl((hx - 2, hy + 4, T + 4.5), .07, 9, MET, 6)
for a in range(3):
    c, s_ = math.cos(a * 2.1) * 2.2, math.sin(a * 2.1) * 2.2; D.box((hx - 2 + c / 2, hy + 4 + s_ / 2, T + 8.4), (2.3, .07, .07), MET, rot=a * 2.1)
# двор: трава, дорожки, жаровни, люди-фигурки
D.box((hx + 3, -66, .3), (41, 40, .12), TRAVA); D.box((hx + 3, -66, .37), (3, 40, .04), TROT); D.box((hx + 3, -66, .37), (41, 3, .041), TROT)
for a, b, h in ((-15, -58, 8), (-16, -79, 9), (15, -80, 7.5), (17, -56, 8.5), (8, -82, 7)): DERE.append((hx + 3 + a, b, h))
CH = [mat(f'ch{i}', c, .8) for i, c in enumerate([(.45, .08, .05), (.08, .14, .3), (.5, .45, .35), (.12, .12, .13), (.1, .25, .16), (.55, .32, .08)])]; KOZH = mat('kozh', (.6, .36, .24), .6)
def figurka(x, y, rot=0., h=1.75):
    c = rng.choice(CH); c2 = rng.choice(CH); D.cyl((x, y, .4 + h * .24), h * .085, h * .48, c2, 10, r2=h * .1); D.cyl((x, y, .4 + h * .64), h * .13, h * .36, c, 12, r2=h * .1); D.cyl((x, y, .4 + h * .9), h * .07, h * .14, KOZH, 10, r2=h * .06)
zharovni = [(hx - 8, -60), (hx + 13, -72), (hx - 4, -76), (hx + 10, -15.5), (hx - 12, -14.5)]
for (a, b) in zharovni:
    D.cyl((a, b, .95), .55, 1.1, TYRE, 14, r2=.62)
    if REZH == 'noch':
        D.cyl((a, b, 1.55), .5, .12, OGON, 12); D.cyl((a, b, 1.95), .34, .75, OGON, 8, r2=.02); svet('POINT', (a, b, 2.6), 900, (1, .42, .12), .5).visible_glossy = False
    for k in range(7):
        t = k * .9 + rng.uniform(-.2, .2); r = rng.uniform(1.9, 3.4); figurka(a + r * math.cos(t), b + r * math.sin(t))
# машины
for _ in range(95):
    if rng.random() < .5: x = rng.choice(X); s_ = rng.choice((-1, 1)); x += s_ * 2.6; y = rng.uniform(-92, 190); r = math.pi / 2 if s_ > 0 else -math.pi / 2
    else: y = rng.choice(Y); s_ = rng.choice((-1, 1)); y += s_ * 2.6; x = rng.uniform(-165, 165); r = 0 if s_ < 0 else math.pi
    v = REZH in ('volna', 'vse'); mashina(D, x, y, r, rng.choice(CAR), STK, TYRE, FARA if v else FARA0, STOP if v else KRASN0)
# фонари
for x in X:
    for y in np.arange(-84, 190, 18.):
        for s_ in (-1, 1):
            a = x + s_ * 6.4; D.cyl((a, y, 3.2), .09, 6.4, MET, 6); D.box((a - s_ * .7, y, 6.35), (1.5, .12, .12), MET); on = zhiv(a, y) and REZH != 'final'
            D.box((a - s_ * 1.25, y, 6.2), (.75, .34, .16), LAMP1 if on else LAMP0)
            if on and -70 < y < 120 and abs(x) < 130: svet('SPOT', (a - s_ * 1.25, y, 6.), 950, (1, .6, .28), .25, look=(a - s_ * 1.25, y, 0), spot=130, blend=.9)
# больница
bx, by = XC[4], YC[4]; dom(S, bx, by, 38, 16, 8, mat('bol', (.62, .64, .62), .8, var=.06), FR[2], ROOF[0], OK, rng, svetl(bx, by, temn=False), metal=MET, ww=2.1, bw=3.2)
for q in ((1.6, 5), (5, 1.6)): D.box((bx, by - 8.5, 27.5), (q[0], .5, q[1]), KRASN if zhiv(bx, by) else KRASN0)

# ---- река, мост, холмы, плотина
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 232, -2.2)); o = bpy.context.object; o.scale = (352, 66, 1); o.data.materials.append(VODA)
S.box((0, 199.3, -1.4), (352, 1.6, 3.6), BETON); S.box((0, 264, -1.4), (352, 1.6, 3.6), BETON)
S.box((0, 232, 2.4), (12, 72, .8), ASF)
for s_ in (-1, 1):
    for k in range(13):
        y = 198 + k * 5.6; D.box((s_ * 6, y, 5.2), (.3, .3, 5), MET); D.box((s_ * 6, y + 2.8, 5.2), (.22, 7.4, .22), MET) if k % 2 else None
    D.box((s_ * 6, 232, 7.7), (.35, 70, .35), MET); D.box((s_ * 6, 232, 3.3), (.35, 70, .35), MET)
for y in (214, 250): S.box((0, y, -.6), (9, 2.4, 5.4), BETON)
def holm(x, y):
    r = lambda a, b, sx, sy, h: h * math.exp(-((x - a) / sx) ** 2 - ((y - b) / sy) ** 2)
    v = r(-150, 345, 95, 52, 74) + r(150, 350, 100, 55, 82) + r(-30, 420, 90, 50, 60) + r(70, 430, 80, 40, 72) - r(12, 330, 30, 80, 14)
    return v * min(1, max(0, (y - 268) / 22)) + .8 * math.sin(x * .21) * math.cos(y * .17) + .5 * math.sin(x * .53 + y * .41)
nx, ny = 150, 90; V = [(-176 + 352 * i / nx, 264 + 210 * j / ny, holm(-176 + 352 * i / nx, 264 + 210 * j / ny)) for j in range(ny + 1) for i in range(nx + 1)]
me = bpy.data.meshes.new('holmy'); me.from_pydata(V, [], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)])
me.materials.append(TRAVA); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); bpy.context.scene.collection.objects.link(bpy.data.objects.new('holmy', me))
for _ in range(150):
    x, y = rng.uniform(-172, 172), rng.uniform(276, 360)
    if abs(x - 12) < 34: continue
    DERE.append((x, y, rng.uniform(6, 11), holm(x, y) - .5))
for k in range(16):                                        # тело плотины: дуга из секций
    a = -1 + 2 * (k + .5) / 16; x = 12 + a * 38; y = 322 + 9 * (1 - a * a); S.box((x, y, 11), (4.9, 7, 30), BETON, rot=-a * .42); D.box((x, y - 3.4, 26.6), (4.9, .4, 1.2), FR[2], rot=-a * .42)
    if k in (6, 7, 8, 9): D.box((x, y - 4.4, 17), (2.2, 2.5, 5), TYRE)
if REZH in ('final', 'vse'):
    for k in range(9): D.box((12 - 28 + k * 7, 326, 28.4), (.5, .5, .5), LAMP1)
bpy.ops.mesh.primitive_plane_add(size=1, location=(12, 296, 2.4)); o = bpy.context.object; o.scale = (40, 60, 1); o.data.materials.append(VODA)

if STIL == 'rentgen':                     # кабель вдоль каждой улицы: светится, пока в нём есть ток
    ZH1 = mat('zhila1', (1, .6, .3), emit=16, ecol=JANTAR); ZH0 = mat('zhila0!', (.07, .075, .09), .7)
    for x in X:
        for y in np.arange(-94, 194, 4.): D.box((x, y + 2, .035), (.5, 3.9, .05), ZH1 if zhiv(x, y + 2) else ZH0)
    for y in Y:
        for x in np.arange(-176, 176, 4.): D.box((x + 2, y, .035), (3.9, .5, .05), ZH1 if zhiv(x + 2, y) else ZH0)
for q in DERE: derevo(*q[:3], LIST, STV, rng, z=q[3] if len(q) > 3 else .2)
bevel(S.build('doma'), .05, 1); D.build('meloch')

# ---- стол и комната
FAN = [mat('fan0', (.50, .34, .19), .6, var=.15, vscale=.8), mat('fan1', (.30, .18, .09), .65, var=.15, vscale=.8)]; K = Set()
for k in range(7): K.box((0, 188, -3.4 - k * 1.5), (356, 576, 1.5), FAN[k % 2])
K.build('osnova'); STOL = mat('stol', (.055, .032, .02), .38, bump=.12, bscale=1.2, var=.3, vscale=.05, coat=.15)
bpy.ops.mesh.primitive_plane_add(size=4000, location=(0, 0, -14)); bpy.context.object.data.materials.append(STOL)

if REZH == 'noch':                         # задник с Млечным Путём, как в павильоне
    bpy.ops.mesh.primitive_plane_add(size=1, location=(60, 900, 430), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.scale = (2400, 1350, 1)
    m = bpy.data.materials.new('nebo'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(ARG[3]); e = nt.nodes.new('ShaderNodeEmission')
    e.inputs[1].default_value = .8; q = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], q.inputs[0]); o.data.materials.append(m)
mir((.010, .014, .024) if REZH != 'noch' else (.004, .006, .013), 1.)
# холодный рассеянный верх: без него темнота — просто чёрный экран
lun = {'volna': .75, 'noch': .42, 'final': .7, 'vse': .6}[REZH]
if STIL == 'rentgen' and os.environ.get('NOCH'): lun *= .2   # «Рентген ночью»: мёртвое уходит в темноту, а не в серый день
svet('AREA', (-260, 60, 330), 1.05e6 * lun, (.50, .66, 1.), 160, look=(0, 60, 0)); svet('AREA', (240, 420, 230), 5.5e5 * lun, (.42, .58, 1.), 120, look=(0, 80, 0))
CAM = {'volna': ((-18, -232, 128), (4, 40, 4), 46), 'noch': ((-45, -118, 12), (-19, 40, 49), 25), 'final': ((-18, -232, 128), (4, 40, 4), 46), 'vse': ((-18, -232, 128), (4, 40, 4), 46)}[REZH]
fok = (hx, hy, 20) if REZH == 'noch' else (0, -2, 12)
kamera(CAM[0], CAM[1], CAM[2], focus=fok, fstop=.0065 if REZH != 'noch' else .03)
w = int(1920 * Q); render(OUT, w, int(w * 9 / 16), spp=int(260 * Q * Q) if Q < 1 else 260, exp={'noch': .55}.get(REZH, .35), glare=.4)
