"""The Filipino cut for the Character Customizer (CC): faded sides and back, a short top, the front gelled up
into spikes. Built on the CC male head and the Side Part's rig, like the pack's own hair:

- the fade is the scalp map (CC's "Baked Groom Map", painted on the head in the head's UVs), made from
  T_Buzzcut_AO: bare skin at the bottom, the buzz's density above the fade line, darker under the top;
- the top is hair cards (one slot, MI_Hair_Long's strand atlas T_Hair_Long, roots at v 1), skinned to `head`
  only, with CC's `compress` morph (the hair pressed down to the scalp, for hats).

Run (Blender 4.0, headless):
  blender -b --factory-startup --python fc_build_bl.py [-- render]
Writes ../SK_FilipinoCut.fbx (LOD0), ../SK_FilipinoCut_LOD1..3.fbx, ../T_FilipinoCut_AO.png and
../filipino_cut.json; `render` adds preview sheets in Saved/AssetGen/preview/hair/.
Needs Tools/AssetGen/hair_export_ue.py's exports in Saved/AssetGen/hair/."""
import json
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fc_head as H  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
RNG = np.random.default_rng(1289)

# --- The cut, in metres (the head: crown z 1.807, front hairline z 1.651 at y -0.10, back of skull y +0.08) ----
FADE_SKIN = 1.652      # bare skin below this at the sides (the back is a little lower, see fade_heights)
FADE_FULL = 1.738      # the buzz's full density from here up
TOP_NZ = 0.42          # the top: scalp whose normal points this much up (the parietal ridge), plus the front
FRONT_X = 0.060        # ... and the front between the temples,
FRONT_Z = 1.745        # above the brows (the front hairline is at z 1.76)
SPACING = 0.0080       # root spacing of the main cards
BASE_SPACING = 0.0105  # the flat layer under them
STRIPS = {             # T_Hair_Long's strand strips (u range), v 0.015-0.98, roots at the top
    "thin": (0.0156, 0.0864), "mid": (0.1357, 0.2588), "dense": (0.2954, 0.4268)}
V_TIP, V_ROOT_MAX, V_REF = 0.02, 0.975, 0.075   # a card of V_REF metres uses the whole strand
U_PER_M = 4.0          # texture u per metre of card width


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def fade_heights(y):
    """The fade's bottom (skin) and top (full) heights; the back drops 1.5 cm."""
    back = smoothstep(0.0, 0.07, y)
    return FADE_SKIN - 0.015 * back, FADE_FULL - 0.012 * back


def frontness(y):
    """0 at the crown and back, 1 at the front hairline."""
    return smoothstep(0.030, -0.095, y)


def zones(pos, nor, cov, buzz):
    """Per texel: hair (the buzz's mask), the fade density and the top (the cards' scalp)."""
    x, y, z = pos[:, :, 0], pos[:, :, 1], pos[:, :, 2]
    face = (y < -0.03) & (z < 1.70)                 # brows and the bridge of the nose: not scalp, left alone
    hair = cov & (buzz[:, :, 0] < 0.9) & ~face
    lo, hi = fade_heights(y)
    dens = np.where(face & (np.abs(x) < 0.045), 1.0, smoothstep(lo, hi, z))
    top = hair & ((nor[:, :, 2] > TOP_NZ) | ((np.abs(x) < FRONT_X) & (y < -0.04) & (z > FRONT_Z)))
    return hair, dens, top


def blur(a, r):
    k = np.exp(-0.5 * (np.arange(-2 * r, 2 * r + 1) / r) ** 2)
    k /= k.sum()
    a = np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 0, a)
    return np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 1, a)


def scalp_map(head):
    """T_FilipinoCut_AO: the buzz map faded to skin, darker under the top."""
    buzz = H.load_image(os.path.join(H.EXP, "tex", "T_Buzzcut_AO.png"))
    n = buzz.shape[0]
    pos, nor, cov = H.position_map(head, n)
    hair, dens, top = zones(pos, nor, cov, buzz)
    dens = np.where(cov, dens, 1.0)                        # outside the skin keep the buzz (no seams in mips)
    r = n / 512 * 3                                        # a soft edge where the cards start; the blur
    c = cov.astype(np.float32)                             # only averages skin texels (no seam at UV edges)
    topw = blur(top.astype(np.float32) * c, r) / np.maximum(blur(c, r), 1e-3)
    out = buzz.copy()
    for c in range(3):
        out[:, :, c] = 1 - (1 - buzz[:, :, c]) * dens
    # under the cards: denser and darker, like the Side Part's map under its hair
    out[:, :, 0] = out[:, :, 0] * (1 - 0.5 * topw)
    out[:, :, 1] = out[:, :, 1] * (1 - 0.9 * topw)
    out[:, :, 2] = out[:, :, 2] * (1 - 0.25 * topw)
    out[:, :, 3] = 1
    return out, (pos, nor, cov, hair, dens, top)


# --- Roots ----------------------------------------------------------------------------------------------------
def sample_scalp(head, top_tex, count):
    """Area-uniform points on the skin with their normals and whether they're on the top."""
    P, N, U = H.skin_tris(head)
    a = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2
    t = RNG.choice(len(P), count, p=a / a.sum())
    r1, r2 = RNG.random(count), RNG.random(count)
    s = np.sqrt(r1)
    L = np.stack([1 - s, s * (1 - r2), s * r2], 1)
    p = np.einsum("ij,ijk->ik", L, P[t])
    nn = np.einsum("ij,ijk->ik", L, N[t])
    nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    uv = np.einsum("ij,ijk->ik", L, U[t])
    n = top_tex.shape[0]
    px = np.clip((uv * n).astype(int), 0, n - 1)
    on = top_tex[px[:, 1], px[:, 0]]
    return p, nn, on


def poisson(p, r, order):
    """Greedy dart throwing: indices of points at least r apart, in the given order."""
    cell = r
    grid = {}
    keep = []
    for i in order:
        k = tuple((p[i] // cell).astype(int))
        ok = True
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for j in grid.get((k[0] + dx, k[1] + dy, k[2] + dz), ()):
                        if np.sum((p[i] - p[j]) ** 2) < r * r:
                            ok = False
                            break
                    if not ok:
                        break
                if not ok:
                    break
            if not ok:
                break
        if ok:
            grid.setdefault(k, []).append(i)
            keep.append(i)
    return np.array(keep)


# --- Cards ------------------------------------------------------------------------------------------------------
def tangent_frame(n, want):
    """The direction `want` laid into the plane of normal n (unit), and the side vector."""
    t = want - n * np.dot(want, n)
    if np.linalg.norm(t) < 1e-6:
        t = np.cross(n, [1, 0, 0])
    t /= np.linalg.norm(t)
    return t, np.cross(n, t)


def rotate(v, axis, ang):
    return np.array(Matrix.Rotation(ang, 3, Vector(axis)) @ Vector(v))


class Card:
    __slots__ = ("pts", "side", "width", "taper", "strip", "length", "kind", "root_n", "clump")


def grow(root, n, kind, F, edge, bvh):
    """One card's centre line (segments+1 points) from a root."""
    c = Card()
    c.kind = kind
    c.root_n = n
    fwd = np.array([0.0, -1.0, 0.0])
    jitter = RNG.normal(0, 1, 3) * 0.12
    if kind == "spike":
        # the front: up and forward, gelled, the tip tipping forward; the sides fan out a little
        want = fwd * (0.45 + 0.2 * F) + np.array([np.sign(root[0]) * 0.25 * min(1, abs(root[0]) / 0.04), 0, 0.8]) + jitter
        t, s = tangent_frame(n, want)
        elev = math.radians(RNG.uniform(60, 76))
        L = RNG.uniform(0.042, 0.054) * (0.85 + 0.15 * F)
        curl = math.radians(RNG.uniform(10, 25))
        segs = 5
    elif kind == "mid":
        # behind the front: shorter spikes, more laid forward
        want = fwd * 0.9 + np.array([np.sign(root[0]) * 0.2, 0, 0.3]) + jitter
        t, s = tangent_frame(n, want)
        elev = math.radians(RNG.uniform(38, 54))
        L = RNG.uniform(0.030, 0.040)
        curl = math.radians(RNG.uniform(5, 15))
        segs = 4
    elif kind == "back":
        # the crown and back of the top: brushed back and down, close to the head
        want = -fwd * 0.8 + np.array([0, 0, -0.6]) + np.array([np.sign(root[0]) * 0.3, 0, 0]) + jitter
        t, s = tangent_frame(n, want)
        elev = math.radians(RNG.uniform(5, 11))
        L = RNG.uniform(0.022, 0.028)
        curl = -math.radians(RNG.uniform(10, 20))   # bends in, to the head
        segs = 3
    else:  # "base": the flat layer that covers the scalp under the rest
        if F > 0.55:
            # under the spikes: stands up with them (laid forward it pokes out over the forehead)
            want = np.array([0, 0, 1.0]) + fwd * 0.25 + jitter * 0.5
            t, s = tangent_frame(n, want)
            elev = math.radians(RNG.uniform(18, 28))
            L = RNG.uniform(0.022, 0.028)
            curl = 0.0
        else:
            want = (fwd * (2 * F - 0.6)) + np.array([np.sign(root[0]) * 0.25 * (1 - F), 0, 0.2 * F]) + jitter * 0.5
            t, s = tangent_frame(n, want)
            elev = math.radians(RNG.uniform(2, 5))
            L = RNG.uniform(0.024, 0.030)
            curl = -math.radians(10)
        segs = 3
    if edge < 0.012 and kind != "spike" and F <= 0.55:
        # along the fade line the top lies down over the ridge
        k = edge / 0.012
        elev *= 0.3 + 0.7 * k
        L *= 0.65 + 0.35 * k
    d = np.array(rotate(t, s, elev))         # rotate up out of the tangent plane (about the side vector)
    if np.dot(d, n) < 0:
        d = np.array(rotate(t, s, -elev))
    pts = [root - n * 0.0015]
    step = L / segs
    for i in range(segs):
        d = rotate(d, s, curl / segs)
        p = pts[-1] + d * step
        # keep the card out of the head
        hit = bvh.find_nearest(Vector(p))
        if hit[0] is not None:
            q, hn = np.array(hit[0]), np.array(hit[1])
            gap = np.dot(p - q, hn)
            if gap < 0.0025 * (i + 1) / segs + 0.0008:
                p = p + hn * (0.0025 * (i + 1) / segs + 0.0008 - gap)
        pts.append(p)
    c.pts = np.array(pts)
    c.side = s
    c.length = L
    if kind == "spike":
        c.width, c.taper, c.strip = RNG.uniform(0.013, 0.018), 0.15, RNG.choice(["mid", "thin"], p=[0.8, 0.2])
    elif kind == "mid":
        c.width, c.taper, c.strip = RNG.uniform(0.013, 0.017), 0.3, "mid"
    elif kind == "back":
        c.width, c.taper, c.strip = RNG.uniform(0.011, 0.015), 0.6, "mid"
    else:
        c.width, c.taper, c.strip = RNG.uniform(0.012, 0.016), 0.7, "dense"
    c.clump = None
    return c


def clump(cards, roots, strength_of):
    """Gathers neighbouring spike/mid cards' tips into shared points: the gelled spikes."""
    idx = [i for i, c in enumerate(cards) if c.kind in ("spike", "mid")]
    if not idx:
        return
    tips = np.array([cards[i].pts[-1] for i in idx])
    rr = np.array([roots[i] for i in idx])
    order = RNG.permutation(len(idx))
    centres = []
    for o in order:
        r = 0.019 if cards[idx[o]].kind == "spike" else 0.022
        if all(np.linalg.norm(rr[o] - rr[c]) > r for c in centres):
            centres.append(o)
    cen = np.array(centres)
    for k, i in enumerate(idx):
        d = np.linalg.norm(rr[cen] - rr[k], axis=1)
        j = cen[np.argmin(d)]
        if j == k:
            continue
        c, lead = cards[i], cards[idx[j]]
        st = strength_of(c)
        n = len(c.pts)
        lp = lead.pts
        if len(lp) != n:
            lp = np.array([lp[min(int(round(t * (len(lp) - 1))), len(lp) - 1)] for t in np.linspace(0, 1, n)])
        for m in range(1, n):
            w = st * (m / (n - 1)) ** 1.4
            target = lp[m] + (c.pts[0] - lp[0]) * (1 - m / (n - 1))
            c.pts[m] = c.pts[m] * (1 - w) + target * w
        c.clump = idx[j]
        # spike members turn about their own axis so the spike reads from every side
        if c.kind == "spike":
            ax = c.pts[-1] - c.pts[0]
            ax /= np.linalg.norm(ax)
            c.side = rotate(c.side, ax, RNG.uniform(-1.2, 1.2))


def card_mesh(cards, bvh, name, lod=0):
    """The cards as one mesh: verts, faces, UVs, custom normals bent to the scalp's."""
    verts, faces, uvs, norms = [], [], [], []
    for c in cards:
        pts = c.pts
        n = len(pts)
        if lod >= 2 and n > 3:
            pts = pts[[0, n // 2, n - 1]]
            n = 3
        if lod >= 3:
            pts = pts[[0, n - 1]]
            n = 2
        lo, hi = STRIPS[c.strip]
        uw = min(c.width * U_PER_M * (1 + 0.4 * lod), hi - lo)
        u0 = RNG.uniform(lo, hi - uw)
        v_root = V_TIP + (V_ROOT_MAX - V_TIP) * min(1.0, c.length / V_REF)
        w = c.width * (1 + 0.35 * lod)
        base = len(verts)
        for m in range(n):
            t = m / (n - 1)
            tang = pts[min(m + 1, n - 1)] - pts[max(m - 1, 0)]
            tang /= np.linalg.norm(tang)
            side = c.side - tang * np.dot(c.side, tang)
            side /= np.linalg.norm(side)
            hw = 0.5 * w * (1 - (1 - c.taper) * t)
            v = v_root + (V_TIP - v_root) * t
            for k, sgn in enumerate((-1, 1)):
                verts.append(pts[m] + side * hw * sgn)
                uvs.append((u0 + uw * k, v))
                # shade like the head under it: the scalp's normal, tipped a little along the card
                hit = bvh.find_nearest(Vector(pts[m]))
                sn = np.array(hit[1]) if hit[0] is not None else c.root_n
                nn = sn * 0.8 + np.cross(side, tang) * 0.2 * np.sign(np.dot(np.cross(side, tang), sn) + 1e-9)
                norms.append(nn / np.linalg.norm(nn))
        for m in range(n - 1):
            a = base + 2 * m
            faces.append((a, a + 1, a + 3, a + 2))
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    uvl = me.uv_layers.new(name="DiffuseUV")
    for poly in me.polygons:
        for li in poly.loop_indices:
            uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))   # one vertex per card corner in UE too
    me.normals_split_custom_set_from_vertices([tuple(n) for n in norms])
    me.update()
    return me


def compress_shape(obj, head_bvh):
    """CC's `compress` morph: every vertex pressed down to 2-6 mm off the scalp."""
    sk0 = obj.shape_key_add(name="Basis")
    sk = obj.shape_key_add(name="compress", from_mix=False)
    bpy.context.view_layer.update()          # matrix_world is stale until the parenting is evaluated
    for i, v in enumerate(obj.data.vertices):
        p = obj.matrix_world @ v.co
        q, hn, _, _ = head_bvh.find_nearest(p)
        if q is None:
            continue
        d = (p - q).dot(hn)
        nd = min(max(d, 0.0), 0.002 + 0.12 * max(d, 0.0))
        sk.data[i].co = obj.matrix_world.inverted() @ (q + hn * nd + (p - q - hn * d) * 0.6)
    return sk0, sk


def world_bvh(ob):
    """A BVH of the object in world space (BVHTree.FromObject works in the object's own space)."""
    mw = ob.matrix_world
    return BVHTree.FromPolygons([tuple(mw @ v.co) for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons])


def build():
    s = H.load()
    head, rig = s["head"], s["rig"]
    bpy.data.objects.remove(s["sidepart"])
    head_bvh = world_bvh(head)

    amap, (pos, nor, cov, hair, dens, top) = scalp_map(head)
    H.save_image(amap, os.path.join(H.HERE, "T_FilipinoCut_AO.png"))

    # roots
    n_tex = top.shape[0]
    p, nn, on = sample_scalp(head, top, 60000)
    inside, outside = p[on], p[~on]
    hair_px = None
    from mathutils.kdtree import KDTree
    # the top's edge: points on the hair but outside the top (the fade side), and the bare forehead
    kd = KDTree(len(outside))
    for i, q in enumerate(outside):
        kd.insert(Vector(q), i)
    kd.balance()
    edge = np.array([kd.find(Vector(q))[2] for q in inside])
    nin = nn[on]
    order = RNG.permutation(len(inside))
    main = poisson(inside, SPACING, order)
    base = poisson(inside, BASE_SPACING, RNG.permutation(len(inside)))

    cards, roots = [], []
    for i in main:
        F = float(frontness(inside[i][1]))
        if F > 0.62:
            kind = "spike"
        elif F > 0.3:
            kind = "mid"
        else:
            kind = "back"
        cards.append(grow(inside[i], nin[i], kind, F, edge[i] if F < 0.62 else 1.0, head_bvh))
        roots.append(inside[i])
    for i in base:
        F = float(frontness(inside[i][1]))
        cards.append(grow(inside[i], nin[i], "base", F, edge[i], head_bvh))
        roots.append(inside[i])
    clump(cards, roots, lambda c: 0.8 if c.kind == "spike" else 0.45)

    stats = {"cards": len(cards), "by_kind": {k: sum(c.kind == k for c in cards) for k in ("spike", "mid", "back", "base")}}
    results = {}
    lod_keep = {0: 1.0, 1: 0.6, 2: 0.3, 3: 0.14}
    prio = np.array([{"spike": 0, "base": 1, "mid": 2, "back": 3}[c.kind] for c in cards]) + RNG.random(len(cards))
    for lod, keep in lod_keep.items():
        if keep < 1:
            # keep the spikes' leads and the base layer longest
            order = np.argsort(prio)
            sel = [cards[i] for i in sorted(order[:int(len(cards) * keep)])]
        else:
            sel = cards
        me = card_mesh(sel, head_bvh, "SK_FilipinoCut" + ("_LOD%d" % lod if lod else ""), lod)
        me.transform(rig.matrix_world.inverted())      # the rig sits under the FBX's 0.01 root: mesh in its space
        ob = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(ob)
        mat = bpy.data.materials.get("MI_Hair_Long") or bpy.data.materials.new("MI_Hair_Long")
        me.materials.append(mat)
        vg = ob.vertex_groups.new(name="head")
        vg.add(list(range(len(me.vertices))), 1.0, "REPLACE")
        ob.parent = rig
        mod = ob.modifiers.new("Armature", "ARMATURE")
        mod.object = rig
        compress_shape(ob, head_bvh)
        results[lod] = {"verts": len(me.vertices), "tris": 2 * len(me.polygons), "cards": len(sel)}
    stats["lods"] = results
    return s, stats


def export(s, stats):
    rig = s["rig"]
    out = {}
    for ob in [o for o in bpy.data.objects if o.name.startswith("SK_FilipinoCut")]:
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        rig.select_set(True)
        bpy.context.view_layer.objects.active = rig
        path = os.path.join(H.HERE, ob.name + ".fbx")
        bpy.ops.export_scene.fbx(
            filepath=path, use_selection=True, object_types={"ARMATURE", "MESH"}, add_leaf_bones=False,
            primary_bone_axis="Y", secondary_bone_axis="X", armature_nodetype="NULL",
            axis_forward="-Y", axis_up="Z", global_scale=1.0, apply_unit_scale=True,
            apply_scale_options="FBX_SCALE_NONE", bake_space_transform=False, bake_anim=False,
            mesh_smooth_type="FACE", use_mesh_modifiers=False, use_custom_props=False,
            use_armature_deform_only=False, use_tspace=False)
        out[ob.name] = path
    stats["fbx"] = out
    with open(os.path.join(H.HERE, "filipino_cut.json"), "w") as f:
        json.dump(stats, f, indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H.HERE, "FilipinoCut.blend"))


if __name__ == "__main__":
    s, stats = build()
    export(s, stats)
    print("FCUT", json.dumps(stats))
    if "render" in ARGS:
        import fc_render
        fc_render.render_all(s)
