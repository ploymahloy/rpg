import math
import bmesh
import bpy
from mathutils import Matrix, Vector

HEIGHT = 1.60


def ensure_col(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


COL = ensure_col("COL_Geo")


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


for n in list(bpy.data.objects.keys()):
    if n.startswith("SM_"):
        delete_if_exists(n)


def loft_body():
    bm = bmesh.new()
    sides = 8
    rings = [
        (1.600, 0.018, 0.016),
        (1.555, 0.115, 0.105),
        (1.500, 0.175, 0.160),
        (1.430, 0.208, 0.195),
        (1.340, 0.214, 0.205),
        (1.250, 0.216, 0.210),
        (1.160, 0.222, 0.215),
        (1.080, 0.228, 0.220),
        (0.980, 0.232, 0.224),
        (0.880, 0.236, 0.226),
        (0.780, 0.232, 0.222),
        (0.680, 0.224, 0.214),
        (0.580, 0.210, 0.200),
        (0.500, 0.190, 0.180),
        (0.440, 0.155, 0.148),
    ]
    ring_verts = []
    for z, rx, ry in rings:
        vs = []
        for i in range(sides):
            a = -math.pi / 2 + i * (2 * math.pi / sides)
            vs.append(bm.verts.new((math.cos(a) * rx, math.sin(a) * ry, z)))
        ring_verts.append(vs)
    bm.verts.ensure_lookup_table()
    for r in range(len(ring_verts) - 1):
        for i in range(sides):
            v0 = ring_verts[r][i]
            v1 = ring_verts[r][(i + 1) % sides]
            v2 = ring_verts[r + 1][(i + 1) % sides]
            v3 = ring_verts[r + 1][i]
            bm.faces.new((v0, v1, v2, v3))
    # caps
    top = bm.verts.new((0.0, 0.0, 1.605))
    bot = bm.verts.new((0.0, 0.0, 0.430))
    for i in range(sides):
        bm.faces.new((top, ring_verts[0][(i + 1) % sides], ring_verts[0][i]))
        bm.faces.new((bot, ring_verts[-1][i], ring_verts[-1][(i + 1) % sides]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj("SM_Caveman_Body", bm)


def cube(name, loc, scale, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    if any(rot):
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(rot[2], 3, "Z") @ Matrix.Rotation(rot[1], 3, "Y") @ Matrix.Rotation(rot[0], 3, "X"), verts=bm.verts)
    bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
    return new_obj(name, bm)


def octa(name, loc, scale, rot_z=0.0):
    bm = bmesh.new()
    s = Vector(scale)
    verts = [
        bm.verts.new((s.x, 0, 0)),
        bm.verts.new((-s.x, 0, 0)),
        bm.verts.new((0, s.y, 0)),
        bm.verts.new((0, -s.y, 0)),
        bm.verts.new((0, 0, s.z)),
        bm.verts.new((0, 0, -s.z)),
    ]
    faces = [
        (0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4),
        (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5),
    ]
    for f in faces:
        bm.faces.new([verts[i] for i in f])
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


def hex_snout():
    bm = bmesh.new()
    # Faceted snout: hexagonal prism pointing forward (-Y), slightly tapered.
    sides = 6
    rings = [
        (-0.205, 0.078, 0.062, 1.248),  # base at face
        (-0.300, 0.092, 0.074, 1.242),
        (-0.365, 0.070, 0.055, 1.236),
        (-0.400, 0.028, 0.022, 1.232),
    ]
    ring_verts = []
    for y, rx, rz, zc in rings:
        vs = []
        for i in range(sides):
            a = i * (2 * math.pi / sides) + math.pi / 6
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
    tip = bm.verts.new((0.0, -0.418, 1.230))
    base = bm.verts.new((0.0, -0.198, 1.250))
    for i in range(sides):
        bm.faces.new((tip, ring_verts[-1][i], ring_verts[-1][(i + 1) % sides]))
        bm.faces.new((base, ring_verts[0][(i + 1) % sides], ring_verts[0][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj("SM_Caveman_Snout", bm)


def brow(name, x):
    # Chunky brow block, slightly angled down toward the nose.
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.078, 0.038, 0.032), verts=bm.verts)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(-8 if x > 0 else 8), 3, "Y"), verts=bm.verts)
    bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(12), 3, "X"), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(x, -0.198, 1.392), verts=bm.verts)
    return new_obj(name, bm)


def hand(name, sign):
    bm = bmesh.new()
    # Flat paddle with three finger notches, matching the reference silhouette.
    coords = [
        (0.00, -0.045, 0.018),
        (0.07, -0.055, 0.012),
        (0.13, -0.050, 0.010),
        (0.175, -0.028, 0.008),
        (0.195, -0.010, 0.006),  # finger 1 tip
        (0.168, 0.000, 0.006),
        (0.198, 0.012, 0.005),  # finger 2
        (0.170, 0.024, 0.005),
        (0.188, 0.040, 0.006),  # finger 3
        (0.145, 0.052, 0.008),
        (0.08, 0.048, 0.012),
        (0.00, 0.040, 0.016),
    ]
    top = [bm.verts.new((sign * x, y, z)) for x, y, z in coords]
    bot = [bm.verts.new((sign * x, y, -z)) for x, y, z in coords]
    n = len(coords)
    bm.faces.new(top if sign > 0 else list(reversed(top)))
    bm.faces.new(list(reversed(bot)) if sign > 0 else bot)
    for i in range(n):
        j = (i + 1) % n
        if sign > 0:
            bm.faces.new((top[i], bot[i], bot[j], top[j]))
        else:
            bm.faces.new((top[i], top[j], bot[j], bot[i]))
    bmesh.ops.translate(bm, vec=(sign * 0.655, -0.01, 1.095), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj(name, bm)


def cloth():
    bm = bmesh.new()
    sides = 10
    rings_z = [0.905, 0.820, 0.735, 0.650, 0.565, 0.490]
    radii = [0.248, 0.262, 0.274, 0.278, 0.270, 0.258]
    ring_verts = []
    for ri, (z, rad) in enumerate(zip(rings_z, radii)):
        vs = []
        for i in range(sides):
            a = -math.pi / 2 + i * (2 * math.pi / sides)
            wobble = 0.012 * math.sin(i * 2.3 + ri * 1.7) + 0.008 * math.cos(i * 1.1 - ri)
            r = rad + wobble
            zz = z + 0.012 * math.sin(i * 1.9 + ri)
            vs.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r * 0.96, zz)))
        ring_verts.append(vs)
    for r in range(len(ring_verts) - 1):
        for i in range(sides):
            bm.faces.new((
                ring_verts[r][i],
                ring_verts[r][(i + 1) % sides],
                ring_verts[r + 1][(i + 1) % sides],
                ring_verts[r + 1][i],
            ))
    # jagged hem
    hem = []
    for i in range(sides):
        a = -math.pi / 2 + i * (2 * math.pi / sides)
        drop = 0.055 + (0.035 if i % 2 == 0 else 0.0) + 0.02 * math.sin(i * 2.7)
        rad = 0.250 + 0.01 * math.cos(i)
        hem.append(bm.verts.new((math.cos(a) * rad, math.sin(a) * rad * 0.96, 0.490 - drop)))
        # extra jag between
    for i in range(sides):
        bm.faces.new((
            ring_verts[-1][i],
            ring_verts[-1][(i + 1) % sides],
            hem[(i + 1) % sides],
            hem[i],
        ))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # solidify-like inner shell
    geom = bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.018)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj("SM_Caveman_Cloth", bm)


def strap():
    bm = bmesh.new()
    # Diagonal wrap over the character's right shoulder, visible front and back.
    pts = [
        Vector((-0.16, -0.20, 1.08)),
        Vector((-0.20, -0.05, 1.14)),
        Vector((-0.18, 0.12, 1.10)),
        Vector((-0.08, 0.22, 0.98)),
        Vector((0.06, 0.20, 0.88)),
        Vector((0.16, 0.08, 0.80)),
        Vector((0.18, -0.10, 0.78)),
        Vector((0.10, -0.22, 0.84)),
        Vector((-0.04, -0.24, 0.94)),
    ]
    width = 0.055
    thick = 0.016
    rings = []
    for i, p in enumerate(pts):
        nxt = pts[min(i + 1, len(pts) - 1)]
        prv = pts[max(i - 1, 0)]
        tangent = (nxt - prv).normalized()
        up = Vector((0, 0, 1))
        side = tangent.cross(up)
        if side.length < 1e-4:
            side = Vector((1, 0, 0))
        side.normalize()
        nrm = side.cross(tangent).normalized()
        rings.append([
            bm.verts.new(p + side * width + nrm * thick),
            bm.verts.new(p - side * width + nrm * thick),
            bm.verts.new(p - side * width - nrm * thick),
            bm.verts.new(p + side * width - nrm * thick),
        ])
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj("SM_Caveman_Strap", bm)


def foot(name, sign):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    # chunky faceted shoe
    for v in bm.verts:
        v.co.x *= 0.095
        v.co.y *= 0.145
        v.co.z *= 0.055
        if v.co.y < 0:
            v.co.z += 0.012
            v.co.x *= 0.92
        if v.co.z > 0:
            v.co.x *= 0.82
            v.co.y *= 0.88
    bmesh.ops.translate(bm, vec=(sign * 0.105, -0.035, 0.055), verts=bm.verts)
    return new_obj(name, bm)


# Build
loft_body()
brow("SM_Caveman_Brow_L", 0.072)
brow("SM_Caveman_Brow_R", -0.072)
icosphere("SM_Caveman_Eye_L", (0.052, -0.208, 1.328), 0.028, 1)
icosphere("SM_Caveman_Eye_R", (-0.052, -0.208, 1.328), 0.028, 1)
hex_snout()

for sign, side in ((1, "L"), (-1, "R")):
    octa(f"SM_Caveman_Shoulder_{side}", (sign * 0.255, -0.01, 1.095), (0.070, 0.062, 0.068), rot_z=0.3)
    octa(f"SM_Caveman_UpperArm_{side}", (sign * 0.385, -0.005, 1.098), (0.095, 0.070, 0.072), rot_z=0.15)
    octa(f"SM_Caveman_ForeArm_{side}", (sign * 0.545, 0.000, 1.096), (0.090, 0.062, 0.064), rot_z=-0.2)
    hand(f"SM_Caveman_Hand_{side}", sign)
    octa(f"SM_Caveman_Thigh_{side}", (sign * 0.100, -0.01, 0.355), (0.062, 0.058, 0.085), rot_z=0.2)
    octa(f"SM_Caveman_Shin_{side}", (sign * 0.108, -0.02, 0.205), (0.055, 0.052, 0.080), rot_z=-0.15)
    foot(f"SM_Caveman_Foot_{side}", sign)

cloth()
strap()

# Hide refs while reviewing silhouette; keep them in the file.
for obj in bpy.data.collections["COL_Reference"].objects:
    obj.hide_viewport = False

print("built", [o.name for o in COL.objects])
print("tris", sum(len(p.vertices) - 2 for o in COL.objects for p in o.data.polygons))
