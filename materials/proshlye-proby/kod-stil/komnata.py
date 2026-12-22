"""Старик с рацией. Вид: maket (кукольный дом без стены) | kino (из глубины комнаты, против света)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
NK = .22 if STIL == 'rentgen' and os.environ.get('NOCH') else 1   # «Рентген ночью»: луна слабее, комнату держит свеча
VID, OUT = ARG[0], ARG[1]; Q = float(ARG[2]); NEBO = ARG[3]
reset(); rng = random.Random(4); MK = VID == 'maket'

OBOI = mat('oboi', (.20, .27, .24), .85, bump=.1, bscale=60, var=.14, vscale=1.5); POLOSA = mat('polosa', (.25, .33, .29), .85, var=.1); PLINT = mat('plint', (.42, .36, .27), .6, var=.1)
POL = [mat(f'pol{i}', c, .42, bump=.15, bscale=18, var=.22, vscale=2.2) for i, c in enumerate([(.23, .12, .06), (.28, .15, .075), (.19, .10, .05)])]
DUB = mat('dub', (.22, .115, .05), .4, bump=.15, bscale=14, var=.25, vscale=2.5, coat=.2); TEM = mat('tem', (.09, .05, .03), .5, var=.2)
MET = mat('met', (.42, .43, .44), .32, .85, var=.15); CHER = mat('cher', (.018, .018, .02), .45, bump=.12, bscale=90); KRA = mat('kra', (.6, .03, .02), .4); BEL = mat('bel', (.75, .72, .65), .7)
KIRP = mat('kirp', (.26, .10, .065), .9, bump=.5, bscale=14, var=.25, vscale=1.4); BET = mat('bet', (.40, .38, .34), .85, bump=.3, bscale=8, var=.15); KRYSH = mat('krysh', (.09, .09, .095), .9, bump=.5, bscale=10, var=.3)
S = Set(); D = Set(); L, G, H = 6.2, 4.4, 2.75
# пол из досок, стены, потолок
y = 0
while y < G: S.box((L / 2, y + .09, -.03), (L, .172, .06), rng.choice(POL)); y += .18
S.box((L / 2, G / 2, -.22), (L + .6, G + .3, .32), BET); S.box((L / 2, G / 2, H + .17), (L + .6, G + .3, .34), BET)
wx0, wx1, wz0, wz1 = 2.15, 3.65, .95, 2.2                 # окно в дальней стене
def stena(a, b, z0, z1): S.box(((a + b) / 2, G + .12, (z0 + z1) / 2), (b - a, .24, z1 - z0), OBOI)
stena(0, wx0, 0, H); stena(wx1, L, 0, H); stena(wx0, wx1, 0, wz0); stena(wx0, wx1, wz1, H)
for x in [k * .31 + .1 for k in range(20)]:
    for a, b in ([(0, wz0), (wz1, H)] if wx0 - .06 < x < wx1 + .06 else [(0, H)]): D.box((x, G - .002, (a + b) / 2), (.09, .006, b - a), POLOSA)
S.box((-.15, G / 2, H / 2), (.3, G + .3, H), OBOI); S.box((L + .15, G / 2, H / 2), (.3, G + .3, H), OBOI)
for k in range(13): D.box((.002, k * .34 + .15, H / 2), (.006, .09, H), POLOSA); D.box((L - .002, k * .34 + .15, H / 2), (.006, .09, H), POLOSA)
D.box((L / 2, G - .02, .07), (L, .04, .14), PLINT); D.box((.02, G / 2, .07), (.04, G, .14), PLINT); D.box((L - .02, G / 2, .07), (.04, G, .14), PLINT)
for c, d in ((((wx0 + wx1) / 2, G - .03, wz0 - .03), (1.75, .32, .06)), (((wx0 + wx1) / 2, G - .01, wz1 + .05), (1.7, .06, .1)), ((wx0 - .05, G - .01, 1.57), (.1, .06, 1.35)), ((wx1 + .05, G - .01, 1.57), (.1, .06, 1.35)),
             (((wx0 + wx1) / 2, G + .1, 1.57), (.06, .06, 1.25)), (((wx0 + wx1) / 2, G + .1, 1.85), (1.5, .05, .05))): D.box(c, d, BEL)
# стол
tx, ty = 4.35, 2.35; S.box((tx, ty, .74), (1.7, 1., .05), DUB); D.box((tx, ty, .66), (1.55, .85, .1), DUB)
for a in (-.76, .76):
    for b in (-.42, .42): D.box((tx + a, ty + b, .35), (.07, .07, .7), DUB)
# рация: корпус, шкала, ручки, динамик; смотрит на старика и на нас
SHK = mat('shk', (1, .62, .25), emit=(3.2 if STIL != 'rentgen' else 9) if MK else 2.6, ecol=(1, .52, .16)); IND = mat('ind', (1, .1, .05), emit=30, ecol=(1, .05, .02))
rx, ry, ra = tx + .28, ty + .2, math.radians(-128); RR = Matrix.Rotation(ra, 3, 'Z'); RC = Vector((rx, ry, .765))
def rb(c, d, m, s=S): s.box(RC + RR @ Vector(c), d, m, ra)
rb((0, 0, .15), (.5, .62, .30), CHER); rb((.256, .11, .20), (.012, .30, .1), SHK); rb((.264, .07, .20), (.012, .006, .1), KRA)
for k in range(13): rb((.263, -.025 + k * .0225, .225 if k % 3 else .215), (.01, .0035, .022 if k % 3 else .042), CHER)
rb((.263, .11, .165), (.01, .24, .004), CHER); rb((.256, -.17, .15), (.012, .2, .22), MET)
for k in range(7): rb((.264, -.17, .065 + k * .028), (.01, .18, .011), CHER)
for k, b in enumerate((.02, .12, .22)):
    q = RC + RR @ Vector((.27, b, .075)); bpy.ops.mesh.primitive_cylinder_add(radius=.036, depth=.05, location=q, rotation=(0, math.pi / 2, ra)); bpy.context.object.data.materials.append(MET)
rb((.262, -.02, .265), (.012, .02, .02), IND); rb((0, 0, .31), (.44, .56, .02), MET)
# свеча в банке, кружка, тетрадь с позывными, карта города
STEK = mat('stek', (.9, .95, .95), .03, trans=.96); VOSK = mat('vosk', (.85, .75, .55), .5, sss=.6); PLAM = mat('plam', (1, .6, .2), emit=160, ecol=(1, .48, .13))
cx, cy = tx - .42, ty + .3; D.cyl((cx, cy, .82), .045, .1, VOSK, 20)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.016, location=(cx, cy, .915)); o = bpy.context.object; o.scale = (1, 1, 2.1); o.data.materials.append(PLAM); o.visible_shadow = False
svet('POINT', (cx, cy, .97), (26 if STIL != 'rentgen' else 7) if MK else 6, (1, .50, .18), .03)
D.cyl((tx - .62, ty - .28, .815), .045, .1, KRA, 20); truba([(tx - .62, ty - .325, .85), (tx - .62, ty - .37, .84), (tx - .62, ty - .37, .80), (tx - .62, ty - .325, .79)], .008, KRA)
BUM = mat('bum', (.78, .72, .58), .85, var=.06); D.box((tx - .16, ty - .26, .77), (.3, .22, .012), BUM, rot=.2); D.box((tx - .16, ty - .26, .779), (.004, .22, .004), TEM, rot=.2); D.box((tx - .10, ty - .24, .785), (.14, .009, .009), KRA, rot=.9)
# табуретка с аккумулятором и провода
ax, ay = 3.72, 1.28; S.box((ax, ay, .44), (.42, .42, .04), DUB)
for a in (-.17, .17):
    for b in (-.17, .17): D.box((ax + a, ay + b, .21), (.04, .04, .42), DUB)
AKB = mat('akb', (.03, .035, .05), .35); S.box((ax, ay, .555), (.34, .2, .19), AKB); D.box((ax, ay - .102, .56), (.26, .006, .1), mat('nakl', (.42, .33, .12), .7)); D.box((ax, ay, .655), (.34, .2, .012), CHER)
ZH = mat('zhila1', (1, .6, .3), emit=7, ecol=JANTAR) if STIL == 'rentgen' else None   # в «Рентгене» провода от аккумулятора светятся: единственный ток в городе
for b, m in ((-.11, KRA), (.11, CHER)):
    D.cyl((ax + b, ay, .68), .018, .05, MET, 12); D.box((ax + b, ay, .715), (.05, .12, .035), m)
    truba([(ax + b, ay + .05, .72), (ax + b + .1, ay + .28, .80), (ax + .35 + b, ay + .42, .66), (tx - .1 + b, ty - .44, .80), (tx + .05 + b, ty - .2, .785), (rx + .1, ry - .1, .80)], .009, ZH or m)
truba([(rx + .22, ry + .2, .9), (rx + .5, ry + .5, .9), (5.6, G - .05, .8), (5.65, G - .04, 1.6), (5.65, G - .04, H)], .007, CHER)   # антенна несёт сигнал, а не ток: не светится
# стул
sx, sy = 2.98, 2.22; S.box((sx, sy, .45), (.46, .46, .045), DUB)
for a in (-.19, .19):
    for b in (-.19, .19): D.box((sx + a, sy + b, .22), (.04, .04, .45), DUB)
for b in (-.2, .2): D.box((sx - .2, sy + b, .72), (.04, .04, .56), DUB)
for z in (.68, .80, .92): D.box((sx - .2, sy, z), (.025, .4, .06), DUB)
# старик: лицом к рации (+x), наклонился к микрофону
SVIT = mat('svit', (.30, .065, .045), .95, bump=.9, bscale=70, var=.14, vscale=5); SHTAN = mat('shtan', (.045, .05, .065), .9, bump=.4, bscale=70, var=.12); KOZH = mat('kozh', (.62, .36, .25), .5, sss=.25, var=.06, vscale=7)
SED = mat('sed', (.72, .70, .66), .9, bump=1., bscale=60); KEP = mat('kep', (.12, .115, .10), .95, bump=.8, bscale=80, var=.2, vscale=14); BOT = mat('bot', (.06, .03, .018), .4); VOR = mat('vor', (.55, .56, .52), .85)
q = lambda x, y, z, r: (sx + x, sy + y, z, r)
slit('tors', [[q(-.06, 0, .57, .165), q(-.01, 0, .80, .17), q(.08, 0, 1.02, .165)], [q(.05, -.15, 1.09, .085), q(.05, .15, 1.09, .085)],
              [q(.06, -.20, 1.07, .075), q(.20, -.27, .88, .06), q(.40, -.17, .97, .05), q(.455, -.10, 1.09, .042)],     # рука с микрофоном (ближняя к нам)
              [q(.05, .19, 1.06, .075), q(.06, .27, .93, .064), q(.11, .31, .82, .058), q(.36, .24, .825, .052), q(.62, .14, .83, .042)]], SVIT, .011, 6)
slit('vorot', [[q(.085, -.07, 1.175, .035), q(.14, 0, 1.15, .035), q(.085, .07, 1.175, .035), q(.03, 0, 1.2, .035), q(.085, -.07, 1.175, .035)]], VOR, .008, 4)
slit('shtany', [[q(-.06, 0, .55, .165), q(0, -.09, .555, .105), q(.36, -.11, .56, .085), q(.39, -.11, .30, .068), q(.37, -.11, .11, .062)], [q(0, .09, .555, .105), q(.38, .11, .56, .085), q(.48, .11, .30, .068), q(.50, .11, .11, .062)]], SHTAN, .011, 6)
slit('boty', [[q(.37, -.11, .055, .055), q(.50, -.115, .045, .048)], [q(.50, .11, .055, .055), q(.63, .115, .045, .048)]], BOT, .008, 4)
hx, hz = .17, 1.335
slit('golova', [[q(.09, 0, 1.17, .058), q(.13, 0, 1.24, .058)], [q(hx - .025, 0, hz + .02, .098), q(hx + .005, 0, hz - .005, .092)], [q(hx + .03, 0, hz - .065, .062), q(hx + .045, 0, hz - .085, .045)],
                [q(hx + .088, 0, hz + .012, .014), q(hx + .118, 0, hz - .018, .021)], [q(hx - .03, -.1, hz - .005, .022), q(hx - .03, -.1, hz - .03, .015)], [q(hx - .03, .1, hz - .005, .022), q(hx - .03, .1, hz - .03, .015)],
                [q(hx + .075, -.035, hz + .028, .02), q(hx + .075, .035, hz + .028, .02)]], KOZH, .0055, 5)
slit('usy', [[q(hx + .092, -.052, hz - .062, .014), q(hx + .108, -.02, hz - .046, .02), q(hx + .108, .02, hz - .046, .02), q(hx + .092, .052, hz - .062, .014)]], SED, .005, 3)
slit('volosy', [[q(hx - .08, -.07, hz - .005, .026), q(hx - .1, 0, hz - .01, .03), q(hx - .08, .07, hz - .005, .026)], [q(hx - .035, -.093, hz + .03, .02), q(hx - .06, -.088, hz - .02, .025)], [q(hx - .035, .093, hz + .03, .02), q(hx - .06, .088, hz - .02, .025)]], SED, .006, 4)
slit('kepka', [[q(hx - .05, 0, hz + .075, .098), q(hx + .03, 0, hz + .072, .085)], [q(hx + .085, -.04, hz + .062, .02), q(hx + .125, -.02, hz + .05, .016), q(hx + .125, .02, hz + .05, .016), q(hx + .085, .04, hz + .062, .02)]], KEP, .006, 5)
for b in (-.037, .037):                                    # очки
    bpy.ops.mesh.primitive_torus_add(major_radius=.027, minor_radius=.0032, location=(sx + hx + .103, sy + b, hz + .022), rotation=(0, math.pi / 2, 0)); bpy.context.object.data.materials.append(MET)
truba([(sx + hx + .1, sy - .06, hz + .025), (sx + hx - .03, sy - .104, hz + .015)], .0028, MET); truba([(sx + hx + .1, sy + .06, hz + .025), (sx + hx - .03, sy + .104, hz + .015)], .0028, MET)
slit('kisti', [[q(.46, -.095, 1.12, .038), q(.455, -.07, 1.165, .034)], [q(.65, .13, .83, .036), q(.73, .12, .81, .03)]], KOZH, .006, 4)
mx = Vector((sx + .42, sy - .06, 1.20)); slit('mik', [[(mx.x, mx.y, mx.z - .06, .03), (mx.x - .02, mx.y, mx.z + .03, .036)]], CHER, .005, 3)  # тангента
sp = [(mx.x + .01, mx.y, mx.z - .09)]; e = Vector((rx - .2, ry - .12, .83)); st = Vector(sp[0])
for k in range(1, 130):
    t = k / 130; p = st.lerp(e, t); p.z -= .30 * math.sin(math.pi * t) * (1 - .35 * t); sp.append((p.x + .013 * math.cos(k * 1.35), p.y + .013 * math.sin(k * 1.35), p.z + .004 * math.cos(k)))
truba(sp, .0035, ZH or CHER)
# кровать, полка, фото, часы, коврик, печка-плитка
S.box((.62, 3.0, .28), (1., 2.3, .22), DUB); S.box((.62, 3.0, .45), (.96, 2.2, .16), BEL); OD = mat('odeyalo', (.10, .16, .25), .95, bump=.8, bscale=30, var=.2); S.box((.63, 2.72, .555), (1.04, 1.66, .07), OD); S.box((1.14, 2.72, .42), (.03, 1.66, .3), OD); S.box((.63, 1.88, .42), (1.04, .03, .3), OD)
slit('podushka', [[(.4, 3.85, .6, .1), (.85, 3.85, .6, .1)]], BEL, .015, 8); S.box((.62, G - .06, .65), (1.04, .06, .7), DUB)
for z in (1.45, 1.85): S.box((.95, G - .13, z), (1.5, .24, .035), DUB)
KN = [mat(f'kn{i}', c, .7) for i, c in enumerate([(.4, .07, .05), (.07, .17, .28), (.5, .38, .15), (.1, .23, .13), (.32, .3, .27), (.2, .08, .16)])]
for z in (1.467, 1.867):
    x = .25
    while x < 1.6: w = rng.uniform(.03, .06); h = rng.uniform(.19, .29); D.box((x + w / 2, G - .12, z + h / 2), (w * .93, .16, h), rng.choice(KN)) if rng.random() < .86 else 0; x += w
for x, z, w, h in ((4.25, 1.75, .34, .44), (4.72, 1.6, .26, .2), (4.72, 1.9, .26, .28)): D.box((x, G - .02, z), (w, .03, h), TEM); D.box((x, G - .038, z), (w - .06, .008, h - .06), BUM)
bpy.ops.mesh.primitive_cylinder_add(radius=.15, depth=.04, location=(3.95, G - .03, 2.35), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(BEL); D.box((3.95, G - .056, 2.40), (.012, .006, .1), CHER); D.box((3.99, G - .056, 2.35), (.08, .006, .012), CHER)
D.box((3.4, 2.1, .008), (2.9, 2.1, .016), mat('kover', (.24, .05, .04), .97, bump=1., bscale=45, var=.3, vscale=4)); D.box((3.4, 2.1, .01), (2.6, 1.8, .016), mat('kover2', (.33, .22, .12), .97, bump=1., bscale=45, var=.3, vscale=4)); D.box((3.4, 2.1, .012), (2.3, 1.5, .016), mat('kover'))
S.box((5.75, 3.5, .45), (.8, .62, .9), BEL); D.box((5.75, 3.18, .45), (.7, .02, .7), MET); D.cyl((5.75, 3.5, 1.0), .12, .17, KRA, 24); truba([(5.75 - .12, 3.5, 1.04), (5.75 - .2, 3.5, 1.1)], .016, KRA); truba([(5.65, 3.5, 1.1), (5.68, 3.5, 1.22), (5.82, 3.5, 1.22), (5.85, 3.5, 1.1)], .009, CHER)
bevel(S.build('krup'), .012, 2); bevel(D.build('melk'), .004, 2)

if MK:                                                     # снаружи: тот же кирпичный дом, крыша, этажи ниже, город за ним
    W = Set(); OK = mat_okno('okno', 2.); FRA = mat('fra', (.5, .47, .40), .75, var=.1)
    for x0, w in ((-8.6, 8.3), (L + .3, 8.3)): fasad(W, (x0, -.15, -.38), (1, 0, 0), (0, -1, 0), w, 1, H + .72, 2.75, 1.35, 1.55, .25, KIRP, FRA, OK, lambda f, k: 0., rng)
    fasad(W, (-8.6, -.15, -.38 - 3.2 * 4), (1, 0, 0), (0, -1, 0), L + 17.2, 4, 3.2, 2.9, 1.35, 1.6, .25, KIRP, FRA, OK, lambda f, k: 0., rng)
    W.box((L / 2, 4.2, H + .42), (L + 17.2, 9, .16), KRYSH); W.box((L / 2, -.14, H + .56), (L + 17.6, .3, .44), KIRP); W.box((L / 2, -.2, H + .81), (L + 17.8, .46, .08), FRA); W.box((L / 2, -.2, -.36), (L + 17.2, .2, .16), FRA)
    W.box((L / 2, -.18, -.2), (L + .6, .12, .3), FRA); W.box((-.15, -.12, H / 2), (.3, .08, H), KIRP); W.box((L + .15, -.12, H / 2), (.3, .08, H), KIRP)
    W.cyl((5.65, 4.0, H + 2.4), .03, 4., MET, 10)
    for a in range(4): c, s_ = math.cos(a * 1.57 + .4), math.sin(a * 1.57 + .4); W.box((5.65 + c * .55, 4. + s_ * .55, H + 4.3), (1.1, .03, .03), MET, rot=a * 1.57 + .4)
    for x, y, r in ((-4, 4, 1.3), (12, 5, 1.2)): W.cyl((x, y, H + 2.2), r, 2.2, TEM, 28); W.cyl((x, y, H + 3.7), r * 1.1, .8, MET, 28, r2=.05)
    for x in (1.2, 2.2): W.box((x, 3, H + .95), (.6, .6, .9), KIRP); W.cyl((x, 3, H + 1.55), .14, .35, TEM, 14)
    WL = [mat(f'gw{i}', c, .85, var=.15, vscale=.3) for i, c in enumerate([(.30, .12, .08), (.40, .32, .24), (.27, .25, .23), (.44, .39, .31)])]
    for _ in range(70):
        x, y = rng.uniform(-75, 85), rng.uniform(24, 120); F = rng.randint(3, 8); dom(W, x, y, rng.uniform(10, 17), rng.uniform(10, 14), F, rng.choice(WL), FRA, KRYSH, OK, rng, lambda *a: 0., z=-28., metal=MET)
    bevel(W.build('dom'), .02, 1)
    svet('AREA', (-14, -16, 15), 2300 * NK, (.48, .64, 1.), 9, look=(3, 0, 0)); svet('AREA', (16, 22, 18), 5200 * NK, (.42, .58, 1.), 12, look=(3, 2, 0)); svet('AREA', (3.1, -6.5, 3.6), 22 if STIL != 'rentgen' else 30 * NK, (1., .74, .5) if STIL != 'rentgen' else (.72, .8, 1.), 3, look=(3.2, 2, 1))
    svet('POINT', (2.0, 1.1, 2.5), 22 if STIL != 'rentgen' else 6, (1, .62, .34) if STIL != 'rentgen' else (.7, .78, 1.), .35)
else:
    svet('AREA', (2.9, 6.6, 2.9), 170, (.42, .60, 1.), 2.2, look=(2.6, 1.6, .9)); tuman(((3, 2.2, 1.4), (6.1, 4.3, 2.7)), .022, (.9, .9, 1.))
    svet('POINT', (4.35, 1.3, 1.5), 1.6, (1, .55, .25), .15)
bpy.ops.mesh.primitive_plane_add(size=1, location=(20, 420, 120), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.scale = (1150, 647, 1)
m = bpy.data.materials.new('nebo'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(NEBO); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = .75
u = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], u.inputs[0]); o.data.materials.append(m)
mir((.004, .006, .012), 1.)
if MK: kamera((1.5, -10.4, 2.6), (3.2, 1.2, 1.47), 46, focus=(sx + .1, sy, 1.2), fstop=.16)
else:  kamera((1.75, .95, 1.36), (4.05, 3.05, 1.17), 31, focus=(sx + .2, sy, 1.3), fstop=1.4)
w = int(1920 * Q); render(OUT, w, int(w * 9 / 16), spp=int(320 * Q) if Q < 1 else 320, exp=.65 if MK else .5, glare=.4)
