"""Blender 4.0, imported by jeepney_uv_bl.py. The chart unwrap jeepney_export_bl.py worked out for the decimated
jeepney (README → Jeepney → Export for maps), as a function on one object, with texture space weighted per face.

Smart project cuts this mesh into thousands of islands (decimation left the normals noisy) and a seams-on-sharp-edges
unwrap folds, so:
1. box charts: each face to one of six axes by its smoothed normal, never one it faces less than MIN_DOT (so a
   projection can't flip it); edge-connected faces on one axis form a chart; charts under MIN_CHART join a neighbour;
2. grown: neighbouring charts merge, longest shared border first, while the result stays a disc (the shared border is
   one path) and nearly flat in total (|integrated Gaussian curvature| <= MAX_K): a tube unrolls into one strip;
3. unwrapped angle-based, seams on the region borders; a region that flips or stretches goes back to box charts;
4. folds (a long strip's angle-based unwrap can fold over itself) found exactly per island, split off until none;
5. every island to the same texel density, then scaled by its faces' weight (area weight, e.g. 0.3 for an underside),
   and packed (concave, margin as a fraction of the map)."""
import heapq
import math

import bmesh
import bpy
import numpy as np

AX = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], np.float64)
BASIS = np.array([[[0, 1, 0], [0, 0, 1]], [[0, -1, 0], [0, 0, 1]], [[-1, 0, 0], [0, 0, 1]],
                  [[1, 0, 0], [0, 0, 1]], [[1, 0, 0], [0, 1, 0]], [[1, 0, 0], [0, -1, 0]]], np.float64)


def uv_of(layer, n):
    a = np.empty(n * 2, np.float32)
    layer.data.foreach_get("uv", a)
    return a.reshape(-1, 2).astype(np.float64)


def find(par, a):
    while par[a] != a:
        par[a] = par[par[a]]
        a = par[a]
    return a


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def unwrap(obj, margin, weight=None, log=print, smooth_iter=2, min_dot=0.15, min_chart=0.002, max_k=1.0, pack=True):
    """obj: a triangulated mesh with a UV layer "UVMap", active and selected, object mode. weight: per face area
    weight (1 = the plain texel density) or None. pack False: no packing, the islands at 1 UV unit = 1 m, overlapping
    (for a tiling material). Writes UVMap; returns an info dict."""
    me = obj.data
    nl = len(me.loops)
    nf = len(me.polygons)
    ls = np.arange(nf) * 3
    lv = np.empty(nl, np.int32)
    me.loops.foreach_get("vertex_index", lv)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).astype(np.float64)
    tri = lv.reshape(-1, 3)
    fn = np.cross(co[tri[:, 1]] - co[tri[:, 0]], co[tri[:, 2]] - co[tri[:, 0]])
    area = 0.5 * np.linalg.norm(fn, axis=1)
    fn_u = fn / np.linalg.norm(fn, axis=1, keepdims=True).clip(1e-12)
    w_face = np.ones(nf) if weight is None else np.asarray(weight, np.float64)
    ia, ib, ic = ls, ls + 1, ls + 2
    info = {"faces": nf}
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
    pairs, elen = np.array(pairs, np.int64).reshape(-1, 2), np.array(elen)

    def components(label):
        par = list(range(nf))
        for a, b in pairs[label[pairs[:, 0]] == label[pairs[:, 1]]]:
            ra, rb = find(par, a), find(par, b)
            if ra != rb:
                par[ra] = rb
        return np.unique([find(par, f) for f in range(nf)], return_inverse=True)[1]

    # 1. box charts
    sm = fn.copy()
    for _ in range(smooth_iter):
        vn = np.zeros((len(co), 3))
        for k in range(3):
            np.add.at(vn, tri[:, k], sm)
        sm = vn[tri].sum(1)
        sm = sm / np.linalg.norm(sm, axis=1, keepdims=True).clip(1e-12) * area[:, None]
    label = np.argmax(sm @ AX.T, 1)
    own = np.argmax(fn_u @ AX.T, 1)
    away = (fn_u * AX[label]).sum(1) < min_dot
    label[away] = own[away]
    for _ in range(8):
        cid = components(label)
        small = np.bincount(cid, area) < min_chart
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
            if label[fs[0]] != ax and ((fn_u[fs] * AX[ax]).sum(1) >= min_dot).all():
                label[fs] = ax
                moved += 1
        if not moved:
            break
    cid = components(label)
    n_box = int(cid.max()) + 1

    # 2. grown regions
    ang = np.zeros((nf, 3))
    for k in range(3):
        a_, b_, c_ = co[tri[:, k]], co[tri[:, (k + 1) % 3]], co[tri[:, (k + 2) % 3]]
        u_, v_ = b_ - a_, c_ - a_
        ang[:, k] = np.arccos(((u_ * v_).sum(1) / (np.linalg.norm(u_, axis=1) * np.linalg.norm(v_, axis=1))
                               .clip(1e-15)).clip(-1, 1))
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
        if len(shared) - len(edges[ra] & edges[rb]) != 1:
            continue
        k_new = K[ra] + K[rb] + sum(deficit[v] for v in shared if interior(v, {ra, rb}))
        if abs(k_new) > max_k:
            continue
        if len(verts[ra]) < len(verts[rb]):
            ra, rb = rb, ra
        rpar[rb] = ra
        verts[ra] |= verts[rb]
        edges[ra] |= edges[rb]
        K[ra] = k_new
        verts[rb] = edges[rb] = None
        merges += 1
    unit = np.array([find(rpar, c) for c in cid], np.int64)
    info.update({"box_charts": n_box, "regions": len(set(unit.tolist()))})

    # 3. angle-based unwrap of every region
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
    uv = uv_of(me.uv_layers["UVMap"], nl)

    def signed(uv):
        e1, e2 = uv[ib] - uv[ia], uv[ic] - uv[ia]
        return e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]

    def flipped_faces(uv, unit):
        cr = signed(uv)
        _, rid = np.unique(unit, return_inverse=True)
        return (np.sign(cr) != np.sign(np.bincount(rid, cr))[rid]) & (np.abs(cr) > 1e-14)

    def project(faces, axis_of, offset=None):
        for k in range(3):
            L = ls[faces] + k
            P = co[lv[L]]
            B = BASIS[axis_of[faces]]
            uv[L, 0] = (P * B[:, 0]).sum(1) + (0 if offset is None else offset)
            uv[L, 1] = (P * B[:, 1]).sum(1)

    def to_box(units):
        faces = np.nonzero(np.isin(unit, list(units)))[0]
        unit[faces] = -1 - cid[faces]
        project(faces, label)
        return len(faces)

    _, rid = np.unique(unit, return_inverse=True)
    a2 = 0.5 * np.abs(signed(uv))
    fr = (a2 / area.clip(1e-12)) / (np.bincount(rid, a2) / np.bincount(rid, area).clip(1e-12))[rid]
    off = np.bincount(rid, np.where((fr < 0.5) | (fr > 2), area, 0)) / np.bincount(rid, area).clip(1e-12)
    bad = set(unit[flipped_faces(uv, unit)].tolist()) | set(unit[(off > 0.05)[rid]].tolist())
    info["faces_back_to_box"] = to_box(bad)

    # 4. folds
    def self_overlaps(uv, unit):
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
        eps = 1e-6 * np.maximum(np.ptp(A, axis=1).max(1), np.ptp(B, axis=1).max(1))
        separated = np.zeros(len(c), bool)
        for P in (A, B):
            for k in range(3):
                e = P[:, (k + 1) % 3] - P[:, k]
                nrm = np.stack([-e[:, 1], e[:, 0]], 1) / np.linalg.norm(e, axis=1, keepdims=True).clip(1e-15)
                pa = np.einsum("nkd,nd->nk", A, nrm)
                pb = np.einsum("nkd,nd->nk", B, nrm)
                separated |= (pa.max(1) <= pb.min(1) + eps) | (pb.max(1) <= pa.min(1) + eps)
        return {(int(a), int(b)) for a, b in c[~separated]}

    detached, rounds = 0, []
    for attempt in range(8):
        fl = flipped_faces(uv, unit)
        hits = self_overlaps(uv, unit)
        rounds.append([int(fl.sum()), len(hits)])
        if not fl.any() and not hits:
            break
        faces = set(np.nonzero(fl)[0].tolist()) | {f for h in hits for f in h}
        loose = sorted(f for f in faces if -n_box <= unit[f] < 0)
        to_box({int(unit[f]) for f in faces if unit[f] >= 0})
        for j, f in enumerate(loose):
            unit[f] = -10 ** 7 - f
            project(np.array([f]), own, offset=1000.0 + 3 * j)
        detached += len(loose)
    else:
        raise RuntimeError("UV islands still fold after %d rounds: %s" % (len(rounds), rounds))
    info.update({"faces_detached": detached, "fold_rounds": rounds})

    # 5. same density, weighted, packed
    me.uv_layers["UVMap"].data.foreach_set("uv", uv.astype(np.float32).ravel())
    me.update()
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    uv[:] = uv_of(me.uv_layers["UVMap"], nl)
    if not pack:   # world scale: 1 UV unit = 1 m
        a2 = 0.5 * np.abs(signed(uv))
        uv *= math.sqrt(area.sum() / max(a2.sum(), 1e-12))
        # every island moved by whole units to near 0-1 (a tiling material can't tell; UE's 16-bit UVs lose
        # precision far out, and split-off faces sit at 1000+)
        _, rid = np.unique(unit, return_inverse=True)
        lr = np.repeat(rid, 3)
        cen = np.zeros((rid.max() + 1, 2))
        np.add.at(cen, lr, uv)
        cen /= np.bincount(lr, minlength=rid.max() + 1).clip(1)[:, None]
        uv -= np.floor(cen)[lr]
        me.uv_layers["UVMap"].data.foreach_set("uv", uv.astype(np.float32).ravel())
        me.update()
        info["unit"] = unit
        info["world_scale"] = True
        log("unwrapped (world scale, not packed): %s" % {k: v for k, v in info.items() if k != "unit"})
        return info
    if weight is not None:   # each island scaled about its middle by sqrt(its area-weighted mean weight)
        _, rid = np.unique(unit, return_inverse=True)
        wu = np.bincount(rid, w_face * area) / np.bincount(rid, area).clip(1e-12)
        s = np.sqrt(wu)[rid]
        cen =np.zeros((rid.max() + 1, 2))
        cnt = np.bincount(np.repeat(rid, 3), minlength=rid.max() + 1).clip(1)
        np.add.at(cen, np.repeat(rid, 3), uv.reshape(-1, 3, 2).reshape(-1, 2))
        cen /= cnt[:, None]
        lr = np.repeat(rid, 3)
        uv[:] = cen[lr] + (uv - cen[lr]) * np.repeat(s, 3)[:, None]
        me.uv_layers["UVMap"].data.foreach_set("uv", uv.astype(np.float32).ravel())
        me.update()
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=margin, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    uv[:] = uv_of(me.uv_layers["UVMap"], nl)
    a2 = 0.5 * np.abs(signed(uv))
    info["used"] = round(float(a2.sum()), 4)
    plain = w_face >= 0.999
    info["px_per_cm_plain_1k"] = round(math.sqrt(a2[plain].sum() * 1024 ** 2 / (area[plain].sum() * 1e4)), 3) \
        if plain.any() else None
    info["unit"] = unit
    log("unwrapped: %s" % {k: v for k, v in info.items() if k != "unit"})
    return info
