# character_v2

Source Blender file and export notes for the Mixamo-compatible caveman character.

## Paths

| Role | Path |
|------|------|
| Source | `assets/characters/character_v2/character_v2.blend` |
| Runtime GLB | `public/models/character_v2.glb` |

Do not overwrite `public/models/caveman.glb`; it stays on disk as the original source of the Mixamo clips.

## Animations

Both clips are baked into `character_v2.glb` (copied from `caveman.glb` in Blender, so the names are unchanged):

| Clip name | Use | Length |
|-----------|-----|--------|
| `mixamo.com.007` | Idle | ~11.4 s (273 frames) |
| `mixamo.com.002` | Run | ~0.7 s (17 frames) |

- Stored as actions on `Walk` (fake user on, slot `OBWalk`); the blend is saved with no active action, in rest pose
- Bone `location` keys are in metres (scaled 0.01 from the cm-scale caveman rig); bones use quaternion rotation
- To preview in Blender: `ad = Walk.animation_data; ad.action = a; ad.action_slot = a.slots[0]`

## Game wiring

- Default player: `CHARACTER_URL = '/models/character_v2.glb'` in `src/App.tsx`, playing the clips above by name from this GLB's own `animations`
- Key `E` toggles `Club.visible` (starts visible); `ClubSocket` stays parented to the hand, only the mesh hides

## Bone contract

- Armature object: `Walk`
- Bone names are **unchanged Mixamo** names (`mixamorig:…`), matching `caveman.glb`
- Required examples: `mixamorig:Hips`, `mixamorig:RightHand`, `mixamorig:LeftHand`
- Full set: 25 bones (hips → legs/toes, spine chain, arms, neck/head)
- `Body` is object-parented to `Walk` with an Armature modifier + vertex groups named after those bones
- Do **not** rename bones when editing or re-exporting

## Club socket

Hierarchy (Blender and GLB):

```
Walk
├── Body          (skinned mesh)
└── mixamorig:Hips … → mixamorig:RightHand
                          └── ClubSocket   (empty, bone-parented to RightHand)
                                └── Club   (rigid mesh, wood/stone materials)
```

- Equip / unequip by parenting or visibility on `Club` / `ClubSocket`
- Grip alignment lives in `Club` local transform under the socket; keep socket at identity on the hand unless intentionally offsetting

## Scale / units

- Metric, unit scale `1.0` (1 Blender unit = 1 m)
- Object scales are `(1, 1, 1)`
- Character stands ~1.87 m tall to the top of the hair (feet at Z=0)

## Materials

Flat Principled BSDF only (no image textures):

- Body: `Skin`, `Cloth`, `Hair`, `Eyes`
- Club: `ClubWood`, `ClubStone`

## Re-export (Blender 5.2)

1. Open `character_v2.blend`
2. Select only `Walk`, `Body`, `ClubSocket`, `Club` (exclude Camera/Light)
3. File → Export → glTF 2.0, or run:

```python
import bpy

keep = {"Walk", "Body", "ClubSocket", "Club"}
for o in bpy.data.objects:
    o.select_set(o.name in keep)
bpy.context.view_layer.objects.active = bpy.data.objects["Walk"]

bpy.ops.export_scene.gltf(
    filepath="/absolute/path/to/rpg/public/models/character_v2.glb",
    export_format="GLB",
    use_selection=True,
    export_animations=True,
    export_skins=True,
    export_apply=False,          # keep armature as skin, do not bake
    export_yup=True,
    export_texcoords=True,
    export_normals=True,
    export_materials="EXPORT",
    export_rest_position_armature=True,
    export_def_bones=False,
    export_leaf_bone=False,
    export_morph=False,
    export_all_influences=False,
    export_influence_nb=4,
)
```

Notes:

- `export_apply=False` is required so the Armature modifier exports as a glTF skin
- `export_animations=True` exports every action on `Walk`; keep only `mixamo.com.007` and `mixamo.com.002` in the blend
- Verify after export: 1 skin, both clip names in `animations`, and `Club ← ClubSocket ← mixamorig:RightHand`
- Influences are capped at 4 joints per vertex (Blender may warn and normalize)
