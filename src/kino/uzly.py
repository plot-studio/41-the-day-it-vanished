"""Короткая запись узлов Blender: чтобы материалы и ветер читались как формулы."""
import bpy


class Uzly:
    def __init__(s, derevo): s.t = derevo; s.N = derevo.nodes; s.L = derevo.links

    def put(s, vhod, x):
        """Подать на вход число, цвет, вектор или выход другого узла."""
        if x is None: return
        if hasattr(x, 'is_output'): s.L.new(x, vhod)
        elif vhod.type == 'RGBA' and hasattr(x, '__len__') and len(x) == 3: vhod.default_value = (*x, 1)
        else: vhod.default_value = x

    def n(s, tip, vhody=None, **svoystva):
        k = s.N.new(tip)
        for a, b in svoystva.items(): setattr(k, a, b)
        for i, x in (vhody or {}).items(): s.put(k.inputs[i], x)
        return k

    def m(s, op, a, b=None, c=None, predel=False):
        k = s.N.new('ShaderNodeMath'); k.operation = op; k.use_clamp = predel
        for i, x in enumerate((a, b, c)): s.put(k.inputs[i], x)
        return k.outputs[0]

    def v(s, op, a, b=None, skala=None):
        k = s.N.new('ShaderNodeVectorMath'); k.operation = op; s.put(k.inputs[0], a); s.put(k.inputs[1], b)
        if skala is not None: s.put(k.inputs['Scale'], skala)
        return k.outputs['Value' if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else 'Vector']

    def xyz(s, v): k = s.n('ShaderNodeSeparateXYZ', {0: v}); return k.outputs[0], k.outputs[1], k.outputs[2]

    def vec(s, x=0., y=0., z=0.): return s.n('ShaderNodeCombineXYZ', {0: x, 1: y, 2: z}).outputs[0]

    def shum(s, v, masshtab=1., detali=4., w=None, grub=.55):
        """Шум от 0 до 1, среднее около 0,5."""
        k = s.n('ShaderNodeTexNoise', noise_dimensions='4D' if w is not None else '3D'); s.put(k.inputs['Vector'], v); s.put(k.inputs['Scale'], masshtab)
        s.put(k.inputs['Detail'], detali); s.put(k.inputs['Roughness'], grub)
        if w is not None: s.put(k.inputs['W'], w)
        return k.outputs[0]

    def plavno(s, x, ot, do):
        """0 ниже ot, 1 выше do, между ними мягко. ot больше do — наоборот."""
        k = s.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); s.put(k.inputs[0], x); k.inputs[1].default_value = ot; k.inputs[2].default_value = do
        return k.outputs[0]

    def smes(s, f, a, b, sposob='MIX'):
        """Смешать два цвета."""
        k = s.n('ShaderNodeMix', data_type='RGBA', blend_type=sposob, clamp_factor=True); s.put(k.inputs[0], f); s.put(k.inputs[6], a); s.put(k.inputs[7], b); return k.outputs[2]

    def na(s, cvet, k): """Цвет умножить на число."""; return s.v('SCALE', cvet, skala=k)
