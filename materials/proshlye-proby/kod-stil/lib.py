"""Общие кирпичи для стилевых кадров «Исчезло»: материалы, сетки, дома, свет, рендер (Blender 5.2, Cycles)."""
import bpy, math, random, os, sys
from mathutils import Vector, Matrix

ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
STIL = os.environ.get('STIL', '')          # rentgen: весь мир из матового гипса, светится только ток
JANTAR = (1, .48, .12)                     # цвет тока в «Рентгене»
SVOI = {'ogon', 'plam', 'nebo'}            # огонь и небо: свой цвет в любом стиле
GASNUT = {'fara', 'stop'}                  # фары машин в «Рентгене» не горят: светится только сеть


def glina(col):
    """Цвет в гипс: сохраняем светлоту, убираем цвет. Тёмное становится серым, светлое — тёплым белым."""
    l = .2126 * col[0] + .7152 * col[1] + .0722 * col[2]; v = .26 + .58 * min(1, l / .55) ** .5
    return (v, v * .985, v * .95)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


# ---------- материалы ----------
def mat(name, col=(.5, .5, .5), rough=.6, metal=0., emit=0., ecol=None, bump=0., bscale=40., var=0., vscale=3., spec=.5, sss=0., trans=0., coat=0.):
    """var — разброс яркости шумом, bump — мелкая фактура: без них всё выглядит пластиком."""
    m = bpy.data.materials.get(name)
    if m: return m
    if STIL == 'rentgen' and name not in SVOI and not name.endswith('!'):
        if emit and name not in GASNUT: col, ecol = (1, .62, .3), JANTAR
        else: col = glina(col); emit = 0.
        rough = max(.62, rough); metal = 0.; coat = 0.; trans = 0.; sss = 0.; var = min(var, .05); spec = .35; bump = min(bump, .15)
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; I = b.inputs
    I['Base Color'].default_value = (*col, 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal
    I['Specular IOR Level'].default_value = spec
    if sss: I['Subsurface Weight'].default_value = sss; I['Subsurface Radius'].default_value = (1, .6, .4); I['Subsurface Scale'].default_value = .05
    if trans: I['Transmission Weight'].default_value = trans
    if coat: I['Coat Weight'].default_value = coat
    if emit: I['Emission Color'].default_value = (*(ecol or col), 1); I['Emission Strength'].default_value = emit
    if var or bump:
        tc = nt.nodes.new('ShaderNodeTexCoord')
    if var:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = vscale; n.inputs['Detail'].default_value = 8
        r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .3; r.inputs['From Max'].default_value = .7
        r.inputs['To Min'].default_value = 1 - var; r.inputs['To Max'].default_value = 1 + var
        x = nt.nodes.new('ShaderNodeVectorMath'); x.operation = 'SCALE'; x.inputs[0].default_value = col
        nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], r.inputs['Value'])
        nt.links.new(r.outputs[0], x.inputs['Scale']); nt.links.new(x.outputs[0], I['Base Color'])
        r2 = nt.nodes.new('ShaderNodeMapRange'); r2.inputs['To Min'].default_value = max(.05, rough - .15); r2.inputs['To Max'].default_value = min(1, rough + .15)
        nt.links.new(n.outputs[0], r2.inputs['Value']); nt.links.new(r2.outputs[0], I['Roughness'])
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bscale; n.inputs['Detail'].default_value = 6
        p = nt.nodes.new('ShaderNodeBump'); p.inputs['Strength'].default_value = bump; p.inputs['Distance'].default_value = .05
        nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], p.inputs['Height']); nt.links.new(p.outputs[0], I['Normal'])
    return m


def mat_okno(name='okno', sila=6., dark=(.012, .016, .022)):
    """Стекло окна: атрибуты грани lit (яркость) и rnd (оттенок), UV — место в окне: шторы по бокам, лампа сверху."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links
    if STIL == 'rentgen': dark = (.05, .058, .075)
    b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (*dark, 1); b.inputs['Roughness'].default_value = .12
    lit = N.new('ShaderNodeAttribute'); lit.attribute_name = 'lit'; rnd = N.new('ShaderNodeAttribute'); rnd.attribute_name = 'rnd'
    uv = N.new('ShaderNodeUVMap'); s = N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0], s.inputs[0])
    def M(op, a, c, d=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for k, v in enumerate((a, c, d)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[k].default_value = v
            else: L.new(v, n.inputs[k])
        return n.outputs[0]
    cx = M('ABSOLUTE', M('SUBTRACT', s.outputs[0], .5), 0)                       # 0 в центре, .5 у края
    sh = M('GREATER_THAN', M('ADD', cx, M('MULTIPLY', rnd.outputs['Fac'], .22)), .46)   # шторы
    gr = M('ADD', M('MULTIPLY', s.outputs[1], .75), .25)                          # светлее к потолку
    k = M('MULTIPLY', gr, M('SUBTRACT', 1., M('MULTIPLY', sh, .62)))
    ramp = N.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
    e[0].color = (1, .42, .13, 1); e[1].color = (1, .78, .5, 1); e.new(.55).color = (1, .58, .25, 1); e.new(.93).color = (.62, .78, 1, 1)
    if STIL == 'rentgen':
        for q, c in zip(e, ((1, .40, .08, 1), (1, .66, .30, 1), (1, .50, .14, 1), (1, .56, .2, 1))): q.color = c
    L.new(rnd.outputs['Fac'], ramp.inputs[0]); L.new(ramp.outputs[0], b.inputs['Emission Color'])
    L.new(M('MULTIPLY', M('MULTIPLY', lit.outputs['Fac'], k), sila), b.inputs['Emission Strength'])
    return m


# ---------- сетка-накопитель ----------
class Set:
    def __init__(s): s.v = []; s.f = []; s.m = []; s.uv = []; s.lit = []; s.rnd = []; s.mats = []; s.smooth = []
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def face(s, pts, m, uv=None, lit=0., rnd=0., smooth=False):
        i = len(s.v); s.v += [tuple(p) for p in pts]; s.f.append(tuple(range(i, i + len(pts)))); s.m.append(s.mi(m))
        s.uv += uv or [(0, 0), (1, 0), (1, 1), (0, 1)][:len(pts)] + [(0, 0)] * max(0, len(pts) - 4); s.lit.append(lit); s.rnd.append(rnd); s.smooth.append(smooth)
    def box(s, c, d, m, rot=0., top=None):
        x, y, z = c; a, b, h = d[0] / 2, d[1] / 2, d[2] / 2; R = Matrix.Rotation(rot, 3, 'Z')
        P = [Vector((x, y, z)) + R @ Vector((sx * a, sy * b, sz * h)) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): s.face([P[k] for k in q], m)
        s.face([P[k] for k in (4, 5, 6, 7)], top or m); s.face([P[k] for k in (3, 2, 1, 0)], m)
    def cyl(s, c, r, h, m, n=16, r2=None, axis='Z', top=None):
        r2 = r if r2 is None else r2; c = Vector(c)
        def p(a, rr, z):
            q = Vector((rr * math.cos(a), rr * math.sin(a), z))
            return c + (q if axis == 'Z' else Vector((q.z, q.x, q.y)) if axis == 'X' else Vector((q.y, q.z, q.x)))
        A = [2 * math.pi * k / n for k in range(n)]
        for k in range(n):
            a, b = A[k], A[(k + 1) % n]; s.face([p(a, r, -h / 2), p(b, r, -h / 2), p(b, r2, h / 2), p(a, r2, h / 2)], m, smooth=True)
        if r2 > 1e-4: s.face([p(a, r2, h / 2) for a in A], top or m)
        if r > 1e-4: s.face([p(a, r, -h / 2) for a in reversed(A)], m)
    def build(s, name='set'):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', s.smooth)
        u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', [c for q in s.uv for c in q])
        for nm, d in (('lit', s.lit), ('rnd', s.rnd)):
            a = me.attributes.new(nm, 'FLOAT', 'FACE'); a.data.foreach_set('value', d)
        me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def bevel(o, w=.03, seg=2):
    m = o.modifiers.new('b', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; m.harden_normals = False
    w2 = o.modifiers.new('w', 'WELD'); w2.merge_threshold = 1e-4
    while o.modifiers[0].type != 'WELD': bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_move_to_index(modifier='w', index=0)
    return o


# ---------- дом ----------
def fasad(S, P, U, n, W, F, fh, bw, ww, wh, rd, wall, frame, okno, lit, rng, z0=0., sill=True, skip=()):
    """Стена из клеток с утопленными окнами. P — левый нижний угол, U — вдоль стены, n — наружу. lit(этаж, окно) -> яркость."""
    N = max(1, int(W / bw)); bw = W / N; Z = Vector((0, 0, 1)); U = Vector(U); n = Vector(n); P = Vector(P)
    for f in range(F):
        for k in range(N):
            a = P + U * (k * bw) + Z * (z0 + f * fh); pt = lambda u, v, d=0.: a + U * u + Z * v - n * d
            if (f, k) in skip: continue
            u0, u1, v0, v1 = (bw - ww) / 2, (bw + ww) / 2, (fh - wh) * .45, (fh - wh) * .45 + wh
            S.face([pt(0, 0), pt(bw, 0), pt(bw, v0), pt(0, v0)], wall); S.face([pt(0, v1), pt(bw, v1), pt(bw, fh), pt(0, fh)], wall)
            S.face([pt(0, v0), pt(u0, v0), pt(u0, v1), pt(0, v1)], wall); S.face([pt(u1, v0), pt(bw, v0), pt(bw, v1), pt(u1, v1)], wall)
            S.face([pt(u0, v0), pt(u1, v0), pt(u1, v0, rd), pt(u0, v0, rd)], frame); S.face([pt(u1, v1), pt(u0, v1), pt(u0, v1, rd), pt(u1, v1, rd)], frame)
            S.face([pt(u0, v1), pt(u0, v0), pt(u0, v0, rd), pt(u0, v1, rd)], frame); S.face([pt(u1, v0), pt(u1, v1), pt(u1, v1, rd), pt(u1, v0, rd)], frame)
            S.face([pt(u0, v0, rd), pt(u1, v0, rd), pt(u1, v1, rd), pt(u0, v1, rd)], okno, lit=lit(f, k), rnd=rng.random())
            t = min(.09, ww * .07)                                                # переплёт
            c = pt((u0 + u1) / 2, (v0 + v1) / 2, rd - .04); h = abs(U.x) > .5
            S.box(c, (t if h else .05, .05 if h else t, wh), frame); S.box(c + Z * wh * .16, (ww if h else .05, .05 if h else ww, t), frame)
            if sill: q = pt((u0 + u1) / 2, v0 - .05, -.08); S.box(q, (ww + .25 if h else .3, .3 if h else ww + .25, .1), frame)


def dom(S, x, y, w, d, F, wall, frame, roof, okno, rng, lit, fh=3., bw=3.2, ww=1.35, wh=1.6, shop=None, roofstuff=True, z=0., metal=None):
    """Дом с плоской крышей. lit(сторона, этаж, окно)."""
    H = F * fh + .6; x0, y0 = x - w / 2, y - d / 2
    for s, (P, U, n, W) in enumerate((((x0, y0, z), (1, 0, 0), (0, -1, 0), w), ((x0 + w, y0, z), (0, 1, 0), (1, 0, 0), d),
                                      ((x0 + w, y0 + d, z), (-1, 0, 0), (0, 1, 0), w), ((x0, y0 + d, z), (0, -1, 0), (-1, 0, 0), d))):
        fasad(S, P, U, n, W, F, fh, bw, ww, wh, .28, wall, frame, okno, lambda f, k, s=s: lit(s, f, k), rng, z0=.6)
        P = Vector(P); U = Vector(U); Z = Vector((0, 0, 1)); S.face([P, P + U * W, P + U * W + Z * .6, P + Z * .6], frame)
    T = z + H; S.face([(x0, y0, T), (x0 + w, y0, T), (x0 + w, y0 + d, T), (x0, y0 + d, T)], roof); p = .35
    for c, q in (((x, y0 + p / 2, T + .45), (w + .3, p, .9)), ((x, y0 + d - p / 2, T + .45), (w + .3, p, .9)), ((x0 + p / 2, y, T + .45), (p, d, .9)), ((x0 + w - p / 2, y, T + .45), (p, d, .9))): S.box(c, q, frame)
    if roofstuff:
        met = metal or frame
        for _ in range(rng.randint(2, 4)):
            a, b = x + rng.uniform(-.33, .33) * w, y + rng.uniform(-.33, .33) * d; k = rng.random()
            if k < .5: S.box((a, b, T + .7), (rng.uniform(1.2, 2.6), rng.uniform(1.2, 2.2), 1.4), met)
            elif k < .8: S.cyl((a, b, T + .9), .35, 1.8, met, 10)
            else:
                S.cyl((a, b, T + 3.1), 1.5, 2.8, roof, 18); S.cyl((a, b, T + 5), 1.65, 1., met, 18, r2=.05)
                for sx in (-1, 1):
                    for sy in (-1, 1): S.box((a + sx, b + sy, T + .9), (.16, .16, 1.8), met)
        S.cyl((x + .2 * w, y + .2 * d, T + 2.5), .05, 5, met, 6)
        for q in range(3): S.box((x + .2 * w, y + .2 * d, T + 3.4 + q * .55), (1.8 - q * .4, .05, .05), met)
    return T


# ---------- мелочи ----------
def derevo(x, y, h, m, trunk, rng, z=0., tonko=False):
    """Дерево как на макетах: проволочный ствол и поролоновая крона."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6 if tonko else 4, radius=1, location=(x, y, z + h * .64)); o = bpy.context.object; bpy.ops.object.shade_smooth()
    o.scale = (h * .3, h * .3, h * .38); o.rotation_euler = (0, 0, rng.uniform(0, 6)); o.data.materials.append(m)
    t = bpy.data.textures.get('krona') or bpy.data.textures.new('krona', 'CLOUDS'); t.noise_scale = .34; t.noise_depth = 4
    d = o.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = .75; d.texture_coords = 'GLOBAL'
    if tonko:
        t.noise_scale = 1.1; d.strength = .95
        for nm, sc, st in (('k2', .34, .5), ('k3', .1, .22)):
            u = bpy.data.textures.get(nm) or bpy.data.textures.new(nm, 'CLOUDS'); u.noise_scale = sc; u.noise_depth = 2; e = o.modifiers.new(nm, 'DISPLACE'); e.texture = u; e.strength = st; e.texture_coords = 'GLOBAL'
    bpy.ops.mesh.primitive_cylinder_add(radius=h * .022, depth=h * .5, vertices=8, location=(x, y, z + h * .25)); bpy.context.object.data.materials.append(trunk)


def mashina(S, x, y, rot, body, glass, tyre, lamp=None, tail=None):
    R = Matrix.Rotation(rot, 3, 'Z'); C = Vector((x, y, 0))
    def b(c, d, m): S.box(C + R @ Vector(c), d, m, rot)
    b((0, 0, .62), (4.3, 1.75, .6), body); b((-.15, 0, 1.15), (2.2, 1.5, .5), glass); b((-.15, 0, 1.43), (2.05, 1.45, .08), body)
    for sx in (-1.35, 1.35):
        for sy in (-.8, .8):
            q = C + R @ Vector((sx, sy, .34)); S.cyl(q, .34, .22, tyre, 14, axis='Y' if abs(math.cos(rot)) > .7 else 'X')
    for sy in (-.6, .6):
        if lamp: b((2.16, sy, .68), (.05, .34, .18), lamp)
        if tail: b((-2.16, sy, .72), (.05, .34, .14), tail)


def slit(name, kuski, m, vox=.012, sm=8):
    """Одежда и тело: цепочки шаров сливаются в одну форму. kuski = [[(x,y,z,r), ...], ...]"""
    import bmesh
    bm = bmesh.new()
    for c in kuski:
        for a, b in zip(c, c[1:]) if len(c) > 1 else [(c[0], c[0])]:
            L = (Vector(a[:3]) - Vector(b[:3])).length; n = max(1, int(L / (min(a[3], b[3]) * .25)))
            for k in range(n + 1):
                t = k / n; p = Vector(a[:3]).lerp(Vector(b[:3]), t); r = a[3] + (b[3] - a[3]) * t
                bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation(p))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox; r.use_smooth_shade = True
    s = o.modifiers.new('s', 'SMOOTH'); s.iterations = sm; s.factor = .5; o.data.materials.append(m); return o

def truba(pts, r, m, name='provod'):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; s = c.splines.new('NURBS'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_endpoint_u = True; s.order_u = 3; o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); c.materials.append(m); return o


def chelovek(x, y, rot, M, z=0., h=1.76, kanistra=None, ruka=None, palto=False):
    """Стоящая фигурка без черт лица. M — материалы: kurtka, shtany, kozha, shapka, boty."""
    k = h / 1.76; R = Matrix.Rotation(rot, 3, 'Z'); C = Vector((x, y, z))
    def q(a, b, c, r): p = C + R @ Vector((a * k, b * k, c * k)); return (p.x, p.y, p.z, r * k)
    v = .011 * k
    if palto: slit('palto', [[q(0, 0, .52, .20), q(0, 0, .95, .175), q(0, 0, 1.3, .15), q(0, 0, 1.45, .10)], [q(0, -.12, 1.40, .09), q(0, -.185, 1.12, .075), q(.06, -.17, .9, .06)], [q(0, .12, 1.40, .09), q(0, .185, 1.12, .075), q(.06, .17, .9, .06)], [q(-.02, -.06, 1.5, .05), q(-.02, .06, 1.5, .05)]], M[0], v, 14)
    else: slit('kurtka', [[q(0, 0, .88, .15), q(0, 0, 1.15, .155), q(0, 0, 1.36, .13)], [q(0, -.16, 1.40, .075), q(0, .16, 1.40, .075)],
                    [q(0, -.21, 1.38, .07), q(.0, -.27, 1.12, .056), q(.04, -.27, .88, .045)], ([q(0, .21, 1.38, .07), q(.03, .27, 1.12, .056), q(.1, .26, .89, .045)] if not ruka else [q(0, .21, 1.38, .07), q(.16, .25, 1.18, .056), q(.38, .2, 1.24, .045)])], M[0], v, 6)
    slit('shtany', [[q(0, -.08, .84, .105), q(.01, -.1, .48, .075), q(-.01, -.11, .1, .06)], [q(0, .08, .84, .105), q(.02, .1, .48, .075), q(.01, .11, .1, .06)]], M[1], v, 6)
    slit('boty', [[q(-.01, -.11, .05, .05), q(.12, -.12, .04, .045)], [q(.01, .11, .05, .05), q(.14, .12, .04, .045)]], M[4], .009 * k, 4)
    slit('golova', [[q(.01, 0, 1.46, .055), q(.02, 0, 1.54, .055)], [q(.0, 0, 1.655, .095), q(.02, 0, 1.63, .088)], [q(.05, 0, 1.575, .055)], [q(.108, 0, 1.63, .018)]], M[2], .007 * k, 5)
    slit('shapka', [[q(-.01, 0, 1.69, .1), q(.0, 0, 1.72, .09)], [q(0, 0, 1.79, .025)]], M[3], .007 * k, 4)
    if not palto: slit('kisti', [[q(.05, -.27, .82, .04)], [q(.11, .26, .83, .04) if not ruka else q(.44, .19, 1.25, .04)]], M[2], .007 * k, 4)
    if kanistra:
        S = Set(); p = C + R @ Vector((.05 * k, -.29 * k, .52 * k)); S.box(p, (.36 * k, .16 * k, .46 * k), kanistra, rot); S.box(p + Vector((0, 0, .27 * k)), (.2 * k, .035 * k, .03 * k), kanistra, rot)
        for s in (-.09, .09): S.box(p + R @ Vector((s * k, 0, .245 * k)), (.03 * k, .035 * k, .05 * k), kanistra, rot)
        bevel(S.build('kanistra'), .02 * k, 2)


# ---------- сцена ----------
def kamera(loc, look, lens=50, focus=None, fstop=None, scale=1.):
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens; c.clip_end = 30000; c.clip_start = .01
    if focus is not None:
        c.dof.use_dof = True; c.dof.aperture_fstop = fstop or 2.8; c.dof.focus_distance = (Vector(focus) - Vector(loc)).length if not isinstance(focus, (int, float)) else focus; c.dof.aperture_blades = 7
    bpy.context.scene.camera = o; return o


def svet(tip, loc, sila, col=(1, 1, 1), size=1., look=None, size_y=None, spot=45, blend=.5):
    l = bpy.data.lights.new(tip, tip); l.energy = sila; l.color = col; o = bpy.data.objects.new('L', l); bpy.context.scene.collection.objects.link(o); o.location = loc
    if tip == 'AREA':
        l.size = size
        if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
    elif tip == 'SUN': l.angle = size
    else: l.shadow_soft_size = size
    if tip == 'SPOT': l.spot_size = math.radians(spot); l.spot_blend = blend
    if look is not None: o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def mir(col=(.01, .013, .02), sila=1., img=None, rot=0.):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; b = nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground')
    b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = sila
    return w


def tuman(box, plot, col=(.7, .8, 1), aniso=.4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=box[0]); o = bpy.context.object; o.scale = box[1]
    m = bpy.data.materials.new('tuman'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    v = nt.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = plot; v.inputs['Color'].default_value = (*col, 1); v.inputs['Anisotropy'].default_value = aniso
    nt.links.new(v.outputs[0], nt.nodes['Material Output'].inputs['Volume']); o.data.materials.append(m); return o


def render(out, w=1920, h=1080, spp=200, look='AgX - Medium High Contrast', exp=0., glare=.35, thr=1.2):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.render.resolution_x = w; s.render.resolution_y = h; s.render.filepath = out
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    c = s.cycles; c.device = 'GPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .015; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 8; c.sample_clamp_indirect = 8; c.use_light_tree = True; c.volume_bounces = 1; s.render.use_persistent_data = False
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exp; s.render.image_settings.file_format = 'PNG'
    if glare:
        g = bpy.data.node_groups.new('post', 'CompositorNodeTree'); s.compositing_node_group = g; g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
        r = g.nodes.new('CompositorNodeRLayers'); q = g.nodes.new('CompositorNodeGlare'); o = g.nodes.new('NodeGroupOutput')
        for k, v in (('Type', 'Bloom'), ('Quality', 'High'), ('Threshold', thr), ('Strength', glare), ('Size', .55)):
            try: q.inputs[k].default_value = v
            except Exception as e: print('glare', k, e)
        g.links.new(r.outputs['Image'], q.inputs['Image']); g.links.new(q.outputs[0], o.inputs[0])
    if os.environ.get('ZAMER'): return zamer(out)
    bpy.ops.render.render(write_still=True); print('GOTOVO', out)


def zamer(out):
    """Сколько секунд уходит на один кадр движения. Камера едет, сцена в памяти; первый кадр не считаем: он собирает сцену."""
    import time
    s = bpy.context.scene; c = s.cycles; k = s.camera; s.render.use_persistent_data = True; s.render.compositor_device = 'GPU'; x0 = k.location.copy(); d = s.camera.matrix_world.to_quaternion() @ Vector((1, 0, 0))
    for name, eng, spp, thr in (('cycles64', 'CYCLES', 64, .04), ('cycles24', 'CYCLES', 24, .08), ('eevee32', 'BLENDER_EEVEE', 32, 0)):
        s.render.engine = eng; T = []
        if eng == 'CYCLES': c.samples = spp; c.adaptive_threshold = thr; c.denoiser = 'OPTIX'
        else: s.eevee.taa_render_samples = spp; s.eevee.use_raytracing = True
        for i in range(4):
            k.location = x0 + d * (.004 * i * max(1, x0.length * .05)); s.render.filepath = out[:-4] + f'_{name}_{i}.png'; t = time.time(); bpy.ops.render.render(write_still=True); T.append(time.time() - t)
        print(f'ZAMER {name}: perviy {T[0]:.1f}, dalshe {sum(T[1:]) / 3:.2f} s/kadr', flush=True)
