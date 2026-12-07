"""Rounded edges for ClaudeMade meshes (2026-12-06, user: "you should start learning to bezel the edges for these models",
"where it makes sense, but even a little bevel would look more autherntice"). Shared by the Blender build scripts.

Why: nothing manufactured has a razor edge. A rounded edge catches a line of light, so a box reads as a made object instead of
a primitive, even at game distance. Rule in Claude-Rules.md section 9.

The method, in the order it runs (round(bm_owner) below does all of it):
  1. weld(bm)  Merge coincident vertices, then split every edge that has another vertex lying on it (a T-junction). Scripted
               builds make these all the time: a frame strip ends halfway along a cap, a panel end is one long face beside
               three strips. An edge that isn't shared by both of its faces can't be bevelled, so without this the most
               visible edges (ends, tops) stay sharp while the small ones round.
               Then coplanar faces of one material merge and in-line vertices go, so a long edge is one edge.
               Build things the way they're made: a part that is a separate piece in life (a drawer front, a lid, a trim)
               is a separate closed box here, so it rounds on its own. Cutting it into a bigger part's faces leaves short
               edges that cap the bevel (the first cubicle pedestal rounded 1.8 mm instead of 7).
  2. mark      Every convex edge between two faces that meet at more than ANGLE gets a bevel weight. Its width is the smaller
               of its two faces' material widths (a fabric face beside a steel frame rounds like fabric). Width 0 = stays sharp
               (glass, decals, faces that butt against another piece). Concave edges never round.
  3. bevel     One Bevel modifier, limited by weight. Blender scales each edge's width by its weight, so weight = width / the
               widest. Clamp overlap keeps thin parts from folding (a 4 mm plate rounds by under 2 mm on its own). Sharp mitres
               keep the corners inside the faces (arc mitres bulge out). Harden normals keeps the flats flat and shades the bevel as a curve, which is what lets
               2 segments read as round.
  4. clean     Triangulate the n-gons the bevel leaves at corners (no tangents in the FBX otherwise) and drop degenerate faces.

Sizes (radius, metres) that read at game distance without looking bloated:
  bent or extruded steel and aluminium (frames, posts, cabinets)  0.005-0.008
  painted timber, board edges, laminate tops                     0.003-0.005
  moulded plastic (whole part soft)                              0.006-0.010
  small hardware (handles, glides, screws, rails)                0.0015-0.003
  cushions and upholstery                                        0.015-0.030 (or model the roll)
  cast concrete and masonry                                      0.003-0.010, uneven
Segments: 1 (a chamfer; hardened normals shade it round) for radii of 2 mm or less and for small parts repeated many
times (keycaps: skip them), 2 for most furniture, 3 only for heroes and large radii. Watch the triangle count: kit
pieces repeat across a level (a catwalk run, a stair), so a 5x rise there costs far more than on a one-off prop.

Use:
    sys.path.insert(0, <this folder>); import cm_edges
    cm_edges.round_object(obj, bm, widths={material_index: radius}, segments=2)   # bm still open, obj made from nothing yet
or the three steps on their own (weld, mark, apply_bevel)."""
import math

import bmesh
import bpy
import numpy as np

ANGLE = math.radians(50)        # flatter than this is a curve built from facets (an octagon's sides): shaded, not rounded


def components(bm):
    """Vertex index -> id of the connected part it belongs to (union-find over edges)."""
    bm.verts.ensure_lookup_table()
    parent = list(range(len(bm.verts)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for e in bm.edges:
        a, b = find(e.verts[0].index), find(e.verts[1].index)
        if a != b:
            parent[a] = b
    return np.array([find(i) for i in range(len(bm.verts))])


def weld(bm, eps=1e-5, passes=30):
    """Merge doubles, then split edges at the vertices that lie on them, until none are left. Only a vertex of the same
    part splits an edge: a bracket whose corner touches a desktop's edge is a separate piece, not a T-junction (welding
    those tears the smaller part). Returns the number of splits.
    If the verts carry an int layer "part" (the builder's placement group: one per panel, post, pedestal), doubles only
    merge inside a group, so a panel end sitting flush on a post stays two pieces."""
    grp = bm.verts.layers.int.get("part")

    def merge():
        if grp is None:
            bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=eps); return
        groups = {}
        for v in bm.verts:
            groups.setdefault(v[grp], []).append(v)
        for vs in groups.values():
            bmesh.ops.remove_doubles(bm, verts=vs, dist=eps)
    merge()
    total = 0
    for _ in range(passes):
        bm.verts.ensure_lookup_table()
        co = np.array([tuple(v.co) for v in bm.verts])
        part = components(bm)
        splits = []
        for e in bm.edges:
            a, b = e.verts
            A = np.array(tuple(a.co)); B = np.array(tuple(b.co))
            emin, emax = np.minimum(A, B) - eps, np.maximum(A, B) + eps
            inside = np.all((co >= emin) & (co <= emax), axis=1) & (part == part[a.index])   # cheap box test, same part
            if inside.sum() <= 2:
                continue
            idx = np.nonzero(inside)[0]
            d = B - A; L2 = d.dot(d)
            if L2 < eps * eps:
                continue
            r = co[idx] - A
            t = r @ d / L2
            perp = r - np.outer(t, d)
            ok = (t > 1e-6 + eps / math.sqrt(L2)) & (t < 1 - 1e-6 - eps / math.sqrt(L2)) & ((perp * perp).sum(1) < eps * eps)
            if ok.any():
                k = np.argmin(np.where(ok, t, 2.0))
                splits.append((e, a, float(t[k]), tuple(co[idx[k]])))
        if not splits:
            break
        for e, a, t, c in splits:
            if e.is_valid and a in e.verts:
                ne, nv = bmesh.utils.edge_split(e, a, t)
                nv.co = c
                if grp is not None:
                    nv[grp] = a[grp]
                total += 1
        merge()
    # flatten: merge coplanar faces of one material and drop the in-line vertices left on edges. A split vertex in the
    # middle of a rounded edge, with a flat seam running off it, makes the bevel corner there and spike outwards.
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.5), use_dissolve_boundaries=False,
                             verts=list(bm.verts), edges=list(bm.edges), delimit={'MATERIAL', 'UV'})
    return total


def mark(bm, widths, angle=ANGLE, keep=None, ground=True):
    """Weight the edges to round. widths: {material_index: radius}; keep(edge) -> True leaves an edge square (one that
    butts against another piece). ground: edges lying on the mesh's lowest plane stay square too; they sit on the floor,
    and rounding a sharp foot (a stair stringer meeting the floor at 38 degrees) pushes it below the floor.
    Returns (largest width, edges marked)."""
    bm.normal_update()
    zmin = min((v.co.z for v in bm.verts), default=0.0)
    bw = bm.edges.layers.float.get("bevel_weight_edge") or bm.edges.layers.float.new("bevel_weight_edge")
    chosen = []
    for e in bm.edges:
        fs = e.link_faces
        if len(fs) != 2 or not e.is_convex or (keep and keep(e)):
            continue
        if ground and all(v.co.z < zmin + 1e-5 for v in e.verts):
            continue
        if fs[0].normal.length == 0 or fs[1].normal.length == 0 or fs[0].normal.angle(fs[1].normal) < angle:
            continue
        w = min(widths.get(fs[0].material_index, 0.0), widths.get(fs[1].material_index, 0.0))
        # local clamp: under half the shortest other edge at either end, so a 4 mm plate or a 2 mm reveal rounds less
        # without shrinking every other bevel in the mesh (the modifier's own clamp is global)
        near = [x.calc_length() for v in e.verts for x in v.link_edges if x is not e]
        if near:
            w = min(w, 0.45 * min(near))
        if w > 0.0004:
            chosen.append((e, w))
    top = max((w for _, w in chosen), default=0.0)
    for e, w in chosen:
        e[bw] = w / top
    return top, len(chosen)


def apply_bevel(obj, width, segments=2):
    """The weighted Bevel modifier, applied, then the clean-up. obj must be in the scene."""
    if width <= 0:
        return
    me = obj.data
    if hasattr(me, "use_auto_smooth"):                      # Blender < 4.1: harden normals needs auto smooth
        me.use_auto_smooth = True
        me.auto_smooth_angle = math.radians(46)
    for x in bpy.context.scene.objects:
        x.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    m = obj.modifiers.new("Round", "BEVEL")
    m.limit_method = "WEIGHT"
    m.width = width
    m.segments = segments
    m.profile = 0.5
    m.use_clamp_overlap = False                             # global in Blender: one short edge shrinks them all. mark() clamps
    m.miter_outer = "MITER_SHARP"                           # arc mitres bulge past the faces where three rounded edges meet
    m.harden_normals = True
    lo, hi = bounds(me)
    bpy.ops.object.modifier_apply(modifier="Round")
    obj.select_set(False)
    clean(me)
    lo2, hi2 = bounds(me)
    grew = max(max(lo[i] - lo2[i], hi2[i] - hi[i]) for i in range(3))
    obj["bevel_grew"] = grew
    if grew > 1e-4:                                         # rounding cuts in; growing means a corner went wrong
        print("CM_EDGES WARNING %s grew %.1f mm past its unrounded bounds" % (obj.name, grew * 1000))


def bounds(me):
    import numpy as np
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    return co.min(0), co.max(0)


def clean(me):
    b = bmesh.new(); b.from_mesh(me)
    bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")
    bmesh.ops.dissolve_degenerate(b, dist=1e-7, edges=list(b.edges))
    b.to_mesh(me); b.free()


def flipped(bm):
    """Edges whose two faces wind the same way: one of them is inside out. A face that points into the part also makes
    its edges look concave, so they never round. Blender's renders show back faces; UE culls them, so the face vanishes
    in game. Should be 0 on every build (the first cubicle panels had both ends inside out)."""
    return sum(1 for e in bm.edges if len(e.link_loops) == 2 and e.link_loops[0].vert == e.link_loops[1].vert)


def round_object(obj, bm, widths, segments=2, angle=ANGLE, keep=None, weld_parts=True):
    """weld + mark on bm, write it to obj's mesh, bevel. bm is freed. Returns (splits, edges rounded, flipped edges)."""
    n = weld(bm) if weld_parts else 0
    bad = flipped(bm)
    top, k = mark(bm, widths, angle, keep)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(obj.data); bm.free()
    apply_bevel(obj, top, segments)
    return n, k, bad
