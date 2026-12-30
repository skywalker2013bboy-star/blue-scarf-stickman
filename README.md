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

## First-Person Variant (Floating Stylized White Hands)

![First-person floating stylized white hands hero render](first_person/renders/fp_hero_hands.png)

The first-person variant replaces the arm/legs view with **two floating stylized white hands** (no arms — clean rounded Rayman-style floating wrist caps) rendered in heavy 3-band cel shading with a bold glossy specular, Fresnel rim highlight, and thick black inverted-hull outline to match Blue Scarf Stickman.

### Pose & Combat Sheets

![15 Expressions and Gestures](first_person/renders/fp_pose_sheet.png)

![17 Combat Poses](first_person/renders/fp_combat_sheet.png)

### Model Specs & Camera

| Spec | Value |
| --- | --- |
| Base Hand Mesh | Refined from Blender Studio Human Base Meshes v1.4.1 (`Hand  - Realistic`), licensed **CC0 1.0 Public Domain**, stylized in Blender 5.3.1 (slimmer palm, tapered simplified fingers, smoothed fine detail, sleek rounded wrist cap) |
| Export Poly Count | 11,652 vertices / 23,288 triangles total across both hands (including baked inverted-hull black outline; 5,826 verts / 11,644 tris per hand) |
| Rig (`StickmanHandsRig`) | 35 bones: `root`, `hand_anchor.L/R`, `wrist.L/R`, and 3 bones per finger & thumb (`thumb_01..03`, `index_01..03`, `middle_01..03`, `ring_01..03`, `pinky_01..03` mirrored L/R) |
| Camera (`FP_Camera`) | Eye at `(0, 0, 1.60)` looking `+Y`, 22 mm lens (~78.5° horizontal FOV), near clip `0.02` |
| GLB/FBX Materials | `Toon_White` and `Outline_Black` exported as non-emissive Principled BSDF (`emissiveFactor` omitted) so there is zero white glow washout in Unity, Godot, Unreal, or three.js |

### Included Poses & Animations (38 Actions)

All 32 poses (1-frame actions) and 6 multi-frame animations are embedded in the `.blend`, `.glb`, and `.fbx` files:

- **15 Expressions & Gestures:** `Pose_Idle_Relaxed`, `Pose_Open_Palm_Stop`, `Pose_Wave`, `Pose_Point`, `Pose_Thumbs_Up`, `Pose_Thumbs_Down`, `Pose_Peace`, `Pose_OK_Sign`, `Pose_Finger_Gun`, `Pose_Shrug_Hands`, `Pose_Clap_Ready`, `Pose_Grab_Reach`, `Pose_Beckon`, `Pose_Count_1_2_3`, `Pose_Fist`
- **17 Combat Poses:** `Combat_Guard_Boxing`, `Combat_Jab`, `Combat_Cross`, `Combat_Uppercut`, `Combat_Hook`, `Combat_Palm_Strike`, `Combat_Knife_Hand_Chop`, `Combat_Block_Cross_Arms`, `Combat_Claw_Swipe`, `Combat_Energy_Charge`, `Combat_Energy_Blast`, `Combat_Grapple_Grab`, `Combat_Parry`, `Combat_Taunt_Come_On`, `Combat_Victory_Fist_Pump`, `Combat_Kung_Fu_Crane`, `Combat_Double_Palm_Push`
- **6 Animations (24 fps):** `Anim_FP_Idle_Float` (48f loop), `Anim_FP_Walk_Bob` (24f loop), `Anim_Punch_Combo` (60f: Guard → Jab → Cross → Hook → Guard), `Anim_Block` (30f), `Anim_Chop` (30f), `Anim_Energy_Charge_Blast` (60f)

### Files

| File | Contents |
| --- | --- |
| [first_person/blue_scarf_stickman_fp_hands.blend](first_person/blue_scarf_stickman_fp_hands.blend) | Blender 5.3.1 source with heavy 3-band cel-shading + glossy rim shader, Solidify outline, `StickmanHandsRig`, `FP_Camera`, and all 38 actions |
| [first_person/blue_scarf_stickman_fp_hands.glb](first_person/blue_scarf_stickman_fp_hands.glb) | Rigged GLB with baked inverted-hull outline, non-emissive materials, `FP_Camera`, and all 38 actions |
| [first_person/blue_scarf_stickman_fp_hands.fbx](first_person/blue_scarf_stickman_fp_hands.fbx) | Rigged FBX with baked outline and all 38 actions |
| [first_person/renders/fp_hero_hands.png](first_person/renders/fp_hero_hands.png) | 1280 × 720 first-person hero render (`Pose_Idle_Relaxed`) |
| [first_person/renders/fp_pose_sheet.png](first_person/renders/fp_pose_sheet.png) | Labeled 15-pose expression & gesture sheet |
| [first_person/renders/fp_combat_sheet.png](first_person/renders/fp_combat_sheet.png) | Labeled 17-pose combat sheet |
