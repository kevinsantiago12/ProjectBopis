"""Blender 4.0, read-only. Imports the Fab jeepney's source FBX (Saved/AssetGen/import/jeepney_src/dyip.fbx, copied
from the launcher's VaultCache) and reports, per object: size, triangles, materials (faces each), UV and colour
layers, loose parts, open edges, and duplicate parts. Per material: its colour, metal/rough, alpha, textures.
Writes Saved/AssetGen/import/jeepney/inspect.json. Optional arg "render" writes workbench views (material colours) to
Saved/AssetGen/preview/jeepney/src_*.png.
Run: .\\Tools\\AnimAuthoring\\RunBlender.ps1 .\\Tools\\AssetGen\\jeepney_inspect_bl.py [render]"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FBX = os.path.join(ROOT, "Saved", "AssetGen", "import", "jeepney_src", "dyip.fbx")
OUT = os.path.join(ROOT, "Saved", "AssetGen", "import", "jeepney")
PREVIEW = os.path.join(ROOT, "Saved", "AssetGen", "preview", "jeepney")
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def p(*a):
    print("[JEEPNEY]", *a, flush=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=FBX)
scn = bpy.context.scene
p("unit scale", scn.unit_settings.scale_length, "objects", len(scn.objects))
for o in scn.objects:
    if o.type != "MESH":
        p("non-mesh", o.name, o.type, "parent", o.parent.name if o.parent else None)

report = {"objects": {}, "materials": {}}
meshes = sorted([o for o in scn.objects if o.type == "MESH"], key=lambda o: o.name)
total = 0
for o in meshes:
    me = o.data
    mw = o.matrix_world
    pts = [mw @ v.co for v in me.vertices]
    lo = Vector([min(q[k] for q in pts) for k in range(3)])
    hi = Vector([max(q[k] for q in pts) for k in range(3)])
    tris = sum(len(f.vertices) - 2 for f in me.polygons)
    total += tris
    per_mat = {}
    for f in me.polygons:
        mn = me.materials[f.material_index].name if me.materials and me.materials[f.material_index] else "(none)"
        per_mat[mn] = per_mat.get(mn, 0) + len(f.vertices) - 2
    bm = bmesh.new()
    bm.from_mesh(me)
    open_edges = sum(1 for e in bm.edges if e.is_boundary)
    seen, islands = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, n, vs = [f], 0, set()
        while stack:
            g = stack.pop()
            if g.index in seen:
                continue
            seen.add(g.index)
            n += len(g.verts) - 2
            vs.update(v.index for v in g.verts)
            stack.extend(x for e in g.edges for x in e.link_faces if x.index not in seen)
        islands.append(n)
    bm.free()
    report["objects"][o.name] = {
        "data": me.name, "users": me.users, "parent": o.parent.name if o.parent else None,
        "tris": tris, "verts": len(me.vertices), "size": [round(c, 2) for c in hi - lo],
        "min": [round(c, 2) for c in lo], "max": [round(c, 2) for c in hi],
        "materials": per_mat, "uv_layers": [u.name for u in me.uv_layers],
        "colour_layers": [c.name for c in getattr(me, "color_attributes", [])],
        "open_edges": open_edges, "parts": len(islands), "biggest_parts": sorted(islands, reverse=True)[:5],
        "scale": [round(c, 4) for c in o.matrix_world.to_scale()],
    }
    p("%-14s tris %7d verts %7d parts %4d open %5d size %s mats %s" % (
        o.name, tris, len(me.vertices), len(islands), open_edges,
        [round(c, 1) for c in hi - lo], per_mat))
p("TOTAL tris", total)

for m in bpy.data.materials:
    d = {"users": m.users}
    if m.node_tree:
        bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf:
            bc = bsdf.inputs["Base Color"]
            d["base"] = [round(c, 4) for c in bc.default_value]
            d["metal"] = round(bsdf.inputs["Metallic"].default_value, 3)
            d["rough"] = round(bsdf.inputs["Roughness"].default_value, 3)
            d["alpha"] = round(bsdf.inputs["Alpha"].default_value, 3)
            d["linked"] = [i.name for i in bsdf.inputs if i.links]
        d["images"] = [n.image.name + " %dx%d" % tuple(n.image.size) for n in m.node_tree.nodes
                       if n.type == "TEX_IMAGE" and n.image]
    d["diffuse_color"] = [round(c, 4) for c in m.diffuse_color]
    report["materials"][m.name] = d
    p("mat %-16s %s" % (m.name, d))

# duplicates: objects whose mesh has the same counts and the same size (any position)
sig = {}
for name, r in report["objects"].items():
    k = (r["tris"], r["verts"], tuple(round(c, 1) for c in sorted(r["size"])))
    sig.setdefault(k, []).append(name)
report["duplicates"] = [v for v in sig.values() if len(v) > 1]
p("duplicate parts", report["duplicates"])

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "inspect.json"), "w") as f:
    json.dump(report, f, indent=1)
p("wrote", os.path.join(OUT, "inspect.json"))

if "render" in args:
    os.makedirs(PREVIEW, exist_ok=True)
    scn.render.engine = "BLENDER_WORKBENCH"
    scn.display.shading.light = "STUDIO"
    scn.display.shading.color_type = "MATERIAL"
    scn.render.resolution_x, scn.render.resolution_y = 1400, 900
    for m in bpy.data.materials:
        bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m.node_tree else None
        if bsdf:
            m.diffuse_color = bsdf.inputs["Base Color"].default_value
        m.use_backface_culling = False
    allp = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    lo = Vector([min(q[k] for q in allp) for k in range(3)])
    hi = Vector([max(q[k] for q in allp) for k in range(3)])
    centre, size = (lo + hi) / 2, (hi - lo).length
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    cam.data.clip_end = size * 10
    for name, yaw, pitch in (("a", 35, 15), ("b", 145, 15), ("c", 215, 15), ("d", 325, 15), ("top", 0, 80),
                             ("x+", 0, 3), ("x-", 180, 3), ("y+", 90, 3), ("y-", 270, 3), ("under", 30, -60)):
        y, pt = math.radians(yaw), math.radians(pitch)
        d = Vector((math.cos(y) * math.cos(pt), math.sin(y) * math.cos(pt), math.sin(pt)))
        cam.location = centre + d * size * 1.4
        cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
        scn.render.filepath = os.path.join(PREVIEW, "src_%s.png" % name)
        bpy.ops.render.render(write_still=True)
    p("renders in", PREVIEW)
