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
    mat = bpy.data.materials.get("MAT_Stone_Gray")
    if mat:
        obj.data.materials.append(mat)
    return obj


def delete_if_exists(name):
    obj = bpy.data.objects.get(name)
    if obj:
        mesh = obj.data if obj.type == "MESH" else None
        bpy.data.objects.remove(obj, do_unlink=True)
        if mesh and mesh.users == 0:
            bpy.data.meshes.remove(mesh)


def octa(name, loc, scale, rot_z=0.0):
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


# Face
for n in ("SM_Caveman_Brow_L", "SM_Caveman_Brow_R", "SM_Caveman_Eye_L", "SM_Caveman_Eye_R", "SM_Caveman_Snout", "SM_Caveman_Brow"):
    delete_if_exists(n)


def brow_ridge():
    bm = bmesh.new()
    # Two chunky brow masses joined as one low-poly ridge.
    blocks = [
        ((-0.078, -0.222, 1.382), (0.100, 0.055, 0.042), 10),
        ((0.078, -0.222, 1.382), (0.100, 0.055, 0.042), -10),
        ((0.000, -0.228, 1.372), (0.070, 0.048, 0.030), 0),
    ]
    for loc, scale, yaw in blocks:
        geom = bmesh.ops.create_cube(bm, size=1.0)
        verts = geom["verts"]
        for v in verts:
            v.co.x *= scale[0]
            v.co.y *= scale[1]
            v.co.z *= scale[2]
            if v.co.y < 0:
                v.co.z -= 0.008
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(yaw), 3, "Y"), verts=verts)
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(16), 3, "X"), verts=verts)
        bmesh.ops.translate(bm, vec=loc, verts=verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj("SM_Caveman_Brow", bm)


brow_ridge()
icosphere("SM_Caveman_Eye_L", (0.050, -0.228, 1.318), 0.030, 1)
icosphere("SM_Caveman_Eye_R", (-0.050, -0.228, 1.318), 0.030, 1)

bm = bmesh.new()
sides = 6
rings = [
    (-0.205, 0.108, 0.086, 1.238),
    (-0.285, 0.132, 0.104, 1.232),
    (-0.355, 0.120, 0.094, 1.226),
    (-0.410, 0.070, 0.055, 1.222),
]
ring_verts = []
for ri, (y, rx, rz, zc) in enumerate(rings):
    vs = []
    for i in range(sides):
        a = i * (2 * math.pi / sides) + 0.35
        jitter = 1.0 + 0.08 * math.sin(i * 2.2 + ri)
        vs.append(bm.verts.new((math.cos(a) * rx * jitter, y, zc + math.sin(a) * rz * jitter)))
    ring_verts.append(vs)
for r in range(len(ring_verts) - 1):
    for i in range(sides):
        bm.faces.new((
            ring_verts[r][i],
            ring_verts[r][(i + 1) % sides],
            ring_verts[r + 1][(i + 1) % sides],
            ring_verts[r + 1][i],
        ))
tip = bm.verts.new((0.012, -0.438, 1.218))
base = bm.verts.new((0.0, -0.198, 1.242))
for i in range(sides):
    bm.faces.new((tip, ring_verts[-1][i], ring_verts[-1][(i + 1) % sides]))
    bm.faces.new((base, ring_verts[0][(i + 1) % sides], ring_verts[0][i]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
new_obj("SM_Caveman_Snout", bm)


def hand(name, sign):
    bm = bmesh.new()
    coords = [
        (0.00, -0.078, 0.032),
        (0.07, -0.086, 0.026),
        (0.13, -0.078, 0.020),
        (0.175, -0.046, 0.016),
        (0.205, -0.018, 0.013),
        (0.178, 0.000, 0.012),
        (0.210, 0.020, 0.011),
        (0.180, 0.040, 0.011),
        (0.198, 0.064, 0.013),
        (0.150, 0.082, 0.016),
        (0.08, 0.078, 0.022),
        (0.00, 0.064, 0.028),
    ]
    top = [bm.verts.new((sign * x, y, z)) for x, y, z in coords]
    bot = [bm.verts.new((sign * x, y * 0.95, -z * 0.8)) for x, y, z in coords]
    n = len(coords)
    bm.faces.new(top if sign > 0 else list(reversed(top)))
    bm.faces.new(list(reversed(bot)) if sign > 0 else bot)
    for i in range(n):
        j = (i + 1) % n
        if sign > 0:
            bm.faces.new((top[i], bot[i], bot[j], top[j]))
        else:
            bm.faces.new((top[i], top[j], bot[j], bot[i]))
    bmesh.ops.translate(bm, vec=(sign * 0.600, -0.010, 1.090), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj(name, bm)


def foot(name, sign):
    bm = bmesh.new()
    top = [
        (0.00, -0.12, 0.070),
        (0.09, -0.09, 0.088),
        (0.115, 0.03, 0.095),
        (0.06, 0.13, 0.078),
        (-0.06, 0.135, 0.074),
        (-0.11, 0.04, 0.086),
        (-0.085, -0.09, 0.076),
    ]
    bot = [
        (0.00, -0.17, 0.000),
        (0.125, -0.13, 0.000),
        (0.150, 0.04, 0.000),
        (0.085, 0.175, 0.000),
        (-0.085, 0.180, 0.000),
        (-0.145, 0.05, 0.000),
        (-0.115, -0.12, 0.000),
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
    bmesh.ops.translate(bm, vec=(sign * 0.118, -0.025, 0.0), verts=bm.verts)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj(name, bm)


for side in ("L", "R"):
    for part in ("Shoulder", "UpperArm", "ForeArm", "Hand", "Thigh", "Shin", "Foot"):
        delete_if_exists(f"SM_Caveman_{part}_{side}")

for sign, side in ((1, "L"), (-1, "R")):
    octa(f"SM_Caveman_Shoulder_{side}", (sign * 0.255, -0.010, 1.090), (0.100, 0.088, 0.094), rot_z=0.4)
    octa(f"SM_Caveman_UpperArm_{side}", (sign * 0.395, -0.004, 1.094), (0.138, 0.102, 0.100), rot_z=0.2)
    octa(f"SM_Caveman_ForeArm_{side}", (sign * 0.545, 0.000, 1.092), (0.130, 0.092, 0.090), rot_z=-0.25)
    hand(f"SM_Caveman_Hand_{side}", sign)
    octa(f"SM_Caveman_Thigh_{side}", (sign * 0.112, -0.010, 0.340), (0.086, 0.080, 0.108), rot_z=0.28)
    octa(f"SM_Caveman_Shin_{side}", (sign * 0.118, -0.016, 0.188), (0.078, 0.074, 0.098), rot_z=-0.2)
    foot(f"SM_Caveman_Foot_{side}", sign)

# Cloth
delete_if_exists("SM_Caveman_Cloth")
delete_if_exists("SM_Caveman_Strap")
bm = bmesh.new()
sides = 12
rings_z = [0.945, 0.850, 0.755, 0.660, 0.565, 0.475]
radii = [0.258, 0.276, 0.292, 0.300, 0.292, 0.278]
ring_verts = []
for ri, (z, rad) in enumerate(zip(rings_z, radii)):
    vs = []
    for i in range(sides):
        a = -math.pi / 2 + i * (2 * math.pi / sides)
        wobble = 0.024 * math.sin(i * 2.3 + ri * 1.5) + 0.016 * math.cos(i * 1.4 - ri)
        r = rad + wobble
        zz = z + 0.020 * math.sin(i * 1.8 + ri * 1.2)
        vs.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r * 0.98, zz)))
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
    drop = 0.085 + (0.055 if i % 2 == 0 else 0.010) + 0.030 * math.sin(i * 2.6)
    rad = 0.270 + 0.020 * math.cos(i * 1.7)
    hem.append(bm.verts.new((math.cos(a) * rad, math.sin(a) * rad * 0.98, 0.475 - drop)))
for i in range(sides):
    bm.faces.new((
        ring_verts[-1][i],
        ring_verts[-1][(i + 1) % sides],
        hem[(i + 1) % sides],
        hem[i],
    ))
bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.024)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
new_obj("SM_Caveman_Cloth", bm)

bm = bmesh.new()
pts = [
    Vector((-0.17, -0.24, 1.05)),
    Vector((-0.24, -0.08, 1.16)),
    Vector((-0.22, 0.12, 1.13)),
    Vector((-0.10, 0.25, 1.00)),
    Vector((0.06, 0.25, 0.89)),
    Vector((0.18, 0.12, 0.80)),
    Vector((0.21, -0.08, 0.76)),
    Vector((0.12, -0.24, 0.83)),
    Vector((-0.02, -0.28, 0.93)),
    Vector((-0.14, -0.26, 1.01)),
]
width = 0.090
thick = 0.020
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

xs=[]; ys=[]; zs=[]
for obj in COL.objects:
    for v in obj.data.vertices:
        w = obj.matrix_world @ v.co
        xs.append(w.x); ys.append(w.y); zs.append(w.z)
print("span", max(xs)-min(xs), "height", max(zs)-min(zs), "depth", max(ys)-min(ys))
print("tris", sum(len(p.vertices) - 2 for o in COL.objects for p in o.data.polygons))
print("objects", [o.name for o in COL.objects])
