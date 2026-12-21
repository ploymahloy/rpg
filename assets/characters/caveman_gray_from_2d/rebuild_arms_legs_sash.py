import math
import bmesh
import bpy
from mathutils import Matrix, Vector

COL = bpy.data.collections["COL_Geo"]
MAT = bpy.data.materials["MAT_Stone_Gray"]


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
    obj.data.materials.append(MAT)
    return obj


def delete_if_exists(name):
    obj = bpy.data.objects.get(name)
    if obj:
        mesh = obj.data if obj.type == "MESH" else None
        bpy.data.objects.remove(obj, do_unlink=True)
        if mesh and mesh.users == 0:
            bpy.data.meshes.remove(mesh)


def unwrap(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.02)
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    shade_flat(obj)


def lumpy_blob(name, loc, scale, seed=0, subdiv=1):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
    rng = (seed * 17 + 3) % 97
    for i, v in enumerate(bm.verts):
        j = 1.0 + 0.10 * math.sin(i * 2.3 + rng) + 0.06 * math.cos(i * 1.7 - rng)
        v.co.x *= scale[0] * j
        v.co.y *= scale[1] * (1.0 + 0.05 * math.sin(i + rng))
        v.co.z *= scale[2] * (1.0 + 0.05 * math.cos(i * 1.3 + rng))
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = new_obj(name, bm)
    unwrap(obj)
    return obj


def loft_limb(name, rings, sides=6, seed=0):
    """rings: list of (x, y, z, rx, ry) along the limb."""
    bm = bmesh.new()
    ring_verts = []
    for ri, (x, y, z, rx, ry) in enumerate(rings):
        vs = []
        for i in range(sides):
            a = i * (2 * math.pi / sides) + 0.2
            j = 1.0 + 0.08 * math.sin(i * 2.1 + ri + seed)
            vs.append(bm.verts.new((x + math.cos(a) * rx * j, y + math.sin(a) * ry * j, z)))
        ring_verts.append(vs)
    for r in range(len(ring_verts) - 1):
        for i in range(sides):
            bm.faces.new((
                ring_verts[r][i],
                ring_verts[r][(i + 1) % sides],
                ring_verts[r + 1][(i + 1) % sides],
                ring_verts[r + 1][i],
            ))
    # caps
    c0 = bm.verts.new((rings[0][0], rings[0][1], rings[0][2] + 0.012))
    c1 = bm.verts.new((rings[-1][0], rings[-1][1], rings[-1][2] - 0.012))
    for i in range(sides):
        bm.faces.new((c0, ring_verts[0][(i + 1) % sides], ring_verts[0][i]))
        bm.faces.new((c1, ring_verts[-1][i], ring_verts[-1][(i + 1) % sides]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = new_obj(name, bm)
    unwrap(obj)
    return obj


def hand(name, sign):
    bm = bmesh.new()
    # Wider, thicker paddle with three finger notches, matching the reference.
    coords = [
        (0.00, -0.095, 0.038),
        (0.055, -0.108, 0.034),
        (0.115, -0.100, 0.028),
        (0.160, -0.062, 0.024),
        (0.205, -0.028, 0.020),
        (0.178, -0.004, 0.018),
        (0.214, 0.018, 0.017),
        (0.180, 0.042, 0.017),
        (0.200, 0.070, 0.019),
        (0.150, 0.092, 0.022),
        (0.085, 0.088, 0.028),
        (0.000, 0.072, 0.034),
    ]
    top = [bm.verts.new((sign * x, y, z)) for x, y, z in coords]
    bot = [bm.verts.new((sign * x, y * 0.96, -z * 0.72)) for x, y, z in coords]
    n = len(coords)
    bm.faces.new(top if sign > 0 else list(reversed(top)))
    bm.faces.new(list(reversed(bot)) if sign > 0 else bot)
    for i in range(n):
        j = (i + 1) % n
        if sign > 0:
            bm.faces.new((top[i], bot[i], bot[j], top[j]))
        else:
            bm.faces.new((top[i], top[j], bot[j], bot[i]))
    # slight droop toward the fingertips
    for v in bm.verts:
        v.co.z -= 0.012 * abs(v.co.x)
    bmesh.ops.translate(bm, vec=(sign * 0.585, -0.012, 1.078), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = new_obj(name, bm)
    unwrap(obj)
    return obj


def foot(name, sign):
    bm = bmesh.new()
    top = [
        (0.00, -0.13, 0.095),
        (0.085, -0.10, 0.112),
        (0.115, 0.02, 0.120),
        (0.060, 0.13, 0.100),
        (-0.055, 0.135, 0.096),
        (-0.110, 0.03, 0.110),
        (-0.080, -0.10, 0.100),
    ]
    mid = [
        (0.00, -0.16, 0.048),
        (0.115, -0.13, 0.052),
        (0.145, 0.03, 0.055),
        (0.080, 0.16, 0.048),
        (-0.075, 0.165, 0.046),
        (-0.140, 0.04, 0.052),
        (-0.105, -0.12, 0.050),
    ]
    bot = [
        (0.00, -0.18, 0.000),
        (0.125, -0.145, 0.000),
        (0.155, 0.035, 0.000),
        (0.085, 0.180, 0.000),
        (-0.080, 0.185, 0.000),
        (-0.150, 0.045, 0.000),
        (-0.115, -0.135, 0.000),
    ]
    rings = []
    for src in (top, mid, bot):
        rings.append([bm.verts.new((sign * x, y, z)) for x, y, z in src])
    n = len(top)
    bm.faces.new(rings[0] if sign > 0 else list(reversed(rings[0])))
    bm.faces.new(list(reversed(rings[2])) if sign > 0 else rings[2])
    for r in range(2):
        for i in range(n):
            j = (i + 1) % n
            if sign > 0:
                bm.faces.new((rings[r][i], rings[r + 1][i], rings[r + 1][j], rings[r][j]))
            else:
                bm.faces.new((rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i]))
    bmesh.ops.translate(bm, vec=(sign * 0.125, -0.030, 0.0), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    obj = new_obj(name, bm)
    unwrap(obj)
    return obj


def rebuild_arms():
    for side in ("L", "R"):
        for part in ("Shoulder", "UpperArm", "ForeArm", "Hand"):
            delete_if_exists(f"SM_Caveman_{part}_{side}")
    for sign, side, seed in ((1, "L", 2), (-1, "R", 5)):
        lumpy_blob(f"SM_Caveman_Shoulder_{side}", (sign * 0.255, -0.012, 1.088), (0.095, 0.088, 0.092), seed=seed)
        lumpy_blob(f"SM_Caveman_UpperArm_{side}", (sign * 0.385, -0.006, 1.086), (0.125, 0.100, 0.098), seed=seed + 1)
        lumpy_blob(f"SM_Caveman_ForeArm_{side}", (sign * 0.525, 0.000, 1.082), (0.118, 0.092, 0.090), seed=seed + 2)
        hand(f"SM_Caveman_Hand_{side}", sign)


def rebuild_legs():
    for side in ("L", "R"):
        for part in ("Thigh", "Shin", "Foot"):
            delete_if_exists(f"SM_Caveman_{part}_{side}")
    for sign, side, seed in ((1, "L", 1), (-1, "R", 4)):
        x = sign * 0.122
        loft_limb(
            f"SM_Caveman_Thigh_{side}",
            [
                (x, -0.010, 0.430, 0.078, 0.072),
                (x, -0.012, 0.355, 0.086, 0.080),
                (x, -0.014, 0.285, 0.074, 0.070),
            ],
            sides=6,
            seed=seed,
        )
        loft_limb(
            f"SM_Caveman_Shin_{side}",
            [
                (x + sign * 0.004, -0.016, 0.285, 0.070, 0.066),
                (x + sign * 0.006, -0.018, 0.210, 0.078, 0.072),
                (x + sign * 0.006, -0.020, 0.125, 0.068, 0.064),
            ],
            sides=6,
            seed=seed + 3,
        )
        foot(f"SM_Caveman_Foot_{side}", sign)


def rebuild_sash():
    delete_if_exists("SM_Caveman_Cloth")
    delete_if_exists("SM_Caveman_Strap")

    bm = bmesh.new()
    sides = 14
    rings_z = [0.955, 0.870, 0.785, 0.700, 0.615, 0.530, 0.455]
    radii = [0.255, 0.272, 0.288, 0.298, 0.302, 0.294, 0.280]
    thick = 0.024
    outer, inner = [], []
    for ri, (z, rad) in enumerate(zip(rings_z, radii)):
        ov, iv = [], []
        for i in range(sides):
            a = -math.pi / 2 + i * (2 * math.pi / sides)
            crumple = (
                0.028 * math.sin(i * 2.4 + ri * 1.6)
                + 0.018 * math.cos(i * 1.5 - ri * 1.1)
                + 0.012 * math.sin(a * 5.0 + z * 8.0)
            )
            r = rad + crumple
            zz = z + 0.022 * math.sin(i * 1.9 + ri * 1.3) + 0.010 * math.cos(i * 3.1 - ri)
            ov.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r * 0.98, zz)))
            iv.append(bm.verts.new((math.cos(a) * (r - thick), math.sin(a) * (r - thick) * 0.98, zz)))
        outer.append(ov)
        inner.append(iv)

    hem_o, hem_i = [], []
    for i in range(sides):
        a = -math.pi / 2 + i * (2 * math.pi / sides)
        drop = 0.070 + (0.070 if i % 3 == 0 else 0.018) + 0.035 * math.sin(i * 2.2) + 0.020 * math.cos(i * 3.4)
        rad = 0.272 + 0.024 * math.cos(i * 1.8) + 0.012 * math.sin(i * 2.7)
        hem_o.append(bm.verts.new((math.cos(a) * rad, math.sin(a) * rad * 0.98, 0.455 - drop)))
        hem_i.append(bm.verts.new((math.cos(a) * (rad - thick), math.sin(a) * (rad - thick) * 0.98, 0.455 - drop + 0.012)))

    def quad(a, b, c, d):
        bm.faces.new((a, b, c, d))

    for r in range(len(outer) - 1):
        for i in range(sides):
            j = (i + 1) % sides
            quad(outer[r][i], outer[r][j], outer[r + 1][j], outer[r + 1][i])
            quad(inner[r][j], inner[r][i], inner[r + 1][i], inner[r + 1][j])
    for i in range(sides):
        j = (i + 1) % sides
        quad(outer[-1][i], outer[-1][j], hem_o[j], hem_o[i])
        quad(inner[-1][j], inner[-1][i], hem_i[i], hem_i[j])
        quad(outer[0][j], outer[0][i], inner[0][i], inner[0][j])
        quad(hem_o[i], hem_o[j], hem_i[j], hem_i[i])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    cloth = new_obj("SM_Caveman_Cloth", bm)
    unwrap(cloth)

    # Wide toga sash: over the character's right shoulder, across the chest, around the back.
    bm = bmesh.new()
    pts = [
        Vector((-0.10, -0.27, 1.08)),
        Vector((-0.22, -0.18, 1.16)),
        Vector((-0.26, 0.00, 1.18)),
        Vector((-0.22, 0.16, 1.12)),
        Vector((-0.08, 0.28, 1.00)),
        Vector((0.08, 0.28, 0.90)),
        Vector((0.20, 0.16, 0.82)),
        Vector((0.24, 0.00, 0.78)),
        Vector((0.20, -0.16, 0.80)),
        Vector((0.08, -0.28, 0.88)),
        Vector((-0.04, -0.30, 0.98)),
    ]
    width = 0.145
    thick_s = 0.022
    rings = []
    for i, p in enumerate(pts):
        nxt = pts[(i + 1) % len(pts)]
        prv = pts[(i - 1) % len(pts)]
        tangent = nxt - prv
        if tangent.length < 1e-6:
            tangent = Vector((1, 0, 0))
        tangent.normalize()
        up = Vector((0, 0, 1))
        side = tangent.cross(up)
        if side.length < 1e-4:
            side = tangent.cross(Vector((0, 1, 0)))
        side.normalize()
        nrm = side.cross(tangent).normalized()
        # keep the band sitting outside the body
        rings.append([
            bm.verts.new(p + side * width + nrm * thick_s),
            bm.verts.new(p - side * width + nrm * thick_s),
            bm.verts.new(p - side * width - nrm * thick_s),
            bm.verts.new(p + side * width - nrm * thick_s),
        ])
    for i in range(len(rings)):
        a, b = rings[i], rings[(i + 1) % len(rings)]
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    strap = new_obj("SM_Caveman_Strap", bm)
    unwrap(strap)


rebuild_arms()
rebuild_legs()
rebuild_sash()

xs, ys, zs = [], [], []
for obj in COL.objects:
    for v in obj.data.vertices:
        w = obj.matrix_world @ v.co
        xs.append(w.x)
        ys.append(w.y)
        zs.append(w.z)
print("span", round(max(xs) - min(xs), 3), "height", round(max(zs) - min(zs), 3), "z0", round(min(zs), 3))
print("tris", sum(len(p.vertices) - 2 for o in COL.objects for p in o.data.polygons))
print("objects", [o.name for o in COL.objects])
