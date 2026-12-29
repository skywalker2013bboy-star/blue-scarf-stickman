"""Build Blue Scarf Stickman: modeled meshes (skin-modifier body, lathed head/hand,
swept cloth scarf), toon materials, inverted-hull outlines, armature + skinning."""
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix

OUT = "/workspace/characters/blue-scarf-stickman"
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def link(ob):
    scene.collection.objects.link(ob)
    return ob

# =====================================================================
# BODY  (skin modifier over an edge skeleton -> smooth continuous joints)
# =====================================================================
J = {
 'pelvis': (0, 0, 0.98), 'spine': (0, 0, 1.10), 'chest': (0, 0, 1.22),
 'neck': (0, 0, 1.33), 'necktop': (0, 0, 1.46),
}
R = {'pelvis': 0.050, 'spine': 0.046, 'chest': 0.046, 'neck': 0.040, 'necktop': 0.036}
E = [('pelvis','spine'),('spine','chest'),('chest','neck'),('neck','necktop')]
for s, sx in (('L', 1), ('R', -1)):
    J['shoulder.'+s] = (sx*0.055, 0, 1.225)
    J['elbow.'+s] = (sx*0.25, 0, 1.08)
    J['wrist.'+s] = (sx*0.43, 0, 0.93)
    J['hand.'+s] = (sx*0.50, 0, 0.875)
    R.update({'shoulder.'+s: 0.044, 'elbow.'+s: 0.041, 'wrist.'+s: 0.040, 'hand.'+s: 0.040})
    E += [('chest','shoulder.'+s), ('shoulder.'+s,'elbow.'+s), ('elbow.'+s,'wrist.'+s), ('wrist.'+s,'hand.'+s)]
    J['hip.'+s] = (sx*0.035, 0, 0.95)
    J['knee.'+s] = (sx*0.06, 0, 0.52)
    J['ankle.'+s] = (sx*0.07, 0.0, 0.075)
    J['toe.'+s] = (sx*0.075, -0.15, 0.045)
    J['toetip.'+s] = (sx*0.075, -0.20, 0.042)
    R.update({'hip.'+s: 0.048, 'knee.'+s: 0.043, 'ankle.'+s: 0.042, 'toe.'+s: 0.040, 'toetip.'+s: 0.034})
    E += [('pelvis','hip.'+s), ('hip.'+s,'knee.'+s), ('knee.'+s,'ankle.'+s), ('ankle.'+s,'toe.'+s), ('toe.'+s,'toetip.'+s)]

names = list(J.keys()); idx = {n: i for i, n in enumerate(names)}
me = bpy.data.meshes.new("BodyMesh")
me.from_pydata([J[n] for n in names], [], [(idx[a], idx[b]) for a, b in E])
body = link(bpy.data.objects.new("Body", me))
sk = body.modifiers.new("Skin", 'SKIN'); sk.use_smooth_shade = True
sv = me.skin_vertices[0].data
for n in names:
    r = R[n]
    if n.startswith('toe'):
        sv[idx[n]].radius = (r*1.05, r*0.62)
    elif n.startswith('ankle'):
        sv[idx[n]].radius = (r, r*0.8)
    else:
        sv[idx[n]].radius = (r, r)
sv[idx['pelvis']].use_root = True
sub = body.modifiers.new("Subd", 'SUBSURF'); sub.levels = 2; sub.render_levels = 2

# =====================================================================
# LATHE helper: revolve a profile (list of (radius, z)) around Z
# =====================================================================
def lathe(name, profile, segs=48, center=(0, 0, 0)):
    bm = bmesh.new()
    vs = [bm.verts.new((r, 0, z)) for r, z in profile]
    es = [bm.edges.new((vs[i], vs[i+1])) for i in range(len(vs)-1)]
    bmesh.ops.spin(bm, geom=vs+es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2*math.pi,
                   steps=segs, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name+"Mesh"); bm.to_mesh(m); bm.free()
    ob = link(bpy.data.objects.new(name, m))
    ob.location = center
    for p in m.polygons: p.use_smooth = True
    return ob

def sphere_profile(r, n=24):
    # from top pole to bottom pole
    return [(r*math.sin(math.pi*i/n), r*math.cos(math.pi*i/n)) for i in range(n+1)]

HEAD_R = 0.37
HEAD_C = Vector((0, 0, 1.72))
head = lathe("Head", sphere_profile(HEAD_R, 28), segs=56, center=HEAD_C)

# white ball hand on character's left hand (+X, viewer's right)
HAND_R = 0.092
handL = lathe("HandBall", sphere_profile(HAND_R, 18), segs=36, center=(0.535, 0, 0.845))

# =====================================================================
# MOUTH: flat horizontal rounded bar (capsule) hugging the head front
# =====================================================================
def mouth_mesh():
    # Capsule (rounded bar) cross-section in the head's frontal plane, built as a
    # dense grid so the flat faces never sink into the sphere, projected onto the
    # sphere and offset outward so it sits proud of the head surface.
    half_len = 0.200
    thick = 0.023
    z0 = -0.065
    OFF = 0.009
    bm = bmesh.new()
    nu, nv = 64, 12
    grid = []
    for i in range(nu):
        for j in range(nv):
            pass
    # outline-based rings: concentric scaled capsules
    outline = []
    cap_n = 12
    straight_n = 16
    # bottom edge left->right, right cap, top edge right->left, left cap
    for i in range(straight_n):
        t = i/straight_n
        outline.append((-half_len + 2*half_len*t, z0 - thick))
    for i in range(cap_n):
        a = -math.pi/2 + math.pi*i/cap_n
        outline.append((half_len + thick*math.cos(a), z0 + thick*math.sin(a)))
    for i in range(straight_n):
        t = i/straight_n
        outline.append((half_len - 2*half_len*t, z0 + thick))
    for i in range(cap_n):
        a = math.pi/2 + math.pi*i/cap_n
        outline.append((-half_len + thick*math.cos(a), z0 + thick*math.sin(a)))
    def surf(x, z, off):
        rr = HEAD_R + off
        yy = -math.sqrt(max(rr*rr - x*x - z*z, 1e-6))
        return (x, yy, z)
    scales = [1.0, 0.75, 0.5, 0.25]
    rings = []
    for sc in scales:
        ring = []
        for x, z in outline:
            xx = x*sc
            zz = z0 + (z - z0)*sc
            ring.append(bm.verts.new(surf(xx, zz, OFF + 0.002*(1-sc))))
        rings.append(ring)
    n = len(outline)
    for k in range(len(rings)-1):
        for i in range(n):
            j = (i+1) % n
            bm.faces.new((rings[k][i], rings[k][j], rings[k+1][j], rings[k+1][i]))
    c = bm.verts.new(surf(0, z0, OFF + 0.002))
    last = rings[-1]
    for i in range(n):
        bm.faces.new((last[i], last[(i+1) % n], c))
    # back shell inside the head, closes the solid
    back = [bm.verts.new(surf(x, z, -0.012)) for x, z in outline]
    for i in range(n):
        j = (i+1) % n
        bm.faces.new((back[j], back[i], rings[0][i], rings[0][j]))
    cb = bm.verts.new(surf(0, z0, -0.012))
    for i in range(n):
        bm.faces.new((back[(i+1) % n], back[i], cb))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new("MouthMesh"); bm.to_mesh(m); bm.free()
    ob = link(bpy.data.objects.new("Mouth", m))
    ob.location = HEAD_C
    for p in m.polygons: p.use_smooth = True
    return ob
mouth = mouth_mesh()

# =====================================================================
# SCARF: swept rounded-rectangle band around the neck + hanging cloth tail
# =====================================================================
def catmull_rom(pts, n_per, closed=False):
    pts = [Vector(p) for p in pts]
    out = []
    N = len(pts)
    rng = range(N) if closed else range(N-1)
    for i in rng:
        if closed:
            p0 = pts[(i-1) % N]; p1 = pts[i]; p2 = pts[(i+1) % N]; p3 = pts[(i+2) % N]
        else:
            p0 = pts[max(i-1, 0)]; p1 = pts[i]; p2 = pts[i+1]; p3 = pts[min(i+2, N-1)]
        for k in range(n_per):
            t = k / n_per
            t2 = t*t; t3 = t2*t
            out.append(0.5*((2*p1) + (-p0+p2)*t + (2*p0-5*p1+4*p2-p3)*t2 + (-p0+3*p1-3*p2+p3)*t3))
    if not closed:
        out.append(pts[-1])
    return out

def rounded_rect_profile(hw, hh, corner, n_corner=4):
    pts = []
    corners = [(hw-corner, hh-corner, 0), (-(hw-corner), hh-corner, math.pi/2),
               (-(hw-corner), -(hh-corner), math.pi), (hw-corner, -(hh-corner), 3*math.pi/2)]
    for cx, cy, a0 in corners:
        for i in range(n_corner+1):
            a = a0 + (math.pi/2)*i/n_corner
            pts.append((cx + corner*math.cos(a), cy + corner*math.sin(a)))
    return pts

def build_band():
    # centreline ellipse around the neck, slightly lower at the front
    cx, cy, cz = 0.0, -0.005, 1.245
    ax, ay = 0.215, 0.195
    n = 72
    prof = rounded_rect_profile(0.080, 0.105, 0.060, 5)  # (radial, vertical)
    bm = bmesh.new()
    rings = []
    for i in range(n):
        t = 2*math.pi*i/n
        c = Vector((cx + ax*math.cos(t), cy + ay*math.sin(t), cz))
        radial = Vector((math.cos(t), math.sin(t), 0))
        up = Vector((0, 0, 1))
        # subtle cloth puff variation
        puff = 1.0 + 0.04*math.sin(3*t + 0.7)
        ring = []
        for pr, pv in prof:
            p = c + radial*(pr*puff) + up*(pv*puff)
            ring.append(bm.verts.new(p))
        rings.append(ring)
    m = len(prof)
    for i in range(n):
        r0 = rings[i]; r1 = rings[(i+1) % n]
        for k in range(m):
            k2 = (k+1) % m
            bm.faces.new((r0[k], r0[k2], r1[k2], r1[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("ScarfBandMesh"); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new("ScarfBand", me))
    for p in me.polygons: p.use_smooth = True
    return ob
band = build_band()

def build_tail():
    # hanging tail on the character's left side (+X), from under the band down to hip level
    path_ctrl = [
        (0.20, -0.02, 1.24),
        (0.28, -0.08, 1.13),
        (0.33, -0.13, 1.00),
        (0.36, -0.17, 0.88),
        (0.38, -0.20, 0.77),
    ]
    path = catmull_rom(path_ctrl, 8, closed=False)
    bm = bmesh.new()
    rows = []
    nseg = 10  # across width
    thick = 0.016
    nP = len(path)
    for i, p in enumerate(path):
        u = i/(nP-1)
        # tangent
        if i == 0: tg = path[1]-path[0]
        elif i == nP-1: tg = path[-1]-path[-2]
        else: tg = path[i+1]-path[i-1]
        tg.normalize()
        # width direction: mostly Y (front-back) with slight turn, perpendicular to tangent
        # twist the cloth: width starts across X (face to the front) and turns
        # toward Y so the hanging tail reads as cloth from the side as well
        tw = math.radians(26) * (u ** 0.8)
        wdir = Vector((math.cos(tw), math.sin(tw), 0))
        wdir = (wdir - tg*wdir.dot(tg)).normalized()
        ndir = tg.cross(wdir).normalized()  # thickness direction (outward-ish)
        if ndir.x < 0: ndir = -ndir
        width = 0.17 + 0.13*u   # widens toward the end
        # wave in the cloth
        row_top = []; row_bot = []
        for k in range(nseg+1):
            v = k/nseg*2 - 1
            wave = 0.012*math.sin(v*math.pi*1.0 + u*2.0) * (0.3 + 0.7*u)
            edge_curl = 0.004*(abs(v)**3) * u
            base = p + wdir*(v*width/2) + ndir*(wave + edge_curl)
            row_top.append(bm.verts.new(base + ndir*thick/2))
            row_bot.append(bm.verts.new(base - ndir*thick/2))
        rows.append((row_top, row_bot, p, wdir, ndir, width))
    for i in range(nP-1):
        t0, b0 = rows[i][0], rows[i][1]
        t1, b1 = rows[i+1][0], rows[i+1][1]
        for k in range(nseg):
            bm.faces.new((t0[k], t0[k+1], t1[k+1], t1[k]))
            bm.faces.new((b0[k+1], b0[k], b1[k], b1[k+1]))
        bm.faces.new((t0[0], t1[0], b1[0], b0[0]))
        bm.faces.new((t1[nseg], t0[nseg], b0[nseg], b1[nseg]))
    # start cap
    t0, b0 = rows[0][0], rows[0][1]
    for k in range(nseg):
        bm.faces.new((t0[k+1], t0[k], b0[k], b0[k+1]))
    # end cap with a ribbon notch (swallowtail): move middle end vertices back up along tangent
    tE, bE, pE, wE, nE, widthE = rows[-1]
    tgE = (path[-1]-path[-2]).normalized()
    for k in range(nseg+1):
        v = k/nseg*2 - 1
        notch = 0.035*(1 - abs(v))**1.6
        tE[k].co -= tgE*notch
        bE[k].co -= tgE*notch
    for k in range(nseg):
        bm.faces.new((tE[k], tE[k+1], bE[k+1], bE[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("ScarfTailMesh"); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new("ScarfTail", me))
    for p in me.polygons: p.use_smooth = True
    s = ob.modifiers.new("Subd", 'SUBSURF'); s.levels = 1; s.render_levels = 1
    return ob
tail = build_tail()

bpy.ops.wm.save_as_mainfile(filepath=OUT + "/work_geometry.blend")
print("GEOMETRY OK")
