# Blue Scarf Stickman

![Blue Scarf Stickman hero render](renders/hero.png)

A cel-shaded, rigged stickman game character with a white round head, a simple black mouth, dark limbs, one white ball hand, and a blue scarf. The source file was made with Blender 5.3.1. This repository includes 3D model formats, a Roblox FBX, rendered views, and 2D sprites.

## Turnaround

![Blue Scarf Stickman turnaround](sprites/turnaround_sheet.png)

Individual transparent PNGs (567 × 997) are in [sprites/turnaround/](sprites/turnaround/). Larger renders: [front](renders/front.png), [three-quarter](renders/three_quarter.png), [side](renders/side.png), [back](renders/back.png), and [rest A-pose](renders/rest_apose_front.png).

## Walk cycle

![Blue Scarf Stickman walk cycle](sprites/walk_cycle_sheet.png)

The 12 individual transparent frames (314 × 564 each) are `sprites/walk/walk_01.png` through `sprites/walk/walk_12.png`. Play them in order and loop back to the first frame.

## Formats

| Format | Files | Contents |
| --- | --- | --- |
| Blender | [models/blue_scarf_stickman.blend](models/blue_scarf_stickman.blend) | Editable source with rig, animations, and original cel-shaded materials |
| GLB | [models/blue_scarf_stickman.glb](models/blue_scarf_stickman.glb) | Self-contained binary glTF with mesh, rig, and animations |
| glTF | [models/blue_scarf_stickman.gltf](models/blue_scarf_stickman.gltf), [models/blue_scarf_stickman.bin](models/blue_scarf_stickman.bin) | Same content as the GLB; keep both files together |
| FBX | [models/blue_scarf_stickman.fbx](models/blue_scarf_stickman.fbx) | Rigged, animated model for game engines |
| OBJ | [models/blue_scarf_stickman.obj](models/blue_scarf_stickman.obj), [models/blue_scarf_stickman.mtl](models/blue_scarf_stickman.mtl) | Static rest-pose mesh; no rig or animation; keep both files together |
| Roblox FBX | [roblox/blue_scarf_stickman_roblox.fbx](roblox/blue_scarf_stickman_roblox.fbx) | Rigged export scaled toward about 5 studs in height |
| PNG | [renders/](renders/), [sprites/](sprites/) | Rendered views and transparent 2D sprites |

## Geometry

The Blender file contains **17,824 vertices** and **35,616 triangles** across six skinned meshes. These counts include the baked outline geometry. Game engines may report a different vertex count because importing can split vertices at material boundaries or normals.

| Mesh | Vertices | Triangles | Materials |
| --- | ---: | ---: | --- |
| `Body` | 6,932 | 13,856 | `Toon_Black`, `Outline_Black` |
| `HandBall` | 1,228 | 2,448 | `Toon_White`, `Outline_Black` |
| `Head` | 3,028 | 6,048 | `Toon_White`, `Outline_Black` |
| `Mouth` | 282 | 560 | `Mouth_Black` |
| `ScarfBand` | 3,456 | 6,912 | `Toon_ScarfBlue`, `Outline_Black` |
| `ScarfTail` | 2,898 | 5,792 | `Toon_ScarfBlue` |
| **Total** | **17,824** | **35,616** | |

All materials use flat colors. The meshes have no UV maps or image textures.

## Rig and animations

The armature `StickmanRig` has **21 bones**, all deform bones. `.L` is the character's left side and `.R` is its right side.

```text
hips
├── spine
│   └── chest
│       ├── neck
│       │   └── head
│       ├── shoulder.L → upper_arm.L → forearm.L → hand.L
│       ├── shoulder.R → upper_arm.R → forearm.R → hand.R
│       └── scarf → scarf_tip
├── thigh.L → shin.L → foot.L
└── thigh.R → shin.R → foot.R
```

| Action | Blender frames | Description |
| --- | --- | --- |
| `Rest_APose` | 1 | Rest A-pose |
| `Reference_WalkPose` | 1 | Static mid-stride pose matching the reference design |
| `Walk_Cycle` | 1–13 at 24 fps | 12-frame walk with frame 13 closing the loop |

The standard model is about 2.1 meters tall. Blender uses Z-up, and the character faces −Y. The exported files are Y-up.

## Cel shading

Open the `.blend` file and render with **EEVEE** to see the original look. The materials `Toon_White`, `Toon_Black`, and `Toon_ScarfBlue` pass diffuse lighting through Shader to RGB and a constant three-step Color Ramp, producing hard bands of shadow, midtone, and highlight.

The outline is an **inverted hull**: an expanded shell with reversed normals, assigned the black `Outline_Black` material with backface culling enabled. `Head`, `HandBall`, `Body`, and `ScarfBand` have outline shells. `ScarfTail` has no shell because it caused banding on the thin cloth, and `Mouth` uses flat `Mouth_Black`. The shells are already baked into the mesh.

Blender's toon node networks do not transfer to game-engine formats. Recreate the stepped lighting in your engine, and keep backface culling enabled for `Outline_Black`. The GLB and glTF exports also store white emission (`emissiveFactor` of 1, 1, 1) on the three toon materials; disable that emission after importing those files so the materials do not appear washed out. For 2D use, the provided sprites already contain the rendered cel shading.

## How to use

### Unity

1. Drag `models/blue_scarf_stickman.fbx` into the Project window's `Assets` folder.
2. In the **Rig** tab, choose **Generic** animation type for the simplest setup, then apply. Humanoid retargeting requires mapping the bones manually if Unity does not map them automatically.
3. In the **Animation** tab, enable **Loop Time** for the walk clip and add the clips to an Animator Controller.
4. Assign toon materials, and use a front-face-culling material (cull back faces) for the outline. For 2D, import the sprite PNGs as **Sprite (2D and UI)**.

### Godot

1. Copy `models/blue_scarf_stickman.glb` into a Godot 4 project. Godot imports it natively.
2. Drag the imported scene into your scene tree and select animations on its `AnimationPlayer`. Set the walk animation to loop.
3. Replace the imported surface materials with toon shaders as needed. For the outline material, enable back-face culling. For 2D, use `AnimatedSprite2D` with the walk frames.

### three.js (web)

Install `three` and serve the GLB from your site (for example, from Vite's `public/` directory).

```js
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";

const gradientMap = new THREE.DataTexture(
  new Uint8Array([110, 185, 255]), 3, 1, THREE.RedFormat
);
gradientMap.minFilter = THREE.NearestFilter;
gradientMap.magFilter = THREE.NearestFilter;
gradientMap.generateMipmaps = false;
gradientMap.unpackAlignment = 1;
gradientMap.needsUpdate = true;

const clock = new THREE.Clock();
let mixer;

new GLTFLoader().load("/models/blue_scarf_stickman.glb", (gltf) => {
  gltf.scene.traverse((obj) => {
    if (!obj.isMesh) return;
    const convert = (m) => {
      if (m.name === "Outline_Black" || m.name === "Mouth_Black") {
        return new THREE.MeshBasicMaterial({ color: 0x000000, side: THREE.FrontSide });
      }
      return new THREE.MeshToonMaterial({
        color: m.color.clone(), gradientMap, side: m.side
      });
    };
    obj.material = Array.isArray(obj.material)
      ? obj.material.map(convert)
      : convert(obj.material);
  });
  scene.add(gltf.scene);
  mixer = new THREE.AnimationMixer(gltf.scene);
  const walk = THREE.AnimationClip.findByName(gltf.animations, "Walk_Cycle");
  if (walk) mixer.clipAction(walk).play();
});

// Add a light to the scene, and call this from your render loop.
function updateCharacter() {
  mixer?.update(clock.getDelta());
}
```

### Roblox Studio

1. In Roblox Studio, open the **3D Importer** (Avatar or Home tab, **Import 3D**) and select `roblox/blue_scarf_stickman_roblox.fbx`.
2. Confirm that the importer detects a **rigged** model with its bones, then import it as a rigged model.
3. Place the imported model in the workspace and check its scale. It uses a custom 21-bone rig, so it is not a ready-made R15 player avatar. Select the model in the Animation Editor to apply bone animations.
4. If needed, set MeshPart colors to match the white head and hand, dark body, and blue scarf. Roblox does not reproduce Blender's toon shader automatically.

## Build scripts

The scripts in [scripts/](scripts/) are the Blender scripts used to build this character. The build and export scripts use the original working directory `/workspace/characters/blue-scarf-stickman`; change `OUT` at the top of each script before running them, and create the `models/` and `roblox/` output folders.

```sh
blender -b -P scripts/build_geometry.py
blender -b -P scripts/rig_and_materials.py
blender -b -P scripts/export_all.py
blender -b -P scripts/render.py -- "$PWD/models/blue_scarf_stickman.blend" Reference_WalkPose 1 "$PWD/hero.png" hero 0 1280
```

The first script builds the meshes, the second adds materials, the rig, and animations, and the third applies the outlines and exports every format. Rebuilding may differ from the finished files if those files received later adjustments; use the files in `models/` for the finished character. The builder scripts overwrite their intermediate and output files, so run them in a separate working directory.

## Downloading

All files are stored in regular Git. No Git LFS is required.

## First-Person Variant

![First-person look-down walk, mid-stride](first_person/renders/fp_walk_lookdown_legs.png)

The first-person variant is the same Blue Scarf Stickman, set up for a camera placed in the character's head. The head, mouth, scarf, and upper torso are hidden from that camera, so the view shows the stub arm with the white outlined circle hand in front of you, and the legs and feet walking below when you look down. The meshes, tube thickness, black toon materials, and outline are the same as the base character.

### Camera setup

The camera `FP_Camera` is parented to the `head` bone of `StickmanRig`, so the head motion in the walk animation moves the camera.

| Setting | Value |
| --- | --- |
| Eye position | `(0, 0.40, 1.72)` in Blender space, about 0.18 m behind the earlier setup so the trailing leg stays in front of the camera when looking down |
| Default pitch | 10° down, vertical field of view 80° |
| Look-down view | 45° down, vertical field of view 90°, lens shift Y −0.12, yaw 18° so the two legs separate on screen |
| Near clip | 0.03 |
| Hidden from the first-person camera | `Head`, `Mouth`, `ScarfBand`, `ScarfTail`, `UpperBody_FPHidden` |

In the exported files the head, mouth, and scarf are included and tagged with the custom property `first_person_hidden = true`, so a game can hide them by name or by that property. `UpperBody_FPHidden` is the upper-body part of the body mesh and should also be hidden in first person; the arms and legs stay in the `Body` mesh.

### Animations

| Action | Blender frames | Description |
| --- | --- | --- |
| `FP_Idle` | 1–48 at 24 fps | Gentle idle |
| `FP_Walk` | 1–25 at 24 fps | 24-frame looping walk (frame 25 repeats frame 1). The legs swing forward and back with the feet lifting and planting, the left arm and circle hand bob and swing in view, and the head bobs twice and sways once per loop, which gives the camera a light bob and sway. |

[preview.mp4](first_person/preview.mp4) is a 5-second, 1280 × 720, 24 fps loop of `FP_Walk` from the look-down view. Other views: [idle forward](first_person/renders/fp_idle_forward.png), [walk forward](first_person/renders/fp_walk_forward.png), and [third-person view of the camera setup](first_person/renders/fp_third_person_camera.png).

### Files

| File | Contents |
| --- | --- |
| [first_person/blue_scarf_stickman_fp.blend](first_person/blue_scarf_stickman_fp.blend) | Blender source with the rig, `FP_Camera`, and both first-person actions |
| [first_person/blue_scarf_stickman_fp.glb](first_person/blue_scarf_stickman_fp.glb) | Rigged GLB with `FP_Idle`, `FP_Walk`, and the camera. The toon materials have no emission. |
| [first_person/blue_scarf_stickman_fp.fbx](first_person/blue_scarf_stickman_fp.fbx) | Rigged FBX with both actions and the camera |
| [first_person/roblox/blue_scarf_stickman_fp_roblox.fbx](first_person/roblox/blue_scarf_stickman_fp_roblox.fbx) | Same FBX scaled toward about 5 studs in height |
| [first_person/preview.mp4](first_person/preview.mp4) | Look-down walk preview |
| [first_person/renders/](first_person/renders/) | First-person renders |

### Using the first-person variant

**Unity.** Import `first_person/blue_scarf_stickman_fp.fbx`, set the rig to **Generic**, and enable **Loop Time** on `FP_Walk` and `FP_Idle`. Put the player camera at the imported `FP_Camera`, or parent your own camera to the `head` bone with a near clip plane of about 0.03. Hide `Head`, `Mouth`, `ScarfBand`, `ScarfTail`, and `UpperBody_FPHidden`, then play `FP_Walk` while moving.

**Godot.** Import `first_person/blue_scarf_stickman_fp.glb`. Use its `AnimationPlayer` and set `FP_Walk` to loop. Make the imported `FP_Camera` current, set its near plane to 0.03, and hide the objects listed above. Pitch the camera down about 45° when you want the legs in view.

**three.js.** Load the GLB with `GLTFLoader`, play `FP_Walk` with an `AnimationMixer`, and use the camera stored in the file:

```js
new GLTFLoader().load("/first_person/blue_scarf_stickman_fp.glb", (gltf) => {
  scene.add(gltf.scene);
  for (const name of ["Head", "Mouth", "ScarfBand", "ScarfTail", "UpperBody_FPHidden"]) {
    const obj = gltf.scene.getObjectByName(name);
    if (obj) obj.visible = false;
  }
  const fpCam = gltf.cameras.find((c) => c.name === "FP_Camera");
  fpCam.near = 0.03;
  fpCam.updateProjectionMatrix();
  const mixer = new THREE.AnimationMixer(gltf.scene);
  const walk = THREE.AnimationClip.findByName(gltf.animations, "FP_Walk");
  if (walk) mixer.clipAction(walk).play();
});
```

Render with `fpCam` instead of your orbit camera. Because the camera is attached to the head bone, the walk animation supplies the bob.

**Roblox Studio.** Import `first_person/roblox/blue_scarf_stickman_fp_roblox.fbx` with the **3D Importer** as a rigged model. In a first-person LocalScript, set the camera to follow the head, hide the head, scarf, and upper-body parts locally, and play `FP_Walk` on the model's `AnimationController` while the character moves. Roblox does not use the Blender camera object, so set the look-down pitch in your own camera script.
