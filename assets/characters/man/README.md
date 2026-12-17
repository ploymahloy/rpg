# man

Bathroom-sign pictogram character: capsule volumes, Mixamo-rigged.

## Paths

| Role | Path |
|------|------|
| Source | `assets/characters/man/man.blend` |
| Runtime GLB | `public/models/man.glb` |
| Reference | `assets/characters/man/reference_men_sign.png` |

Prior characters stay on disk: `public/models/character_v2.glb`, `public/models/caveman.glb`.

## Animations

| Clip name | Use |
|-----------|-----|
| `mixamo.com.007` | Idle |
| `mixamo.com.002` | Run |

## Bone contract

- Armature object: `Walk`
- Bone names: Mixamo `mixamorig:*` (unchanged)
- Stock Mixamo rest pose (T/A-pose)
- Single `Body` mesh made of **separate capsule islands** (no remesh bridges across arm/torso gaps)
- **Hard exclusive weights**: each mesh island → exactly one Mixamo bone (prevents soft-skin webbing)
- No `Club` / `ClubSocket`

## Materials

- `ManBody`: soft off-white / light gray Principled BSDF

## Re-export

Select `Walk` + `Body`. Export with skins + animations, `export_apply=False`.
