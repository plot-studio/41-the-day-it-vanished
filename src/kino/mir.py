"""Единый мир канала для Blender 5.2: свет, воздух, износ, окна, лужи, экспозиция.

    import mir; mir.vsyo('utro', azimut=0, steklo=['steklo'], zemlya=['asfalt'])
Все сцены всех роликов проходят через эти функции. Своих цветов, света и дымки в сценах не заводить: так держится один стиль.

Это заготовка, а не образец. Дневная часть запускалась на Blender 5.2.2 LTS, Cycles, на одной улице из простых форм, потом код
вычищен. Ночь, подземка, орбита, космос и лужи по точкам дописаны и не запускались. EEVEE, модели с текстурами, анимация
не проверены. Запусти, проверь, улучши.
"""
import bpy, json, math, os, sys, tempfile
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uzly import Uzly

VID = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vid.json'), encoding='utf-8'))
SVET, KAM, PL = VID['svet'], VID['kamera'], VID['plyonka']                                              # числа вида живут в vid.json; зерно, ореол и стекло — в plyonka.py


def _drevo(m):
    if m.node_tree is None: m.use_nodes = True
    return m.node_tree


def napravlenie(azimut, vysota):
    """Куда смотреть, чтобы увидеть солнце. Азимут 0 — вдоль +Y, 90 — вдоль +X."""
    a, h = math.radians(azimut), math.radians(vysota); return Vector((math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), math.sin(h)))


# ---------- свет ----------
def nebo(svet='utro', azimut=0., vysota=None, sila=1., hdri=None, povorot=0.):
    """Настоящее небо и солнце по физике: отношение солнца к тени верное само, руками его не подбирать.
    hdri — путь к карте неба Poly Haven: тогда солнце уже на ней, а povorot крутит её вокруг вертикали.
    Ночь и подземка: вместо неба — тёмный цвет, светят твои лампы. Орбита и космос: чёрное небо, лампа-солнце, hdri — карта звёзд."""
    P = SVET[svet]; sc = bpy.context.scene; w = bpy.data.worlds.new('kino_nebo'); sc.world = w; t = _drevo(w); t.nodes.clear(); u = Uzly(t); vysota = P.get('vysota', 0.) if vysota is None else vysota
    for o in [o for o in sc.objects if o.name.startswith('kino_solnce')]: bpy.data.objects.remove(o)
    if P.get('solnce_vt'):
        l = bpy.data.lights.new('kino_solnce', 'SUN'); l.energy = P['solnce_vt']; l.angle = math.radians(.53); o = bpy.data.objects.new('kino_solnce', l); sc.collection.objects.link(o); o.rotation_euler = napravlenie(azimut, vysota).to_track_quat('Z', 'Y').to_euler()
        if hdri: sila = P['zvyozdy'] * 2 ** -P['ekspoziciya']                                           # звёзды видны на экране, хотя рядом с солнцем их не снять: условность
    if 'nebo_cvet' in P and not hdri: z = u.xyz(u.n('ShaderNodeTexCoord').outputs['Generated'])[2]; cv = u.smes(u.plavno(z, -.02, .35), P['nebo_cvet'][0], P['nebo_cvet'][1])
    elif hdri:
        k = u.n('ShaderNodeTexCoord'); r = u.n('ShaderNodeMapping', {0: k.outputs['Generated']}); r.inputs['Rotation'].default_value = (0, 0, math.radians(povorot))
        e = u.n('ShaderNodeTexEnvironment', {0: r.outputs[0]}); e.image = bpy.data.images.load(hdri, check_existing=True); cv = e.outputs[0]
    else:
        e = u.n('ShaderNodeTexSky', sky_type='MULTIPLE_SCATTERING', sun_disc=True, sun_elevation=math.radians(vysota), sun_rotation=math.radians(azimut), aerosol_density=P['aerozol'], altitude=30.); cv = e.outputs[0]
    b = u.n('ShaderNodeBackground', {0: cv, 1: sila}); u.L.new(b.outputs[0], u.n('ShaderNodeOutputWorld').inputs[0])
    sc['kino_svet'] = svet; sc['kino_solnce'] = tuple(napravlenie(azimut, vysota)); return w


def panorama(shirina=128):
    """Снимок неба во все стороны: массив высота × ширина × 3 в линейном свете. Верхняя строка — зенит."""
    sc = bpy.context.scene; s = bpy.data.scenes.new('kino_zamer'); s.world = sc.world; c = bpy.data.cameras.new('kino_zamer'); o = bpy.data.objects.new('kino_zamer', c); s.collection.objects.link(o); s.camera = o
    c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; o.rotation_euler = (math.pi / 2, 0, 0); s.render.engine = 'CYCLES'; s.cycles.samples = 4; s.cycles.use_denoising = False
    s.render.resolution_x, s.render.resolution_y = shirina, shirina // 2; s.render.image_settings.file_format = 'OPEN_EXR'; f = os.path.join(tempfile.gettempdir(), f'kino_nebo_{os.getpid()}.exr'); s.render.filepath = f
    bpy.ops.render.render(write_still=True, scene=s.name); im = bpy.data.images.load(f); im.colorspace_settings.name = 'Linear Rec.709'; a = np.array(im.pixels[:], np.float32).reshape(shirina // 2, shirina, -1)[::-1, :, :3].copy()
    bpy.data.images.remove(im); bpy.data.scenes.remove(s); bpy.data.objects.remove(o); bpy.data.cameras.remove(c); os.remove(f); return a


# ---------- воздух ----------
def _gruppa_vozduha(polrastvor, vysota_sloya):
    """Воздушная перспектива: дальнее светлеет до цвета неба у горизонта, ярче и теплее — в сторону солнца. Без шума и долгого счёта."""
    imya = 'kino_vozduh'; g = bpy.data.node_groups.get(imya)
    if g: return g
    a = panorama(); H, W, _ = a.shape; S = Vector(bpy.context.scene.get('kino_solnce', (0, 1, .2))); az0 = math.atan2(S.x, S.y)
    poyas = a[int(H * .5 - H * 7 / 180):int(H * .5 - H * 1 / 180)].mean(0); az = (np.arange(W) + .5) / W * 2 * math.pi - math.pi                    # полоса 1–7° над горизонтом; середина снимка смотрит на +Y
    raz = np.degrees(np.abs((az - az0 + math.pi) % (2 * math.pi) - math.pi)); g = bpy.data.node_groups.new(imya, 'ShaderNodeTree')
    for n, t in (('Shader', 'NodeSocketShader'), ('Alpha', 'NodeSocketFloat')): q = g.interface.new_socket(n, in_out='INPUT', socket_type=t)
    q.default_value = 1.; g.interface.new_socket('Shader', in_out='OUTPUT', socket_type='NodeSocketShader'); u = Uzly(g); vh = u.n('NodeGroupInput'); vy = u.n('NodeGroupOutput')
    geo = u.n('ShaderNodeNewGeometry'); lp = u.n('ShaderNodeLightPath'); cam = u.n('ShaderNodeCameraData'); P, I = geo.outputs['Position'], geo.outputs['Incoming']
    d = u.m('ADD', u.m('MULTIPLY', cam.outputs['View Distance'], lp.outputs['Is Camera Ray']), u.m('MULTIPLY', lp.outputs['Ray Length'], u.m('SUBTRACT', 1., lp.outputs['Is Camera Ray'])))
    zp = u.xyz(P)[2]; iz = u.xyz(I)[2]; dz = u.m('MULTIPLY', iz, d); zo = u.m('ADD', zp, dz); h = float(vysota_sloya)                                # воздух гуще у земли: среднее по лучу считаем точно
    dz2 = u.m('ADD', dz, u.m('MULTIPLY', u.m('LESS_THAN', u.m('ABSOLUTE', dz), .05), .1)); e = lambda z: u.m('EXPONENT', u.m('DIVIDE', u.m('MULTIPLY', z, -1.), h))
    gust = u.m('ABSOLUTE', u.m('DIVIDE', u.m('SUBTRACT', e(zp), e(u.m('ADD', zp, dz2))), u.m('DIVIDE', dz2, h)))
    dolya = u.m('SUBTRACT', 1., u.m('EXPONENT', u.m('MULTIPLY', u.m('MULTIPLY', d, gust), -math.log(2) / polrastvor)))
    nx, ny, _ = u.xyz(I); gor = u.v('NORMALIZE', u.vec(u.m('MULTIPLY', nx, -1.), u.m('MULTIPLY', ny, -1.), 0.)); L = Vector((S.x, S.y, 0)); L = L.normalized() if L.length > 1e-4 else Vector((0, 1, 0))
    cos = u.v('DOT_PRODUCT', gor, tuple(L)); r = u.n('ShaderNodeValToRGB'); u.L.new(u.m('ADD', u.m('MULTIPLY', cos, .5), .5), r.inputs[0]); el = r.color_ramp.elements
    sred = float(np.median(poyas @ np.array([.2126, .7152, .0722]))); tochki = []; yark = 1e-6                                                              # у самого солнца воздух ярче не больше чем в 2,5 раза: улица в тени домов
    for gr in (180, 120, 90, 60, 40, 25, 14, 6, 0): k = np.argsort(np.abs(raz - gr))[:6]; c = poyas[k].mean(0); c = c * min(1., 2.5 * sred / max(1e-6, float(c @ np.array([.2126, .7152, .0722])))); yark = max(yark, float(c.max())); tochki.append([.5 + .5 * math.cos(math.radians(gr)), c])
    tochki = [(p, c / yark) for p, c in tochki]
    el[0].position, el[1].position = tochki[0][0], tochki[-1][0]; el[0].color, el[1].color = (*tochki[0][1], 1), (*tochki[-1][1], 1)
    for p, c in tochki[1:-1]: q = el.new(p); q.color = (*c, 1)
    vid = u.m('MAXIMUM', lp.outputs['Is Camera Ray'], u.m('MAXIMUM', lp.outputs['Is Glossy Ray'], lp.outputs['Is Transmission Ray'])); f = u.m('MULTIPLY', u.m('MULTIPLY', dolya, vid), vh.outputs['Alpha'], predel=True)
    em = u.n('ShaderNodeEmission', {0: r.outputs[0], 1: yark}); mx = u.n('ShaderNodeMixShader', {0: f}); u.L.new(vh.outputs['Shader'], mx.inputs[1]); u.L.new(em.outputs[0], mx.inputs[2]); u.L.new(mx.outputs[0], vy.inputs[0]); return g


def vozduh(polrastvor=None, vysota_sloya=160.):
    """Надеть воздух на все материалы сцены. polrastvor — где предмет наполовину растворяется, м."""
    svet = bpy.context.scene.get('kino_svet', 'utro'); g = _gruppa_vozduha(polrastvor or SVET[svet]['polrastvor'], vysota_sloya)
    for m in bpy.data.materials:
        if m.is_grease_pencil or m.get('kino_bez_vozduha') or m.get('kino_vozduh'): continue
        t = _drevo(m); out = t.get_output_node('ALL') if hasattr(t, 'get_output_node') else next((n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'), None)
        if not out or not out.inputs['Surface'].is_linked: continue
        L = out.inputs['Surface'].links[0]; sh = L.from_node; k = t.nodes.new('ShaderNodeGroup'); k.node_tree = g; k.name = 'kino_vozduh'
        prozr = next((n for n in t.nodes if n.type == 'BSDF_TRANSPARENT'), None); al = None
        if sh.type == 'MIX_SHADER' and prozr:                                                             # листья и решётки: воздух только там, где есть предмет
            i = 2 if sh.inputs[1].is_linked and sh.inputs[1].links[0].from_node == prozr else 1; q = sh.inputs[i]
            if q.is_linked: a = q.links[0].from_socket; t.links.new(a, k.inputs[0]); t.links.new(k.outputs[0], q)
        else:
            if sh.type == 'BSDF_PRINCIPLED': al = sh.inputs['Alpha']
            t.links.new(L.from_socket, k.inputs[0]); t.links.new(k.outputs[0], out.inputs['Surface'])
            if al is not None: t.links.new(al.links[0].from_socket, k.inputs['Alpha']) if al.is_linked else setattr(k.inputs['Alpha'], 'default_value', al.default_value)
        svetitsya = any(n.type in ('EMISSION',) or (n.type == 'BSDF_PRINCIPLED' and (n.inputs['Emission Strength'].is_linked or n.inputs['Emission Strength'].default_value > 0)) for n in t.nodes)
        if hasattr(m, 'cycles') and not svetitsya: m.cycles.emission_sampling = 'NONE'                      # иначе Cycles сочтёт лампой каждую стену
        m['kino_vozduh'] = 1


# ---------- износ: одна грязь на весь мир ----------
def _gruppa_iznosa():
    imya = 'kino_iznos'; g = bpy.data.node_groups.get(imya)
    if g: return g
    g = bpy.data.node_groups.new(imya, 'ShaderNodeTree'); I = g.interface
    for n, t, d in (('Color', 'NodeSocketColor', (.5, .5, .5, 1)), ('Roughness', 'NodeSocketFloat', .6), ('Normal', 'NodeSocketVector', None), ('Sila', 'NodeSocketFloat', 1.), ('Pyl', 'NodeSocketFloat', 1.), ('Dvizhetsya', 'NodeSocketFloat', 0.), ('Relief', 'NodeSocketFloat', 1.)):
        q = I.new_socket(n, in_out='INPUT', socket_type=t)
        if d is not None: q.default_value = d
        else: q.hide_value = True
    for n, t in (('Color', 'NodeSocketColor'), ('Roughness', 'NodeSocketFloat'), ('Normal', 'NodeSocketVector')): I.new_socket(n, in_out='OUTPUT', socket_type=t)
    u = Uzly(g); vh = u.n('NodeGroupInput').outputs; vy = u.n('NodeGroupOutput').inputs; geo = u.n('ShaderNodeNewGeometry'); tc = u.n('ShaderNodeTexCoord'); ob = u.n('ShaderNodeObjectInfo'); s = vh['Sila']
    k = u.n('ShaderNodeMix', data_type='VECTOR'); u.put(k.inputs[0], vh['Dvizhetsya']); u.put(k.inputs[4], geo.outputs['Position']); u.put(k.inputs[5], tc.outputs['Object']); p = k.outputs[1]
    x, y, z = u.xyz(p); nz = u.xyz(geo.outputs['True Normal'])[2]; stena = u.plavno(u.m('ABSOLUTE', nz), .5, .15); verh = u.plavno(nz, .55, .9)
    krup = u.shum(p, .22, 5); sred = u.shum(p, 1.7, 6, grub=.62); melk = u.shum(p, 26., 4, grub=.7)
    ton = u.m('MULTIPLY', u.m('ADD', .72, u.m('MULTIPLY', krup, .56)), u.m('ADD', .86, u.m('MULTIPLY', melk, .28)))                                 # крупный и мелкий разброс светлоты
    c = u.na(vh['Color'], u.m('ADD', 1., u.m('MULTIPLY', s, u.m('SUBTRACT', ton, 1.))))
    hs = u.n('ShaderNodeHueSaturation'); r = ob.outputs['Random']; u.put(hs.inputs['Hue'], u.m('ADD', .5, u.m('MULTIPLY', u.m('SUBTRACT', r, .5), .022))); u.put(hs.inputs['Saturation'], u.m('SUBTRACT', 1., u.m('MULTIPLY', s, .16)))
    u.put(hs.inputs['Value'], u.m('ADD', .88, u.m('MULTIPLY', u.m('FRACT', u.m('MULTIPLY', r, 7.13)), .24))); u.put(hs.inputs['Color'], c); c = hs.outputs[0]                       # одинаковых предметов нет: у каждого свой оттенок
    polosy = u.m('MULTIPLY', u.plavno(u.shum(u.vec(u.m('MULTIPLY', x, 5.), u.m('MULTIPLY', y, 5.), u.m('MULTIPLY', z, .16)), 1., 5, grub=.6), .52, .78), u.plavno(krup, .38, .62)); potek = u.m('MULTIPLY', u.m('MULTIPLY', polosy, stena), u.m('MULTIPLY', s, .55))
    pyatna = u.m('MULTIPLY', u.plavno(sred, .56, .72), u.m('MULTIPLY', s, .34)); gryaz = u.na(u.smes(1., c, (.62, .53, .43), 'MULTIPLY'), .5); c = u.smes(u.m('MAXIMUM', potek, pyatna), c, gryaz)
    ao = u.n('ShaderNodeAmbientOcclusion', samples=4); ao.inputs['Distance'].default_value = .45; ug = u.m('MULTIPLY', u.m('POWER', u.m('SUBTRACT', 1., ao.outputs['AO']), 1.3), u.m('MULTIPLY', s, .85), predel=True); c = u.smes(ug, c, u.na(gryaz, .55))        # грязь в углах и стыках
    niz = u.m('MULTIPLY', u.m('MULTIPLY', u.plavno(u.m('ADD', z, u.m('MULTIPLY', sred, .5)), 1.05, .15), stena), u.m('MULTIPLY', s, .5)); c = u.smes(niz, c, u.na(gryaz, .7))                                                                               # брызги понизу стен
    pyl = u.m('MULTIPLY', u.m('MULTIPLY', verh, u.m('ADD', .12, u.m('MULTIPLY', sred, .5))), u.m('MULTIPLY', vh['Pyl'], .55)); c = u.smes(pyl, c, (.36, .33, .285))                                                                                          # пыль лежит на всём, что смотрит вверх
    ro = u.m('ADD', vh['Roughness'], u.m('MULTIPLY', s, u.m('ADD', u.m('MULTIPLY', u.m('SUBTRACT', sred, .5), .42), u.m('MULTIPLY', u.m('MAXIMUM', ug, u.m('MAXIMUM', potek, pyl)), .3))), predel=True)
    b = u.n('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .004; u.put(b.inputs['Height'], u.m('MULTIPLY', u.m('ADD', melk, u.m('MULTIPLY', u.shum(p, 95., 3), .5)), vh['Relief'])); u.L.new(vh['Normal'], b.inputs['Normal'])
    u.put(vy['Color'], c); u.put(vy['Roughness'], ro); u.put(vy['Normal'], b.outputs[0]); return g


def iznos(sila=1., pyl=1., krome=()):
    """Состарить все материалы одной и той же грязью. krome — имена материалов, которые не трогать.
    Предмет, который движется (машина, человек), пометь свойством материала m['kino_dvizhetsya'] = 1: иначе грязь «поплывёт» по нему."""
    g = _gruppa_iznosa()
    for m in bpy.data.materials:
        if m.is_grease_pencil or m.name in krome or m.get('kino_iznos') or m.get('kino_bez_iznosa'): continue
        for b in [n for n in _drevo(m).nodes if n.type == 'BSDF_PRINCIPLED']:
            t = m.node_tree; k = t.nodes.new('ShaderNodeGroup'); k.node_tree = g; k.name = 'kino_iznos'
            for n in ('Base Color', 'Roughness', 'Normal'):
                a, q = b.inputs[n], k.inputs['Color' if n == 'Base Color' else n]
                if a.is_linked: t.links.new(a.links[0].from_socket, q)
                elif n != 'Normal': q.default_value = a.default_value
                t.links.new(k.outputs['Color' if n == 'Base Color' else n], a)
            if not b.inputs['Normal'].is_linked or not k.inputs['Normal'].is_linked: t.links.new(t.nodes.new('ShaderNodeNewGeometry').outputs['Normal'], k.inputs['Normal'])
            k.inputs['Sila'].default_value = m.get('kino_sila', sila); k.inputs['Pyl'].default_value = m.get('kino_pyl', pyl); k.inputs['Dvizhetsya'].default_value = float(m.get('kino_dvizhetsya', 0))
        m['kino_iznos'] = 1


# ---------- окна с комнатами ----------
def okna(m, komnata=(3.2, 3.2, 4.5), gorit=.12, stekla=.6):
    """Плоское стекло превращается в комнаты: стены, пол, потолок, шторы, лампы. Геометрии внутри нет, глубина настоящая.
    komnata — ширина, высота, глубина в метрах; gorit — доля окон с лампой; дом стоит вдоль своих осей X и Y.
    Узел kino_tok в материале — ток в доме: 1 — лампы горят, 0 — погасли. Анимируй его, и квартал гаснет."""
    t = _drevo(m); t.nodes.clear(); u = Uzly(t); tc = u.n('ShaderNodeTexCoord'); geo = u.n('ShaderNodeNewGeometry'); w, h, gl = komnata; n = tc.outputs['Normal']
    vt = u.n('ShaderNodeVectorTransform', vector_type='VECTOR', convert_from='WORLD', convert_to='OBJECT'); u.put(vt.inputs[0], geo.outputs['Incoming']); D = u.v('SCALE', vt.outputs[0], skala=-1.)
    nx, ny, _ = u.xyz(n); po_x = u.m('GREATER_THAN', u.m('ABSOLUTE', nx), .5); rx = u.m('ADD', u.m('MULTIPLY', po_x, gl), u.m('MULTIPLY', u.m('SUBTRACT', 1., po_x), w)); ry = u.m('ADD', u.m('MULTIPLY', po_x, w), u.m('MULTIPLY', u.m('SUBTRACT', 1., po_x), gl)); R = u.vec(rx, ry, h)
    P = u.v('SUBTRACT', tc.outputs['Object'], u.v('SCALE', n, skala=.03))                                                                                             # отсчёт глубины — от стекла внутрь
    cx, cy, cz = u.xyz(u.v('DIVIDE', P, R)); ex, ey, ez = u.xyz(u.v('DIVIDE', D, R))
    def do_steny(c, e, glub):
        """Доля пути до ближайшей стены по одной оси. Вдоль глубины комната начинается у самого стекла."""
        stenka = u.m('ADD', u.m('FLOOR', c), u.m('GREATER_THAN', e, 0.)); obych = u.m('DIVIDE', u.m('SUBTRACT', stenka, c), u.m('ADD', e, 1e-5)); vg = u.m('DIVIDE', 1., u.m('ADD', u.m('ABSOLUTE', e), 1e-5))
        return u.m('ADD', u.m('MULTIPLY', glub, vg), u.m('MULTIPLY', u.m('SUBTRACT', 1., glub), obych))
    ne_x = u.m('SUBTRACT', 1., po_x); tx, ty, tz = do_steny(cx, ex, po_x), do_steny(cy, ey, ne_x), do_steny(cz, ez, 0.); tm = u.m('MINIMUM', tx, u.m('MINIMUM', ty, tz))
    po_z = u.m('GREATER_THAN', tm, u.m('SUBTRACT', tz, 1e-4)); vniz = u.m('LESS_THAN', ez, 0.); tg = u.m('ADD', u.m('MULTIPLY', po_x, tx), u.m('MULTIPLY', ne_x, ty)); zad = u.m('GREATER_THAN', tm, u.m('SUBTRACT', tg, 1e-4))
    vdol = u.m('ADD', u.m('MULTIPLY', po_x, cy), u.m('MULTIPLY', ne_x, cx)); nomer = u.vec(u.m('FLOOR', vdol), u.m('FLOOR', cz), u.m('ADD', u.m('ROUND', u.m('MULTIPLY', nx, 2.)), u.m('MULTIPLY', u.m('ROUND', ny), 5.)))
    ob = u.n('ShaderNodeObjectInfo'); wn = u.n('ShaderNodeTexWhiteNoise', noise_dimensions='4D'); u.put(wn.inputs[0], nomer); u.put(wn.inputs[1], u.m('MULTIPLY', ob.outputs['Random'], 97.)); r1, r2, r3 = u.xyz(wn.outputs['Color']); r0 = wn.outputs['Value']
    sten = u.n('ShaderNodeValToRGB'); e = sten.color_ramp.elements; e[0].color = (.42, .36, .28, 1); e[1].color = (.22, .27, .30, 1)
    for p, c in ((.3, (.5, .47, .42, 1)), (.55, (.33, .2, .14, 1)), (.75, (.3, .33, .24, 1))): e.new(p).color = c
    u.put(sten.inputs[0], r1); hx = u.v('ADD', u.v('DIVIDE', P, R), u.v('SCALE', u.v('DIVIDE', D, R), skala=tm)); qx, qy, qz = u.xyz(hx); vd2 = u.m('FRACT', u.m('ADD', u.m('MULTIPLY', po_x, qy), u.m('MULTIPLY', ne_x, qx))); vz2 = u.m('FRACT', qz)
    shkaf = u.m('MULTIPLY', zad, u.m('MULTIPLY', u.m('LESS_THAN', u.m('ABSOLUTE', u.m('SUBTRACT', vd2, u.m('ADD', .25, u.m('MULTIPLY', r2, .5)))), .17), u.m('LESS_THAN', vz2, u.m('ADD', .3, u.m('MULTIPLY', r3, .4)))))
    cv = u.smes(shkaf, sten.outputs[0], (.07, .05, .035)); cv = u.smes(u.m('MULTIPLY', po_z, vniz), cv, (.12, .075, .045)); cv = u.smes(u.m('MULTIPLY', po_z, u.m('SUBTRACT', 1., vniz)), cv, (.55, .53, .5))
    glub = u.m('MULTIPLY', tm, u.v('LENGTH', D)); dnem = u.m('ADD', .10, u.m('MULTIPLY', .55, u.m('EXPONENT', u.m('MULTIPLY', glub, -.55)))); lampa = u.m('LESS_THAN', r0, gorit)
    v0 = u.m('FRACT', vdol); z0 = u.m('FRACT', cz); shtora = u.m('LESS_THAN', u.m('MINIMUM', v0, u.m('SUBTRACT', 1., v0)), u.m('MULTIPLY', u.plavno(r2, .25, .95), .36)); zhal = u.m('GREATER_THAN', z0, u.m('SUBTRACT', 1.05, u.m('MULTIPLY', u.plavno(r3, .45, 1.), .75))); pered = u.m('MAXIMUM', shtora, zhal)
    skl = u.m('ADD', .72, u.m('MULTIPLY', .28, u.m('SINE', u.m('MULTIPLY', vdol, 95.)))); tkan = u.na(u.smes(r1, (.62, .58, .5), (.34, .36, .4)), skl)
    nutro = u.smes(pered, u.na(cv, dnem), u.na(tkan, .62)); sc = bpy.context.scene; yark = float(sc.get('kino_yarkost_teni', 1.)); lamp = float(sc.get('kino_yarkost_lampy', yark)); tok = u.n('ShaderNodeValue'); tok.name = 'kino_tok'; tok.outputs[0].default_value = 1.; teplo = u.smes(r2, (1., .62, .3), (1., .82, .6))
    svoy = u.na(u.smes(1., u.smes(pered, u.na(cv, 1.6), u.na(tkan, .9)), teplo, 'MULTIPLY'), u.m('MULTIPLY', u.m('MULTIPLY', lampa, 2.6), tok.outputs[0])); em = u.v('ADD', u.na(nutro, yark * .55), u.na(svoy, lamp))
    krivo = u.v('SUBTRACT', wn.outputs['Color'], (.5, .5, .5)); volna = u.n('ShaderNodeBump'); volna.inputs['Strength'].default_value = .12; volna.inputs['Distance'].default_value = .02; u.put(volna.inputs['Height'], u.shum(tc.outputs['Object'], .9, 2)); N = u.v('NORMALIZE', u.v('ADD', volna.outputs[0], u.na(krivo, .02)))   # каждое стекло стоит чуть криво: отражения живые
    b = u.n('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (.004, .005, .006, 1); u.put(b.inputs['Roughness'], u.m('ADD', .015, u.m('MULTIPLY', u.shum(geo.outputs['Position'], 3., 5), .07))); b.inputs['IOR'].default_value = 1.52; b.inputs['Specular IOR Level'].default_value = stekla; u.put(b.inputs['Normal'], N)
    u.put(b.inputs['Emission Color'], em); b.inputs['Emission Strength'].default_value = 1.; u.L.new(b.outputs[0], u.n('ShaderNodeOutputMaterial').inputs[0]); m['kino_iznos'] = 1; m.cycles.emission_sampling = 'NONE'; return m


# ---------- мокрая земля ----------
def luzhi(m, dolya=.35, syrost=.6, krupnost=.28, tochki=()):
    """Асфальт после дождя: лужи зеркалом, вокруг темнее. dolya — какая часть земли под водой.
    tochki — где лужа обязана быть: [(x, y, радиус в метрах), …]. Лужу у жёлтой куртки ставь так, а не ищи среди случайных."""
    t = _drevo(m); b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); u = Uzly(t); P = u.n('ShaderNodeNewGeometry').outputs['Position']; x, y, _ = u.xyz(P); q = u.vec(x, y, 0.)
    sh = u.m('ADD', u.m('MULTIPLY', u.shum(q, krupnost, 5, grub=.5), .8), u.m('MULTIPLY', u.shum(q, 2.6, 5), .2)); por = .5 + (.5 - dolya) * .42; voda = u.plavno(sh, por, por + .035); vlaga = u.m('MULTIPLY', u.plavno(sh, por - .16, por + .02), syrost)
    for px, py, rad in tochki:                                                                          # край неровный: его ломает тот же шум
        ras = u.m('ADD', u.v('DISTANCE', q, (px, py, 0.)), u.m('MULTIPLY', u.m('SUBTRACT', sh, .5), rad * 1.4)); voda = u.m('MAXIMUM', voda, u.plavno(ras, rad, rad * .94)); vlaga = u.m('MAXIMUM', vlaga, u.m('MULTIPLY', u.plavno(ras, rad * 1.7, rad), syrost))
    c, r, nr = b.inputs['Base Color'], b.inputs['Roughness'], b.inputs['Normal']; c0 = c.links[0].from_socket if c.is_linked else tuple(c.default_value); r0 = r.links[0].from_socket if r.is_linked else r.default_value
    mokro = u.na(c0, .5) if hasattr(c0, 'is_output') else tuple(v * .5 for v in c0[:3]); u.put(c, u.smes(voda, u.smes(vlaga, c0, mokro), (.012, .013, .014)))
    ryab = u.n('ShaderNodeBump'); ryab.inputs['Strength'].default_value = .05; ryab.inputs['Distance'].default_value = .02; vr = u.n('ShaderNodeValue'); vr.name = 'kino_vremya'; d = vr.outputs[0].driver_add('default_value').driver; d.expression = 'frame/30*.9'; u.put(ryab.inputs['Height'], u.shum(q, 5., 3, w=vr.outputs[0]))
    u.put(r, u.m('ADD', u.m('MULTIPLY', voda, .012), u.m('MULTIPLY', u.m('SUBTRACT', 1., voda), u.m('MULTIPLY', r0, u.m('SUBTRACT', 1., u.m('MULTIPLY', vlaga, .55))))))
    k = u.n('ShaderNodeMix', data_type='VECTOR'); u.put(k.inputs[0], voda); u.put(k.inputs[5], ryab.outputs[0]); u.put(k.inputs[4], nr.links[0].from_socket if nr.is_linked else u.n('ShaderNodeNewGeometry').outputs['Normal']); u.put(nr, k.outputs[1]); return m


# ---------- объектив и плёнка внутри Blender ----------
def kamera_i_plyonka(diafragma=None, vyderzhka=None):
    """Тональная кривая плёнки, смаз в полкадра, глубина резкости, кадр 9:16 как у повёрнутой камеры. Числа — из vid.json."""
    diafragma, vyderzhka = diafragma or KAM['diafragma'], vyderzhka or KAM['vyderzhka_dolya_kadra']
    sc = bpy.context.scene; v = sc.view_settings; v.view_transform = 'AgX'; v.look = PL['krivaya']; r = sc.render; r.use_motion_blur = True; r.motion_blur_shutter = vyderzhka; r.motion_blur_position = 'CENTER'; r.fps = KAM['kadrov_v_sekundu']
    r.film_transparent = False; r.filter_size = 1.6; c = sc.camera.data; c.sensor_fit = 'VERTICAL'; c.sensor_height, c.sensor_width = 36., 24.; c.dof.use_dof = True; c.dof.aperture_fstop = diafragma; c.dof.aperture_blades = 9; c.clip_start = .02; c.clip_end = 40000.
    if hasattr(sc, 'cycles'): sc.cycles.sample_clamp_indirect = 10.; sc.cycles.use_light_tree = True; sc.cycles.filter_width = 1.6


def eksponometr(svet='utro'):
    """Замерить кадр, как камера, и выставить экспозицию. Все дневные сцены получают одну яркость: так держится общий вид.
    Снимаем маленькую пробу. День — средняя по серединам: яркое небо и чёрные щели почти не влияют. Ночь и подземка — по самым ярким
    местам, темнота остаётся тёмной. Орбита и космос — без замера. Зови один раз на место, пока всё горит: погасли огни — кадр темнеет."""
    P = SVET[svet]; zamer = P.get('zamer', 'seredina'); sc = bpy.context.scene; r = sc.render
    if zamer == 'net': sc.view_settings.exposure = P['ekspoziciya']; return P['ekspoziciya']
    st = (r.resolution_x, r.resolution_y, r.resolution_percentage, r.filepath, r.image_settings.file_format, r.use_motion_blur, r.engine, sc.cycles.samples, sc.cycles.use_denoising, sc.view_settings.exposure)
    f = os.path.join(tempfile.gettempdir(), f'kino_eksp_{os.getpid()}.exr'); k = 128 / max(r.resolution_x, r.resolution_y); r.resolution_x, r.resolution_y, r.resolution_percentage = max(8, int(r.resolution_x * k)), max(8, int(r.resolution_y * k)), 100
    r.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; r.use_motion_blur = False; r.image_settings.file_format = 'OPEN_EXR'; r.filepath = f; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f); im.colorspace_settings.name = 'Linear Rec.709'; a = np.array(im.pixels[:], np.float32).reshape(-1, im.channels)[:, :3]; bpy.data.images.remove(im); os.remove(f)
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.filepath, r.image_settings.file_format, r.use_motion_blur, r.engine, sc.cycles.samples, sc.cycles.use_denoising, _ = st
    y = np.sort(a @ np.array([.2126, .7152, .0722], np.float32))
    if zamer == 'sveta': mera, cel = float(np.percentile(y, 97)), PL['sveta_nochyu']
    else: y = y[int(len(y) * .1):int(len(y) * .85)]; mera, cel = float(np.exp(np.log(np.maximum(y, 1e-6)).mean())), PL['sredne_seroe']
    sc.view_settings.exposure = math.log2(cel / max(mera, 1e-6)) + P['ekspoziciya']; return sc.view_settings.exposure


def vsyo(svet='utro', azimut=0., vysota=None, sila_iznosa=1., steklo=(), zemlya=(), luzhi_v=(), polrastvor=None, hdri=None, povorot=0., diafragma=None):
    """Всё сразу. svet — режим из vid.json: день, ночь, подземка, орбита, космос. steklo — имена материалов оконного стекла,
    zemlya — имена материалов асфальта, luzhi_v — точки, где лужа обязана быть. Дымка — только там, где она есть в режиме."""
    P = SVET[svet]; sc = bpy.context.scene; nebo(svet, azimut, vysota, hdri=hdri, povorot=povorot); a = panorama(64); ten = float(np.median(a[: a.shape[0] // 2].mean(-1))); sc['kino_yarkost_teni'] = ten; sc['kino_yarkost_lampy'] = P.get('lampa', ten)
    for n in steklo: okna(bpy.data.materials[n], gorit=P.get('gorit', .12))
    for n in zemlya: luzhi(bpy.data.materials[n], tochki=luzhi_v)
    iznos(sila_iznosa)
    if polrastvor or P['polrastvor']: vozduh(polrastvor)
    kamera_i_plyonka(diafragma); return eksponometr(svet)
