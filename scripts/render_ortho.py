"""Render helper.
usage: blender -b -P render.py -- blend action frame outpath view transparent(0/1) res [samples]
views: front, back, left, right, tq, hero, tqback
"""
import bpy, math, sys
from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]
blend, action, frame, out, view, transp, res = a[0], a[1], int(a[2]), a[3], a[4], int(a[5]), int(a[6])
bpy.ops.wm.open_mainfile(filepath=blend)
scene = bpy.context.scene
arm = bpy.data.objects["StickmanRig"]
if action != "none":
    arm.animation_data.action = bpy.data.actions[action]
    if hasattr(arm.animation_data, "action_slot") and bpy.data.actions[action].slots:
        try:
            arm.animation_data.action_slot = bpy.data.actions[action].slots[0]
        except Exception as e:
            print("slot", e)
scene.frame_set(frame)

scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x = res
scene.render.resolution_y = int(res * 1.25) if view in ("hero",) else res
scene.render.film_transparent = bool(transp)
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'
try:
    scene.eevee.taa_render_samples = 32
except Exception:
    pass

world = bpy.data.worlds.new("W"); scene.world = world
bg = world.node_tree.nodes.get('Background') if world.node_tree else None
if bg is None:
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
bg.inputs[0].default_value = (0.93, 0.93, 0.95, 1)
bg.inputs[1].default_value = 0.6

# key light from upper front-left (viewer's left => -X, -Y)
sun = bpy.data.lights.new("Key", 'SUN'); sun.energy = 3.0; sun.angle = math.radians(8)
so = bpy.data.objects.new("Key", sun); scene.collection.objects.link(so)
d = Vector((0.45, 0.8, -0.7)).normalized()  # direction light travels: from front-left toward back
so.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()

cam = bpy.data.cameras.new("Cam"); cam.type = 'ORTHO'; cam.ortho_scale = float(__import__("os").environ.get("ORTHO","2.30"))
co = bpy.data.objects.new("Cam", cam); scene.collection.objects.link(co)
scene.camera = co
target = Vector((0, 0, 1.04))
dist = 6
views = {
 'front': Vector((0, -dist, 1.04)),
 'back': Vector((0, dist, 1.04)),
 'left': Vector((dist, 0, 1.04)),    # camera on +X = character's left side
 'right': Vector((-dist, 0, 1.04)),
 'tq': Vector((dist*0.62, -dist*0.78, 1.45)),
 'tqback': Vector((-dist*0.62, dist*0.78, 1.45)),
 'hero': Vector((2.6, -5.4, 1.9)),
}
if view == "hero":
    cam.type = 'PERSP'; cam.lens = 70
    target = Vector((0, 0, 1.02))
co.location = views[view]
co.rotation_euler = (target - co.location).to_track_quat('-Z', 'Y').to_euler()
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("WROTE", out)
