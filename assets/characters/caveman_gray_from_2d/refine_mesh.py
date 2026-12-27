import math
import bmesh
import bpy
from mathutils import Matrix, Vector

COL = bpy.data.collections["COL_Geo"]


def shade_flat(obj):
    for p in obj.data.polygons:
        p.use_smooth = False
    obj.data.update()


def link_geo(obj):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    COL.objects.link(obj)
    return obj


def new_obj(name, bm):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    link_geo(obj)
    shade_flat(obj)
    return obj


def delete_if_exists(name):
    obj = bpy.data.objects.get(name)
    if obj:
        mesh = obj.data if obj.type == "MESH" else None
        bpy.data.objects.remove(obj, do_unlink=True)
        if mesh and mesh.users == 0:
            bpy.data.meshes.remove(mesh)


def octa(name, loc, scale, rot_z=0.0, rot_y=0.0):
    bm = bmesh.new()
    sx, sy, sz = scale
    verts = [
        bm.verts.new((sx, 0, 0)),
        bm.verts.new((-sx, 0, 0)),
        bm.verts.new((0, sy, 0)),
        bm.verts.new((0, -sy, 0)),
        bm.verts.new((0, 0, sz)),
        bm.verts.new((0, 0, -sz)),
    ]
    faces = [
        (0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4),
        (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5),
    ]
    for f in faces:
        bm.faces.new([verts[i] for i in f])
    if rot_y:
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rot_y, 3, "Y"), verts=bm.verts)
    if rot_z:
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rot_z, 3, "Z"), verts=bm.verts)
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj(name, bm)


def icosphere(name, loc, radius, subdiv=1):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    return new_obj(name, bm)


def rebuild_body():
    delete_if_exists("SM_Caveman_Body")
    bm = bmesh.new()
    sides = 8
    rings = [
        (1.600, 0.020, 0.018),
        (1.552, 0.128, 0.118),
        (1.495, 0.188, 0.172),
        (1.425, 0.222, 0.208),
        (1.335, 0.230, 0.218),
        (1.245, 0.232, 0.224),
        (1.155, 0.238, 0.228),
        (1.070, 0.244, 0.232),
        (0.970, 0.248, 0.236),
        (0.870, 0.250, 0.238),
        (0.770, 0.246, 0.232),
        (0.670, 0.236, 0.222),
        (0.570, 0.220, 0.208),
        (0.490, 0.198, 0.186),
        (0.430, 0.160, 0.150),
    ]
    ring_verts = []
    for z, rx, ry in rings:
        vs = []
        for i in range(sides):
            a = -math.pi / 2 + i * (2 * math.pi / sides)
            vs.append(bm.verts.new((math.cos(a) * rx, math.sin(a) * ry, z)))
        ring_verts.append(vs)
    for r in range(len(ring_verts) - 1):
        for i in range(sides):
            bm.faces.new((
                ring_verts[r][i],
                ring_verts[r][(i + 1) % sides],
                ring_verts[r + 1][(i + 1) % sides],
                ring_verts[r + 1][i],
            ))
    top = bm.verts.new((0.0, 0.0, 1.608))
    bot = bm.verts.new((0.0, 0.0, 0.418))
    for i in range(sides):
        bm.faces.new((top, ring_verts[0][(i + 1) % sides], ring_verts[0][i]))
        bm.faces.new((bot, ring_verts[-1][i], ring_verts[-1][(i + 1) % sides]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj("SM_Caveman_Body", bm)


def rebuild_face():
    for n in (
        "SM_Caveman_Brow_L", "SM_Caveman_Brow_R",
        "SM_Caveman_Eye_L", "SM_Caveman_Eye_R",
        "SM_Caveman_Snout",
    ):
        delete_if_exists(n)

    def brow(name, x):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        # chunky hexagonal-ish brow by cutting corners via scale + slight taper
        for v in bm.verts:
            v.co.x *= 0.092
            v.co.y *= 0.048
            v.co.z *= 0.038
            if v.co.y < 0:
                v.co.z -= 0.006
                v.co.x *= 0.92
        sign = 1 if x > 0 else -1
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-10 * sign), 3, "Y"), verts=bm.verts)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(14), 3, "X"), verts=bm.verts)
        bmesh.ops.translate(bm, vec=(x, -0.214, 1.388), verts=bm.verts)
        return new_obj(name, bm)

    brow("SM_Caveman_Brow_L", 0.078)
    brow("SM_Caveman_Brow_R", -0.078)
    icosphere("SM_Caveman_Eye_L", (0.055, -0.222, 1.322), 0.032, 1)
    icosphere("SM_Caveman_Eye_R", (-0.055, -0.222, 1.322), 0.032, 1)

    bm = bmesh.new()
    sides = 7
    rings = [
        (-0.210, 0.095, 0.078, 1.242),
        (-0.290, 0.118, 0.095, 1.236),
        (-0.360, 0.108, 0.086, 1.230),
        (-0.415, 0.062, 0.050, 1.226),
    ]
    ring_verts = []
    for y, rx, rz, zc in rings:
        vs = []
        for i in range(sides):
            a = i * (2 * math.pi / sides) + 0.2
            vs.append(bm.verts.new((math.cos(a) * rx, y, zc + math.sin(a) * rz)))
        ring_verts.append(vs)
    for r in range(len(ring_verts) - 1):
        for i in range(sides):
            bm.faces.new((
                ring_verts[r][i],
                ring_verts[r][(i + 1) % sides],
                ring_verts[r + 1][(i + 1) % sides],
                ring_verts[r + 1][i],
            ))
    tip = bm.verts.new((0.0, -0.445, 1.224))
    base = bm.verts.new((0.0, -0.200, 1.246))
    for i in range(sides):
        bm.faces.new((tip, ring_verts[-1][i], ring_verts[-1][(i + 1) % sides]))
        bm.faces.new((base, ring_verts[0][(i + 1) % sides], ring_verts[0][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    new_obj("SM_Caveman_Snout", bm)


def hand(name, sign):
    bm = bmesh.new()
    coords = [
        (0.00, -0.070, 0.028),
        (0.08, -0.078, 0.022),
        (0.15, -0.070, 0.018),
        (0.20, -0.040, 0.014),
        (0.235, -0.016, 0.012),
        (0.205, 0.000, 0.011),
        (0.240, 0.018, 0.010),
        (0.208, 0.036, 0.010),
        (0.228, 0.058, 0.012),
        (0.175, 0.074, 0.014),
        (0.10, 0.070, 0.018),
        (0.00, 0.058, 0.024),
    ]
    top = [bm.verts.new((sign * x, y, z)) for x, y, z in coords]
    bot = [bm.verts.new((sign * x, y * 0.96, -z * 0.85)) for x, y, z in coords]
    n = len(coords)
    bm.faces.new(top if sign > 0 else list(reversed(top)))
    bm.faces.new(list(reversed(bot)) if sign > 0 else bot)
    for i in range(n):
        j = (i + 1) % n
        if sign > 0:
            bm.faces.new((top[i], bot[i], bot[j], top[j]))
        else:
            bm.faces.new((top[i], top[j], bot[j], bot[i]))
    bmesh.ops.translate(bm, vec=(sign * 0.70, -0.012, 1.092), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj(name, bm)


def foot(name, sign):
    bm = bmesh.new()
    # Low-poly rock foot: irregular hex prism, wider at the sole.
    top = [
        (0.00, -0.10, 0.055),
        (0.07, -0.08, 0.070),
        (0.09, 0.02, 0.078),
        (0.05, 0.11, 0.062),
        (-0.05, 0.12, 0.058),
        (-0.09, 0.03, 0.068),
        (-0.07, -0.07, 0.060),
    ]
    bot = [
        (0.00, -0.14, 0.000),
        (0.10, -0.11, 0.000),
        (0.125, 0.03, 0.000),
        (0.07, 0.15, 0.000),
        (-0.07, 0.155, 0.000),
        (-0.12, 0.04, 0.000),
        (-0.095, -0.10, 0.000),
    ]
    tv = [bm.verts.new((sign * x, y, z)) for x, y, z in top]
    bv = [bm.verts.new((sign * x, y, z)) for x, y, z in bot]
    n = len(top)
    bm.faces.new(tv if sign > 0 else list(reversed(tv)))
    bm.faces.new(list(reversed(bv)) if sign > 0 else bv)
    for i in range(n):
        j = (i + 1) % n
        if sign > 0:
            bm.faces.new((tv[i], bv[i], bv[j], tv[j]))
        else:
            bm.faces.new((tv[i], tv[j], bv[j], bv[i]))
    bmesh.ops.translate(bm, vec=(sign * 0.112, -0.03, 0.0), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj(name, bm)


def rebuild_limbs():
    names = []
    for side in ("L", "R"):
        names += [
            f"SM_Caveman_Shoulder_{side}", f"SM_Caveman_UpperArm_{side}",
            f"SM_Caveman_ForeArm_{side}", f"SM_Caveman_Hand_{side}",
            f"SM_Caveman_Thigh_{side}", f"SM_Caveman_Shin_{side}",
            f"SM_Caveman_Foot_{side}",
        ]
    for n in names:
        delete_if_exists(n)

    for sign, side in ((1, "L"), (-1, "R")):
        octa(f"SM_Caveman_Shoulder_{side}", (sign * 0.268, -0.012, 1.092), (0.092, 0.080, 0.086), rot_z=0.35)
        octa(f"SM_Caveman_UpperArm_{side}", (sign * 0.420, -0.006, 1.096), (0.125, 0.092, 0.090), rot_z=0.18)
        octa(f"SM_Caveman_ForeArm_{side}", (sign * 0.590, 0.000, 1.094), (0.118, 0.082, 0.080), rot_z=-0.22)
        hand(f"SM_Caveman_Hand_{side}", sign)
        octa(f"SM_Caveman_Thigh_{side}", (sign * 0.108, -0.012, 0.348), (0.078, 0.072, 0.100), rot_z=0.25)
        octa(f"SM_Caveman_Shin_{side}", (sign * 0.114, -0.018, 0.195), (0.070, 0.066, 0.092), rot_z=-0.18)
        foot(f"SM_Caveman_Foot_{side}", sign)


def rebuild_cloth():
    delete_if_exists("SM_Caveman_Cloth")
    delete_if_exists("SM_Caveman_Strap")
    bm = bmesh.new()
    sides = 12
    rings_z = [0.930, 0.845, 0.760, 0.675, 0.590, 0.515]
    radii = [0.262, 0.278, 0.292, 0.298, 0.290, 0.276]
    ring_verts = []
    for ri, (z, rad) in enumerate(zip(rings_z, radii)):
        vs = []
        for i in range(sides):
            a = -math.pi / 2 + i * (2 * math.pi / sides)
            wobble = 0.018 * math.sin(i * 2.1 + ri * 1.4) + 0.012 * math.cos(i * 1.3 - ri * 0.8)
            r = rad + wobble
            zz = z + 0.016 * math.sin(i * 1.7 + ri * 1.1)
            vs.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r * 0.97, zz)))
        ring_verts.append(vs)
    for r in range(len(ring_verts) - 1):
        for i in range(sides):
            bm.faces.new((
                ring_verts[r][i],
                ring_verts[r][(i + 1) % sides],
                ring_verts[r + 1][(i + 1) % sides],
                ring_verts[r + 1][i],
            ))
    hem = []
    for i in range(sides):
        a = -math.pi / 2 + i * (2 * math.pi / sides)
        drop = 0.070 + (0.045 if i % 2 == 0 else 0.008) + 0.025 * math.sin(i * 2.4)
        rad = 0.268 + 0.016 * math.cos(i * 1.6)
        hem.append(bm.verts.new((math.cos(a) * rad, math.sin(a) * rad * 0.97, 0.515 - drop)))
    for i in range(sides):
        bm.faces.new((
            ring_verts[-1][i],
            ring_verts[-1][(i + 1) % sides],
            hem[(i + 1) % sides],
            hem[i],
        ))
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.022)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    new_obj("SM_Caveman_Cloth", bm)

    # Wider cloth strap over the right shoulder.
    bm = bmesh.new()
    pts = [
        Vector((-0.18, -0.22, 1.06)),
        Vector((-0.23, -0.06, 1.15)),
        Vector((-0.20, 0.12, 1.12)),
        Vector((-0.10, 0.24, 1.00)),
        Vector((0.04, 0.24, 0.90)),
        Vector((0.16, 0.12, 0.82)),
        Vector((0.20, -0.06, 0.78)),
        Vector((0.12, -0.22, 0.84)),
        Vector((-0.02, -0.26, 0.94)),
        Vector((-0.14, -0.24, 1.02)),
    ]
    width = 0.078
    thick = 0.018
    rings = []
    for i, p in enumerate(pts):
        nxt = pts[(i + 1) % len(pts)]
        prv = pts[(i - 1) % len(pts)]
        tangent = (nxt - prv)
        if tangent.length < 1e-6:
            tangent = Vector((1, 0, 0))
        tangent.normalize()
        up = Vector((0, 0, 1))
        side = tangent.cross(up)
        if side.length < 1e-4:
            side = tangent.cross(Vector((0, 1, 0)))
        side.normalize()
        nrm = side.cross(tangent).normalized()
        rings.append([
            bm.verts.new(p + side * width + nrm * thick),
            bm.verts.new(p - side * width + nrm * thick),
            bm.verts.new(p - side * width - nrm * thick),
            bm.verts.new(p + side * width - nrm * thick),
        ])
    for i in range(len(rings)):
        a, b = rings[i], rings[(i + 1) % len(rings)]
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    new_obj("SM_Caveman_Strap", bm)


rebuild_body()
rebuild_face()
rebuild_limbs()
rebuild_cloth()

# Gray clay for lookdev checks
mat = bpy.data.materials.get("MAT_Stone_Gray")
if mat is None:
    mat = bpy.data.materials.new("MAT_Stone_Gray")
    mat.use_nodes = True
bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Base Color"].default_value = (0.62, 0.62, 0.63, 1.0)
bsdf.inputs["Roughness"].default_value = 0.72
bsdf.inputs["Metallic"].default_value = 0.0
mat.diffuse_color = (0.62, 0.62, 0.63, 1.0)

for obj in COL.objects:
    if obj.type != "MESH":
        continue
    obj.data.materials.clear()
    obj.data.materials.append(mat)

print("refined", [o.name for o in COL.objects])
print("tris", sum(len(p.vertices) - 2 for o in COL.objects for p in o.data.polygons))
