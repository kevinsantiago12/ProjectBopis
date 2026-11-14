"""Blender 4.0, read-only. Imports the Fab motorcab glb and reports, per object: size, triangles, how far its
shading normals disagree with its faces, how many faces a consistent "recalculate outside" would flip, open edges,
and whether the textures carry real alpha. Optional arg "render" writes workbench views to
Saved/AssetGen/preview/motorcab/. Run: .\\Tools\\AnimAuthoring\\RunBlender.ps1 .\\Tools\\AssetGen\\motorcab_inspect_bl.py [render] [glb]"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
GLB = next((a for a in args if a.endswith(".glb")),
           os.path.join(ROOT, "Saved", "AssetGen", "import", "motorcab_src", "philippines_motorcab.glb"))
PREVIEW = os.path.join(ROOT, "Saved", "AssetGen", "preview", "motorcab")


def p(*a):
    print("[MOTORCAB]", *a, flush=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
report = {}
for o in meshes:
    me = o.data
    me.calc_normals_split() if hasattr(me, "calc_normals_split") else None
    mw = o.matrix_world
    pts = [mw @ v.co for v in me.vertices]
    lo = Vector((min(q.x for q in pts), min(q.y for q in pts), min(q.z for q in pts)))
    hi = Vector((max(q.x for q in pts), max(q.y for q in pts), max(q.z for q in pts)))
    # Shading normals against the face they sit on.
    opposed = 0
    skewed = 0
    for poly in me.polygons:
        for li in poly.loop_indices:
            d = me.loops[li].normal.dot(poly.normal)
            if d < 0:
                opposed += 1
            elif d < math.cos(math.radians(60)):
                skewed += 1
    # Winding consistency: what a recalc-outside would flip.
    bm = bmesh.new()
    bm.from_mesh(me)
    before = [f.normal.copy() for f in bm.faces]
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    flipped = sum(1 for f, n in zip(bm.faces, before) if f.normal.dot(n) < 0)
    open_edges = sum(1 for e in bm.edges if e.is_boundary)
    nonmanifold = sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary)
    islands = 0
    seen = set()
    for f in bm.faces:
        if f.index in seen:
            continue
        islands += 1
        stack = [f]
        while stack:
            g = stack.pop()
            if g.index in seen:
                continue
            seen.add(g.index)
            for e in g.edges:
                stack.extend(x for x in e.link_faces if x.index not in seen)
    bm.free()
    loops = len(me.loops)
    report[o.name] = {
        "size_m": [round(c, 3) for c in (hi - lo)], "min": [round(c, 3) for c in lo], "max": [round(c, 3) for c in hi],
        "tris": sum(len(pp.vertices) - 2 for pp in me.polygons), "faces": len(me.polygons),
        "loops_opposed_pct": round(100.0 * opposed / loops, 2), "loops_skewed_pct": round(100.0 * skewed / loops, 2),
        "recalc_would_flip": flipped, "open_edges": open_edges, "nonmanifold_edges": nonmanifold, "islands": islands,
        "has_custom_normals": me.has_custom_normals, "materials": [m.name for m in me.materials if m],
        "uv_layers": [uv.name for uv in me.uv_layers],
    }
    p(o.name, json.dumps(report[o.name]))

for img in bpy.data.images:
    if img.size[0] == 0:
        continue
    px = list(img.pixels[:])  # RGBA floats
    a = px[3::4]
    lowa = sum(1 for v in a if v < 0.99)
    rgb_mean = [round(sum(px[c::4]) / len(a), 3) for c in range(3)]
    p("image", img.name, img.size[0], img.size[1], "alpha<0.99 %.2f%%" % (100.0 * lowa / len(a)), "mean rgb", rgb_mean)

if "render" in args:
    os.makedirs(PREVIEW, exist_ok=True)
    scn = bpy.context.scene
    scn.render.engine = "BLENDER_WORKBENCH"
    scn.display.shading.light = "STUDIO"
    scn.display.shading.color_type = "TEXTURE"
    scn.display.shading.show_backface_culling = True
    scn.render.resolution_x, scn.render.resolution_y = 1200, 900
    for m in bpy.data.materials:
        m.use_backface_culling = True
    keep = [o for o in meshes if "ground_ground" not in o.name]
    for o in meshes:
        o.hide_render = o not in keep
    lo = Vector((min(min((o.matrix_world @ Vector(c)).x for c in o.bound_box) for o in keep),
                 min(min((o.matrix_world @ Vector(c)).y for c in o.bound_box) for o in keep),
                 min(min((o.matrix_world @ Vector(c)).z for c in o.bound_box) for o in keep)))
    hi = Vector((max(max((o.matrix_world @ Vector(c)).x for c in o.bound_box) for o in keep),
                 max(max((o.matrix_world @ Vector(c)).y for c in o.bound_box) for o in keep),
                 max(max((o.matrix_world @ Vector(c)).z for c in o.bound_box) for o in keep)))
    centre = (lo + hi) / 2
    radius = (hi - lo).length
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    cam.data.lens = 50
    for name, yaw, pitch in (("front34", 35, 15), ("rear34", 215, 15), ("side", 90, 5), ("top", 0, 80), ("under", 30, -30)):
        y, pt = math.radians(yaw), math.radians(pitch)
        d = Vector((math.sin(y) * math.cos(pt), -math.cos(y) * math.cos(pt), math.sin(pt)))
        cam.location = centre + d * radius * 1.6
        cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
        for mode, cull in (("cull", True), ("nocull", False)):
            if mode == "nocull" and name not in ("front34", "rear34"):
                continue
            scn.display.shading.show_backface_culling = cull
            for m in bpy.data.materials:
                m.use_backface_culling = cull
            scn.render.filepath = os.path.join(PREVIEW, "src_%s_%s.png" % (name, mode))
            bpy.ops.render.render(write_still=True)
    p("renders in", PREVIEW)
