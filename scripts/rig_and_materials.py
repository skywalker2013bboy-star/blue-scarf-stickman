"""Materials, outlines, armature, skinning, poses for Blue Scarf Stickman."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion

OUT = "/workspace/characters/blue-scarf-stickman"
bpy.ops.wm.open_mainfile(filepath=OUT + "/work_geometry.blend")
scene = bpy.context.scene

def apply_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    m = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    old = ob.data
    ob.modifiers.clear()
    ob.data = m
    bpy.data.meshes.remove(old)
    for p in m.polygons: p.use_smooth = True

body = bpy.data.objects["Body"]
apply_mods(body)
apply_mods(bpy.data.objects["ScarfTail"])

# ---------------------------------------------------------------- materials
def toon_material(name, shadow, mid, light, t1=0.42, t2=0.72):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (600, 0)
    dif = nt.nodes.new('ShaderNodeBsdfDiffuse'); dif.location = (-400, 0)
    dif.inputs['Color'].default_value = (1, 1, 1, 1)
    s2r = nt.nodes.new('ShaderNodeShaderToRGB'); s2r.location = (-200, 0)
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.location = (0, 0)
    cr = ramp.color_ramp
    cr.interpolation = 'CONSTANT'
    cr.elements[0].position = 0.0
    cr.elements[0].color = (*shadow, 1)
    cr.elements[1].position = t1
    cr.elements[1].color = (*mid, 1)
    e = cr.elements.new(t2)
    e.color = (*light, 1)
    emit = nt.nodes.new('ShaderNodeEmission'); emit.location = (350, 0)
    bw = nt.nodes.new('ShaderNodeRGBToBW'); bw.location = (-300, -200)
    nt.links.new(dif.outputs['BSDF'], s2r.inputs['Shader'])
    nt.links.new(s2r.outputs['Color'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], emit.inputs['Color'])
    nt.links.new(emit.outputs['Emission'], out.inputs['Surface'])
    mat.diffuse_color = (*mid, 1)
    return mat

def flat_material(name, color):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    emit = nt.nodes.new('ShaderNodeEmission')
    emit.inputs['Color'].default_value = (*color, 1)
    nt.links.new(emit.outputs['Emission'], out.inputs['Surface'])
    mat.diffuse_color = (*color, 1)
    return mat

M_WHITE = toon_material("Toon_White", (0.62, 0.66, 0.76), (0.90, 0.91, 0.95), (1.0, 1.0, 1.0), 0.40, 0.80)
M_BLACK = toon_material("Toon_Black", (0.004, 0.004, 0.006), (0.018, 0.019, 0.024), (0.035, 0.036, 0.045), 0.50, 0.80)
M_BLUE = toon_material("Toon_ScarfBlue", (0.0, 0.16, 0.50), (0.0, 0.33, 0.84), (0.05, 0.45, 0.95), 0.42, 0.80)
M_MOUTH = flat_material("Mouth_Black", (0.0, 0.0, 0.0))
M_OUTLINE = flat_material("Outline_Black", (0.0, 0.0, 0.0))
M_OUTLINE.use_backface_culling = True

def assign(ob, mat):
    ob.data.materials.clear()
    ob.data.materials.append(mat)

assign(body, M_BLACK)
assign(bpy.data.objects["Head"], M_WHITE)
assign(bpy.data.objects["HandBall"], M_WHITE)
assign(bpy.data.objects["Mouth"], M_MOUTH)
assign(bpy.data.objects["ScarfBand"], M_BLUE)
assign(bpy.data.objects["ScarfTail"], M_BLUE)

def add_outline(ob, thickness):
    ob.data.materials.append(M_OUTLINE)
    mod = ob.modifiers.new("Outline", 'SOLIDIFY')
    mod.thickness = thickness
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.use_rim = False
    mod.material_offset = 1
    mod.material_offset_rim = 1
    mod.use_quality_normals = True
    return mod

add_outline(bpy.data.objects["Head"], 0.040)
add_outline(bpy.data.objects["HandBall"], 0.020)
add_outline(body, 0.006)
add_outline(bpy.data.objects["ScarfBand"], 0.007)
# tail outline removed: solidify hull caused banding on the thin cloth

# ---------------------------------------------------------------- armature
arm_data = bpy.data.armatures.new("StickmanRig")
arm = bpy.data.objects.new("StickmanRig", arm_data)
scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
eb = arm_data.edit_bones

def bone(name, head, tail, parent=None, connect=False):
    b = eb.new(name)
    b.head = head; b.tail = tail
    if parent:
        b.parent = eb[parent]
        b.use_connect = connect
    return b

bone("hips", (0, 0, 0.98), (0, 0, 1.10))
bone("spine", (0, 0, 1.10), (0, 0, 1.22), "hips", True)
bone("chest", (0, 0, 1.22), (0, 0, 1.30), "spine", True)
bone("neck", (0, 0, 1.30), (0, 0, 1.40), "chest", True)
bone("head", (0, 0, 1.40), (0, 0, 1.95), "neck", True)
for s, sx in (("L", 1), ("R", -1)):
    bone("shoulder."+s, (0, 0, 1.24), (sx*0.055, 0, 1.225), "chest")
    bone("upper_arm."+s, (sx*0.055, 0, 1.225), (sx*0.25, 0, 1.08), "shoulder."+s, True)
    bone("forearm."+s, (sx*0.25, 0, 1.08), (sx*0.43, 0, 0.93), "upper_arm."+s, True)
    bone("hand."+s, (sx*0.43, 0, 0.93), (sx*0.56, 0, 0.83), "forearm."+s, True)
    bone("thigh."+s, (sx*0.035, 0, 0.95), (sx*0.06, 0, 0.52), "hips")
    bone("shin."+s, (sx*0.06, 0, 0.52), (sx*0.07, 0, 0.075), "thigh."+s, True)
    bone("foot."+s, (sx*0.07, 0, 0.075), (sx*0.075, -0.21, 0.042), "shin."+s, True)
bone("scarf", (0.20, -0.02, 1.25), (0.33, -0.13, 1.02), "chest")
bone("scarf_tip", (0.33, -0.13, 1.02), (0.38, -0.20, 0.77), "scarf", True)
bpy.ops.object.mode_set(mode='OBJECT')
print("BONES", len(arm_data.bones))

# ---------------------------------------------------------------- skinning
def bind_auto(ob):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    ob.select_set(True); arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')

def bind_rigid(ob, bone_name):
    vg = ob.vertex_groups.new(name=bone_name)
    vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    mod = ob.modifiers.new("Armature", 'ARMATURE')
    mod.object = arm
    ob.parent = arm

for bn in ("scarf", "scarf_tip"):
    arm.data.bones[bn].use_deform = False
bind_auto(body)
for bn in ("scarf", "scarf_tip"):
    arm.data.bones[bn].use_deform = True
for gname in ("scarf", "scarf_tip"):
    if gname in body.vertex_groups:
        body.vertex_groups.remove(body.vertex_groups[gname])
# renormalize
for v in body.data.vertices:
    tot = sum(g.weight for g in v.groups)
    if tot > 0:
        for g in v.groups:
            g.weight /= tot
bind_rigid(bpy.data.objects["Head"], "head")
bind_rigid(bpy.data.objects["Mouth"], "head")
bind_rigid(bpy.data.objects["HandBall"], "hand.L")
bind_rigid(bpy.data.objects["ScarfBand"], "chest")

# scarf tail: blend from chest (top) to scarf bones (lower)
tail = bpy.data.objects["ScarfTail"]
vg_chest = tail.vertex_groups.new(name="chest")
vg_s = tail.vertex_groups.new(name="scarf")
vg_t = tail.vertex_groups.new(name="scarf_tip")
zs = [v.co.z for v in tail.data.vertices]
ztop, zbot = max(zs), min(zs)
for v in tail.data.vertices:
    u = (ztop - v.co.z) / max(ztop - zbot, 1e-6)  # 0 top, 1 bottom
    if u < 0.15:
        w_chest = 1.0 - u/0.15*0.5
    else:
        w_chest = 0.5 * max(0.0, 1 - (u-0.15)/0.35)
    rest = 1 - w_chest
    w_tip = min(1.0, max(0.0, (u - 0.35) / 0.5)) * rest
    w_s = rest - w_tip
    if w_chest > 0: vg_chest.add([v.index], w_chest, 'REPLACE')
    if w_s > 0: vg_s.add([v.index], w_s, 'REPLACE')
    if w_tip > 0: vg_t.add([v.index], w_tip, 'REPLACE')
mod = tail.modifiers.new("Armature", 'ARMATURE'); mod.object = arm
tail.parent = arm

# check body weights coverage
unweighted = [v.index for v in body.data.vertices if not v.groups]
print("BODY unweighted verts:", len(unweighted), "groups:", [g.name for g in body.vertex_groups])

# ---------------------------------------------------------------- poses
# store poses as actions
def reset_pose():
    for pb in arm.pose.bones:
        pb.rotation_mode = 'XYZ'
        pb.rotation_euler = (0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)

def rot_world(pb, axis, angle):
    """Rotate pose bone about a world axis through its head. Build the pose-space
    basis change explicitly (matrix assignment gets clobbered by child updates)."""
    bpy.context.view_layer.update()
    R = Matrix.Rotation(angle, 3, Vector(axis))
    Mw = pb.matrix.to_3x3()
    local = Mw.inverted() @ R @ Mw
    pb.rotation_euler = (local @ pb.rotation_euler.to_matrix()).to_euler('XYZ')
    bpy.context.view_layer.update()

X = (1, 0, 0); Y = (0, 1, 0); Z = (0, 0, 1)
PB = arm.pose.bones

def key_all(frame):
    for pb in arm.pose.bones:
        pb.keyframe_insert("rotation_euler", frame=frame)
        pb.keyframe_insert("location", frame=frame)

arm.animation_data_create()

def new_action(name):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    arm.animation_data.action = act
    return act

# --- Rest / A-pose : frame 1 of action "Rest_APose"
reset_pose()
act_rest = new_action("Rest_APose")
key_all(1)

def pose_reference_walk():
    """Match the reference: mid-stride walk, arms hanging, ball hand on character left."""
    reset_pose()
    # arms drop from A-pose (~37deg below horizontal) to hanging ~12deg from vertical
    # left arm (+X): rotate about Y negative? rotation around Y: positive rotates +X toward -Z? 
    # Right-hand rule about +Y: +X goes to -Z. For left arm pointing +X and down, rotate about Y positive to swing down.
    rot_world(PB["upper_arm.L"], Y, math.radians(36))
    rot_world(PB["forearm.L"], Y, math.radians(4))
    rot_world(PB["upper_arm.R"], Y, math.radians(-34))
    rot_world(PB["forearm.R"], Y, math.radians(-4))
    # slight arm swing: left arm (ball) forward, right arm back
    rot_world(PB["upper_arm.L"], X, math.radians(-10))
    rot_world(PB["upper_arm.R"], X, math.radians(12))
    # legs: stride. Left leg forward (-Y), right leg back
    rot_world(PB["thigh.L"], X, math.radians(-22))
    rot_world(PB["shin.L"], X, math.radians(6))
    rot_world(PB["thigh.R"], X, math.radians(18))
    rot_world(PB["shin.R"], X, math.radians(10))
    rot_world(PB["thigh.L"], Y, math.radians(-3))
    rot_world(PB["thigh.R"], Y, math.radians(3))
    # feet point outward a little
    rot_world(PB["foot.L"], Z, math.radians(18))
    rot_world(PB["foot.R"], Z, math.radians(-18))

pose_reference_walk()
act_walkpose = new_action("Reference_WalkPose")
key_all(1)

# --- walk cycle, 12 frames + loop frame
def walk_cycle(frame_count=12):
    reset_pose()
    act = new_action("Walk_Cycle")
    for f in range(frame_count + 1):
        ph = 2*math.pi * f / frame_count
        reset_pose()
        # arms hang down
        swing = math.sin(ph)
        rot_world(PB["upper_arm.L"], Y, math.radians(28))
        rot_world(PB["upper_arm.R"], Y, math.radians(-28))
        # arm swing opposite to legs: left leg forward when left arm back
        rot_world(PB["upper_arm.L"], X, math.radians(22) * swing)
        rot_world(PB["upper_arm.R"], X, math.radians(-22) * swing)
        rot_world(PB["forearm.L"], X, math.radians(-8) - math.radians(6)*swing)
        rot_world(PB["forearm.R"], X, math.radians(-8) + math.radians(6)*swing)
        # legs
        rot_world(PB["thigh.L"], X, math.radians(-24) * swing)
        rot_world(PB["thigh.R"], X, math.radians(24) * swing)
        # knees bend on the back swing / passing
        bendL = max(0.0, -swing) * 22 + max(0.0, math.cos(ph)) * 10
        bendR = max(0.0, swing) * 22 + max(0.0, -math.cos(ph)) * 10
        rot_world(PB["shin.L"], X, math.radians(bendL))
        rot_world(PB["shin.R"], X, math.radians(bendR))
        rot_world(PB["foot.L"], X, math.radians(-bendL*0.4))
        rot_world(PB["foot.R"], X, math.radians(-bendR*0.4))
        # bob
        PB["hips"].location = (0, 0, 0)  # local
        bob = 0.025 * (1 - math.cos(2*ph)) / 2
        # hips bone local Y is along bone (up)
        PB["hips"].location = (0, -bob, 0)
        # scarf sway
        rot_world(PB["scarf"], X, math.radians(6) * math.sin(ph + 0.8))
        rot_world(PB["scarf_tip"], X, math.radians(8) * math.sin(ph + 1.6))
        key_all(f + 1)
    return act

walk_cycle(12)
arm.animation_data.action = act_walkpose

bpy.ops.wm.save_as_mainfile(filepath=OUT + "/work_rigged.blend")
print("RIG OK")
