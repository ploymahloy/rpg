import math
import bpy
from mathutils import Euler

REF_DIR = "/Users/patrickmahloy/dev/rpg/assets/characters/caveman_gray_from_2d/refs"
HEIGHT = 1.60

# Remove previous empties / planes
for name in list(bpy.data.objects.keys()):
    if name.startswith("REF_"):
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)


def ensure_col(name):
    col = bpy.data.collections.get(name)
    if col is None:
        col = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(col)
    return col


col_ref = ensure_col("COL_Reference")


def image_plane(name, path, width, height, location, rotation, char_cx, img_w, feet_from_bottom, img_h, px_per_m):
    img = bpy.data.images.load(path, check_existing=True)
    mesh = bpy.data.meshes.new(name)
    hw, hh = width * 0.5, height * 0.5
    verts = [(-hw, 0.0, -hh), (hw, 0.0, -hh), (hw, 0.0, hh), (-hw, 0.0, hh)]
    faces = [(0, 1, 2, 3)]
    mesh.from_pydata(verts, [], faces)
    mesh.uv_layers.new(name="UVMap")
    uv = mesh.uv_layers.active.data
    uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
    for i, loop in enumerate(mesh.loops):
        uv[i].uv = uvs[loop.vertex_index]
    obj = bpy.data.objects.new(name, mesh)
    obj.location = location
    obj.rotation_euler = rotation
    obj.hide_render = True
    col_ref.objects.link(obj)

    mat = bpy.data.materials.new(name + "_MAT")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    emit.inputs["Strength"].default_value = 1.0
    nt.links.new(tex.outputs["Color"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    mat.blend_method = "OPAQUE"
    obj.data.materials.append(mat)

    # Shift so the measured character center / feet land on world origin.
    # Plane local X is image horizontal, local Z is image vertical.
    cx_off = (char_cx - img_w * 0.5) / px_per_m
    z_off = (img_h * 0.5 - feet_from_bottom) / px_per_m
    # After rotation, apply offsets in plane local space.
    obj.location = location
    return obj, cx_off, z_off


# Front: 1024x809, char h=786, cx=457.5, feet_y=795 from top => feet_from_bottom=809-795=14
front_h_px = 786
front_ppm = front_h_px / HEIGHT
front_img_w, front_img_h = 1024, 809
front_w = front_img_w / front_ppm
front_h = front_img_h / front_ppm
front, cx_off, z_off = image_plane(
    "REF_Front",
    f"{REF_DIR}/front.jpg",
    front_w,
    front_h,
    (0.0, 0.62, HEIGHT * 0.5),
    (math.radians(90.0), 0.0, 0.0),
    457.5,
    front_img_w,
    14,
    front_img_h,
    front_ppm,
)
# Plane local: +X right, +Z up after rot X 90. Character cx is left of image center.
front.location.x -= cx_off
front.location.z = HEIGHT * 0.5 + (front_img_h * 0.5 - 14) / front_ppm - front_h * 0.5
# Simpler: put plane so feet sit at z=0 and char cx at x=0
front.location.x = -(457.5 - 512) / front_ppm
front.location.y = 0.62
front.location.z = (809 * 0.5 - 14) / front_ppm

# Back: 1024x782, char h=753, cx=466.5, feet_y=769, feet_from_bottom=13
back_ppm = 753 / HEIGHT
back_w = 1024 / back_ppm
back_h = 782 / back_ppm
back, _, _ = image_plane(
    "REF_Back",
    f"{REF_DIR}/back.jpg",
    back_w,
    back_h,
    (0.0, -0.62, 0.0),
    (math.radians(90.0), 0.0, math.radians(180.0)),
    466.5,
    1024,
    13,
    782,
    back_ppm,
)
back.location.x = (466.5 - 512) / back_ppm  # mirrored because of 180 yaw
back.location.y = -0.62
back.location.z = (782 * 0.5 - 13) / back_ppm

# Side snout-right: character faces +X in this screenshot? Snout points right, so camera looks from -X? 
# We'll place on +X as a right-side plate and flip after looking.
side_ppm = 815 / HEIGHT
side_w = 1024 / side_ppm
side_h = 830 / side_ppm
side, _, _ = image_plane(
    "REF_Side",
    f"{REF_DIR}/side_snout_right.png",
    side_w,
    side_h,
    (0.72, 0.0, 0.0),
    (math.radians(90.0), 0.0, math.radians(90.0)),
    427.5,
    1024,
    1,
    830,
    side_ppm,
)
# After rot Z 90, local +X maps to world -Y. Keep simple and correct after look.
side.location.x = 0.72
side.location.y = -(427.5 - 512) / side_ppm
side.location.z = (830 * 0.5 - 1) / side_ppm

print("front ppm", round(front_ppm, 2), "size", round(front_w, 3), round(front_h, 3), "loc", tuple(round(v, 3) for v in front.location))
print("back ppm", round(back_ppm, 2), "loc", tuple(round(v, 3) for v in back.location))
print("side ppm", round(side_ppm, 2), "loc", tuple(round(v, 3) for v in side.location))
print("refs", [o.name for o in col_ref.objects])
