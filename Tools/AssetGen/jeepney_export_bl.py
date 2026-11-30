"""Blender 4.0. SM_Jeepney's LOD0, for making texture maps outside (normal, AO, roughness and so on), to
Saved/AssetGen/export/jeepney/:
  SM_Jeepney_LOD0.fbx          LOD0 as it went into UE (from Saved/AssetGen/import/jeepney/SM_Jeepney.fbx), one mesh,
                               slots Body, Metal, Interior, Dark, Glass, triangulated (UE triangulated it on import;
                               now both sides use this one). UV0 "UVMap" is a new texture unwrap (charts grown from
                               box projection, see the UV0 section; no overlaps or flips, MARGIN between islands),
                               UV1 "PaletteUV" the palette cells it had in UV0. Normals as in UE, tangents (MikkTSpace
                               on UV0) written, the colour reference embedded.
  T_Jeepney_BaseColor_Ref.png  the palette colours baked onto UV0
  T_Jeepney_SlotID.png         one flat colour per slot on UV0 (SLOT_ID), for masks
  T_Jeepney_UVLayout.png       UV0's edges over the colours
  README_maps.txt              notes for whoever makes the maps
  export.json                  numbers: UV use, scale spread, overlaps, texel density
SM_Jeepney_HighPoly.fbx (the culled full-detail parts in the same space, to bake from) comes from
jeepney_clean_bl.py highpoly. Nothing in Saved/AssetGen/import or in UE changes. The maps fit this file's UV0 only, so
when they come back, this LOD0 is the one that goes into UE with them.
Optional arg "render": workbench views of the result to Saved/AssetGen/preview/jeepney/maps_<view>.png.
Run: .\\Tools\\AnimAuthoring\\RunBlender.ps1 .\\Tools\\AssetGen\\jeepney_export_bl.py [render]"""
import heapq
import json
import math
import os
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "Saved", "AssetGen", "import", "jeepney", "SM_Jeepney.fbx")
PALETTE = os.path.join(ROOT, "Saved", "AssetGen", "import", "jeepney", "T_Jeepney_Palette.png")
OUT = os.path.join(ROOT, "Saved", "AssetGen", "export", "jeepney")
PREVIEW = os.path.join(ROOT, "Saved", "AssetGen", "preview", "jeepney")
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SIZE = 2048
MARGIN = 0.002     # of the map's width between islands: 4 px at 2048, 2 at 1024
SMOOTH_ITER = 2    # box charts: rounds of normal smoothing before each face picks its axis
MIN_DOT = 0.15     # a face never goes on an axis it faces less than this (so a projection can't flip it)
MIN_CHART = 0.002  # m2: box charts smaller than this join a neighbour where they can
MAX_K = 1.0        # rad: the most |integrated Gaussian curvature| a merged region may hold
SLOTS = ["Body", "Metal", "Interior", "Dark", "Glass"]
SLOT_ID = {"Body": (1, 0, 0), "Metal": (0, 0, 1), "Interior": (0, 1, 0), "Dark": (1, 0, 1), "Glass": (0, 1, 1)}
# as the UE instances have them (jeepney_import_ue.py), so the FBX opens looking about right
LOOK = {"Body": (0.45, 0.0, 1.0), "Metal": (0.35, 0.0, 1.0), "Interior": (0.75, 0.0, 1.0), "Dark": (0.85, 0.0, 1.0),
        "Glass": (0.05, 0.0, 0.3)}   # roughness, metallic, alpha
info = {}
t0 = time.time()


def p(*a):
    print("[JEEPNEY %5.0fs]" % (time.time() - t0), *a, flush=True)


def loop_faces(me):
    ls = np.empty(len(me.polygons), np.int32)
    lt = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("loop_start", ls)
    me.polygons.foreach_get("loop_total", lt)
    if not (lt == 3).all():
        raise RuntimeError("LOD0 isn't all triangles")
    return ls


def uv_of(layer, n):
    a = np.empty(n * 2, np.float32)
    layer.data.foreach_get("uv", a)
    return a.reshape(-1, 2)


def tri_area(a, b, c):
    return 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)


def save_png(img, name):
    img.filepath_raw = os.path.join(OUT, name)
    img.file_format = "PNG"
    img.save()
    p("wrote", name)


# --- LOD0 out of SM_Jeepney.fbx ----------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=SRC)
scn = bpy.context.scene
lod0 = next(o for o in scn.objects if o.type == "MESH" and o.name.startswith("SM_Jeepney_LOD0"))
mw = lod0.matrix_world.copy()
lod0.parent = None
lod0.data.transform(mw)
lod0.matrix_world = Matrix.Identity(4)
for o in [o for o in scn.objects if o != lod0]:
    bpy.data.objects.remove(o, do_unlink=True)
lod0.name = lod0.data.name = "SM_Jeepney_LOD0"


def corner_normals(me):
    """{(vertex, normal to 0.001)}: the shading at every corner, comparable across a triangulation"""
    me.calc_normals_split()
    nr = np.empty(len(me.loops) * 3, np.float32)
    me.loops.foreach_get("normal", nr)
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", vi)
    q = np.round(nr.reshape(-1, 3) * 1000).astype(np.int32)
    return set(zip(vi.tolist(), map(tuple, q.tolist())))


# The parts that were under budget kept their quads and n-gons; UE triangulated them on import, so the maps' mesh is
# triangulated here (beauty, custom normals kept) and is then the one triangulation both sides use.
before = corner_normals(lod0.data)
n_faces_in = len(lod0.data.polygons)
tri = lod0.modifiers.new("tri", "TRIANGULATE")
tri.quad_method, tri.ngon_method, tri.min_vertices, tri.keep_custom_normals = "BEAUTY", "BEAUTY", 4, True
dg = bpy.context.evaluated_depsgraph_get()
new = bpy.data.meshes.new_from_object(lod0.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
old = lod0.data
lod0.modifiers.clear()
lod0.data = new
bpy.data.meshes.remove(old)
lod0.data.name = "SM_Jeepney_LOD0"
me = lod0.data
after = corner_normals(me)
info["triangulate"] = {"faces_in": n_faces_in, "triangles_out": len(me.polygons),
                       "corner_normals_changed": len(before ^ after)}
p("triangulated: %s" % info["triangulate"])
n_loops = len(me.loops)
ls = loop_faces(me)
p("LOD0: %d triangles, materials %s, UV layers %s, custom normals %s" % (
    len(me.polygons), [m.name for m in me.materials], [u.name for u in me.uv_layers], me.has_custom_normals))
if [m.name.split(".")[0] for m in me.materials] != SLOTS:
    raise RuntimeError("slots aren't %s" % SLOTS)
palette_uv = uv_of(me.uv_layers[0], n_loops)
info["source"] = {"fbx": SRC, "triangles": len(me.polygons), "uv_layers_in": [u.name for u in me.uv_layers],
                  "matrix_identity": all(abs(mw[i][j] - (i == j)) < 1e-5 for i in range(4) for j in range(4))}

# --- UV0: a texture unwrap; UV1: the palette as it was ------------------------------------------------------
# Blender's smart project cuts this mesh into ~6,700 islands (decimation left the normals noisy), and a seams-on-
# sharp-edges unwrap folds. So: box charts (each face to one of six axes by its smoothed normal, edge-connected
# faces on one axis form a chart, small charts join a neighbour whose axis they face), then neighbouring charts are
# merged while the result stays a disc (the shared border is one path) and nearly flat in total (|integrated
# Gaussian curvature| <= MAX_K, so a tube unrolls into one strip but a dome doesn't), and each merged region is
# unwrapped angle-based. A region that flips or stretches goes back to its box charts, projected flat; any overlap
# left is split off until none is. Then every island to the same texel density and packed.
while me.uv_layers:
    me.uv_layers.remove(me.uv_layers[0])
tex = me.uv_layers.new(name="UVMap")
pal = me.uv_layers.new(name="PaletteUV")
pal.data.foreach_set("uv", palette_uv.ravel())
me.uv_layers.active = tex
tex.active_render = True
bpy.ops.object.select_all(action="DESELECT")
lod0.select_set(True)
bpy.context.view_layer.objects.active = lod0

AX = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], np.float64)
BASIS = np.array([[[0, 1, 0], [0, 0, 1]], [[0, -1, 0], [0, 0, 1]], [[-1, 0, 0], [0, 0, 1]],
                  [[1, 0, 0], [0, 0, 1]], [[1, 0, 0], [0, 1, 0]], [[1, 0, 0], [0, -1, 0]]], np.float64)  # e1 x e2 = axis
lv = np.empty(n_loops, np.int32)
me.loops.foreach_get("vertex_index", lv)
co = np.empty(len(me.vertices) * 3, np.float32)
me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3).astype(np.float64)
nf = len(ls)
tri = np.stack([lv[ls], lv[ls + 1], lv[ls + 2]], 1)
fn = np.cross(co[tri[:, 1]] - co[tri[:, 0]], co[tri[:, 2]] - co[tri[:, 0]])
area = 0.5 * np.linalg.norm(fn, axis=1)
fn_u = fn / np.linalg.norm(fn, axis=1, keepdims=True).clip(1e-12)
bm = bmesh.new()
bm.from_mesh(me)
pairs, elen, open_v = [], [], np.zeros(len(co), bool)
for e in bm.edges:
    if len(e.link_faces) == 2:
        pairs.append((e.link_faces[0].index, e.link_faces[1].index))
        elen.append(e.calc_length())
    else:
        open_v[e.verts[0].index] = open_v[e.verts[1].index] = True
bm.free()
pairs, elen = np.array(pairs, np.int64), np.array(elen)


def find(par, a):
    while par[a] != a:
        par[a] = par[par[a]]
        a = par[a]
    return a


def components(label):
    """edge-connected faces with the same label: an id per face"""
    par = list(range(nf))
    for a, b in pairs[label[pairs[:, 0]] == label[pairs[:, 1]]]:
        ra, rb = find(par, a), find(par, b)
        if ra != rb:
            par[ra] = rb
    return np.unique([find(par, f) for f in range(nf)], return_inverse=True)[1]


# Box charts
sm = fn.copy()
for _ in range(SMOOTH_ITER):
    vn = np.zeros((len(co), 3))
    for k in range(3):
        np.add.at(vn, tri[:, k], sm)
    sm = vn[tri].sum(1)
    sm = sm / np.linalg.norm(sm, axis=1, keepdims=True).clip(1e-12) * area[:, None]
label = np.argmax(sm @ AX.T, 1)
own = np.argmax(fn_u @ AX.T, 1)
away = (fn_u * AX[label]).sum(1) < MIN_DOT
label[away] = own[away]
for _ in range(8):
    cid = components(label)
    small = np.bincount(cid, area) < MIN_CHART
    if not small.any():
        break
    border = {}
    for (a, b), L in zip(pairs, elen):
        ca, cb = cid[a], cid[b]
        if ca != cb:
            if small[ca]:
                border[(ca, cb)] = border.get((ca, cb), 0) + L
            if small[cb]:
                border[(cb, ca)] = border.get((cb, ca), 0) + L
    best = {}
    for (c, nb), L in border.items():
        if c not in best or L > best[c][1]:
            best[c] = (nb, L)
    first_face = {c: f for f, c in reversed(list(enumerate(cid)))}
    moved = 0
    for c, (nb, _) in best.items():
        fs = np.nonzero(cid == c)[0]
        ax = label[first_face[nb]]
        if label[fs[0]] != ax and ((fn_u[fs] * AX[ax]).sum(1) >= MIN_DOT).all():
            label[fs] = ax
            moved += 1
    if not moved:
        break
cid = components(label)
n_box = int(cid.max()) + 1

# Grow regions out of the box charts
ang = np.zeros((nf, 3))
for k in range(3):
    a_, b_, c_ = co[tri[:, k]], co[tri[:, (k + 1) % 3]], co[tri[:, (k + 2) % 3]]
    u_, v_ = b_ - a_, c_ - a_
    ang[:, k] = np.arccos(((u_ * v_).sum(1) / (np.linalg.norm(u_, axis=1) * np.linalg.norm(v_, axis=1)).clip(1e-15))
                          .clip(-1, 1))
vang = np.zeros(len(co))
for k in range(3):
    np.add.at(vang, tri[:, k], ang[:, k])
deficit = 2 * np.pi - vang
vfaces = [[] for _ in range(len(co))]
for f in range(nf):
    for v in tri[f]:
        vfaces[v].append(f)
verts = [set() for _ in range(n_box)]
edges = [set() for _ in range(n_box)]
for f in range(nf):
    a, b, c = (int(x) for x in tri[f])
    verts[cid[f]].update((a, b, c))
    edges[cid[f]].update(((min(a, b), max(a, b)), (min(b, c), max(b, c)), (min(a, c), max(a, c))))
rpar = list(range(n_box))


def interior(v, regions):
    return not open_v[v] and all(find(rpar, cid[f]) in regions for f in vfaces[v])


K = [sum(deficit[v] for v in verts[c] if interior(v, {c})) for c in range(n_box)]
border = {}
for (a, b), L in zip(pairs, elen):
    if cid[a] != cid[b]:
        k = (min(cid[a], cid[b]), max(cid[a], cid[b]))
        border[k] = border.get(k, 0) + L
heap = [(-L, a, b) for (a, b), L in border.items()]
heapq.heapify(heap)
merges = 0
while heap:
    _, a, b = heapq.heappop(heap)
    ra, rb = find(rpar, a), find(rpar, b)
    if ra == rb:
        continue
    shared = verts[ra] & verts[rb]
    if len(shared) - len(edges[ra] & edges[rb]) != 1:   # the border isn't one path: the result wouldn't be a disc
        continue
    k_new = K[ra] + K[rb] + sum(deficit[v] for v in shared if interior(v, {ra, rb}))
    if abs(k_new) > MAX_K:
        continue
    if len(verts[ra]) < len(verts[rb]):
        ra, rb = rb, ra
    rpar[rb] = ra
    verts[ra] |= verts[rb]
    edges[ra] |= edges[rb]
    K[ra] = k_new
    verts[rb] = edges[rb] = None
    merges += 1
unit = np.array([find(rpar, c) for c in cid], np.int64)   # what's unwrapped as one island
info["charts"] = {"box_charts": n_box, "regions": len(set(unit.tolist())), "merges": merges}

# Angle-based unwrap of every region (seams on region borders)
bm = bmesh.new()
bm.from_mesh(me)
for e in bm.edges:
    lf = e.link_faces
    e.seam = bool(len(lf) != 2 or unit[lf[0].index] != unit[lf[1].index])
bm.to_mesh(me)
bm.free()
me.update()
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.unwrap(method="ANGLE_BASED", fill_holes=True, correct_aspect=True, margin=0.001)
bpy.ops.object.mode_set(mode="OBJECT")
uv = uv_of(me.uv_layers["UVMap"], n_loops).astype(np.float64)
ia, ib, ic = ls, ls + 1, ls + 2


def signed(uv):
    e1, e2 = uv[ib] - uv[ia], uv[ic] - uv[ia]
    return e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]


def flipped_faces(uv, unit):
    cr = signed(uv)
    _, rid = np.unique(unit, return_inverse=True)
    maj = np.bincount(rid, cr)   # signed area: the island's winding
    return (np.sign(cr) != np.sign(maj)[rid]) & (np.abs(cr) > 1e-14)


def overlap_pairs(uv, res=1024):
    """(face, face) pairs whose triangles share a pixel centre at res, and the pixels covered twice"""
    own_ = np.full((res, res), -1, np.int64)
    hits, twice = set(), 0
    P = np.stack([uv[ia], uv[ib], uv[ic]], 1) * res - 0.5
    for f, t in enumerate(P):
        x0, y0 = np.floor(t.min(0)).astype(int)
        x1, y1 = np.ceil(t.max(0)).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, res - 1), min(y1, res - 1)
        if x1 < x0 or y1 < y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        (ax, ay), (bx, by), (cx, cy) = t
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-12:
            continue
        l1 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / d
        l2 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / d
        inside = (l1 > 1e-4) & (l2 > 1e-4) & (1 - l1 - l2 > 1e-4)
        ys, xs = gy[inside], gx[inside]
        prev = own_[ys, xs]
        twice += int((prev >= 0).sum())
        for g in np.unique(prev[prev >= 0]):
            hits.add((int(g), f))
        own_[ys, xs] = f
    return hits, twice


def project(faces, axis_of, offset=None):
    for k in range(3):
        L = ls[faces] + k
        P = co[lv[L]]
        B = BASIS[axis_of[faces]]
        uv[L, 0] = (P * B[:, 0]).sum(1) + (0 if offset is None else offset)
        uv[L, 1] = (P * B[:, 1]).sum(1)


def to_box(units):
    """those regions back to their box charts, each projected along its axis"""
    faces = np.nonzero(np.isin(unit, list(units)))[0]
    unit[faces] = -1 - cid[faces]
    project(faces, label)
    return len(faces)


# Regions that flip or stretch (over 5% of their area off their own texel density by 2x) go back to box charts
_, rid = np.unique(unit, return_inverse=True)
a2 = 0.5 * np.abs(signed(uv))
fr = (a2 / area.clip(1e-12)) / (np.bincount(rid, a2) / np.bincount(rid, area).clip(1e-12))[rid]
off = np.bincount(rid, np.where((fr < 0.5) | (fr > 2), area, 0)) / np.bincount(rid, area).clip(1e-12)
bad = set(unit[flipped_faces(uv, unit)].tolist()) | set(unit[(off > 0.05)[rid]].tolist())
info["charts"]["regions_back_to_box"] = len(bad)
info["charts"]["faces_back_to_box"] = to_box(bad)


def pack(shape):
    """every island to the same texel density, then packed (the packer is deterministic: same input, same layout)"""
    me.uv_layers["UVMap"].data.foreach_set("uv", uv.astype(np.float32).ravel())
    me.update()
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=MARGIN, shape_method=shape)
    bpy.ops.object.mode_set(mode="OBJECT")
    uv[:] = uv_of(me.uv_layers["UVMap"], n_loops)


def self_overlaps(uv, unit):
    """(face, face) pairs of one island whose UV triangles overlap (exact: no edge of either separates them), found
    before packing, as packing only moves, turns and scales an island"""
    T = np.stack([uv[ia], uv[ib], uv[ic]], 1)
    lo_, hi_ = T.min(1), T.max(1)
    cand = set()
    for uid in np.unique(unit):
        fs = np.nonzero(unit == uid)[0]
        if len(fs) < 2:
            continue
        cs = max(float(np.median((hi_[fs] - lo_[fs]).max(1))) * 2, 1e-9)
        cells = {}
        for f in fs:
            x0, y0 = np.floor(lo_[f] / cs).astype(int)
            x1, y1 = np.floor(hi_[f] / cs).astype(int)
            for gx in range(x0, x1 + 1):
                for gy in range(y0, y1 + 1):
                    cells.setdefault((gx, gy), []).append(f)
        for fl_ in cells.values():
            for i in range(len(fl_)):
                for j in range(i + 1, len(fl_)):
                    cand.add((fl_[i], fl_[j]) if fl_[i] < fl_[j] else (fl_[j], fl_[i]))
    if not cand:
        return set()
    c = np.array(sorted(cand), np.int64)
    A, B = T[c[:, 0]], T[c[:, 1]]
    ok = (lo_[c[:, 0]] < hi_[c[:, 1]]).all(1) & (lo_[c[:, 1]] < hi_[c[:, 0]]).all(1)
    A, B, c = A[ok], B[ok], c[ok]
    scale = np.maximum(np.ptp(A, axis=1).max(1), np.ptp(B, axis=1).max(1))
    eps = 1e-6 * scale
    separated = np.zeros(len(c), bool)
    for P in (A, B):
        for k in range(3):
            e = P[:, (k + 1) % 3] - P[:, k]
            nrm = np.stack([-e[:, 1], e[:, 0]], 1) / np.linalg.norm(e, axis=1, keepdims=True).clip(1e-15)
            pa = np.einsum("nkd,nd->nk", A, nrm)
            pb = np.einsum("nkd,nd->nk", B, nrm)
            separated |= (pa.max(1) <= pb.min(1) + eps) | (pb.max(1) <= pa.min(1) + eps)
    return {(int(a), int(b)) for a, b in c[~separated]}


# What overlaps is a region folding over itself (angle-based unwraps of long strips can), not the packer. So the folds
# are found exactly, island by island, and split off (a region to its box charts, a box chart's faces one by one)
# until there are none; then the pack, and a pixel check of the packed result as a baker would see it.
detached, rounds = 0, []
for attempt in range(8):
    fl = flipped_faces(uv, unit)
    hits = self_overlaps(uv, unit)
    rounds.append([int(fl.sum()), len(hits)])
    p("round %d: %d flipped faces, %d overlapping face pairs" % (attempt, int(fl.sum()), len(hits)))
    if not fl.any() and not hits:
        break
    faces = set(np.nonzero(fl)[0].tolist()) | {f for h in hits for f in h}
    loose = sorted(f for f in faces if -n_box <= unit[f] < 0)   # in a box chart already: each face on its own
    to_box({int(unit[f]) for f in faces if unit[f] >= 0})
    for j, f in enumerate(loose):
        unit[f] = -10 ** 7 - f
        project(np.array([f]), own, offset=1000.0 + 3 * j)
    detached += len(loose)
else:
    raise RuntimeError("UV0 islands still fold after %d rounds: %s" % (len(rounds), rounds))
pack("CONCAVE")
fl = flipped_faces(uv, unit)
hits, twice = overlap_pairs(uv, SIZE)
p("packed: %d flipped faces, %d overlapping face pairs (%d px at %d)" % (int(fl.sum()), len(hits), twice, SIZE))
if fl.any() or hits:
    raise RuntimeError("UV0 overlaps after packing: %d flipped, %d pairs" % (int(fl.sum()), len(hits)))
info["charts"]["faces_detached"] = detached
info["charts"]["fold_rounds"] = rounds
me.uv_layers.active = me.uv_layers["UVMap"]   # (re-fetched: a held layer goes stale once edit mode rewrites the mesh)
me.uv_layers["UVMap"].active_render = True
p("charts: %s" % info["charts"])

# --- How good the unwrap is --------------------------------------------------------------------------------
a3 = area   # m2
a2 = 0.5 * np.abs(signed(uv))   # of the unit square
ok = a3 > 1e-10
ratio = (a2[ok] / a3[ok]) / (a2.sum() / a3.sum())          # 1 = the mesh's average texel density
w = a3[ok] / a3[ok].sum()
hits, twice = overlap_pairs(uv, SIZE)
info["uv"] = {"used": round(float(a2.sum()), 4), "inside_0_1": bool((uv >= -1e-6).all() and (uv <= 1 + 1e-6).all()),
              "px_per_cm_at_2048": round(math.sqrt(a2.sum() * SIZE ** 2 / (a3.sum() * 1e4)), 2),
              "px_per_cm_at_1024": round(math.sqrt(a2.sum() * 1024 ** 2 / (a3.sum() * 1e4)), 2),
              "surface_m2": round(float(a3.sum()), 2),
              "area_within_0.8_1.25": round(float(w[(ratio > 0.8) & (ratio < 1.25)].sum()), 3),
              "area_within_0.5_2": round(float(w[(ratio > 0.5) & (ratio < 2)].sum()), 3),
              "flipped_faces": int(flipped_faces(uv, unit).sum()), "overlap_px_at_2048": twice}

# Islands as a baker sees them: faces joined through corners with the same vertex and the same UV
ipar = list(range(nf))
seen_corner = {}
q = np.round(uv * 1e6).astype(np.int64)
for l in range(n_loops):
    key = (int(lv[l]), int(q[l, 0]), int(q[l, 1]))
    f = l // 3
    if key in seen_corner:
        ra, rb = find(ipar, f), find(ipar, seen_corner[key])
        if ra != rb:
            ipar[ra] = rb
    else:
        seen_corner[key] = f
info["uv"]["islands"] = len({find(ipar, f) for f in range(nf)})
p("UV0: %s" % info["uv"])

# --- Bakes: the palette colours and the slot IDs onto UV0 ------------------------------------------------------
scn.render.engine = "CYCLES"
scn.cycles.device = "CPU"
scn.cycles.samples = 1
scn.render.bake.margin = 16
scn.render.bake.margin_type = "EXTEND"
pal_img = bpy.data.images.load(PALETTE)
mats = {m.name.split(".")[0]: m for m in me.materials}


def bake_target(name):
    img = bpy.data.images.new(name, SIZE, SIZE, alpha=False)
    img.generated_color = (0, 0, 0, 1)
    return img


def setup(slot, img, mode):
    m = mats[slot]
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    outp = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    if mode == "colour":
        uvn = nt.nodes.new("ShaderNodeUVMap")
        uvn.uv_map = "PaletteUV"
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image, t.interpolation = pal_img, "Closest"
        nt.links.new(uvn.outputs["UV"], t.inputs["Vector"])
        nt.links.new(t.outputs["Color"], em.inputs["Color"])
    else:
        em.inputs["Color"].default_value = SLOT_ID[slot] + (1,)
    nt.links.new(em.outputs["Emission"], outp.inputs["Surface"])
    target = nt.nodes.new("ShaderNodeTexImage")
    target.image = img
    nt.nodes.active = target


baked = {}
for name, mode in (("T_Jeepney_BaseColor_Ref", "colour"), ("T_Jeepney_SlotID", "id")):
    img = bake_target(name)
    for s in SLOTS:
        setup(s, img, mode)
    bpy.ops.object.bake(type="EMIT", uv_layer="UVMap", target="IMAGE_TEXTURES", use_clear=True, margin=16,
                        margin_type="EXTEND")
    save_png(img, name + ".png")
    baked[name] = img

# Does the colour bake match the palette? Each triangle's centre pixel against its palette cell.
pal_px = np.array(pal_img.pixels[:], np.float32).reshape(pal_img.size[1], pal_img.size[0], 4)
ref_px = np.array(baked["T_Jeepney_BaseColor_Ref"].pixels[:], np.float32).reshape(SIZE, SIZE, 4)
c_uv = (uv[ia] + uv[ib] + uv[ic]) / 3
c_pal = (palette_uv[ia] + palette_uv[ib] + palette_uv[ic]) / 3
perim = sum(np.linalg.norm(uv[x] - uv[y], axis=1) for x, y in ((ia, ib), (ib, ic), (ic, ia)))
big = 2 * a2 / perim.clip(1e-12) * SIZE > 2.0   # inradius over 2 px: the centre pixel is surely the triangle's own
got = ref_px[(c_uv[big, 1] * SIZE).astype(int).clip(0, SIZE - 1), (c_uv[big, 0] * SIZE).astype(int).clip(0, SIZE - 1), :3]
want = pal_px[(c_pal[big, 1] * pal_img.size[1]).astype(int), (c_pal[big, 0] * pal_img.size[0]).astype(int), :3]
err = np.abs(got - want).max(1) * 255
info["bake_check"] = {"triangles_checked": int(big.sum()), "max_err_8bit": round(float(err.max()), 2),
                      "over_2_8bit": int((err > 2).sum())}
p("colour bake against the palette: %s" % info["bake_check"])

# UV layout: UV0's edges, dark, over the colours at 60%
lay = ref_px.copy()
lay[:, :, :3] *= 0.6
seg0 = np.concatenate([uv[ia], uv[ib], uv[ic]])
seg1 = np.concatenate([uv[ib], uv[ic], uv[ia]])
n = np.ceil(np.linalg.norm(seg1 - seg0, axis=1) * SIZE).astype(int) + 2
idx = np.repeat(np.arange(len(n)), n)
k = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
t = (k / (n[idx] - 1))[:, None]
pts = seg0[idx] + (seg1 - seg0)[idx] * t
px_ = (pts * SIZE).astype(int).clip(0, SIZE - 1)
lay[px_[:, 1], px_[:, 0], :3] = 0.02
layout = bpy.data.images.new("T_Jeepney_UVLayout", SIZE, SIZE, alpha=False)
layout.pixels.foreach_set(lay.ravel())
save_png(layout, "T_Jeepney_UVLayout.png")

# --- Materials for the FBX: the colour reference through UV0, and roughly the UE look ---------------------------
ref = baked["T_Jeepney_BaseColor_Ref"]
ref.filepath = os.path.join(OUT, "T_Jeepney_BaseColor_Ref.png")
ref.reload()
for s in SLOTS:
    m = mats[s]
    m.name = s
    nt = m.node_tree
    nt.nodes.clear()
    outp = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    rough, metal, alpha = LOOK[s]
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Alpha"].default_value = alpha
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = ref
    nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], outp.inputs["Surface"])
    m.diffuse_color = (1, 1, 1, alpha)
    if alpha < 1:
        m.blend_method = "BLEND"

fbx = os.path.join(OUT, "SM_Jeepney_LOD0.fbx")
bpy.ops.object.select_all(action="DESELECT")
lod0.select_set(True)
bpy.context.view_layer.objects.active = lod0
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={"MESH"}, mesh_smooth_type="OFF",
                         use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False, use_tspace=True,
                         apply_scale_options="FBX_SCALE_NONE", path_mode="COPY", embed_textures=True)
p("wrote", fbx)
lo = np.min(co, 0) * 100
hi = np.max(co, 0) * 100
info["bounds_cm"] = [[round(float(c), 1) for c in lo], [round(float(c), 1) for c in hi]]

# --- Previews ----------------------------------------------------------------------------------------------
if "render" in args:
    os.makedirs(PREVIEW, exist_ok=True)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    cam.data.clip_start, cam.data.clip_end, cam.data.angle = 0.02, 200, math.radians(40)
    scn.render.engine = "BLENDER_WORKBENCH"
    sh = scn.display.shading
    sh.light, sh.color_type = "STUDIO", "TEXTURE"
    sh.show_backface_culling = True
    sh.show_cavity = sh.show_shadows = sh.show_object_outline = False
    sh.show_specular_highlight = True
    scn.display.render_aa = "8"
    scn.view_settings.view_transform = "Standard"
    scn.render.resolution_x, scn.render.resolution_y = 1400, 900
    centre, size = Vector(((lo + hi) / 200).tolist()), Vector(((hi - lo) / 100).tolist()).length
    for name, yaw, pitch, k in (("front34", 35, 14, 1.6), ("rear34", 215, 14, 1.6), ("left", 90, 4, 1.5)):
        y, pt = math.radians(yaw), math.radians(pitch)
        d = Vector((math.cos(y) * math.cos(pt), math.sin(y) * math.cos(pt), math.sin(pt)))
        cam.location = centre + d * size * k
        cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
        scn.render.filepath = os.path.join(PREVIEW, "maps_%s.png" % name)
        bpy.ops.render.render(write_still=True)
    p("rendered maps_*.png")

hp_path = os.path.join(OUT, "SM_Jeepney_HighPoly.fbx")
if os.path.exists(hp_path):   # its numbers, for the notes
    before_objs = set(scn.objects)
    bpy.ops.import_scene.fbx(filepath=hp_path)
    hp = [o for o in scn.objects if o not in before_objs and o.type == "MESH"]
    info["highpoly"] = {"parts": len(hp), "triangles": sum(sum(len(f.vertices) - 2 for f in o.data.polygons) for o in hp)}
with open(os.path.join(OUT, "export.json"), "w") as f:
    json.dump(info, f, indent=1)
p("wrote export.json")

# --- Notes for whoever makes the maps ----------------------------------------------------------------------------
u = info["uv"]
size_m = [round((h - l) / 100, 2) for l, h in zip(lo, hi)]
hp_line = ("The original model at full detail (%s triangles, %d parts), hidden faces removed, in the same place, size\n"
           "  and axes as LOD0." % (format(info["highpoly"]["triangles"], ","), info["highpoly"]["parts"])
           if "highpoly" in info else "The original model at full detail, in the same place, size and axes as LOD0.")
notes = """SM_Jeepney: files for making texture maps

Make the maps for SM_Jeepney_LOD0.fbx, on its first UV channel (UV0).

SM_Jeepney_LOD0.fbx
  The game mesh: {tris} triangles, one object, 5 materials. {L} m long, {W} m wide, {H} m tall. Front is +X,
  Z is up, origin on the ground under the middle.
  UV0 "UVMap": the unwrap to make the maps on. {islands} islands, no overlaps, no flipped faces, {mpx} px between
    islands at 2048 ({mpx2} px at 1024). {used}% of the square is used, about {pxcm} px per cm of surface at 2048.
  UV1 "PaletteUV": ignore it. It points each face at one cell of a small colour palette, which is how the game
    colours the jeepney now.
  Materials: Body (painted panels; the paint colour changes per jeepney in the game), Metal (stainless trim, bare
    grey metal, wheel rims), Interior (seats, floor, dashboard), Dark (tyres, rubber, underside), Glass (windscreen
    and windows, see-through).
  Normals and tangents are in the file; the tangents are MikkTSpace on UV0, as Unreal computes them. It is already
  triangulated: keep the triangles as they are, so the tangents match.

SM_Jeepney_HighPoly.fbx
  {hp}
  Bake normals, ambient occlusion and the like from this onto LOD0. The tyre tread, the seat tufting and the panel
  bevels are only in this one.

T_Jeepney_BaseColor_Ref.png  the colours the jeepney has now, on UV0 ({size} px). Also embedded in the LOD0 FBX.
T_Jeepney_SlotID.png         one flat colour per material on UV0: Body red, Metal blue, Interior green, Dark magenta,
                             Glass cyan; black is empty.
T_Jeepney_UVLayout.png       UV0's triangle edges over the colours.

What to send back
- PNG, square, 2048 x 2048, made on UV0.
- Normal map: tangent space. Unreal wants DirectX (green channel down). OpenGL (green up, as Blender bakes) is fine
  too; say which, and it gets flipped on import.
- Ambient occlusion, roughness, metallic: one greyscale PNG each, or packed in one RGB file (R occlusion, G roughness,
  B metallic).
- A base colour map is optional. The game paints the Body per jeepney, so keep the paint colour itself out of it
  (or send a greyscale mask of where the paint goes).
- Fill the empty space around the islands by extending their edge pixels (16 px or more), so the seams don't show
  from far away.
- Don't change the mesh, its triangles or UV0: the maps only fit this exact file. If the UVs have to change, send the
  FBX back as well.
""".format(tris=format(len(me.polygons), ","), L=size_m[0], W=size_m[1], H=size_m[2], islands=format(u["islands"], ","),
           mpx=round(MARGIN * 2048), mpx2=round(MARGIN * 1024), used=round(u["used"] * 100), pxcm=u["px_per_cm_at_2048"],
           hp=hp_line, size=SIZE)
with open(os.path.join(OUT, "README_maps.txt"), "w", encoding="utf-8", newline="\r\n") as f:
    f.write(notes)
p("wrote README_maps.txt")
