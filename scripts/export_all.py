"""Export Blue Scarf Stickman to glb, gltf, fbx, obj, and Roblox FBX."""
import bpy, os, math
from mathutils import Matrix

OUT = "/workspace/characters/blue-scarf-stickman"
MODELS = OUT + "/models"
ROBLOX = OUT + "/roblox"
os.makedirs(MODELS, exist_ok=True)
os.makedirs(ROBLOX, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=OUT + "/work_rigged.blend")
scene = bpy.context.scene
arm = bpy.data.objects["StickmanRig"]

# Apply outline modifiers (keep armature) so outlines survive export.
dg = bpy.context.evaluated_depsgraph_get()
for ob in list(scene.objects):
    if ob.type != 'MESH':
        continue
    sol = [m for m in ob.modifiers if m.type == 'SOLIDIFY']
    if not sol:
        continue
    # evaluate only solidify: temporarily disable armature
    arm_mods = [m for m in ob.modifiers if m.type == 'ARMATURE']
    for m in arm_mods:
        m.show_viewport = False
    dg = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    for m in sol:
        ob.modifiers.remove(m)
    for m in arm_mods:
        m.show_viewport = True
    old = ob.data
    ob.data = new
    bpy.data.meshes.remove(old)

# Put the reference walk pose on the exported default? Keep rest pose as default,
# store poses as actions. Set rest.
rest = bpy.data.actions["Rest_APose"]
arm.animation_data.action = rest
try:
    arm.animation_data.action_slot = rest.slots[0]
except Exception:
    pass
scene.frame_set(1)

# NLA tracks so all actions export
arm.animation_data.action = None
for act_name in ("Rest_APose", "Reference_WalkPose", "Walk_Cycle"):
    act = bpy.data.actions[act_name]
    tr = arm.animation_data.nla_tracks.new()
    tr.name = act_name
    strip = tr.strips.new(act_name, 1, act)
    try:
        if act.slots:
            strip.action_slot = act.slots[0]
    except Exception as e:
        print("slot", e)

bpy.ops.wm.save_as_mainfile(filepath=MODELS + "/blue_scarf_stickman.blend")

# GLB
bpy.ops.export_scene.gltf(
    filepath=MODELS + "/blue_scarf_stickman.glb",
    export_format='GLB',
    export_animations=True,
    export_animation_mode='NLA_TRACKS',
    export_skins=True,
    export_yup=True,
    export_apply=False,
)
bpy.ops.export_scene.gltf(
    filepath=MODELS + "/blue_scarf_stickman.gltf",
    export_format='GLTF_SEPARATE',
    export_animations=True,
    export_animation_mode='NLA_TRACKS',
    export_skins=True,
    export_yup=True,
)

# FBX
bpy.ops.export_scene.fbx(
    filepath=MODELS + "/blue_scarf_stickman.fbx",
    use_selection=False,
    add_leaf_bones=False,
    bake_anim=True,
    bake_anim_use_nla_strips=True,
    bake_anim_use_all_actions=True,
    mesh_smooth_type='FACE',
    path_mode='COPY',
    embed_textures=True,
    axis_forward='-Z',
    axis_up='Y',
)

# OBJ (rest pose, evaluated)
bpy.ops.wm.obj_export(
    filepath=MODELS + "/blue_scarf_stickman.obj",
    export_materials=True,
    export_triangulated_mesh=False,
    forward_axis='NEGATIVE_Z',
    up_axis='Y',
    apply_modifiers=True,
)

# Roblox FBX: scale so character is ~5 studs tall, Y up, facing -Z
# duplicate scene objects and scale
factor = 5.0 / 2.13
for ob in scene.objects:
    if ob.parent is None:
        ob.scale = ob.scale * factor
bpy.context.view_layer.update()
bpy.ops.export_scene.fbx(
    filepath=ROBLOX + "/blue_scarf_stickman_roblox.fbx",
    use_selection=False,
    add_leaf_bones=False,
    bake_anim=True,
    bake_anim_use_nla_strips=True,
    mesh_smooth_type='FACE',
    path_mode='COPY',
    embed_textures=True,
    axis_forward='-Z',
    axis_up='Y',
    apply_scale_options='FBX_SCALE_ALL',
    global_scale=1.0,
)
print("EXPORT OK")
