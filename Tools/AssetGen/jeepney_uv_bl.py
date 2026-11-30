"""Blender 4.0. SM_Jeepney LOD0's texture UVs in three sets, laid out the way the vehicle packs lay theirs: the body
on its own map, the rest on others, the two sides sharing texture space, the wheels sharing one wheel's. The one-map
unwrap (jeepney_export_bl.py) gave every face its own space on a single 2048 map: 0.94 px/cm everywhere, against the
pack bodies' 4.5-5 and their other parts' 2-2.9, and the tyres' tread didn't show.
From Saved/AssetGen/export/jeepney/SM_Jeepney_LOD0.fbx (LOD0 triangulated, PaletteUV in UV1) to
Saved/AssetGen/import/jeepney_tex/:
  jeepney_uv.blend   the LOD0 object: UV0 "UVMap" (each set's faces fill their own 0-1 square), "PaletteUV", and face
                     attributes uv_set (index into SETS) and uv_instance (1 = a copy: its UVs come from the face it
                     copies, and it's left out of the bakes); jeepney_textures_bl.py starts from it
  uv_<Set>.png       each set's layout (originals light, copies drawn over them in orange)
  uv.json            texel densities and counts
How:
- Sets (SETS): Body (2048), Trim = Metal + Dark (2048), Interior + Glass (1024; the glass samples no texture).
- Copies: the right half (Blender -Y) mirrors onto the left where it matches it (every corner within MIRROR_TOL of the
  left's surface, normals agreeing); the other four wheels (tyre, rim, hub) onto the front left one, moved (and
  mirrored) onto it, within WHEEL_TOL. What matches nothing (the spare's mount, the driver's side) is unwrapped as it is.
- The originals are unwrapped set by set with jeepney_charts.py, texture space weighted (WEIGHT): undersides,
  the cabin's inner walls, the roof top and the ceiling get less, the wheel more.
- Each copy face takes the island under its moved middle, its corners that island's nearest points: so a copy's
  UVs are its original's (mirrored ones wind the other way; UE's tangents handle that).
Run: .\\Tools\\AnimAuthoring\\RunBlender.ps1 .\\Tools\\AssetGen\\jeepney_uv_bl.py"""
import json
import math
import os
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import jeepney_charts  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "Saved", "AssetGen", "export", "jeepney", "SM_Jeepney_LOD0.fbx")
OUT = os.path.join(ROOT, "Saved", "AssetGen", "import", "jeepney_tex")
SLOTS = ["Body", "Metal", "Interior", "Dark", "Glass"]
SETS = [("Body", ("Body",), 2048), ("Trim", ("Metal", "Dark"), 2048), ("Interior", ("Interior", "Glass"), 1024)]
MARGIN_PX = 4
MIRROR_TOL, WHEEL_TOL, NORMAL_DOT = 0.02, 0.025, 0.7
CENTRE_Y = 0.01               # m: faces this close to the middle stay originals
TYRE_CELL = 34                # palette cell of the tyres (jeepney.json)
WHEEL_R, WHEEL_HALF_W = 0.43, 0.22   # m: a wheel's faces: within this of its axis, this far either side of its middle
WEIGHT = {"glass": 0.02, "underside": 0.3, "inner_wall": 0.5, "roof_top": 0.7, "ceiling": 0.5, "wheel": 2.0}
info = {}
t0 = time.time()


def p(*a):
    print("[JEEPNEY %5.0fs]" % (time.time() - t0), *a, flush=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
bpy.ops.import_scene.fbx(filepath=SRC)
l0 = next(o for o in scn.objects if o.type == "MESH")
for o in [o for o in scn.objects if o is not l0]:
    bpy.data.objects.remove(o, do_unlink=True)
mw = l0.matrix_world.copy()
l0.parent = None
l0.data.transform(mw)
l0.matrix_world = Matrix.Identity(4)
l0.name = l0.data.name = "SM_Jeepney_LOD0"
me = l0.data
nf, nl = len(me.polygons), len(me.loops)
lv = np.empty(nl, np.int32)
me.loops.foreach_get("vertex_index", lv)
tri = lv.reshape(-1, 3)
co = np.empty(len(me.vertices) * 3, np.float32)
me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3).astype(np.float64)
fn = np.cross(co[tri[:, 1]] - co[tri[:, 0]], co[tri[:, 2]] - co[tri[:, 0]])
area = 0.5 * np.linalg.norm(fn, axis=1)
nrm = fn / np.linalg.norm(fn, axis=1, keepdims=True).clip(1e-12)
ctr = co[tri].mean(1)
slot = np.empty(nf, np.int32)
me.polygons.foreach_get("material_index", slot)
slot_name = [m.name.split(".")[0] for m in me.materials]
if slot_name != SLOTS:
    raise RuntimeError("slots %s" % slot_name)
fset = np.array([next(i for i, (_, slots, _) in enumerate(SETS) if SLOTS[s] in slots) for s in slot])
puv = np.empty(nl * 2, np.float32)
me.uv_layers["PaletteUV"].data.foreach_get("uv", puv)
puv = puv.reshape(-1, 3, 2).mean(1)
cell = (np.floor(puv[:, 1] * 16) * 16 + np.floor(puv[:, 0] * 16)).astype(int)
# --- The stainless pipes: a slot of their own, a plain metal material, no baked texture ----------------------------
# User: "theres alot of artifacts on the stainless pipes", "isolate those parts, we will use material mettalic on
# them". All of the source's "stain" (its tubes: the cage, the rear frame, seat frames), and every other stainless or
# chrome piece that's a tube or bar: rays in from most of its faces (THIN_SHARE of the area) meet its own far wall
# within THIN, and it's long for its size (the tube length its area and thickness imply under LONG x its bounding
# size; a 1 cm sheet like a fender implies ~26x). They get world-scale UVs (1 unit = 1 m) for a tiling material.
STAINLESS_CELLS = (1, 11, 12, 16, 19, 21, 32, 43)   # stainless and chrome (jeepney_textures_bl.py CELL_ROLE), no wheels
TUBE_CELLS = (11,)
THIN, THIN_SHARE, LONG = 0.08, 0.6, 5.0
cand = np.isin(cell, STAINLESS_CELLS)
cf = np.nonzero(cand)[0]
par = {int(f): int(f) for f in cf}


def fnd(a):
    while par[a] != a:
        par[a] = par[par[a]]
        a = par[a]
    return a


first = {}
for f in cf:
    for v in tri[f]:
        v = int(v)
        if v in first:
            a, b = fnd(int(f)), fnd(first[v])
            if a != b:
                par[a] = b
        else:
            first[v] = int(f)
piece = np.array([fnd(int(f)) for f in cf])
stainless = np.zeros(nf, bool)
pieces_info = []
for pid in np.unique(piece):
    fs = cf[piece == pid]
    a_tot = area[fs].sum()
    if np.isin(cell[fs], TUBE_CELLS).all():
        stainless[fs] = True
        pieces_info.append(["stain", len(fs)])
        continue
    vs, inv = np.unique(tri[fs], return_inverse=True)
    t = BVHTree.FromPolygons([Vector(v) for v in co[vs]], inv.reshape(-1, 3).tolist())
    dists, thin_area = [], 0.0
    for f in fs:
        d = Vector(-nrm[f])
        loc, hn, _, dist = t.ray_cast(Vector(ctr[f] - nrm[f] * 1e-4), d, THIN)
        if loc is not None and hn.dot(d) > 0:   # its own far wall, met from inside
            thin_area += area[f]
            dists.append(dist)
    if thin_area < THIN_SHARE * a_tot or not dists:
        continue
    thick = float(np.median(dists))
    lo_, hi_ = co[vs].min(0), co[vs].max(0)
    ratio = (a_tot / (math.pi * max(thick, 1e-3))) / max(np.linalg.norm(hi_ - lo_), 1e-3)
    if ratio < LONG:
        stainless[fs] = True
        pieces_info.append(["tube", len(fs), round(thick * 100, 1), round(float(ratio), 2)])
st_mat = bpy.data.materials.new("Stainless")
me.materials.append(st_mat)
SLOTS = SLOTS + ["Stainless"]
slot[stainless] = SLOTS.index("Stainless")
me.polygons.foreach_set("material_index", slot)
fset[stainless] = -1
info["stainless"] = {"faces": int(stainless.sum()), "area_m2": round(float(area[stainless].sum()), 2),
                     "pieces": len(pieces_info), "from_stain": sum(1 for x in pieces_info if x[0] == "stain")}
p("stainless pipes: %s" % info["stainless"])
p("LOD0: %d triangles; per set %s" % (nf, [int((fset == i).sum()) for i in range(len(SETS))]))

# --- The wheels, from the tyres' faces -----------------------------------------------------------------------------
tyre = np.nonzero(cell == TYRE_CELL)[0]
par = list(range(len(tyre)))
for i in range(len(tyre)):
    d = np.linalg.norm(ctr[tyre] - ctr[tyre[i]], axis=1)
    for j in np.nonzero((d < 0.15) & (np.arange(len(tyre)) > i))[0]:
        a, b = jeepney_charts.find(par, i), jeepney_charts.find(par, int(j))
        if a != b:
            par[a] = b
roots = np.array([jeepney_charts.find(par, i) for i in range(len(tyre))])
wheels = []
for r in np.unique(roots):
    q = ctr[tyre[roots == r]]
    if len(q) >= 50:
        wheels.append((q.min(0) + q.max(0)) / 2)
wheels.sort(key=lambda c: (-c[0], -c[1]))
master = max(wheels, key=lambda c: (c[0] > 1.0, c[1] > 0, c[0]))   # the front left
info["wheels"] = [[round(float(x), 3) for x in c] for c in wheels]
p("wheels %s, master %s" % (info["wheels"], master.round(3)))


def in_wheel(c):
    return ((np.abs(ctr[:, 1] - c[1]) < WHEEL_HALF_W) & (np.hypot(ctr[:, 0] - c[0], ctr[:, 2] - c[2]) < WHEEL_R)
            & np.isin(slot, [SLOTS.index("Metal"), SLOTS.index("Dark")]))


# --- Texture-space weights -----------------------------------------------------------------------------------------
weight = np.ones(nf)
glass = slot == SLOTS.index("Glass")
weight[(nrm[:, 2] < -0.5) & (ctr[:, 2] < 0.8)] = WEIGHT["underside"]
inner = ((slot == SLOTS.index("Body")) & (np.abs(ctr[:, 1]) < 0.93) & (nrm[:, 1] * np.sign(ctr[:, 1]) < -0.5)
         & (ctr[:, 2] > 0.4) & (ctr[:, 2] < 2.0))
weight[inner] = WEIGHT["inner_wall"]
weight[(ctr[:, 2] > 2.0) & (nrm[:, 2] > 0.7)] = WEIGHT["roof_top"]
weight[(slot == SLOTS.index("Interior")) & (nrm[:, 2] < -0.7) & (ctr[:, 2] > 1.6)] = WEIGHT["ceiling"]
master_wheel = in_wheel(master)
weight[master_wheel] = WEIGHT["wheel"]
weight[glass] = WEIGHT["glass"]


# --- Copies: the other wheels onto the master, the right half onto the left ----------------------------------------
def tree_of(faces):
    vs, inv = np.unique(tri[faces], return_inverse=True)
    return BVHTree.FromPolygons([Vector(v) for v in co[vs]], inv.reshape(-1, 3).tolist()), faces


def mover(mirror, shift):
    def f(pts):
        q = pts.copy()
        if mirror:
            q[..., 1] = -q[..., 1]
        return q + shift
    return f


def nmover(mirror):
    def f(n):
        q = n.copy()
        if mirror:
            q[..., 1] = -q[..., 1]
        return q
    return f


def matching(cands, move, nmove, tree, tol):
    """the candidates whose moved corners all lie within tol of the tree's surface, normals agreeing"""
    t, faces = tree
    ok = np.zeros(len(cands), bool)
    pts = move(co[tri[cands]])
    ns = nmove(nrm[cands])
    for i, f in enumerate(cands):
        good = True
        for k in range(3):
            loc, n_, idx, dist = t.find_nearest(Vector(pts[i, k]))
            if loc is None or dist > tol:
                good = False
                break
        if good:
            loc, n_, idx, dist = t.find_nearest(Vector(pts[i].mean(0)))
            good = loc is not None and dist <= tol and Vector(ns[i]).dot(n_) > NORMAL_DOT
        ok[i] = good
    return ok


copy_of = np.full(nf, -1, np.int64)   # -1 original; else the index into MOVES
MOVES = []                             # (move, normal move, target faces)
mw_tree = tree_of(np.nonzero(master_wheel)[0])
for c in wheels:
    if c is master:
        continue
    mirror = c[1] * master[1] < 0
    cm = c.copy()
    if mirror:
        cm[1] = -cm[1]
    move, nmove = mover(mirror, master - cm), nmover(mirror)
    cands = np.nonzero(in_wheel(c) & (copy_of < 0))[0]
    ok = matching(cands, move, nmove, mw_tree, WHEEL_TOL)
    MOVES.append((move, nmove, mw_tree[1]))
    copy_of[cands[ok]] = len(MOVES) - 1
    info.setdefault("wheel_copies", []).append([int(ok.sum()), len(cands)])
    p("wheel at %s: %d of %d faces copy the master" % (c.round(2), ok.sum(), len(cands)))
for s in range(len(SETS)):
    left = np.nonzero((fset == s) & (ctr[:, 1] >= -CENTRE_Y) & (copy_of < 0))[0]
    # only faces wholly on the right: one that crosses the middle (the roof's big triangles) has no single mirror image
    # on the left (its mirrored corners fell on two islands, and it ended up one flat colour, a dark triangle)
    right = np.nonzero((fset == s) & (co[tri][:, :, 1].max(1) < -CENTRE_Y) & (copy_of < 0))[0]
    if not len(left) or not len(right):
        continue
    tree = tree_of(left)
    move, nmove = mover(True, np.zeros(3)), nmover(True)
    ok = matching(right, move, nmove, tree, MIRROR_TOL)
    MOVES.append((move, nmove, left))
    copy_of[right[ok]] = len(MOVES) - 1
    info.setdefault("mirror_copies", {})[SETS[s][0]] = [int(ok.sum()), len(right),
                                                        round(float(area[right[ok]].sum() / area[right].sum()), 3)]
    p("%s: %d of %d right-half faces mirror the left (%.0f%% of the area)" % (
        SETS[s][0], ok.sum(), len(right), 100 * area[right[ok]].sum() / area[right].sum()))

# --- Unwrap each set's originals --------------------------------------------------------------------------------------
uv_all = np.zeros((nl, 2))
orig_attr = me.attributes.new("orig", "INT", "FACE")
orig_attr.data.foreach_set("value", np.arange(nf, dtype=np.int32))
# The stainless pipes: world-scale UVs (not packed: a tiling material doesn't care where an island sits)
keep = np.nonzero(stainless)[0]
if len(keep):
    sub = l0.copy()
    sub.data = me.copy()
    scn.collection.objects.link(sub)
    bm = bmesh.new()
    bm.from_mesh(sub.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[int(i)] for i in np.nonzero(~stainless)[0]], context="FACES")
    bm.to_mesh(sub.data)
    bm.free()
    sm = sub.data
    for u in [u for u in sm.uv_layers if u.name != "UVMap"]:
        sm.uv_layers.remove(u)
    origs = np.empty(len(sm.polygons), np.int32)
    sm.attributes["orig"].data.foreach_get("value", origs)
    bpy.ops.object.select_all(action="DESELECT")
    sub.select_set(True)
    bpy.context.view_layer.objects.active = sub
    jeepney_charts.unwrap(sub, 0.0, None, log=lambda m: p("Stainless", m), pack=False)
    suv = jeepney_charts.uv_of(sm.uv_layers["UVMap"], len(sm.loops))
    for k in range(3):
        uv_all[origs * 3 + k] = suv[np.arange(len(origs)) * 3 + k]
    bpy.data.objects.remove(sub, do_unlink=True)

# --- Unwrap each set's originals, then the copies take their originals' UVs; a copy whose corners don't all land
# on its original's island (within COPY_TOL: a big copy triangle spanning two islands smeared another part's texture
# across it, e.g. a dark oval on the roof) becomes an original, and it all runs again until none is left
COPY_TOL = 0.01
ROUNDS = 6
for attempt in range(ROUNDS):
    for s, (name, _, size) in enumerate(SETS):
        keep = np.nonzero((fset == s) & (copy_of < 0))[0]
        sub = l0.copy()
        sub.data = me.copy()
        scn.collection.objects.link(sub)
        bm = bmesh.new()
        bm.from_mesh(sub.data)
        bm.faces.ensure_lookup_table()
        drop = np.ones(nf, bool)
        drop[keep] = False
        bmesh.ops.delete(bm, geom=[bm.faces[int(i)] for i in np.nonzero(drop)[0]], context="FACES")
        bm.to_mesh(sub.data)
        bm.free()
        sm = sub.data
        for u in [u for u in sm.uv_layers if u.name != "UVMap"]:
            sm.uv_layers.remove(u)
        origs = np.empty(len(sm.polygons), np.int32)
        sm.attributes["orig"].data.foreach_get("value", origs)
        bpy.ops.object.select_all(action="DESELECT")
        sub.select_set(True)
        bpy.context.view_layer.objects.active = sub
        r = jeepney_charts.unwrap(sub, MARGIN_PX / size, weight[origs], log=lambda m: p(name, m))
        suv = jeepney_charts.uv_of(sm.uv_layers["UVMap"], len(sm.loops))
        for k in range(3):
            uv_all[origs * 3 + k] = suv[np.arange(len(origs)) * 3 + k]
        plain = r["px_per_cm_plain_1k"] * size / 1024 if r["px_per_cm_plain_1k"] else None
        info.setdefault("sets", {})[name] = {"size": size, "originals": len(keep), "used": r["used"],
                                            "px_per_cm_plain": round(plain, 2) if plain else None,
                                            "faces_detached": r["faces_detached"], "fold_rounds": r["fold_rounds"]}
        bpy.data.objects.remove(sub, do_unlink=True)
        p("%s (%d px): %s" % (name, size, info["sets"][name]))
    orig_faces = copy_of < 0
    q = np.round(uv_all * 1e6).astype(np.int64)
    par = list(range(nf))
    seen = {}
    for l in range(nl):
        f = l // 3
        if not orig_faces[f]:
            continue
        key = (int(fset[f]), int(lv[l]), int(q[l, 0]), int(q[l, 1]))
        if key in seen:
            a, b = jeepney_charts.find(par, f), jeepney_charts.find(par, seen[key])
            if a != b:
                par[a] = b
        else:
            seen[key] = f
    island = np.array([jeepney_charts.find(par, f) for f in range(nf)])
    island_trees = {}
    far = 0
    worst = np.zeros(nf)
    centre_uv = np.zeros((nf, 2))
    for mi_, (move, nmove, targets) in enumerate(MOVES):
        faces = np.nonzero(copy_of == mi_)[0]
        if not len(faces):
            continue
        t_all = tree_of(targets)
        for f in faces:
            pts = move(co[tri[f]])
            # the nearest original facing the same way: the source's stacked panels (an outer roof over an inner sheet
            # a few mm below) otherwise hand a roof copy the inner sheet's dark texture
            nm_ = Vector(nmove(nrm[f]))
            hits = [h for h in t_all[0].find_nearest_range(Vector(pts.mean(0)), 0.05) if h[1].dot(nm_) > 0.5]
            k = min(hits, key=lambda h: h[3])[2] if hits else t_all[0].find_nearest(Vector(pts.mean(0)))[2]
            isl = int(island[targets[k]])
            if isl not in island_trees:
                island_trees[isl] = tree_of(np.nonzero(island == isl)[0])
            it, ifaces = island_trees[isl]
            loc, _, kk, _ = it.find_nearest(Vector(pts.mean(0)))   # its middle's UV, for a collapse below
            g = ifaces[kk]
            uvc = barycentric_transform(loc, *(Vector(co[v]) for v in tri[g]),
                                        *(Vector((uv_all[3 * g + j, 0], uv_all[3 * g + j, 1], 0.0)) for j in range(3)))
            centre_uv[f] = (uvc.x, uvc.y) if math.isfinite(uvc.x) and math.isfinite(uvc.y) else uv_all[3 * g]
            for c in range(3):
                loc, _, kk, dist = it.find_nearest(Vector(pts[c]))
                g = ifaces[kk]
                a, b, cc = (Vector(co[v]) for v in tri[g])
                ua, ub, uc = (Vector((uv_all[3 * g + j, 0], uv_all[3 * g + j, 1], 0.0)) for j in range(3))
                uvp = barycentric_transform(loc, a, b, cc, ua, ub, uc)
                if not (math.isfinite(uvp.x) and math.isfinite(uvp.y)):
                    uvp = (ua + ub + uc) / 3
                uv_all[3 * f + c] = (uvp.x, uvp.y)
                far += dist > COPY_TOL
                worst[f] = max(worst[f], dist)
    info["copy_corners_over_1cm"] = int(far)
    bad = (copy_of >= 0) & (worst > COPY_TOL)
    p("round %d: %d copies, %d corners over %.0f cm off; %d copies become originals" % (
        attempt, (copy_of >= 0).sum(), far, COPY_TOL * 100, bad.sum()))
    if not bad.any():
        break
    if attempt == ROUNDS - 1:   # still some: they stay copies, all three corners on their middle's UV (one flat colour
        for f in np.nonzero(bad)[0]:   # from the right place; a copy isn't baked, so nothing else is touched)
            uv_all[3 * f:3 * f + 3] = centre_uv[f]
        info["copies_collapsed"] = int(bad.sum())
        p("%d copies collapsed to one colour" % bad.sum())
        break
    copy_of[bad] = -1
me.attributes.remove(me.attributes["orig"])
p("copies: %d faces took their originals' UVs (%d corners over 1 cm off)" % ((copy_of >= 0).sum(), far))

me.uv_layers["UVMap"].data.foreach_set("uv", uv_all.astype(np.float32).ravel())
me.uv_layers.active = me.uv_layers["UVMap"]
me.uv_layers["UVMap"].active_render = True
a_set = me.attributes.new("uv_set", "INT", "FACE")
a_set.data.foreach_set("value", fset.astype(np.int32))
a_inst = me.attributes.new("uv_instance", "INT", "FACE")
a_inst.data.foreach_set("value", (copy_of >= 0).astype(np.int32))
me.update()

# Tyre texel density (the master wheel's tyre), and the layouts
for s, (name, _, size) in enumerate(SETS):
    sel = (fset == s) & orig_faces
    e1 = uv_all[np.arange(nf) * 3 + 1] - uv_all[np.arange(nf) * 3]
    e2 = uv_all[np.arange(nf) * 3 + 2] - uv_all[np.arange(nf) * 3]
    a2 = 0.5 * np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0])
    if s == 1:
        ty = master_wheel & (cell == TYRE_CELL)
        info["tyre_px_per_cm"] = round(math.sqrt(a2[ty].sum() * size ** 2 / (area[ty].sum() * 1e4)), 2)
    img = np.zeros((size, size, 4), np.float32)
    img[:, :, 3] = 1
    for faces_, colour in ((np.nonzero(sel)[0], (0.85, 0.85, 0.85)), (np.nonzero((fset == s) & ~orig_faces)[0],
                                                                       (1.0, 0.5, 0.1))):
        if not len(faces_):
            continue
        L = faces_[:, None] * 3 + np.arange(3)
        seg0 = uv_all[L].reshape(-1, 2)
        seg1 = uv_all[L[:, [1, 2, 0]]].reshape(-1, 2)
        n = np.ceil(np.linalg.norm(seg1 - seg0, axis=1) * size).astype(int) + 2
        idx = np.repeat(np.arange(len(n)), n)
        k = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
        pts = seg0[idx] + (seg1 - seg0)[idx] * (k / (n[idx] - 1))[:, None]
        px = (pts * size).astype(int).clip(0, size - 1)
        img[px[:, 1], px[:, 0], :3] = colour
    o = bpy.data.images.new("uv_" + name, size, size, alpha=False)
    o.pixels.foreach_set(img.ravel())
    os.makedirs(OUT, exist_ok=True)
    o.filepath_raw = os.path.join(OUT, "uv_%s.png" % name)
    o.file_format = "PNG"
    o.save()
p("tyre %.2f px/cm; sets %s" % (info.get("tyre_px_per_cm", 0), info["sets"]))

with open(os.path.join(OUT, "uv.json"), "w") as f:
    json.dump(info, f, indent=1)
for o in [o for o in scn.objects if o is not l0]:
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "jeepney_uv.blend"))
p("wrote jeepney_uv.blend, uv.json, uv_*.png")
