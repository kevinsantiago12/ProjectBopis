"""Claude-made stair banister (2026-12-07, user: "generate a banister for stairs, use the stairs in S4 as reference and scale").
A Filipino house banister: painted square steel bars set into the treads, a steel top rail with a wooden handrail on it, a flat
bottom rail, square steel newel posts with a wooden cap. Built with the Mesh helper from ClaudeMade/Props/scripts/cm_props.py
(world-scale UVs, 0.5 m per UV unit; vertex colour R = 1 clean, 0 grimed; rounded edges through cm_edges).

Scale: Lvl_01_Slum Section 4's stairs (TRAP_Stair3 and the fitted row-house stairs): the kit flight SM_Stair_A_002 at
0.538 x 1.015, six steps of 26.9 cm going and 19.4 cm rise (35.8 degrees), 1.166 m a flight, so a 3.5 m storey is three
flights. One handrail height on stair and landing, 0.90 m (2026-12-07, user: "make sure the stair banister and floor banister
connect on the same height", "lower one or raise the other": the landing came down from 1.05 m).

Joins: every rail end (handrail, steel top rail, bottom rail) is cut on one plane, half way between the slope and level
(MITRE), through the rail's top line at the piece's end. So slope meets slope, level meets level, and a slope meets a level
run at its head or foot as one continuous handrail with a mitred bend: no post needed at a knee.

Slots: Steel_Green (bars, rails, posts), Wood (handrail, post caps). The UE import maps slot X to MI_CM_X; repaint by swapping
in MI_CM_Steel_Oxide / _Grey / _Blue.

Axes (Blender; FBX to UE flips Y, so in UE the stair climbs toward -Y), metres, the banister's centreline is x = 0:
  Slope_6 / _3 / _2  six (one flight), three or two treads. Pivot on the stair's nosing line at a nosing, the stair climbing +Y:
                     nosing k is at (0, k * 0.269, k * 0.194) and tread k is level at z = k * 0.194 behind it. Bars two to
                     a tread, reaching 30 cm under the nosing line (SINK), so they meet the concrete under uneven treads
                     too. Stand the piece 5 cm or more in from the stair's open edge.
                     Pieces butt end to end up a stair of any length. Handrail top 0.90 m plumb above the nosing line.
  Level_1m / _0_5m   landing and stairwell-edge rail, along +Y from y = 0, on the floor (z = 0). Handrail top 0.90 m.
                     Bars every 12.5 cm. Runs butt together. Straight on from a stair's head: pivot on the top nosing;
                     into a stair's foot: its end on the first nosing (the slope piece's pivot). Same direction as the
                     stair only (+Y); a run turned back or to the side needs a newel at the corner.
  Post               the post (11 cm square, the handrail ends inside it) at a free end (a flight's foot or head with no level run, centred on that nosing; a level
                     run's end, 3 cm past it) and at corners. Pivot at its foot, centred; 1.10 m to the top of its cap, so
                     the 0.90 m handrail meets its side.
Collision: one UCX box per piece (a slab the bars stand in), so nothing passes through the bars.
Run: blender --background --factory-startup --python banister.py -- <out dir> [only=Name,Name] [render]"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Props", "scripts"))
from cm_props import Mesh, U, nz, smoothstep, OUT, ONLY, args, ucx_box   # noqa: E402

STEEL, WOOD = "Steel_Green", "Wood"
G, R = 3.0 * 0.538 / 6.0, 1.149 * 1.015 / 6.0          # S4 going and rise, metres (0.269, 0.1944)
ANG = math.atan2(R, G)
H_RAIL = 0.90                                           # handrail top, plumb above the nosing line and the floor: one height
                                                        # on stair and landing (user: "make sure the stair banister and floor
                                                        # banister connect on the same height", "lower one or raise the other")
MITRE = Vector((0, 1 + math.cos(ANG), math.sin(ANG))).normalized()   # every rail end is cut on this plane: half way between
                                                        # the slope and level, so any piece meets any other, slope or level
BAR = 0.012                                             # square bar
SINK = 0.30                                             # slope bars reach this far plumb under the nosing line (S4: the overlapping
                                                        # kit flights leave treads 21-27 cm deep, nosings up to 9 cm off a straight
                                                        # line; the concrete runs 45 cm or more under it, so the bars stay hidden)
HR_W, HR_H, HR_RC = 0.065, 0.045, 0.016                 # wooden handrail: width, height, corner radius
TR_W, TR_H = 0.040, 0.025                               # steel top rail under it
BR_W, BR_H, BR_TOP = 0.030, 0.010, 0.135                 # flat bottom rail: height, thickness, its top above the nosing line / floor
POST, POST_H, CAP = 0.11, 1.07, 0.035                   # post: square tube (wider than the 6.5 cm handrail, so the rail ends inside it:
                                                        # user 2026-12-07, "make the pillars wider ... so that it goes in to the pillar"),
                                                        # steel height, wooden cap height


def grime(co):
    """Faint dirt patches (painted steel chips and grime, the handrail darkened by hands)."""
    return max(0.0, nz(co, 3.0) - 0.3) * 0.45


def rr_ring(w, h, rc, n=4):
    """Rounded-rectangle profile (u across, v up), centred, counter-clockwise."""
    pts = []
    for cx, cy, a0 in ((w / 2 - rc, h / 2 - rc, 0), (-w / 2 + rc, h / 2 - rc, 90), (-w / 2 + rc, -h / 2 + rc, 180),
                       (w / 2 - rc, -h / 2 + rc, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + rc * math.cos(a), cy + rc * math.sin(a)))
    return pts


def swept(m, prof, p0, p1, up, slot, c0=None, c1=None):
    """A straight bar with the (u, v) profile, from p0 to p1; v is along `up` (made square to the axis). Smooth sides, flat
    ends: tagged a tube, so cm_edges leaves it alone (the profile carries its own rounding; the ends butt).
    c0 / c1: the end planes as points; each end is cut on the plane through that point with normal MITRE (default: square
    to the bar, through p0 / p1)."""
    m._close("free")
    p0, p1 = Vector(p0), Vector(p1)
    ax = (p1 - p0).normalized()
    v = (Vector(up) - ax * Vector(up).dot(ax)).normalized()
    u = ax.cross(v).normalized()
    if u.dot(Vector((1, 0, 0))) < 0 and abs(ax.x) < 0.5: u = -u

    def end(p, c):
        out = []
        for a, b in prof:
            q = p + u * a + v * b
            if c is not None:
                q = q + ax * ((Vector(c) - q).dot(MITRE) / ax.dot(MITRE))
            out.append(m.bm.verts.new(q))
        return out
    A, B = end(p0, c0), end(p1, c1)
    L = (p1 - p0).length
    s, n = 0.0, len(prof)
    for i in range(n):
        j = (i + 1) % n
        d = math.hypot(prof[j][0] - prof[i][0], prof[j][1] - prof[i][1])
        q = [A[i], A[j], B[j], B[i]]
        f = m.bm.faces.new(q); f.normal_update()
        if f.normal.dot((q[0].co + q[2].co) / 2 - (p0 + p1) / 2) < 0:
            f.normal_flip()
        f.material_index = m.slot(slot); f.smooth = True
        uvs = {A[i]: (0, s), A[j]: (0, s + d), B[j]: (L / U, s + d), B[i]: (L / U, s)}
        for l in f.loops: l[m.uv].uv = (uvs[l.vert][0], uvs[l.vert][1] / U)
        s += d
    for ring, sgn in ((A, -1), (B, 1)):
        f = m.bm.faces.new(ring); f.normal_update()
        if f.normal.dot(ax) * sgn < 0: f.normal_flip()
        f.material_index = m.slot(slot); f.smooth = False
        for l in f.loops: l[m.uv].uv = (l.vert.co.x / U, l.vert.co.z / U)
    m._close("tube")


def rails(m, p0, p1, up, h_top, c=1.0):
    """Wooden handrail on a steel top rail, both from p0 to p1 (points on the nosing line / floor), the handrail's top
    h_top plumb above them. up: the profile's up, square to the rail; c: the cosine of the slope (plumb = square / c).
    Offsetting plumb, not square to the slope, keeps the rail over the bars and its ends over p0 and p1."""
    up, Z = Vector(up), Vector((0, 0, 1))
    p0, p1 = Vector(p0), Vector(p1)
    k0, k1 = p0 + Z * h_top, p1 + Z * h_top               # the mitre planes pass through the handrail's top line at the ends
    hc = h_top - HR_H / 2 / c
    swept(m, rr_ring(HR_W, HR_H, HR_RC), p0 + Z * hc, p1 + Z * hc, up, WOOD, k0, k1)
    tc = h_top - (HR_H + TR_H / 2 - 0.002) / c           # tucked 2 mm into the handrail
    swept(m, [(-TR_W / 2, -TR_H / 2), (TR_W / 2, -TR_H / 2), (TR_W / 2, TR_H / 2), (-TR_W / 2, TR_H / 2)],
          p0 + Z * tc, p1 + Z * tc, up, STEEL, k0, k1)
    bc = BR_TOP - BR_W / 2 / c                            # the bottom rail, mitred the same way through its own top line
    swept(m, [(-BR_H / 2, -BR_W / 2), (BR_H / 2, -BR_W / 2), (BR_H / 2, BR_W / 2), (-BR_H / 2, BR_W / 2)],
          p0 + Z * bc, p1 + Z * bc, up, STEEL, p0 + Z * BR_TOP, p1 + Z * BR_TOP)
    return h_top - (HR_H + TR_H / 2) / c                 # plumb height of the steel rail's centre, where the bars end


def bar(m, x, y, z0, z1):
    m.box((x - BAR / 2, y - BAR / 2, z0), (x + BAR / 2, y + BAR / 2, z1), STEEL, grain=2)


def slope(name, n):
    m = Mesh(name)
    k = R / G
    L = n * G
    up = Vector((0, -math.sin(ANG), math.cos(ANG)))      # square to the slope, upward
    mid = rails(m, (0, 0, 0), (0, L, L * k), up, H_RAIL, math.cos(ANG))
    for i in range(n):
        for f in (0.25, 0.75):
            y = (i + f) * G
            z_top = y * k + mid                           # the steel rail's centre over this bar
            bar(m, 0.0, y, y * k - SINK, z_top)            # sunk well into the flight: lands on any tread, regular or not
    m.soot = grime
    o = m.finish()
    # collision: a slab along the slope with plumb ends, from just under the nosing line to the handrail's top
    c = ucx_box(name, (-0.035, 0.0, -0.06), (0.035, L, H_RAIL))
    c.data.transform(Matrix(((1, 0, 0, 0), (0, 1, 0, 0), (0, k, 1, 0), (0, 0, 0, 1))))   # shear: z += y * k
    return [o, c]


def level(name, L):
    m = Mesh(name)
    up = Vector((0, 0, 1))
    mid = rails(m, (0, 0, 0), (0, L, 0), up, H_RAIL)
    pitch = 0.125
    for i in range(int(round(L / pitch))):
        bar(m, 0.0, (i + 0.5) * pitch, -0.02, mid)
    m.soot = grime
    o = m.finish()
    return [o, ucx_box(name, (-0.035, 0.0, 0.0), (0.035, L, H_RAIL))]


def newel(name):
    m = Mesh(name)
    m.box((-0.085, -0.085, 0.0), (0.085, 0.085, 0.008), STEEL)                          # base plate
    m.box((-POST / 2, -POST / 2, 0.008), (POST / 2, POST / 2, POST_H), STEEL, grain=2)  # square tube
    m.box((-0.07, -0.07, POST_H), (0.07, 0.07, POST_H + CAP), WOOD)                     # wooden cap, 1.5 cm proud of the tube
    m.soot = grime
    o = m.finish()
    return [o, ucx_box(name, (-0.085, -0.085, 0.0), (0.085, 0.085, POST_H + CAP))]


PIECES = {
    "Slope_6": lambda: slope("SM_Banister_Slope_6", 6),
    "Slope_3": lambda: slope("SM_Banister_Slope_3", 3),
    "Slope_2": lambda: slope("SM_Banister_Slope_2", 2),
    "Level_1m": lambda: level("SM_Banister_Level_1m", 1.0),
    "Level_0_5m": lambda: level("SM_Banister_Level_0_5m", 0.5),
    "Post": lambda: newel("SM_Banister_Post"),
}


def assembly(built):
    """Preview only (never exported): an S4 storey (18 steps, three flights' worth) with the banister on its open side,
    a level run into its foot and another straight on from its head, so both knees show; newels at the free ends."""
    objs = []
    def put(key, loc, rz=0.0):
        src = built[key][0]
        o = bpy.data.objects.new(src.name + "_A", src.data); bpy.context.scene.collection.objects.link(o)
        o.location = loc; o.rotation_euler = (0, 0, math.radians(rz)); objs.append(o)
    W, N = 1.0, 18
    bm = bmesh.new()
    for k in range(1, N + 1):                             # step k: top z = k * R from its nosing at y = k * G back
        y0, y1, z1 = k * G, N * G + 2.3, k * R
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, (y0 + y1) / 2, z1 / 2)) @
                              Matrix.Diagonal((W, y1 - y0, z1, 1)))
    me = bpy.data.meshes.new("stair"); bm.to_mesh(me); bm.free()
    mat = bpy.data.materials.new("Liquid_Concrete"); mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.54, 0.5, 1); me.materials.append(mat)
    s = bpy.data.objects.new("stair", me); bpy.context.scene.collection.objects.link(s); objs.append(s)
    x = W / 2 - 0.07
    put("Post", (x, -0.53, 0.0))                        # a level run on the floor into the foot (the lower knee)
    put("Level_0_5m", (x, -0.5, 0.0))
    for f in range(3):
        put("Slope_6", (x, f * 6 * G, f * 6 * R))
    top = N * G
    put("Level_1m", (x, top, N * R)); put("Level_1m", (x, top + 1.0, N * R))   # straight on at the head (the upper knee)
    put("Post", (x, top + 2.03, N * R))
    return objs


def closeup(objs, out, shots=None):
    """Close renders of a slope piece's top end (handrail, top rail, bars) and the newel cap, to check the edges."""
    sc = bpy.context.scene
    co = sc.camera
    shots = shots or {"closeup_rail": (Vector((0.45, 0.7, 1.85)), Vector((0.0, 1.05, 1.55))),
             "closeup_newel": (Vector((0.3, -0.35, 1.3)), Vector((0.0, 0.0, 1.08)))}
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o.name not in ("fl",): o.hide_render = o not in objs
    for k, (eye, at) in shots.items():
        co.location = eye
        co.rotation_euler = (at - eye).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(out, "preview_%s.png" % k)
        bpy.ops.render.render(write_still=True)
        print("RENDERED", k)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    built = {}
    for key, fn in PIECES.items():
        if ONLY and key not in ONLY: continue
        built[key] = fn()
    os.makedirs(OUT, exist_ok=True)
    names = {key: [o.name for o in objs] for key, objs in built.items()}
    blend = os.path.join(OUT, "CM_Banister.blend")
    for objs in built.values():
        o = objs[0]
        for x in bpy.context.scene.objects: x.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o
        t = o.modifiers.new("T", "TRIANGULATE"); t.min_vertices = 5; t.keep_custom_normals = True
        bpy.ops.object.modifier_apply(modifier="T")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    bpy.ops.wm.open_mainfile(filepath=blend)        # colours written through the data API need a fresh load
    built = {key: [bpy.data.objects[n] for n in ns] for key, ns in names.items()}
    for key, objs in built.items():
        for x in bpy.context.scene.objects: x.select_set(False)
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, objs[0].name + ".fbx"), use_selection=True,
                                 apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE', path_mode='STRIP',
                                 add_leaf_bones=False, use_tspace=True, colors_type='LINEAR')
        print("EXPORTED", objs[0].name, "with", len(objs) - 1, "UCX")
    if "render" in args:
        import cm_render
        tex = next(a[4:] for a in args if a.startswith("tex="))
        shown = {key: [objs[0]] for key, objs in built.items()}
        if not ONLY:
            shown["Assembly"] = assembly(built)
        cm_render.render_all(shown, OUT, tex_dir=tex)
        if "Slope_6" in built and "Post" in built:
            closeup([built["Slope_6"][0], built["Post"][0]], OUT)
        if "Assembly" in shown:                    # the assembled storey, from its open side: the foot and the landing
            top, zt = 18 * G, 18 * R
            closeup(shown["Assembly"], OUT, {"closeup_foot": (Vector((1.5, -0.7, 1.5)), Vector((0.43, 0.05, 0.85))),
                                             "closeup_landing": (Vector((1.6, top - 0.9, zt + 1.4)), Vector((0.43, top, zt + 0.85)))})
    print("DONE")
