"""Земля ночью. Вид: kino (с орбиты, как снимают с МКС) | rentgen (глобус-макет, светятся только жилы сети).
blender -b -P planeta.py -- вид выход.png качество папка_с_картами [svet=1|0|0.5]
svet: 1 — всё горит, 0 — всё погасло, 0.5 — гаснет волной с востока на запад."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
VID, OUT, Q, KART = ARG[0], ARG[1], float(ARG[2]), ARG[3]; SV = float(ARG[4]) if len(ARG) > 4 else 1.
reset(); sc = bpy.context.scene


def v3(lat, lon, r=1.):
    la, lo = math.radians(lat), math.radians(lon); return Vector((r * math.cos(la) * math.cos(lo), r * math.cos(la) * math.sin(lo), r * math.sin(la)))


def shar(name, r, nx=720, ny=360):
    """Шар с развёрткой широта-долгота: u = (долгота+180)/360, v = (широта+90)/180."""
    V, F, UV = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            V.append(tuple(v3(-90 + 180 * j / ny, -180 + 360 * i / nx, r)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; F.append((a, a + 1, a + nx + 2, a + nx + 1)); UV += [(i / nx, j / ny), ((i + 1) / nx, j / ny), ((i + 1) / nx, (j + 1) / ny), (i / nx, (j + 1) / ny)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', [c for q in UV for c in q])
    me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


def node(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items():
        if k in n.inputs: n.inputs[k].default_value = v
        else: setattr(n, k, v)
    return n


def karta(nt, f):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(KART, f)); t.image.colorspace_settings.name = 'Non-Color'; t.interpolation = 'Cubic'; return t


def volna(nt, L, val):
    """Множитель света: 1 — горит. При svet=0.5 граница темноты проходит по долготе -40°: восточнее уже темно."""
    if SV >= 1 or SV <= 0: c = node(nt, 'ShaderNodeValue'); c.outputs[0].default_value = max(0, SV); return c.outputs[0]
    g = node(nt, 'ShaderNodeNewGeometry'); s = node(nt, 'ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], s.inputs[0])
    a = node(nt, 'ShaderNodeMath', operation='ARCTAN2'); L.new(s.outputs[1], a.inputs[0]); L.new(s.outputs[0], a.inputs[1])
    m = node(nt, 'ShaderNodeMapRange'); m.inputs['From Min'].default_value = math.radians(-44); m.inputs['From Max'].default_value = math.radians(-36)
    m.inputs['To Min'].default_value = 1; m.inputs['To Max'].default_value = 0; L.new(a.outputs[0], m.inputs['Value']); return m.outputs[0]


Z = shar('zemlya', 1.); m = bpy.data.materials.new('zemlya'); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N['Principled BSDF']; Z.data.materials.append(m)
if VID == 'kino':
    t = karta(nt, 'ogni.png')
    # облака: шум в координатах объекта, лунный свет на них еле виден, огни под ними тускнеют
    tc = node(nt, 'ShaderNodeTexCoord'); nz = node(nt, 'ShaderNodeTexNoise', Scale=3.2, Detail=12., Roughness=.62); L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ob = node(nt, 'ShaderNodeMapRange'); ob.inputs['From Min'].default_value = .5; ob.inputs['From Max'].default_value = .72; L.new(nz.outputs[0], ob.inputs['Value'])
    base = node(nt, 'ShaderNodeMix', data_type='RGBA'); base.inputs['A'].default_value = (.004, .008, .016, 1); base.inputs['B'].default_value = (.20, .22, .26, 1); L.new(ob.outputs[0], base.inputs['Factor']); L.new(base.outputs['Result'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .55; b.inputs['Specular IOR Level'].default_value = .25
    ramp = node(nt, 'ShaderNodeValToRGB'); e = ramp.color_ramp.elements; e[0].color = (1, .30, .04, 1); e[1].color = (1, .93, .80, 1); e.new(.4).color = (1, .52, .16, 1); e.new(.78).color = (1, .78, .48, 1)
    L.new(t.outputs['Color'], ramp.inputs[0]); L.new(ramp.outputs[0], b.inputs['Emission Color'])
    pw = node(nt, 'ShaderNodeMath', operation='POWER'); pw.inputs[1].default_value = 1.9; L.new(t.outputs['Color'], pw.inputs[0])
    obl = node(nt, 'ShaderNodeMath', operation='MULTIPLY_ADD'); obl.inputs[1].default_value = -.7; obl.inputs[2].default_value = 1.; L.new(ob.outputs[0], obl.inputs[0])
    k1 = node(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(pw.outputs[0], k1.inputs[0]); L.new(obl.outputs[0], k1.inputs[1])
    k2 = node(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(k1.outputs[0], k2.inputs[0]); L.new(volna(nt, L, None), k2.inputs[1])
    k3 = node(nt, 'ShaderNodeMath', operation='MULTIPLY'); k3.inputs[1].default_value = 7.; L.new(k2.outputs[0], k3.inputs[0]); L.new(k3.outputs[0], b.inputs['Emission Strength'])
    # атмосфера: оболочка с рассеянием, свечение у края (солнце за планетой) и слабый зелёный ночной свет
    A = shar('atmo', 1.022, 360, 180); ma = bpy.data.materials.new('atmo'); ma.use_nodes = True; na = ma.node_tree; na.nodes.remove(na.nodes['Principled BSDF'])
    pv = node(na, 'ShaderNodeVolumePrincipled'); pv.inputs['Color'].default_value = (.22, .5, 1., 1); pv.inputs['Anisotropy'].default_value = .7
    pv.inputs['Emission Color'].default_value = (.2, 1., .5, 1)
    gq = node(na, 'ShaderNodeNewGeometry'); ln = node(na, 'ShaderNodeVectorMath', operation='LENGTH'); na.links.new(gq.outputs['Position'], ln.inputs[0])
    hh = node(na, 'ShaderNodeMath', operation='MULTIPLY_ADD'); hh.inputs[1].default_value = -1 / .0045; hh.inputs[2].default_value = 1 / .0045; na.links.new(ln.outputs['Value'], hh.inputs[0])
    ex = node(na, 'ShaderNodeMath', operation='EXPONENT'); na.links.new(hh.outputs[0], ex.inputs[0])
    dn = node(na, 'ShaderNodeMath', operation='MULTIPLY'); dn.inputs[1].default_value = 30.; na.links.new(ex.outputs[0], dn.inputs[0]); na.links.new(dn.outputs[0], pv.inputs['Density'])
    em = node(na, 'ShaderNodeMath', operation='MULTIPLY'); em.inputs[1].default_value = .06; na.links.new(ex.outputs[0], em.inputs[0]); na.links.new(em.outputs[0], pv.inputs['Emission Strength'])
    na.links.new(pv.outputs[0], na.nodes['Material Output'].inputs['Volume']); A.data.materials.append(ma)
    # солнце за краем Земли, справа сверху
    cam_p = v3(16, -93, 1.95); cel = v3(43, -86, 1.)
    sun = svet('SUN', (0, 0, 0), 5., (1, .93, .84), math.radians(.6))
    sv = v3(10, 40); sun.rotation_euler = (-sv).to_track_quat('-Z', 'Y').to_euler()
    # звёзды
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nw = w.node_tree; bg = nw.nodes['Background']
    tcw = node(nw, 'ShaderNodeTexCoord'); vo = node(nw, 'ShaderNodeTexVoronoi', Scale=380.); nw.links.new(tcw.outputs['Generated'], vo.inputs['Vector'])
    st = node(nw, 'ShaderNodeMapRange'); st.inputs['From Min'].default_value = .055; st.inputs['From Max'].default_value = .0; nw.links.new(vo.outputs['Distance'], st.inputs['Value'])
    sp = node(nw, 'ShaderNodeSeparateColor'); nw.links.new(vo.outputs['Color'], sp.inputs[0]); jj = node(nw, 'ShaderNodeMath', operation='POWER'); jj.inputs[1].default_value = 6.; nw.links.new(sp.outputs[0], jj.inputs[0])
    mm = node(nw, 'ShaderNodeMath', operation='MULTIPLY'); nw.links.new(st.outputs[0], mm.inputs[0]); nw.links.new(jj.outputs[0], mm.inputs[1])
    m2 = node(nw, 'ShaderNodeMath', operation='MULTIPLY'); m2.inputs[1].default_value = 1.6; nw.links.new(mm.outputs[0], m2.inputs[0]); nw.links.new(m2.outputs[0], bg.inputs['Strength'])
    bg.inputs['Color'].default_value = (.85, .9, 1, 1)
    kamera(tuple(cam_p), tuple(cel), 24)
    w_ = int(1920 * Q); render(OUT, w_, int(w_ * 9 / 16), spp=int(256 * Q) if Q < 1 else 256, exp=.2, glare=.3, thr=1.6)
else:
    # глобус-макет: матовый гипс, светятся только линии сети и города
    t = karta(nt, 'zhily.png'); o2 = karta(nt, 'ogni.png'); b.inputs['Roughness'].default_value = .8
    tc = node(nt, 'ShaderNodeTexCoord'); nz = node(nt, 'ShaderNodeTexNoise', Scale=60., Detail=6.); L.new(tc.outputs['Object'], nz.inputs['Vector'])
    bp = node(nt, 'ShaderNodeBump', Strength=.1, Distance=.002); L.new(nz.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal'])
    b.inputs['Emission Color'].default_value = (1, .50, .12, 1)
    tk = node(nt, 'ShaderNodeMapRange'); tk.inputs['From Min'].default_value = .2; tk.inputs['From Max'].default_value = .5; L.new(o2.outputs['Color'], tk.inputs['Value'])   # огни -> чёткие точки
    mx = node(nt, 'ShaderNodeMath', operation='MAXIMUM'); L.new(t.outputs['Color'], mx.inputs[0]); L.new(tk.outputs[0], mx.inputs[1])
    pw = node(nt, 'ShaderNodeMath', operation='POWER'); pw.inputs[1].default_value = 1.3; L.new(mx.outputs[0], pw.inputs[0])
    k2 = node(nt, 'ShaderNodeMath', operation='MULTIPLY'); L.new(pw.outputs[0], k2.inputs[0]); L.new(volna(nt, L, None), k2.inputs[1])
    k3 = node(nt, 'ShaderNodeMath', operation='MULTIPLY'); k3.inputs[1].default_value = 7.; L.new(k2.outputs[0], k3.inputs[0]); L.new(k3.outputs[0], b.inputs['Emission Strength'])
    dk = node(nt, 'ShaderNodeMix', data_type='RGBA'); dk.inputs['A'].default_value = (.13, .15, .19, 1); dk.inputs['B'].default_value = (.06, .065, .075, 1); L.new(mx.outputs[0], dk.inputs['Factor']); L.new(dk.outputs['Result'], b.inputs['Base Color'])
    Z.rotation_euler = (0, 0, 0)
    # студия: синий фон-градиент, мягкий верхний свет, холодный контур
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nw = w.node_tree; bg = nw.nodes['Background']
    tcw = node(nw, 'ShaderNodeTexCoord'); sx = node(nw, 'ShaderNodeSeparateXYZ'); nw.links.new(tcw.outputs['Generated'], sx.inputs[0])
    gr = node(nw, 'ShaderNodeMapRange'); gr.inputs['From Min'].default_value = -.6; gr.inputs['From Max'].default_value = .9; nw.links.new(sx.outputs[2], gr.inputs['Value'])
    cr = node(nw, 'ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].color = (.012, .018, .034, 1); e[1].color = (.07, .10, .17, 1); nw.links.new(gr.outputs[0], cr.inputs[0]); nw.links.new(cr.outputs[0], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 1.
    cam_p = v3(36, 6, 6.)
    svet('AREA', tuple(v3(62, -50, 8.)), 420, (.78, .86, 1.), 4., look=(0, 0, 0)); svet('AREA', tuple(v3(5, 95, 6.)), 600, (.42, .58, 1.), 3., look=(0, 0, 0))
    svet('AREA', tuple(v3(-30, 6, 8.)), 30, (.6, .7, 1.), 6., look=(0, 0, 0))
    k = kamera(tuple(cam_p), (0, .05, -.02), 46)
    w_ = int(1920 * Q); render(OUT, w_, int(w_ * 9 / 16), spp=int(160 * Q) if Q < 1 else 160, exp=.1, glare=.6, thr=.8)
