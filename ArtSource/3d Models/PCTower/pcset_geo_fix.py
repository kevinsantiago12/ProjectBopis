"""Geometry clean-up of the Tripo PC set (2026-12-05, "the tripo has a bunch of deformities, can you fix those in blender?",
"only for the PC set"). Runs on the game-ready SM_<Name>.fbx that retopo_pass.py wrote (fronts at -Y, metres); the first
run copies each to SM_<Name>_tripo.fbx and every later run starts from that copy, so it can be re-run. Vertices only move
(and the keyboard's cable is cut off); UVs are kept, so the baked textures still fit, and their detail (grilles, buttons)
carries what the flattened geometry no longer models.
  CRTMonitor  the glass refitted to a smooth bulge (least squares, outliers dropped), which takes out the two dents along
              its top; dents in the bezel under the glass pushed back out to the bezel's plane; the lumpy knobs on
              the chin and the strip below pressed flat and replaced by flat bevelled rectangular buttons, mapped to
              a free corner of the atlas painted the bezel's beige (T_CRTMonitor_*_tripo.png keep Tripo's originals)
  PCTower     the torn middle of the front panel (fan grille, 6-24.5 cm) covered by a clean plate 0.8 mm proud, mapped
              to an unused corner of the atlas painted as panel with a round fan grille (T_PCTower_*_tripo.png keep
              Tripo's originals); torn bits that stuck forward pushed back behind it
  Keyboard    the cable arch hanging in the air behind the body cut off and the hole filled; Tripo's misshapen keys
              replaced by a uniform 104-key set of tapered caps on its stepped rows (keyboard_keys), the front step a palm
              ledge (T_Keyboard_*_tripo.png keep Tripo's originals)
Normals are rebuilt (40-degree auto smooth); writes SM_<Name>.fbx again plus compare_fix_<Name>.png (before | after, clay).
Run: blender --background --factory-startup --python pcset_geo_fix.py -- <ArtSource/3d Models dir> [only=Name,Name]"""
import bpy
import mathutils, bmesh, sys, os, math, shutil, numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
ROOT = a[0]
ONLY = next((x[5:].split(",") for x in a if x.startswith("only=")), None)


def load(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    o = [x for x in bpy.data.objects if x not in before and x.type == 'MESH'][0]
    for x in bpy.data.objects: x.select_set(x == o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return o


def arrays(bm):
    bm.verts.ensure_lookup_table(); bm.normal_update()
    co = np.array([tuple(v.co) for v in bm.verts]); nr = np.array([tuple(v.normal) for v in bm.verts])
    return co, nr


def robust_fit(X, y, iters=4, keep=0.8):
    """Least squares y ~ X, dropping the worst residuals each pass."""
    m = np.ones(len(y), bool)
    for _ in range(iters):
        c, *_ = np.linalg.lstsq(X[m], y[m], rcond=None)
        r = np.abs(X @ c - y)
        m = r <= np.quantile(r[m], keep) + 1e-5
    return c


def screen_mask(o, co, dark=0.16):
    """Vertices whose texels are dark (the CRT glass)."""
    me = o.data; uv = me.uv_layers.active.data
    p = os.path.join(ROOT, "CRTMonitor", "T_CRTMonitor_D_tripo.png")
    if not os.path.exists(p): shutil.copyfile(os.path.join(ROOT, "CRTMonitor", "T_CRTMonitor_D.png"), p)
    im = bpy.data.images.load(p, check_existing=True)
    W, H = im.size; px = np.array(im.pixels[:], np.float32).reshape(H, W, 4)
    lum = np.zeros(len(co)); cnt = np.zeros(len(co))
    for l in me.loops:
        u, v = uv[l.index].uv
        lum[l.vertex_index] += px[min(H - 1, max(0, int(v * H))), min(W - 1, max(0, int(u * W))), :3].mean()
        cnt[l.vertex_index] += 1
    return lum / np.maximum(cnt, 1) < dark


def load_maps(name):
    """D/N/ORM of a prop as float arrays, read from T_<name>_*_tripo.png (copied from the current file on the first run)."""
    d = os.path.join(ROOT, name); imgs = {}
    for s in ("D", "N", "ORM"):
        cur, orig = os.path.join(d, "T_%s_%s.png" % (name, s)), os.path.join(d, "T_%s_%s_tripo.png" % (name, s))
        if not os.path.exists(orig): shutil.copyfile(cur, orig)
        im = bpy.data.images.load(orig)
        if s != "D": im.colorspace_settings.name = 'Non-Color'
        W, H = im.size
        imgs[s] = (im, np.array(im.pixels[:], np.float32).reshape(H, W, 4), cur)
    return imgs


def save_maps(imgs):
    for im, px, cur in imgs.values():
        im.pixels = px.ravel(); im.filepath_raw = cur; im.file_format = 'PNG'; im.save()


def free_square(bm, skip, G=128):
    """Largest square of the uv atlas no face outside `skip` uses: (u, v, side), one grid cell of margin."""
    uvl = bm.loops.layers.uv.active
    occ = np.zeros((G, G), bool)
    for f in bm.faces:
        if f in skip: continue
        us = np.array([tuple(l[uvl].uv) for l in f.loops])
        u0, v0 = np.clip(np.floor(us.min(0) * G).astype(int) - 1, 0, G - 1)
        u1, v1 = np.clip(np.ceil(us.max(0) * G).astype(int) + 1, 0, G - 1)
        occ[v0:v1 + 1, u0:u1 + 1] = True
    best, bi, bj = 0, 0, 0
    dp = np.zeros((G + 1, G + 1), int)
    for i in range(G):
        for j in range(G):
            if not occ[i, j]:
                dp[i + 1, j + 1] = min(dp[i, j + 1], dp[i + 1, j], dp[i, j]) + 1
                if dp[i + 1, j + 1] > best: best, bi, bj = dp[i + 1, j + 1], i, j
    return (bj - best + 1) / G + 0.5 / G, (bi - best + 1) / G + 0.5 / G, (best - 1) / G


def monitor_buttons(bm):
    """2026-12-05, "fix the buttons on the monitor, they should be flat" / "flat rectangles" / "bezeled": Tripo's lumpy
    knobs on the chin under the glass and on the strip below it are pressed back into their face, and each footprint gets
    a flat rectangular button, 1.8 mm proud with a 0.6 mm bevel round its face. The buttons share one free corner of the
    atlas, painted the bezel's beige (T_CRTMonitor_*_tripo.png keep Tripo's originals)."""
    co, nr = arrays(bm)
    PROUD, BEVEL, SINK = 0.0018, 0.0006, 0.0005
    rects = []
    for z0, z1 in ((0.082, 0.104), (0.061, 0.081)):                   # chin, strip
        band = (co[:, 2] > z0) & (co[:, 2] < z1) & (np.abs(co[:, 0]) < 0.165) & (co[:, 1] < -0.14)
        A = np.stack([np.ones(band.sum()), co[band, 0], co[band, 2]], 1)
        c = robust_fit(A, co[band, 1], iters=8, keep=0.4)
        off = co[:, 1] - (c[0] + c[1] * co[:, 0] + c[2] * co[:, 2])
        pro = band & (off < -0.0012)
        # knobs: linked groups of proud verts (the band's own plane only finds them; each button gets a local one)
        idx = set(np.where(pro)[0]); seen = set(); groups = []
        for i in idx:
            if i in seen: continue
            st, comp = [i], []; seen.add(i)
            while st:
                j = st.pop(); comp.append(j)
                for e in bm.verts[j].link_edges:
                    k = e.other_vert(bm.verts[j]).index
                    if k in idx and k not in seen: seen.add(k); st.append(k)
            groups.append(comp)
        rs = []
        for g in groups:
            P = co[g]
            print("MON   group n=%d x %.4f..%.4f z %.4f..%.4f proud %.4f" % (len(g), P[:, 0].min(), P[:, 0].max(),
                  P[:, 2].min(), P[:, 2].max(), -off[g].min()))
            if len(g) < 4 or -off[g].min() < 0.0025 or np.ptp(P[:, 0]) > 0.03: continue   # a ridge of the bezel, not a knob
            gx0, gx1 = P[:, 0].min() - 0.0025, P[:, 0].max() + 0.0025
            zc = (P[:, 2].min() + P[:, 2].max()) / 2; hz = min(0.0055, max(0.0035, (P[:, 2].max() - P[:, 2].min()) / 2 + 0.0015))
            za, zb = max(z0 + 0.001, zc - hz), min(z1 - 0.001, zc + hz)
            k = max(1, int(round((gx1 - gx0) / 0.02)))                 # a wide lump is several buttons, about 1.5 cm each
            w = (gx1 - gx0 - 0.004 * (k - 1)) / k
            for m in range(k):
                x0 = gx0 + m * (w + 0.004)
                rs.append([x0, x0 + w, za, zb, g])
        rs.sort(key=lambda r: r[0])
        for r, q in zip(rs, rs[1:]):                                  # footprints that touch meet halfway, 3 mm apart
            if q[0] < r[1] + 0.003:
                mid = (r[1] + q[0]) / 2; r[1], q[0] = mid - 0.0015, mid + 0.0015
        used = set(i for r in rs for i in r[4])
        for x0, x1, za, zb, g in rs:
            if x1 - x0 < 0.006: continue
            # the face round the button: band verts beside it (not knob verts), plane fitted on them
            ring = band & (co[:, 0] > x0 - 0.014) & (co[:, 0] < x1 + 0.014) & ~pro & \
                ~((co[:, 0] > x0 - 0.001) & (co[:, 0] < x1 + 0.001) & (co[:, 2] > za - 0.001) & (co[:, 2] < zb + 0.001))
            # the band's slope (a local slope tilts the button), the face's depth from the verts beside it
            cl = c.copy()
            if ring.sum() >= 3:
                cl[0] = np.median(co[ring, 1] - c[1] * co[ring, 0] - c[2] * co[ring, 2])
            rects.append(((x0, x1, za, zb), cl, Vector((cl[1], -1.0, cl[2])).normalized()))
        # press the used knobs back onto the face round them (nearest button's plane)
        flat = 0
        for i in used:
            x = co[i, 0]
            (x0, x1, za, zb), cl, n = min((r for r in rects if za < 0.104), key=lambda r: abs((r[0][0] + r[0][1]) / 2 - x))
            yp = cl[0] + cl[1] * x + cl[2] * co[i, 2]
            inside = any(r[0][0] < x < r[0][1] and r[0][2] < co[i, 2] < r[0][3] for r in rects)
            yp += 0.0003 if inside else 0.0                            # under a button: just behind its face
            if bm.verts[i].co.y < yp: bm.verts[i].co.y = yp; flat += 1
        print("MON band z %.3f-%.3f: %d knob groups, %d verts pressed flat, buttons %s" % (
            z0, z1, len(groups), flat, [tuple(round(v * 100, 2) for v in r[:4]) for r in rs]))
    # anything else under or just round a button that stands in front of its face goes behind it too
    co = np.array([tuple(v.co) for v in bm.verts]); extra = 0
    for (x0, x1, za, zb), cl, n in rects:
        near = (co[:, 0] > x0 - 0.003) & (co[:, 0] < x1 + 0.003) & (co[:, 2] > za - 0.004) & (co[:, 2] < zb + 0.006) & (co[:, 1] < -0.14)
        for i in np.where(near)[0]:
            under = x0 < co[i, 0] < x1 and za < co[i, 2] < zb           # under the button: just behind its face; round it: on the face
            yp = cl[0] + cl[1] * co[i, 0] + cl[2] * co[i, 2] + (0.0003 if under else 0.0)
            rim = not under and max(x0 - co[i, 0], co[i, 0] - x1, za - co[i, 2], co[i, 2] - zb) < 0.0025
            if bm.verts[i].co.y < yp or (rim and bm.verts[i].co.y - yp < 0.003):   # the rim sits on the face: no lip, no dent
                bm.verts[i].co.y = yp; extra += 1
    print("MON verts round the buttons pressed back", extra)
    faces = []
    for (x0, x1, z0, z1), c, n in rects:
        def P(x, z, h):
            return Vector((x, c[0] + c[1] * x + c[2] * z, z)) + n * h
        base = [bm.verts.new(P(x, z, -SINK)) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
        top = [bm.verts.new(P(x, z, PROUD)) for x, z in ((x0 + BEVEL, z0 + BEVEL), (x1 - BEVEL, z0 + BEVEL),
                                                         (x1 - BEVEL, z1 - BEVEL), (x0 + BEVEL, z1 - BEVEL))]
        ctr = P((x0 + x1) / 2, (z0 + z1) / 2, 0)
        fs = [bm.faces.new(top)] + [bm.faces.new([base[k], base[(k + 1) % 4], top[(k + 1) % 4], top[k]]) for k in range(4)]
        for f in fs:
            f.normal_update()
            out = n if f is fs[0] else (f.calc_center_median() - ctr)
            if f.normal.dot(out) < 0: f.normal_flip()
            f.smooth = False; f.material_index = 0
        faces += fs
    # uvs: every button into one free square, by (x, z), aspect kept
    uvl = bm.loops.layers.uv.active
    fset = set(faces)
    u0, v0, side = free_square(bm, fset)
    X0 = min(r[0][0] for r in rects); X1 = max(r[0][1] for r in rects)
    Z0 = min(r[0][2] for r in rects); Z1 = max(r[0][3] for r in rects)
    s = side / max(X1 - X0, Z1 - Z0)
    for f in faces:
        for l in f.loops:
            l[uvl].uv = (u0 + (l.vert.co.x - X0) * s, v0 + (l.vert.co.z - Z0) * s)
    # paint the square: the bezel's beige round the buttons (80th percentile at face uv centres), clean, flat normal
    imgs = load_maps("CRTMonitor")
    D, N, O = imgs["D"][1], imgs["N"][1], imgs["ORM"][1]
    H, W = D.shape[:2]
    pts = []
    for f in bm.faces:
        if f in fset: continue
        cm = f.calc_center_median()
        if 0.062 < cm.z < 0.104 and abs(cm.x) < 0.15 and cm.y < -0.14 and f.normal.y < -0.8:
            u, v = sum((l[uvl].uv for l in f.loops), Vector((0, 0))) / len(f.loops)
            pts.append(D[min(H - 1, int(v * H)), min(W - 1, int(u * W)), :3])
    col = np.percentile(np.array(pts), 80, axis=0) * 0.97 if pts else np.array([0.64, 0.6, 0.5])
    a0, b0 = int(u0 * W), int(v0 * H); a1, b1 = int((u0 + side) * W) + 2, int((v0 + side) * H) + 2
    yy, xx = np.mgrid[b0:b1, a0:a1]
    D[b0:b1, a0:a1, :3] = col * (0.985 + 0.015 * np.sin(xx * 0.9) * np.cos(yy * 0.7))[..., None]
    N[b0:b1, a0:a1, :3] = (0.5, 0.5, 1.0)
    O[b0:b1, a0:a1, 0] = 1.0; O[b0:b1, a0:a1, 1] = 0.55; O[b0:b1, a0:a1, 2] = 0.0
    # paint out Tripo's knob shading on the bezel round each button ("Yes, clean them"): texels of the bezel's own faces
    # within 5 mm of a button and within 1.2 mm of its face (so the recessed slot keeps its paint) take the median colour of
    # the bezel 6-10 mm out, feathered over the last 2 mm; normal flat, AO 1 there
    MARG, FEATH = 0.005, 0.002
    def dist(rect, x, z):                                             # distance outside the rect in the face's (x, z)
        x0, x1, za, zb = rect
        return np.hypot(np.maximum(np.maximum(x0 - x, x - x1), 0), np.maximum(np.maximum(za - z, z - zb), 0))
    hits, ring = [], []                                               # (py, px, weight) and colours of the ring
    front = []                                                        # texels on the chin and strip faces
    for f in bm.faces:
        if f in fset: continue
        cm = f.calc_center_median()
        if not (0.05 < cm.z < 0.112 and cm.y < -0.14 and abs(cm.x) < 0.17): continue
        ls = list(f.loops)
        for t in range(1, len(ls) - 1):
            tri = (ls[0], ls[t], ls[t + 1])
            uv = np.array([tuple(l[uvl].uv) for l in tri]) * (W, H); p3 = np.array([tuple(l.vert.co) for l in tri])
            a0, b0 = np.floor(uv.min(0)).astype(int); a1, b1 = np.ceil(uv.max(0)).astype(int)
            if a1 - a0 > 400 or b1 - b0 > 400: continue
            yy, xx = np.mgrid[b0:b1 + 1, a0:a1 + 1]; q = np.stack([xx.ravel() + 0.5, yy.ravel() + 0.5], 1)
            T = np.array([uv[1] - uv[0], uv[2] - uv[0]]).T
            if abs(np.linalg.det(T)) < 1e-9: continue
            l12 = np.linalg.solve(T, (q - uv[0]).T).T; bc = np.column_stack([1 - l12.sum(1), l12])
            ins = (bc >= -0.02).all(1)
            if not ins.any(): continue
            P3 = bc[ins] @ p3; px, py = np.clip(q[ins, 0].astype(int), 0, W - 1), np.clip(q[ins, 1].astype(int), 0, H - 1)
            if f.normal.y < -0.9:                                       # the bezel's front: for the blotch pass below
                _, cl, _ = min(rects, key=lambda r: float(dist(r[0], cm.x, cm.z)))    # the button nearest the face
                on2 = np.abs(P3[:, 1] - (cl[0] + cl[1] * P3[:, 0] + cl[2] * P3[:, 2])) < 0.0025
                front.append((py[on2], px[on2]))
            for rect, cl, n in rects:
                d = dist(rect, P3[:, 0], P3[:, 2])
                on = np.abs(P3[:, 1] - (cl[0] + cl[1] * P3[:, 0] + cl[2] * P3[:, 2])) < 0.0012
                m = on & (d < MARG)
                if m.any():
                    w = np.clip((MARG - d[m]) / FEATH, 0, 1)
                    hits.append((py[m], px[m], w))
                r = on & (d > MARG + 0.001) & (d < MARG + 0.005)
                if r.any(): ring.append(D[py[r], px[r], :3])
    if hits:
        ref = np.median(np.concatenate(ring), 0) if ring else col / 0.97
        Y = np.concatenate([h[0] for h in hits]); X = np.concatenate([h[1] for h in hits]); Wt = np.concatenate([h[2] for h in hits])
        best = np.zeros((H, W), np.float32); np.maximum.at(best, (Y, X), Wt)
        mk = best > 0; w3 = best[mk][:, None]
        D[mk, :3] = D[mk, :3] * (1 - w3) + ref * w3
        N[mk, :3] = N[mk, :3] * (1 - w3) + np.array([0.5, 0.5, 1.0]) * w3
        O[mk, 0] = O[mk, 0] * (1 - best[mk]) + best[mk]
        print("MON smudges painted out: %d texels, bezel colour %s" % (mk.sum(), np.round(ref, 3)))
        # blotches further out (a painted ring, dark blots): texels on the face far from the bezel's brightness, grown by
        # 3 texels and feathered, take the same colour
        Fy = np.concatenate([p[0] for p in front]); Fx = np.concatenate([p[1] for p in front])
        onf = np.zeros((H, W), bool); onf[Fy, Fx] = True
        lum = D[..., :3].mean(2); bad = onf & (np.abs(lum - ref.mean()) > 0.07)
        g = bad.astype(np.float32)
        for _ in range(3):
            g = np.maximum.reduce([g, np.roll(g, 1, 0), np.roll(g, -1, 0), np.roll(g, 1, 1), np.roll(g, -1, 1)])
        for _ in range(2):
            g = (g + np.roll(g, 1, 0) + np.roll(g, -1, 0) + np.roll(g, 1, 1) + np.roll(g, -1, 1)) / 5
        g = np.where(onf, np.clip(g * 1.5, 0, 1), 0); mb = g > 0.01; w3 = g[mb][:, None]
        D[mb, :3] = D[mb, :3] * (1 - w3) + ref * w3
        N[mb, :3] = N[mb, :3] * (1 - w3) + np.array([0.5, 0.5, 1.0]) * w3
        O[mb, 0] = O[mb, 0] * (1 - g[mb]) + g[mb]
        print("MON blotches painted out: %d texels flagged, %d touched" % (bad.sum(), mb.sum()))
    save_maps(imgs)
    print("MON buttons %d (%d faces), uv square %.3f at (%.3f, %.3f), colour %s" % (
        len(rects), len(faces), side, u0, v0, np.round(col, 3)))


def fix_monitor(o):
    bm = bmesh.new(); bm.from_mesh(o.data); co, nr = arrays(bm)
    # the glass: dark, facing forward, inside the bezel
    glass = screen_mask(o, co) & (nr[:, 1] < -0.5) & (co[:, 2] > 0.11) & (np.abs(co[:, 0]) < 0.155)
    x, z = co[glass, 0], co[glass, 2]
    X = np.stack([np.ones_like(x), x, z, x * x, z * z, x * z], 1)
    c = robust_fit(X, co[glass, 1])
    # the glass's whole area (bounding box of the dark verts), not just the dark ones: the dents sit on its edge
    x0, x1, z0, z1 = x.min() - 0.004, x.max() + 0.004, z.min() - 0.004, z.max() + 0.004
    area = (co[:, 0] > x0) & (co[:, 0] < x1) & (co[:, 2] > z0) & (co[:, 2] < z1) & (nr[:, 1] < -0.3)
    Xa = np.stack([np.ones(area.sum()), co[area, 0], co[area, 2], co[area, 0] ** 2, co[area, 2] ** 2,
                   co[area, 0] * co[area, 2]], 1)
    fit = Xa @ c
    moved = 0
    for i, yf in zip(np.where(area)[0], fit):
        if abs(bm.verts[i].co.y - yf) < 0.012:                      # glass, not the bezel lip round it
            bm.verts[i].co.y = yf; moved += 1
    print("MON glass verts", glass.sum(), "area", area.sum(), "moved", moved)
    # the bezel under the glass: fit its plane on the frame round the glass, push dents (behind it) back out
    co, nr = arrays(bm)
    frame = (nr[:, 1] < -0.8) & ~area & (co[:, 2] > 0.06) & (np.abs(co[:, 0]) < 0.175)
    P = np.stack([np.ones(frame.sum()), co[frame, 0], co[frame, 2]], 1)
    p = robust_fit(P, co[frame, 1], keep=0.6)
    band = (co[:, 2] > 0.055) & (co[:, 2] < z0 + 0.002) & (np.abs(co[:, 0]) < 0.17) & (nr[:, 1] < -0.2)
    pushed = 0
    for i in np.where(band)[0]:
        v = bm.verts[i]; yp = p[0] + p[1] * v.co.x + p[2] * v.co.z
        if 0.0004 < v.co.y - yp < 0.02:                             # sunk behind the bezel
            v.co.y = yp; pushed += 1
    print("MON bezel plane", np.round(p, 4), "dents pushed out", pushed)
    monitor_buttons(bm)
    bm.to_mesh(o.data); bm.free()


def tower_plate_texture(bm, plate, rect):
    """Paint the plate into an unused corner of the atlas: the panel's own beige (median of the front panel's texels)
    with grime, a round fan grille, normal flat, AO ~0.92, metal 0. Starts from T_PCTower_*_tripo.png (made on the first
    run) so it can be re-run; nothing else in the texture changes."""
    d = os.path.join(ROOT, "PCTower")
    imgs = {}
    for s in ("D", "N", "ORM"):
        cur, orig = os.path.join(d, "T_PCTower_%s.png" % s), os.path.join(d, "T_PCTower_%s_tripo.png" % s)
        if not os.path.exists(orig): shutil.copyfile(cur, orig)
        im = bpy.data.images.load(orig)
        if s != "D": im.colorspace_settings.name = 'Non-Color'
        W, H = im.size
        imgs[s] = (im, np.array(im.pixels[:], np.float32).reshape(H, W, 4), cur)
    W, H = imgs["D"][0].size
    uvl = bm.loops.layers.uv.active
    # occupancy of every other face's uvs, on a coarse grid
    G = 128
    occ = np.zeros((G, G), bool)
    for f in bm.faces:
        if f in plate: continue
        us = np.array([tuple(l[uvl].uv) for l in f.loops])
        u0, v0 = np.clip(np.floor(us.min(0) * G).astype(int) - 1, 0, G - 1)
        u1, v1 = np.clip(np.ceil(us.max(0) * G).astype(int) + 1, 0, G - 1)
        occ[v0:v1 + 1, u0:u1 + 1] = True
    # largest free square (dynamic programming)
    best, bi, bj = 0, 0, 0
    dp = np.zeros((G + 1, G + 1), int)
    for i in range(G):
        for j in range(G):
            if not occ[i, j]:
                dp[i + 1, j + 1] = min(dp[i, j + 1], dp[i + 1, j], dp[i, j]) + 1
                if dp[i + 1, j + 1] > best: best, bi, bj = dp[i + 1, j + 1], i, j
    side = (best - 1) / G                                            # one cell of margin
    v_lo, u_lo = (bi - best + 1) / G + 0.5 / G, (bj - best + 1) / G + 0.5 / G
    x0, x1, z0, z1 = rect[:4]
    s = side / max(x1 - x0, z1 - z0)
    for f in plate:
        for l in f.loops:
            l[uvl].uv = (u_lo + (l.vert.co.x - x0) * s, v_lo + (l.vert.co.z - z0) * s)
    # paint it: texel -> (x, z) on the plate
    D, N, O = imgs["D"][1], imgs["N"][1], imgs["ORM"][1]
    lo_u, lo_v = int(u_lo * W), int(v_lo * H)
    n_u, n_v = int((x1 - x0) * s * W) + 2, int((z1 - z0) * s * H) + 2
    yy, xx = np.mgrid[lo_v:lo_v + n_v, lo_u:lo_u + n_u]
    X = x0 + ((xx + 0.5) / W - u_lo) / s; Z = z0 + ((yy + 0.5) / H - v_lo) / s
    # the panel's colour: its texels just above and below the plate (median), from the front panel faces
    pts = []
    for f in bm.faces:
        if f in plate: continue
        c = f.calc_center_median()
        if abs(c.y - rect[4]) < 0.003 and abs(c.x) < 0.08 and 0.03 < c.z < 0.3 and f.normal.y < -0.9:
            # the face's uv centre, not its corners: corners sit on the dark seams of Tripo's atlas islands
            u, v = sum((l[uvl].uv for l in f.loops), mathutils.Vector((0, 0))) / len(f.loops)
            pts.append(D[min(H - 1, int(v * H)), min(W - 1, int(u * W)), :3])
    pal = np.percentile(np.array(pts), 80, axis=0) if pts else np.array([0.66, 0.61, 0.5])
    grime = 0.98 + 0.03 * np.sin(X * 410 + Z * 230) * np.cos(Z * 330 - X * 120)
    col = pal * grime[..., None]
    # grime gathers low on the panel
    col *= (1 - 0.06 * np.clip((0.1 - Z) / 0.04, 0, 1))[..., None]
    cx, cz, R = -0.022, 0.16, 0.034
    r = np.hypot(X - cx, Z - cz)
    slots = (np.sin(r / R * math.pi * 6.5) > 0.2) & (r < R - 0.002) & (r > R * 0.25)
    spokes = (np.abs(np.sin(np.arctan2(Z - cz, X - cx) * 3)) < 0.12) & (r < R) & (r > R * 0.25)
    grille = slots & ~spokes
    rim = np.abs(r - R) < 0.0016
    col[grille] = (0.05, 0.045, 0.04)
    col[rim] *= 0.82
    D[yy, xx, :3] = col
    N[yy, xx, :3] = (0.5, 0.5, 1.0)
    O[yy, xx, 0] = np.where(grille, 0.5, 0.92); O[yy, xx, 1] = np.where(grille, 0.85, 0.6); O[yy, xx, 2] = 0.0
    for s_, (im, px, cur) in imgs.items():
        im.pixels = px.ravel(); im.filepath_raw = cur; im.file_format = 'PNG'; im.save()
    print("TOWER plate uv square %.3f at (%.3f, %.3f), %dx%d texels, panel colour %s" % (side, u_lo, v_lo, n_u, n_v, np.round(pal, 3)))


def fix_tower(o):
    """The middle of the front panel (fan grille, 6-24.5 cm up) is torn in Tripo's mesh. A clean plate now covers it, 0.8 mm
    in front of the panel (the power and reset buttons on the right stay uncovered); torn bits that stuck forward through
    it are pushed back behind it. The plate gets its own corner of the atlas, painted (tower_plate_texture)."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    panel, hw = -0.1864, 0.089
    x0, x1, z0, z1 = -0.074, 0.074, 0.062, 0.245
    bx, bz = 0.032, 0.18                                              # buttons: x > bx and z > bz stay uncovered
    def covered(x, z):
        return x0 < x < x1 and z0 < z < z1 and not (x > bx and z > bz)
    pushed = 0
    for v in bm.verts:
        if covered(v.co.x, v.co.z) and v.co.y < panel + 0.0003 and v.co.y > panel - 0.012:
            v.co.y = panel + 0.0003; pushed += 1
    # the plate: a grid, cells under the buttons left out
    step = 0.0125
    nx, nz = int(round((x1 - x0) / step)), int(round((z1 - z0) / step))
    yp = panel - 0.0008
    grid = {}
    def vert(i, k):
        if (i, k) not in grid:
            grid[(i, k)] = bm.verts.new((x0 + (x1 - x0) * i / nx, yp, z0 + (z1 - z0) * k / nz))
        return grid[(i, k)]
    mat = 0
    plate = []
    for i in range(nx):
        for k in range(nz):
            cxx, czz = x0 + (x1 - x0) * (i + 0.5) / nx, z0 + (z1 - z0) * (k + 0.5) / nz
            if not covered(cxx, czz): continue
            f = bm.faces.new([vert(i, k), vert(i + 1, k), vert(i + 1, k + 1), vert(i, k + 1)])
            f.material_index = mat; f.smooth = False
            plate.append(f)
    bm.normal_update()
    for f in plate:
        if f.normal.y > 0: f.normal_flip()
    tower_plate_texture(bm, set(plate), (x0, x1, z0, z1, panel))
    clamped = 0
    for v in bm.verts:
        if abs(v.co.x) > hw:
            v.co.x = math.copysign(hw, v.co.x); clamped += 1
    print("TOWER torn bits pushed back %d, plate faces %d, clamped to the sides %d" % (pushed, len(plate), clamped))
    bm.to_mesh(o.data); bm.free()


def face_texels(f, uvl, W, H):
    """The texels a face covers in its uv island: (py, px, 3D point) per texel."""
    out_y, out_x, out_p = [], [], []
    ls = list(f.loops)
    for t in range(1, len(ls) - 1):
        tri = (ls[0], ls[t], ls[t + 1])
        uv = np.array([tuple(l[uvl].uv) for l in tri]) * (W, H); p3 = np.array([tuple(l.vert.co) for l in tri])
        a0, b0 = np.floor(uv.min(0)).astype(int); a1, b1 = np.ceil(uv.max(0)).astype(int)
        if a1 - a0 > 600 or b1 - b0 > 600: continue
        yy, xx = np.mgrid[b0:b1 + 1, a0:a1 + 1]; q = np.stack([xx.ravel() + 0.5, yy.ravel() + 0.5], 1)
        T = np.array([uv[1] - uv[0], uv[2] - uv[0]]).T
        if abs(np.linalg.det(T)) < 1e-9: continue
        l12 = np.linalg.solve(T, (q - uv[0]).T).T; bc = np.column_stack([1 - l12.sum(1), l12])
        ins = (bc >= -0.02).all(1)
        if not ins.any(): continue
        out_p.append(bc[ins] @ p3)
        out_x.append(np.clip(q[ins, 0].astype(int), 0, W - 1)); out_y.append(np.clip(q[ins, 1].astype(int), 0, H - 1))
    if not out_p: return np.zeros(0, int), np.zeros(0, int), np.zeros((0, 3))
    return np.concatenate(out_y), np.concatenate(out_x), np.concatenate(out_p)


# ANSI 104 in key units: (row, x, width[, rows spanned]); rows 0 = F row (back) .. 5 = Ctrl/space row; nav from 15.25, pad from 18.5
KB_LAYOUT = (
    [(0, 0, 1)] + [(0, x, 1) for x in (2, 3, 4, 5, 6.5, 7.5, 8.5, 9.5, 11, 12, 13, 14)] + [(0, x, 1) for x in (15.25, 16.25, 17.25)] +
    [(1, x, 1) for x in range(13)] + [(1, 13, 2)] + [(1, x, 1) for x in (15.25, 16.25, 17.25, 18.5, 19.5, 20.5, 21.5)] +
    [(2, 0, 1.5)] + [(2, 1.5 + x, 1) for x in range(12)] + [(2, 13.5, 1.5)] + [(2, x, 1) for x in (15.25, 16.25, 17.25, 18.5, 19.5, 20.5)] +
    [(2, 21.5, 1, 2)] +
    [(3, 0, 1.75)] + [(3, 1.75 + x, 1) for x in range(11)] + [(3, 12.75, 2.25)] + [(3, x, 1) for x in (18.5, 19.5, 20.5)] +
    [(4, 0, 2.25)] + [(4, 2.25 + x, 1) for x in range(10)] + [(4, 12.25, 2.75)] + [(4, x, 1) for x in (16.25, 18.5, 19.5, 20.5)] +
    [(4, 21.5, 1, 2)] +
    [(5, x, 1.25) for x in (0, 1.25, 2.5)] + [(5, 3.75, 6.25)] + [(5, x, 1.25) for x in (10, 11.25, 12.5, 13.75)] +
    [(5, x, 1) for x in (15.25, 16.25, 17.25)] + [(5, 18.5, 2), (5, 20.5, 1)])


def keyboard_keys(bm):
    """2026-12-05, "fix the key size uniformity on the keyboard": Tripo's keys came out as mixed trapezoids, many fused into long
    strips, so they can't be reshaped one by one. A standard 104-key layout replaces them: tapered caps all on one 19.2 mm grid
    (2.4 mm gaps, 16.6 mm deep), tops level with Tripo's key tops on each of its stepped rows. The old keys are deleted and a
    clean stepped floor goes under the caps (a plate per step, risers between, tucked under the frame), dark where it shows in
    the gaps; the body's front step (a seventh row in Tripo's mesh) becomes a flat palm ledge in the body's beige. The caps share a free corner of the atlas: blank beige tops, darker sides
    (T_Keyboard_*_tripo.png keep Tripo's originals)."""
    co, nr = arrays(bm)
    X0, U, GAP, DEP, TAPER, FLOOR = -0.2183, 0.433 / 22.5, 0.0024, 0.0166, 0.0014, 0.007
    # Tripo's seven steps, back to front (y bounds where its key tops meet); the last is the palm ledge
    B = [0.0077, -0.0088, -0.0315, -0.052, -0.071, -0.089, -0.108, -0.1292]
    yc = [(B[i] + B[i + 1]) / 2 for i in range(7)]
    def row_of(y):
        for i in range(7):
            if B[i + 1] <= y <= B[i]: return i
        return -1
    # each step's key-top height: 75th percentile of the up-facing verts in the field, per row
    xs_max = X0 + 22.5 * U
    top = []
    for i in range(7):
        m = (co[:, 1] < B[i]) & (co[:, 1] > B[i + 1]) & (co[:, 0] > X0) & (co[:, 0] < xs_max) & (nr[:, 2] > 0.7)
        top.append(float(np.percentile(co[m, 2], 75)))
    # the colours, read before anything moves: key tops (light), the gaps (dark), the frame round the keys (body)
    uvl = bm.loops.layers.uv.active
    imgs = load_maps("Keyboard"); D, N, O = imgs["D"][1], imgs["N"][1], imgs["ORM"][1]; H, W = D.shape[:2]
    field_faces = []; key_px = []; frame_px = []
    for f in bm.faces:
        c = f.calc_center_median()
        infield = row_of(c.y) >= 0 and X0 - 0.002 < c.x < xs_max + 0.002
        py, px, _ = face_texels(f, uvl, W, H)
        if not len(py): continue
        if infield:
            field_faces.append(f)
            if f.normal.z > 0.9: key_px.append(D[py, px, :3])
        elif f.normal.z > 0.9 and abs(c.x) < 0.22:
            frame_px.append(D[py, px, :3])
    kp = np.concatenate(key_px); lum = kp.mean(1)
    cap_col = np.median(kp[lum > np.percentile(lum, 40)], 0)
    well_col = np.median(kp[lum < np.percentile(lum, 8)], 0)
    body_col = np.median(np.concatenate(frame_px), 0) if frame_px else cap_col * 0.95
    # the caps' fields per row (x extents), the floor and ledge levels
    ext = {}
    for k in KB_LAYOUT:
        r, x, w = k[0], k[1], k[2]
        for rr in range(r, r + (k[3] if len(k) > 3 else 1)):
            a, b = ext.get(rr, (1e9, -1e9)); ext[rr] = (min(a, X0 + x * U), max(b, X0 + (x + w) * U))
    floor = [top[i] - FLOOR for i in range(6)] + [top[6] - 0.002]
    TUCK, HG, BACK, WALL = 0.005, GAP / 2, 0.009, 0.015
    def xr(r):                                                        # a step's key field across (the ledge: the whole width)
        return (ext[r][0] - HG, ext[r][1] + HG) if r < 6 else (X0 - HG, xs_max + HG)
    # the old keys go: every face wholly over a step's key field (and the old F keys' backs, sloping down behind that row).
    # A face reaching out into the frame stays, its inside corners pressed just under the new floor, so the frame stays shut
    def field(v):
        r = row_of(v.co.y)
        if r >= 0:
            a, b = xr(r)
            return r if a < v.co.x < b else -1
        a, b = xr(0)
        return 0 if B[0] < v.co.y < B[0] + BACK and a < v.co.x < b and v.co.z > floor[0] - 0.006 else -1
    vin = {v: field(v) for v in bm.verts}
    dead = [f for f in bm.faces if all(vin[v] >= 0 for v in f.verts)]
    dset = set(dead); pressed = 0
    straddle = [f for f in bm.faces if f not in dset and any(vin[v] >= 0 for v in f.verts)]
    before = {f: f.normal.copy() for f in straddle}
    for f in straddle:
        for v in f.verts:
            if vin[v] >= 0 and v.co.z > floor[vin[v]] - 0.001:
                v.co.z = floor[vin[v]] - 0.001; pressed += 1
    flipped = 0
    for f in straddle:                                                # a face pressed over on its back turns back round
        f.normal_update()
        if f.normal.dot(before[f]) < 0: f.normal_flip(); flipped += 1
    bmesh.ops.delete(bm, geom=dead, context='FACES_ONLY')
    # Tripo built some of the frame's step walls facing into the keyboard; the old keys hid them. A step wall faces forward
    for f in bm.faces:
        f.normal_update(); c = f.calc_center_median()
        if f.normal.y > 0.5 and any(abs(c.y - B[r + 1]) < 0.003 and c.z > floor[r + 1] for r in range(6)):
            f.normal_flip(); flipped += 1
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    # a clean floor: one plate per step (tucked under the frame round it), risers between the steps
    plates, body = {}, {}
    def quad(ps, out):
        f = bm.faces.new([bm.verts.new(p) for p in ps]); f.normal_update()
        if f.normal.dot(out) < 0: f.normal_flip()
        f.smooth = False; f.material_index = 0
        return f
    for r in range(7):
        a, b = xr(r); a -= TUCK; b += TUCK
        y1 = B[r]; y0 = B[r + 1] - (TUCK if r == 6 else 0.0)
        z, zw = floor[r], floor[r] - WALL
        plates[r] = [quad(((a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z)), Vector((0, 0, 1)))]
        body[r] = [quad(((a, y0, z), (a, y1, z), (a, y1, zw), (a, y0, zw)), Vector((-1, 0, 0))),     # ends, down into the frame
                   quad(((b, y0, z), (b, y1, z), (b, y1, zw), (b, y0, zw)), Vector((1, 0, 0)))]
        if r == 0:                                                    # behind the F row: a strip of case, and its back wall
            yb_ = B[0] + BACK
            body[r] += [quad(((a, y1, z), (b, y1, z), (b, yb_, z), (a, yb_, z)), Vector((0, 0, 1))),
                        quad(((a, yb_, z), (b, yb_, z), (b, yb_, zw), (a, yb_, zw)), Vector((0, 1, 0))),
                        quad(((a, y1, z), (a, yb_, z), (a, yb_, zw), (a, y1, zw)), Vector((-1, 0, 0))),
                        quad(((b, y1, z), (b, yb_, z), (b, yb_, zw), (b, y1, zw)), Vector((1, 0, 0)))]
        if r == 6:                                                    # the ledge's front, down to the lip
            body[r].append(quad(((a, y0, z), (b, y0, z), (b, y0, zw), (a, y0, zw)), Vector((0, -1, 0))))
    for r in range(6):
        (a1, b1), (a2, b2) = xr(r), xr(r + 1)
        a, b = max(a1, a2) - TUCK, min(b1, b2) + TUCK
        plates[r + 1].append(quad(((a, B[r + 1], floor[r + 1]), (b, B[r + 1], floor[r + 1]), (b, B[r + 1], floor[r]),
                                   (a, B[r + 1], floor[r])), Vector((0, -1, 0))))
        # where the lower step runs on past the upper one's keys (the F row ends short of the numpad), the frame behind it
        # needs its own wall down to the floor: up to the height of whatever stands behind
        for sa, sb in ((a2 - TUCK, a), (b, b2 + TUCK)):
            if sb - sa < 0.001: continue
            # the nearest edge of the frame behind (the old keys there are gone): its height and where it starts
            mine = set(v for fs in list(plates.values()) + list(body.values()) for f in fs for v in f.verts)
            behind = [(v.co.y, v.co.z) for v in bm.verts if v.link_faces and v not in mine and sa - 0.02 < v.co.x < sb + 0.02 and
                      B[r + 1] - 0.001 < v.co.y < B[r + 1] + 0.02 and v.co.z > floor[r + 1] + 0.002]
            if not behind: continue
            ye = min(y for y, z in behind)
            h = float(np.median([z for y, z in behind if y < ye + 0.002]))
            walls = [quad(((sa, B[r + 1], floor[r + 1]), (sb, B[r + 1], floor[r + 1]), (sb, B[r + 1], h), (sa, B[r + 1], h)),
                          Vector((0, -1, 0)))]
            if ye > B[r + 1] + 0.0005:                                 # a strip of case from the wall back to that edge
                walls.append(quad(((sa, B[r + 1], h), (sb, B[r + 1], h), (sb, ye + 0.001, h), (sa, ye + 0.001, h)), Vector((0, 0, 1))))
            body[r + 1] = body.get(r + 1, []) + walls
            print("KB step %d past the keys x %.3f-%.3f: wall up to %.4f, case strip back to y %.4f" % (r, sa, sb, h, ye))
    # the caps
    caps = []
    for k in KB_LAYOUT:
        r, x, w = k[0], k[1], k[2]; r2 = r + (k[3] if len(k) > 3 else 1) - 1
        xa, xb = X0 + x * U + GAP / 2, X0 + (x + w) * U - GAP / 2
        yb, yf = yc[r] + DEP / 2, yc[r2] - DEP / 2
        zb_, zf_ = floor[r] - 0.002, floor[r2] - 0.002
        tb, tf = top[r], top[r2]
        bot = [bm.verts.new(p) for p in ((xa, yf, zf_), (xb, yf, zf_), (xb, yb, zb_), (xa, yb, zb_))]
        tp = [bm.verts.new(p) for p in ((xa + TAPER, yf + TAPER, tf), (xb - TAPER, yf + TAPER, tf),
                                        (xb - TAPER, yb - TAPER, tb), (xa + TAPER, yb - TAPER, tb))]
        topf = bm.faces.new(tp)
        sides = [bm.faces.new([bot[j], bot[(j + 1) % 4], tp[(j + 1) % 4], tp[j]]) for j in range(4)]
        ctr = Vector(((xa + xb) / 2, (yb + yf) / 2, (tb + tf) / 2 - 0.004))
        for f in [topf] + sides:
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - ctr) < 0: f.normal_flip()
            f.smooth = False; f.material_index = 0
        caps.append((topf, sides, xa, xb, yf, yb))
    newf = set(f for c in caps for f in [c[0]] + c[1]) | set(f for fs in plates.values() for f in fs) |         set(f for fs in body.values() for f in fs)
    # Tripo faces round the key area that face down but lie open to the sky (the old keys hid them) turn over
    from mathutils.bvhtree import BVHTree
    bm.normal_update(); tree = BVHTree.FromBMesh(bm); upturned = 0
    for f in bm.faces:
        if f in newf: continue
        c = f.calc_center_median()
        if not (X0 - 0.015 < c.x < xs_max + 0.015 and B[7] - 0.015 < c.y < B[0] + BACK + 0.015): continue
        if f.normal.z < -0.2 and tree.ray_cast(c + Vector((0, 0, 0.0005)), Vector((0, 0, 1)))[0] is None:
            f.normal_flip(); upturned += 1
    print("KB faces open to the sky turned face up %d" % upturned)
    # uvs, in a free corner of the atlas (the old keys' space is free now): cap tops fill one tile; sides, the dark well
    # and the ledge's beige are flat patches beside it
    u0, v0, side = free_square(bm, newf)
    tw = side * 0.6
    def patch(cu, cv):                                                # a flat-colour patch's centre, in the square's units
        return (u0 + side * cu, v0 + side * cv)
    P_SIDE, P_WELL, P_BODY = patch(0.8, 0.15), patch(0.8, 0.5), patch(0.8, 0.85)
    for topf, sides, xa, xb, yf, yb in caps:
        for l in topf.loops:
            l[uvl].uv = (u0 + side * 0.02 + (l.vert.co.x - xa) / (xb - xa) * tw, v0 + side * 0.02 + (l.vert.co.y - yf) / (yb - yf) * tw)
        for f in sides:
            for j, l in enumerate(f.loops):
                l[uvl].uv = (P_SIDE[0] + side * 0.05 * (j in (1, 2)), P_SIDE[1] + side * 0.05 * (j in (2, 3)))
    for r, fs in list(plates.items()) + [(6, fs) for fs in body.values()]:
        p = P_BODY if r == 6 else P_WELL
        for f in fs:
            for j, l in enumerate(f.loops):
                l[uvl].uv = (p[0] + side * 0.05 * (j in (1, 2)), p[1] + side * 0.05 * (j in (2, 3)))
    a0, b0 = int(u0 * W), int(v0 * H); n = int(side * W) + 1
    def region(cu0, cu1, cv0, cv1):
        return slice(b0 + int(cv0 * n), b0 + int(cv1 * n)), slice(a0 + int(cu0 * n), a0 + int(cu1 * n))
    well = body_col * 0.55                                            # the case seen down the gaps, in shadow
    for (cu0, cu1, cv0, cv1), col, ao in (((0, 0.66, 0, 0.66), None, 1.0), ((0.66, 1, 0, 0.33), cap_col * 0.8, 0.88),
                                         ((0.66, 1, 0.33, 0.66), well, 0.6), ((0.66, 1, 0.66, 1), body_col, 1.0),
                                         ((0, 0.66, 0.66, 1), body_col, 1.0)):
        sy, sx = region(cu0, cu1, cv0, cv1)
        if col is None:
            h, w = D[sy, sx].shape[:2]                                 # the cap tile: offset 2 % in, tw across
            yy, xx = (np.mgrid[0:h, 0:w] - side * 0.02 * W) / (tw * W)
            edge = np.clip(1 - np.minimum.reduce([xx, yy, 1 - xx, 1 - yy]) / 0.12, 0, 1)   # dirt gathers at a cap's edges
            grime = 0.985 + 0.015 * np.sin(xx * 37) * np.cos(yy * 29)
            D[sy, sx, :3] = cap_col * (grime * (1 - 0.1 * edge))[..., None]
        else:
            D[sy, sx, :3] = col
        N[sy, sx, :3] = (0.5, 0.5, 1.0); O[sy, sx, 0] = ao; O[sy, sx, 1] = 0.6; O[sy, sx, 2] = 0.0
    save_maps(imgs)
    print("KB straddling corners pressed under the floor %d, faces turned back %d" % (pressed, flipped))
    print("KB rows top %s, old key faces %d gone, caps %d, uv square %.3f at (%.3f, %.3f), cap %s body %s" % (
        np.round(top, 4), len(dead), len(caps), side, u0, v0, np.round(cap_col, 3), np.round(body_col, 3)))


def fix_keyboard(o):
    """Only the cable arch goes: it hangs in the air behind the body. The body's back is where the full-width rows end; the
    cable is the narrow part behind it. (Turning the slab flat and levelling the key rows were tried and made it worse:
    Tripo's stepped key rows are the keyboard's real profile.)"""
    bm = bmesh.new(); bm.from_mesh(o.data); co, nr = arrays(bm)
    yb = float(co[np.abs(co[:, 0]) > 0.2, 1].max())
    cut = [v for v in bm.verts if v.co.y > yb + 0.002]
    bmesh.ops.delete(bm, geom=cut, context='VERTS')
    edges = [e for e in bm.edges if e.is_boundary]
    if edges:
        bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    print("KB back y %.4f, cable verts cut %d, boundary edges filled %d" % (yb, len(cut), len(edges)))
    keyboard_keys(bm)
    bm.to_mesh(o.data); bm.free()


def finish(o):
    me = o.data
    if me.has_custom_normals:
        for x in bpy.data.objects: x.select_set(x == o)
        bpy.context.view_layer.objects.active = o
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    me.use_auto_smooth = True; me.auto_smooth_angle = math.radians(40)
    # smoothing flags come from the FBX (and the tower patch is set flat on purpose)
    me.update()


def clay_pair(name, before, after):
    sc = bpy.context.scene
    m = bpy.data.materials.get("clay") or bpy.data.materials.new("clay"); m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.7, 0.68, 0.62, 1)
    for o in (before, after):
        o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
    pts = [Vector(c) for c in before.bound_box]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    gap = (hi.x - lo.x) * 1.4
    after.location = (gap, 0, 0)
    ctr = (lo + hi) / 2 + Vector((gap / 2, 0, 0)); r = (hi - lo + Vector((gap, 0, 0))).length / 2
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.render.resolution_x, sc.render.resolution_y = 1200, 600
    if not sc.world:
        w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
        sun = bpy.data.lights.new("s", "SUN"); sun.energy = 2.5; so = bpy.data.objects.new("s", sun)
        so.rotation_euler = (0.7, 0.2, -0.6); sc.collection.objects.link(so)
        cd = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co); sc.camera = co
    for x in bpy.data.objects:
        if x.type == 'MESH': x.hide_render = x not in (before, after)
    cam = sc.camera
    cam.location = ctr + Vector((0.35, -1, 0.5)).normalized() * r / math.tan(math.radians(17))
    cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(ROOT, "PCTower", "compare_fix_%s.png" % name)
    bpy.ops.render.render(write_still=True)


FIX = {"CRTMonitor": fix_monitor, "PCTower": fix_tower, "Keyboard": fix_keyboard}
bpy.ops.wm.read_factory_settings(use_empty=True)
for name, fn in FIX.items():
    if ONLY and name not in ONLY: continue
    fbx = os.path.join(ROOT, name, "SM_%s.fbx" % name)
    orig = os.path.join(ROOT, name, "SM_%s_tripo.fbx" % name)
    if not os.path.exists(orig):
        shutil.copyfile(fbx, orig)                                    # Tripo's shape, kept for re-runs
    before = load(orig); before.name = name + "_before"
    o = load(orig); o.name = o.data.name = "SM_" + name
    fn(o)
    finish(o)
    for x in bpy.data.objects: x.select_set(x == o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
                             mesh_smooth_type='FACE', path_mode='STRIP', add_leaf_bones=False, use_tspace=True)
    print("EXPORTED", name, "tris", sum(len(p.vertices) - 2 for p in o.data.polygons), "dims",
          tuple(round(d, 3) for d in o.dimensions))
    clay_pair(name, before, o)
    bpy.data.objects.remove(before); bpy.data.objects.remove(o)
print("DONE")
