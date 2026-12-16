# character_v2

Source Blender file and export notes for the Mixamo-compatible caveman character.

## Paths

| Role | Path |
|------|------|
| Source | `assets/characters/character_v2/character_v2.blend` |
| Runtime GLB | `public/models/character_v2.glb` |

Do not overwrite `public/models/caveman.glb`. Game wiring of this asset is out of scope for the asset pass.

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
- Character stands ~1.8 m tall (feet near Z=0)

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
    export_animations=False,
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
- Animations are omitted for this asset (`export_animations=False`); clips can be added later
- Influences are capped at 4 joints per vertex (Blender may warn and normalize)
