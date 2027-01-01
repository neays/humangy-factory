# HUMANGY 3D engine – toon style library (Blender 5.3 bpy, EEVEE)
# Build characters/sets ONCE; animate per frame with plain Python (no keyframes).
import bpy, bmesh, math
from mathutils import Vector, Euler

S = None
OUTLINE = None
_MATS = {}


def reset_scene():
    global S, OUTLINE, _MATS
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    _MATS = {}
    OUTLINE = mat_emit('outline', (0.11, 0.06, 0.07), cull=True)
    return S


# ---------------------------------------------------------------- materials
def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    return m, nt


def mat_emit(name, col, strength=1.0, cull=False):
    m, nt = _new_mat(name)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1); em.inputs['Strength'].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], out.inputs[0])
    if cull:
        m.use_backface_culling = True
        try: m.use_backface_culling_shadow = True
        except Exception: pass
    return m


def mat_toon(name, col, shade=0.70, pattern=None, col2=None, scale=6.0, rim=0.0):
    """Toon: Diffuse -> ShaderToRGB -> soft 2-step ramp -> * base color -> Emission.
    pattern: None | 'checker' | 'stripes' (vertical, object coords) | 'planks'"""
    if name in _MATS:
        return _MATS[name]
    m, nt = _new_mat(name)
    N, L = nt.nodes, nt.links
    dif = N.new('ShaderNodeBsdfDiffuse'); dif.inputs['Color'].default_value = (1, 1, 1, 1)
    s2r = N.new('ShaderNodeShaderToRGB'); L.new(dif.outputs[0], s2r.inputs[0])
    ramp = N.new('ShaderNodeValToRGB'); r = ramp.color_ramp; r.interpolation = 'EASE'
    r.elements[0].position = 0.42; r.elements[0].color = (shade, shade * 0.97, min(1, shade * 1.06), 1)
    r.elements[1].position = 0.52; r.elements[1].color = (1, 1, 1, 1)
    L.new(s2r.outputs['Color'], ramp.inputs['Fac'])
    base = N.new('ShaderNodeRGB'); base.outputs[0].default_value = (*col, 1)
    basesock = base.outputs[0]
    if pattern:
        tc = N.new('ShaderNodeTexCoord')
        c2 = N.new('ShaderNodeRGB'); c2.outputs[0].default_value = (*(col2 or (1, 1, 1)), 1)
        mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        if pattern == 'checker':
            ck = N.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value = scale
            L.new(tc.outputs['Object'], ck.inputs['Vector'])
            L.new(ck.outputs['Fac'], mix.inputs['Factor'])
        else:
            wv = N.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
            wv.inputs['Scale'].default_value = scale; wv.inputs['Distortion'].default_value = 0
            L.new(tc.outputs['Object'], wv.inputs['Vector'])
            mr = N.new('ShaderNodeMapRange')
            if pattern == 'stripes':
                mr.inputs['From Min'].default_value = 0.49; mr.inputs['From Max'].default_value = 0.51
            else:  # planks: thin dark seams
                mr.inputs['From Min'].default_value = 0.06; mr.inputs['From Max'].default_value = 0.10
                mr.inputs['To Min'].default_value = 1; mr.inputs['To Max'].default_value = 0
            L.new(wv.outputs['Fac'], mr.inputs['Value'])
            L.new(mr.outputs['Result'], mix.inputs['Factor'])
        L.new(base.outputs[0], mix.inputs['A']); L.new(c2.outputs[0], mix.inputs['B'])
        basesock = mix.outputs['Result']
    mul = N.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs['Factor'].default_value = 1
    L.new(basesock, mul.inputs['A']); L.new(ramp.outputs['Color'], mul.inputs['B'])
    final = mul.outputs['Result']
    if rim > 0:  # soft fresnel rim light (toy plastic look)
        fr = N.new('ShaderNodeLayerWeight'); fr.inputs['Blend'].default_value = 0.25
        mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.55; mr.inputs['From Max'].default_value = 0.8
        mr.inputs['To Max'].default_value = rim
        L.new(fr.outputs['Facing'], mr.inputs['Value'])
        add = N.new('ShaderNodeMix'); add.data_type = 'RGBA'; add.blend_type = 'SCREEN'
        L.new(mr.outputs['Result'], add.inputs['Factor']); L.new(final, add.inputs['A']); add.inputs['B'].default_value = (1, 1, 1, 1)
        final = add.outputs['Result']
    em = N.new('ShaderNodeEmission'); L.new(final, em.inputs['Color'])
    out = N.new('ShaderNodeOutputMaterial'); L.new(em.outputs[0], out.inputs[0])
    _MATS[name] = m
    return m


# ---------------------------------------------------------------- geometry
def _finish(o, mat, name, parent, outline, smooth, bevel=0, segs=3):
    o.name = name
    if mat is not None:
        o.data.materials.clear(); o.data.materials.append(mat)
    if smooth and hasattr(o.data, 'polygons'):
        for p in o.data.polygons:
            p.use_smooth = True
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = segs; b.limit_method = 'ANGLE'
    if outline:
        add_outline(o, outline)
    if parent is not None:
        o.parent = parent
    return o


def add_outline(o, thick):
    o.data.materials.append(OUTLINE)
    sm = o.modifiers.new('outline', 'SOLIDIFY')
    sm.thickness = thick; sm.offset = 1; sm.use_flip_normals = True; sm.use_rim = False
    sm.material_offset = len(o.data.materials) - 1
    sm.use_even_offset = False


def sphere(name, r, loc=(0, 0, 0), scale=(1, 1, 1), mat=None, parent=None, outline=0.012, seg=32, ring=16, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=ring, radius=r, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = scale
    return _finish(o, mat, name, parent, outline, True)


def cyl(name, r, depth, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), mat=None, parent=None, outline=0.01, verts=24, bevel=0, r2=None):
    if r2 is not None:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = scale
    return _finish(o, mat, name, parent, outline, True, bevel)


def box(name, size, loc=(0, 0, 0), rot=(0, 0, 0), mat=None, parent=None, outline=0.01, bevel=0.02, segs=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o = _finish(o, mat, name, parent, 0, True, bevel, segs)
    for p in o.data.polygons:
        p.use_smooth = False
    if outline:
        add_outline(o, outline)
    return o


def cap_sphere(name, r, zcut, loc=(0, 0, 0), scale=(1, 1, 1), mat=None, parent=None, outline=0.01, rot=(0, 0, 0)):
    """Sphere keeping only vertices with z > zcut*r (a lid / hair cap)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=r)
    kill = [v for v in bm.verts if v.co.z < zcut * r - 1e-6]
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    o.location = loc; o.scale = scale; o.rotation_euler = rot
    sol = o.modifiers.new('thick', 'SOLIDIFY'); sol.thickness = r * 0.08; sol.offset = 1
    return _finish(o, mat, name, parent, outline, True)


def tube(name, pts, r, mat=None, parent=None, outline=0.0):
    """Bezier tube through pts (list of 3D points)."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 3
    cu.resolution_u = 8; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o)
    if mat:
        cu.materials.append(mat)
    if parent is not None:
        o.parent = parent
    return o


def tube_mesh(name, pts, r, mat=None, parent=None, outline=0.01):
    o = tube(name, pts, r, mat=mat)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.object
    for p in o.data.polygons:
        p.use_smooth = True
    if outline:
        add_outline(o, outline)
    if parent is not None:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    o = bpy.data.objects.new(name, None); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot
    if parent is not None:
        o.parent = parent
    return o


# ---------------------------------------------------------------- shared colors
C = dict(
    gy_pink=(0.93, 0.36, 0.58), gy_lid=(0.96, 0.52, 0.70), white=(0.97, 0.97, 0.96), black=(0.04, 0.03, 0.04),
    nose=(0.86, 0.04, 0.07), teal=(0.10, 0.66, 0.60), navy=(0.10, 0.13, 0.30), red=(0.86, 0.12, 0.14),
    brown=(0.40, 0.25, 0.14), silver=(0.78, 0.80, 0.84), mouth=(0.30, 0.04, 0.10), tongue=(0.95, 0.50, 0.55),
)


def m(name):
    return mat_toon('c_' + name, C[name], rim=0.10)


# ---------------------------------------------------------------- Gy
class Gy:
    """Gy per HUMANGY sheet: pink oval head, eyes on stalks (left giant, right small) with pink lids,
    red shiny nose, smile with ONE tooth, teal tee + red/white checker bandana, navy shorts, fork."""

    def __init__(self, scale=1.0, loc=(0, 0, 0)):
        self.root = empty('gy_root', loc); self.root.scale = (scale,) * 3
        R = self.root
        self.hips = empty('gy_hips', (0, 0, 0.62), R)
        self.chest = empty('gy_chest', (0, 0, 0.0), self.hips)
        ol = 0.010
        # legs / socks / shoes
        for sx, nm in ((-0.09, 'L'), (0.09, 'R')):
            cyl('gy_leg' + nm, 0.042, 0.42, (sx, 0, 0.25), mat=m('gy_pink'), parent=R, outline=ol)
            cyl('gy_sock' + nm, 0.048, 0.12, (sx, 0, 0.12), mat=m('white'), parent=R, outline=ol)
            cyl('gy_stripe' + nm, 0.050, 0.025, (sx, 0, 0.15), mat=m('red'), parent=R, outline=0)
            box('gy_shoe' + nm, (0.13, 0.20, 0.07), (sx, -0.03, 0.05), mat=m('white'), parent=R, outline=ol, bevel=0.03)
            box('gy_sole' + nm, (0.14, 0.21, 0.025), (sx, -0.03, 0.012), mat=m('brown'), parent=R, outline=ol, bevel=0.008)
        # shorts + shirt
        box('gy_shorts', (0.40, 0.26, 0.18), (0, 0, 0.0), mat=m('navy'), parent=self.hips, outline=ol, bevel=0.04)
        cyl('gy_shirt', 0.21, 0.36, (0, 0, 0.24), scale=(1.12, 0.72, 1), mat=m('teal'), parent=self.chest, outline=ol, r2=0.17, verts=32)
        # bandana: inverted triangle with checker
        bd = cyl('gy_bandana', 0.17, 0.03, (0, -0.135, 0.27), rot=(math.radians(90), math.radians(90), 0), scale=(1, 1.25, 1),
                 mat=mat_toon('gy_bandana', C['red'], pattern='checker', col2=C['white'], scale=26), parent=self.chest, outline=0.006, verts=3)
        # arms (pivot at shoulders)
        self.armL = empty('gy_armL', (-0.20, 0, 0.36), self.chest)
        self.armR = empty('gy_armR', (0.20, 0, 0.36), self.chest)
        for a, sgn in ((self.armL, -1), (self.armR, 1)):
            cyl(a.name + '_up', 0.038, 0.34, (0, 0, -0.17), mat=m('gy_pink'), parent=a, outline=ol)
            sphere(a.name + '_hand', 0.06, (0, 0, -0.36), mat=m('gy_pink'), parent=a, outline=ol)
            cyl(a.name + '_sleeve', 0.065, 0.10, (0, 0, -0.03), mat=m('teal'), parent=a, outline=ol, r2=0.055)
        # fork in right hand
        fk = empty('gy_fork', (0, 0, -0.36), self.armR)
        cyl('fork_handle', 0.014, 0.42, (0, -0.02, 0.12), mat=m('silver'), parent=fk, outline=0.006)
        box('fork_neck', (0.06, 0.02, 0.05), (0, -0.02, 0.35), mat=m('silver'), parent=fk, outline=0.006, bevel=0.006)
        for i in range(4):
            cyl('fork_tine%d' % i, 0.007, 0.13, (-0.024 + 0.016 * i, -0.02, 0.43), mat=m('silver'), parent=fk, outline=0.005)
        self.fork = fk
        # head
        self.head = empty('gy_head', (0, 0, 0.78), self.chest)
        H = self.head
        sphere('gy_headmesh', 0.36, (0, 0, 0), scale=(1.15, 0.95, 0.96), mat=mat_toon('gy_skin', C['gy_pink'], rim=0.16), parent=H, outline=0.014, seg=48, ring=24)
        sphere('gy_headshine', 0.06, (-0.18, -0.24, 0.20), scale=(1.4, 0.4, 0.7), mat=mat_emit('shine', (1, 0.78, 0.86)), parent=H, outline=0)
        # nose
        self.nose_mat = mat_emit('gy_nose_glow', (1.0, 0.28, 0.32), 1.0)
        sphere('gy_nose', 0.062, (0, -0.335, -0.02), mat=mat_toon('nose', C['nose'], shade=0.6, rim=0.2), parent=H, outline=0.008)
        sphere('gy_noseshine', 0.016, (-0.022, -0.388, 0.012), scale=(1.2, 0.5, 1), mat=mat_emit('w', (1, 1, 1)), parent=H, outline=0)
        self.nose_glow = sphere('gy_noseglow', 0.085, (0, -0.335, -0.02), mat=self.nose_mat, parent=H, outline=0)
        self.nose_glow.hide_render = True
        # mouth: smile tube + open mouth + one tooth
        self.mouth = empty('gy_mouth', (0, -0.31, -0.15), H)
        self.smile = tube('gy_smile', [(-0.15, 0, 0.03), (0, -0.012, -0.03), (0.17, 0, 0.05)], 0.011, mat=mat_emit('blk', C['black']), parent=self.mouth)
        self.mouth_open = sphere('gy_mouthopen', 0.11, (0.01, 0.0, -0.03), scale=(1.2, 0.35, 0.01), mat=mat_toon('mouth', C['mouth'], shade=0.85), parent=self.mouth, outline=0.008)
        self.tooth = box('gy_tooth', (0.035, 0.02, 0.045), (-0.04, -0.012, -0.03), mat=mat_toon('tooth', C['white'], shade=0.85), parent=self.mouth, outline=0.005, bevel=0.006)
        # eyes on stalks: L = giant, R = small
        self.eyes = []
        for nm, base, tip, er in (('L', (-0.13, 0.0, 0.27), (-0.22, -0.02, 0.62), 0.165),
                                  ('R', (0.15, 0.0, 0.26), (0.25, -0.02, 0.55), 0.105)):
            mid = ((base[0] + tip[0]) / 2 + (0.02 if nm == 'L' else -0.02), base[1], (base[2] + tip[2]) / 2)
            tube_mesh('gy_stalk' + nm, [base, mid, (tip[0], tip[1], tip[2] - er * 0.6)], 0.042 if nm == 'L' else 0.036, mat=mat_toon('gy_skin', C['gy_pink']), parent=H, outline=0.010)
            piv = empty('gy_eye' + nm, tip, H)
            sphere('gy_eyeball' + nm, er, (0, 0, 0), mat=mat_toon('eyewhite', C['white'], shade=0.82), parent=piv, outline=0.012)
            look = empty('gy_look' + nm, (0, 0, 0), piv)
            sphere('gy_pupil' + nm, er * 0.30, (0, -er * 0.93, 0), scale=(1, 0.35, 1), mat=mat_emit('blk', C['black']), parent=look, outline=0)
            sphere('gy_glint' + nm, er * 0.09, (-er * 0.10, -er * 1.02, er * 0.12), mat=mat_emit('w', (1, 1, 1)), parent=look, outline=0)
            lidp = empty('gy_lidp' + nm, (0, 0, 0), piv)
            lid = cap_sphere('gy_lid' + nm, er * 1.07, 0.05, mat=mat_toon('gy_lid', C['gy_lid'], rim=0.15), parent=lidp, outline=0.012)
            lowp = empty('gy_lowp' + nm, (0, 0, 0), piv)
            low = cap_sphere('gy_low' + nm, er * 1.065, 0.05, rot=(math.pi, 0, 0), mat=mat_toon('gy_lid', C['gy_lid']), parent=lowp, outline=0.012)
            self.eyes.append(dict(piv=piv, look=look, lid=lidp, low=lowp, r=er))
        self.set(0)

    # ---- animation controls -------------------------------------------------
    def set(self, t, lid=0.55, lidL=None, lidR=None, tilt=0.0, low=0.15, look=(0, 0), smile=1.0, open_=0.0,
            head=(0, 0, 0), lean=0.0, armL=(0, 0, 8), armR=(0, 0, -8), glow=0.0, bob=1.0, stalk_wiggle=1.0):
        """lid: 0 = wide open (lid hidden up), 1 = closed. tilt: + sleepy/smug inner-down. smile -1..1, open_ 0..1"""
        br = 0.012 * math.sin(t * 2 * math.pi * 0.5) * bob
        self.chest.location.z = br; self.chest.rotation_euler = (math.radians(lean), 0, 0)
        self.head.rotation_euler = tuple(math.radians(a) for a in head)
        self.head.location.z = 0.78 + br * 0.6
        for i, e in enumerate(self.eyes):
            sgn = -1 if i == 0 else 1
            L = (lidL if i == 0 else lidR)
            L = lid if L is None else L
            # lid rotates around X: open lid sits at top (-80deg), closed covers front (+70)
            e['lid'].rotation_euler = (math.radians(-95 + 175 * L), math.radians(tilt * 25 * sgn), 0)
            e['low'].rotation_euler = (math.radians(95 - 60 * low), 0, 0)
            e['look'].rotation_euler = (math.radians(look[1] * 25), 0, math.radians(look[0] * 30))
            w = stalk_wiggle * math.sin(t * 2.3 + i * 1.7) * 4
            e['piv'].rotation_euler = (math.radians(w * 0.5), math.radians(w), 0)
        # mouth
        s = self.smile.data.splines[0].bezier_points
        s[1].co.z = -0.03 * smile - (0.02 if open_ > 0.1 else 0)
        s[0].co.z = s[2].co.z = 0.03 * smile + 0.01
        for bp in s:
            bp.handle_left_type = bp.handle_right_type = 'AUTO'
        self.mouth_open.scale = (1.2 + 0.2 * open_, 0.35, max(0.01, 0.75 * open_))
        self.mouth_open.hide_render = open_ < 0.05
        self.tooth.location.z = -0.03 + (0.0 if open_ < 0.1 else -0.005)
        self.armL.rotation_euler = tuple(math.radians(a) for a in armL)
        self.armR.rotation_euler = tuple(math.radians(a) for a in armR)
        self.nose_glow.hide_render = glow <= 0.05
        g = 0.6 + 0.6 * glow
        self.nose_glow.scale = (g, g, g)


def blink_curve(t, period=3.1, phase=0.0, dur=0.16):
    """Returns 0..1 lid closure contribution for natural blinks."""
    x = (t + phase) % period
    if x < dur:
        return math.sin(x / dur * math.pi)
    return 0.0


# ---------------------------------------------------------------- tiny HUMANGY human
class Human:
    """HUMANGY human: round head, dot eyes, line brows, rosy cheeks, nightshirt + nightcap (own design)."""

    def __init__(self, name, loc=(0, 0, 0), shirt=(0.55, 0.70, 0.95), hair=(0.25, 0.14, 0.07), skin=(0.98, 0.78, 0.64),
                 cap=None, mustache=False, stripes=True, scale=1.0, bald=False, glasses=False, wig=False):
        self.name = name
        self.root = empty(name, loc); self.root.scale = (scale,) * 3
        R = self.root; ol = 0.008
        sk = mat_toon(name + '_skin', skin, shade=0.74, rim=0.08)
        shm = mat_toon(name + '_shirt', shirt, shade=0.72, pattern='stripes' if stripes else None, col2=tuple(min(1, c * 0.82 + 0.16) for c in shirt), scale=7)
        self.body = empty(name + '_body', (0, 0, 0.0), R)
        sphere(name + '_torso', 0.16, (0, 0, 0.36), scale=(1.0, 0.85, 1.35), mat=shm, parent=self.body, outline=ol)
        cyl(name + '_gown', 0.15, 0.20, (0, 0, 0.13), mat=shm, parent=self.body, outline=ol, r2=0.13, verts=28)
        for sx in (-0.05, 0.05):
            sphere(name + '_foot%.2f' % sx, 0.045, (sx, -0.03, 0.04), scale=(1, 1.5, 0.7), mat=sk, parent=self.body, outline=ol)
        self.arms = []
        for sx in (-0.12, 0.12):
            a = empty(name + '_arm%.2f' % sx, (sx, 0, 0.50), self.body)
            cyl(a.name + 'm', 0.032, 0.24, (0, 0, -0.11), mat=shm, parent=a, outline=ol)
            sphere(a.name + 'h', 0.035, (0, 0, -0.24), mat=sk, parent=a, outline=ol)
            self.arms.append(a)
        self.head = empty(name + '_head', (0, 0, 0.70), self.body)
        H = self.head
        sphere(name + '_headm', 0.16, (0, 0, 0), scale=(1.0, 0.95, 1.02), mat=sk, parent=H, outline=0.009)
        hm = mat_toon(name + '_hairm', hair, shade=0.7)
        if bald:   # long side/back hair, bald crown (Franklin-like silhouette, generic)
            for sx in (-0.15, 0.15):
                sphere(name + '_side%.2f' % sx, 0.07, (sx, 0.03, -0.02), scale=(0.7, 1.0, 1.5), mat=hm, parent=H, outline=0.007)
            sphere(name + '_back', 0.14, (0, 0.07, -0.03), scale=(1.05, 0.7, 1.0), mat=hm, parent=H, outline=0.007)
        elif wig:  # white powdered hair with side rolls
            cap_sphere(name + '_hair', 0.17, 0.1, (0, 0.012, 0.0), rot=(math.radians(-10), 0, 0), mat=hm, parent=H, outline=0.008)
            for sx in (-0.155, 0.155):
                for zz in (0.02, -0.05):
                    cyl(name + '_roll%.2f%.2f' % (sx, zz), 0.03, 0.10, (sx, 0.01, zz), rot=(math.radians(90), 0, 0), mat=hm, parent=H, outline=0.006)
        else:
            cap_sphere(name + '_hair', 0.168, 0.15, (0, 0.012, 0.0), rot=(math.radians(-12), 0, 0), mat=hm, parent=H, outline=0.008)
        if glasses:
            gm = mat_emit('glassframe', (0.25, 0.18, 0.12))
            for sx in (-0.055, 0.055):
                bpy.ops.mesh.primitive_torus_add(major_radius=0.034, minor_radius=0.005, location=(sx, -0.158, 0.02), rotation=(math.radians(90), 0, 0))
                g = bpy.context.object; g.name = name + '_glass%.2f' % sx; g.data.materials.append(gm); g.parent = H
            cyl(name + '_bridge', 0.004, 0.04, (0, -0.16, 0.025), rot=(0, math.radians(90), 0), mat=gm, parent=H, outline=0)
        if cap is not None:
            cm = mat_toon(name + '_capm', cap, shade=0.72)
            cyl(name + '_cap', 0.15, 0.24, (0.03, 0.03, 0.17), rot=(math.radians(-15), math.radians(28), 0), mat=cm, parent=H, outline=0.008, r2=0.02)
            sphere(name + '_pom', 0.04, (0.12, 0.08, 0.25), mat=mat_toon('pom', (0.98, 0.97, 0.92)), parent=H, outline=0.007)
            cyl(name + '_capband', 0.158, 0.04, (0.0, 0.01, 0.085), rot=(math.radians(-12), math.radians(8), 0), mat=mat_toon('pom', (0.98, 0.97, 0.92)), parent=H, outline=0.007)
        self.eyes = []; self.brows = []
        for sx in (-0.055, 0.055):
            e = empty(name + '_eye%.2f' % sx, (sx, -0.148, 0.02), H)
            sphere(e.name + 'm', 0.022, (0, 0, 0), scale=(1, 0.5, 1.25), mat=mat_emit('blk', C['black']), parent=e, outline=0)
            sphere(e.name + 'g', 0.007, (-0.006, -0.010, 0.010), mat=mat_emit('w', (1, 1, 1)), parent=e, outline=0)
            self.eyes.append(e)
            b = empty(name + '_brow%.2f' % sx, (sx, -0.150, 0.075), H)
            cyl(b.name + 'm', 0.008, 0.05, (0, 0, 0), rot=(0, math.radians(90), 0), mat=mat_emit('hairdark', tuple(c * 0.7 for c in hair)), parent=b, outline=0)
            self.brows.append(b)
            sphere(name + '_blush%.2f' % sx, 0.026, (sx * 1.6, -0.135, -0.03), scale=(1, 0.3, 0.6), mat=mat_emit(name + 'blush', (0.98, 0.58, 0.55)), parent=H, outline=0)
        self.mouthE = empty(name + '_mouth', (0, -0.152, -0.06), H)
        self.mouth = sphere(name + '_mouthm', 0.03, (0, 0, 0), scale=(1, 0.4, 0.3), mat=mat_toon('hmouth', (0.45, 0.08, 0.12), shade=0.9), parent=self.mouthE, outline=0.004)
        if mustache:
            sphere(name + '_must', 0.05, (0, -0.152, -0.025), scale=(1.1, 0.35, 0.32), mat=mat_toon(name + '_hairm', hair), parent=H, outline=0.005)

    def set(self, t, blink=0.0, brow=0.0, brow_in=0.0, mouth=0.2, mouth_w=1.0, look=(0, 0), head=(0, 0, 0), arms=(10, 10),
            bounce=0.0, breathe=1.0, shake=0.0):
        """brow: + raised (surprise), - angry. brow_in: + inner up (despair). mouth 0..1 open."""
        self.head.rotation_euler = (math.radians(head[0]), math.radians(head[1] + shake * 6 * math.sin(t * 40)), math.radians(head[2]))
        self.body.location.z = abs(math.sin(t * 9)) * 0.05 * bounce + 0.006 * math.sin(t * 3.0) * breathe
        for i, e in enumerate(self.eyes):
            e.scale = (1, 1, max(0.08, 1 - blink))
            e.location.x = (-0.055 if i == 0 else 0.055) + look[0] * 0.012
            e.location.z = 0.02 + look[1] * 0.01
        for i, b in enumerate(self.brows):
            sgn = -1 if i == 0 else 1
            b.location.z = 0.075 + brow * 0.025
            b.rotation_euler = (0, math.radians(sgn * (brow_in * 25 - max(0, -brow) * 22)), 0)
        self.mouth.scale = (mouth_w * (1.0 + 0.3 * mouth), 0.4, 0.25 + 1.5 * mouth)
        self.arms[0].rotation_euler = (0, math.radians(-arms[0]), 0)
        self.arms[1].rotation_euler = (0, math.radians(arms[1]), 0)


# ---------------------------------------------------------------- render setup
def setup_render(res_x=720, res_y=1280, samples=1):
    S.render.engine = 'BLENDER_EEVEE'
    E = S.eevee
    for k, v in (('taa_render_samples', samples), ('use_shadows', True), ('shadow_ray_count', 1), ('shadow_step_count', 2),
                 ('use_raytracing', False), ('use_fast_gi', False), ('use_volumetric_shadows', False), ('use_bokeh_jittered', False)):
        try: setattr(E, k, v)
        except Exception as ex: print('skip', k, ex)
    try:
        E.shadow_resolution_scale = 0.5
    except Exception: pass
    S.render.resolution_x = res_x; S.render.resolution_y = res_y; S.render.resolution_percentage = 100
    S.render.fps = 30
    S.view_settings.view_transform = 'Standard'
    S.view_settings.look = 'None'
    S.render.film_transparent = False
    S.render.image_settings.file_format = 'BMP'
    try: S.render.use_compositing = False
    except Exception: pass
    try: S.render.use_sequencer = False
    except Exception: pass


def world(col=(0.85, 0.85, 0.9), strength=0.35):
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = strength
    return w


def sun(rot=(50, 0, -35), strength=4.0, angle=8):
    ld = bpy.data.lights.new('sun', 'SUN'); ld.energy = strength; ld.angle = math.radians(angle)
    o = bpy.data.objects.new('sun', ld); bpy.context.collection.objects.link(o)
    o.rotation_euler = tuple(math.radians(a) for a in rot)
    return o


def camera(lens=32):
    cd = bpy.data.cameras.new('cam'); cd.lens = lens; cd.clip_start = 0.05; cd.clip_end = 400
    cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24
    o = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(o); S.camera = o
    return o


def look_at(cam, eye, target, roll=0.0):
    cam.location = eye
    d = Vector(target) - Vector(eye)
    q = d.to_track_quat('-Z', 'Y')
    cam.rotation_euler = q.to_euler()
    if roll:
        cam.rotation_euler.rotate_axis('Z', math.radians(roll))


def dof(cam, dist, fstop=2.8):
    cam.data.dof.use_dof = True; cam.data.dof.focus_distance = dist; cam.data.dof.aperture_fstop = fstop


def set_visible(obj, vis):
    obj.hide_render = not vis
    for c in obj.children:
        set_visible(c, vis)
