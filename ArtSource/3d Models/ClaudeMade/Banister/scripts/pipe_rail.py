"""Claude-made steel pipe rail for the bodega (2026-12-07, user: "now make an actual metal rail banister for the bodega").
An all-steel warehouse rail: a 42 mm pipe handrail, a 33 mm mid rail, 42 mm pipe posts on welded flanges, and a flat toe
board along level edges. Grey paint (slot Steel_Grey -> MI_CM_Steel_Grey; swap for _Yellow / _Green / _Oxide / _Blue).
Built with cm_props.Mesh (world-scale UVs, 0.5 m per UV unit; vertex colour R = 1 clean, 0 grimed). Pipes are swept
round profiles with their own roundness; the toe board's edges round through cm_edges (Claude-Rules section 9).

Fitted to Lvl_01_Slum's bodega stair (S5): the kit flight SM_Stair_A_002 at 0.5278 x 0.6097 x 0.8703, three flights end to
end, each 1.583 m long and 1.00 m high. The kit flight is NOT even, and every flight repeats it exactly (traced 2026-12-07),
from the flight's foot corner (the actor's bounds min along its run, its base):
  treads at 0.254 / 0.376 / 0.542 / 0.700 / 0.847 / 0.997 m, starting 0.00 / 0.20 / 0.42 / 0.64 / 0.86 / 1.08 m in; the
  last tread runs 0.50 m deep to the flight's end, where the next flight starts 0.254 m higher.
So the rail's line is the flight's own slope (1.00 / 1.583) fitted through the five nosings (C over the foot corner, worst
nosing 3.6 cm off it), and the handrail stands H_RAIL plumb over it: 86-94 cm over every nosing. Flights chain: a flight's
line ends where the next one's starts.

Joins: every rail end is cut on one plane half way between this slope and level (MITRE), through that rail's own line, so
flight meets flight and the head's knee meets a level run. Posts are welded under the handrail.

Pieces (Blender axes; FBX to UE flips Y, so in UE a piece runs toward its local -Y; yaw 90 runs it toward UE +X):
  KitFlight      one flight. Pivot at the flight's foot corner on the stair's open-side rail line. Posts on the 0.542 and
                 0.997 treads.
  KitFlightHead  the top flight: the slope bends level where its line reaches the top floor (+1.00 m), and runs level at
                 0.90 m over that floor to HEAD_END (1.65 m: the flight's end plus 7 cm, to a corner post on the landing
                 edge's rail line).
  Level_2m / _1m / _0_5m   landing-edge rail with a toe board, along +Y from y = 0 on the floor, handrail top 0.90 m,
                 a post at the middle. Butt end to end; scale up to about 3 % along Y to fit a run.
  Post           end or corner post, a 70 mm pipe (wider than the 42 mm handrail, so the rail ends inside it) on a flange,
                 1.00 m to its domed cap top. Pivot at its foot, centred. At a stair foot it stands on the first tread and is
                 scaled to reach the handrail (about 1.0 x 1.0 x 1.0 there: the rail top is 0.95 m over that tread).
Collision: UCX boxes, a slab along each straight run.
Run: blender --background --factory-startup --python pipe_rail.py -- <out dir> [only=PipeRail_KitFlight,...] [render tex=<dir>]"""
import bpy, bmesh, sys, os, math
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Props", "scripts"))
from cm_props import Mesh, U, nz, OUT, ONLY, args, ucx_box   # noqa: E402

STEEL = "Steel_Grey"
FL, FH = 1.5833, 1.0                                    # one kit flight: run, rise (m)
K = FH / FL                                             # slope 0.6316 (32.3 degrees)
ANG = math.atan(K)
C = 0.288                                               # the nosing line's height over the flight's foot corner
TREADS = [(0.00, 0.254), (0.20, 0.376), (0.42, 0.542), (0.64, 0.700), (0.86, 0.847), (1.08, 0.997)]   # (start, top)
H_RAIL, H_MID = 0.90, 0.45                              # handrail top, mid rail centre: over the nosing line / floor
HR_R, MR_R, PO_R = 0.021, 0.0165, 0.021                 # pipe radii: handrail, mid rail, posts
TOE_H, TOE_T = 0.10, 0.006                              # toe board
HEAD_END = FL + 0.07
EP_R, EP_H = 0.035, 1.00                                # end post
MITRE = Vector((0, 1 + math.cos(ANG), math.sin(ANG))).normalized()
CS = math.cos(ANG)


def grime(co):
    return max(0.0, nz(co, 3.0) - 0.3) * 0.45


def ring(r, n=16):
    return [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def swept(m, prof, p0, p1, up, c0=None, c1=None, slot=STEEL):
    """A straight pipe / bar with profile (u, v) from p0 to p1; ends cut on the MITRE plane through c0 / c1 (else square)."""
    m._close("free")
    p0, p1 = Vector(p0), Vector(p1)
    ax = (p1 - p0).normalized()
    v = (Vector(up) - ax * Vector(up).dot(ax)).normalized()
    u = ax.cross(v).normalized()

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
    for rg, sgn in ((A, -1), (B, 1)):
        f = m.bm.faces.new(rg); f.normal_update()
        if f.normal.dot(ax) * sgn < 0: f.normal_flip()
        f.material_index = m.slot(slot); f.smooth = False
        for l in f.loops: l[m.uv].uv = (l.vert.co.x / U, l.vert.co.z / U)
    m._close("tube")


def run(m, p0, p1, slope, cut0=True, cut1=True, toe=False):
    """Handrail + mid rail (+ toe board) from p0 to p1, points on the nosing line / floor. Mitred at both ends."""
    p0, p1, Z = Vector(p0), Vector(p1), Vector((0, 0, 1))
    c = CS if slope else 1.0
    up = Vector((0, -math.sin(ANG), math.cos(ANG))) if slope else Z
    hc = H_RAIL - HR_R / c                                # handrail centre, plumb
    k0, k1 = p0 + Z * H_RAIL, p1 + Z * H_RAIL
    swept(m, ring(HR_R), p0 + Z * hc, p1 + Z * hc, up, k0 if cut0 else None, k1 if cut1 else None)
    mc = H_MID
    swept(m, ring(MR_R, 12), p0 + Z * mc, p1 + Z * mc, up, p0 + Z * (mc + MR_R / c) if cut0 else None,
          p1 + Z * (mc + MR_R / c) if cut1 else None)
    if toe:
        m.box((-TOE_T / 2, p0.y, 0.01), (TOE_T / 2, p1.y, 0.01 + TOE_H), STEEL, grain=1)
    return hc


def post(m, y, z0, z1):
    """A 42 mm pipe post with a small welded flange, from z0 (its foot) to z1 (under the handrail's centre)."""
    m.lathe([(0.0, z0), (0.040, z0), (0.040, z0 + 0.006), (PO_R + 0.003, z0 + 0.009), (PO_R, z0 + 0.012), (PO_R, z1),
             (0.0, z1)], STEEL, seg=16, x0=0.0, y0=y)


def line(y):
    return C + K * y


def flight(name, head=False):
    m = Mesh(name)
    ucx = []
    if not head:
        run(m, (0, 0, C), (0, FL, line(FL)), True)
        y_end = FL
    else:
        yk = (FH - C) / K                                 # the line reaches the top floor (+1.00 m) here: the knee
        run(m, (0, 0, C), (0, yk, FH), True)
        run(m, (0, yk, FH), (0, HEAD_END, FH), False, cut1=False)
        y_end = yk
    for y0, top in (TREADS[2], TREADS[5]):
        y = y0 + 0.10
        zr = (FH if head and y >= (FH - C) / K else line(y)) + H_RAIL - HR_R
        post(m, y, top - 0.005, zr)
    m.soot = grime
    o = m.finish()
    c = ucx_box(name, (-0.04, 0.0, -0.05), (0.04, y_end, H_RAIL))
    c.data.transform(Matrix(((1, 0, 0, 0), (0, 1, 0, 0), (0, K, 1, C), (0, 0, 0, 1))))   # z += C + y * K
    c.name = "UCX_%s_00" % name; ucx.append(c)
    if head:
        c2 = ucx_box(name, (-0.04, y_end, FH - 0.05), (0.04, HEAD_END, FH + H_RAIL))
        c2.name = "UCX_%s_01" % name; ucx.append(c2)
    return [o] + ucx


def level(name, L):
    m = Mesh(name)
    run(m, (0, 0, 0), (0, L, 0), False, toe=True)
    post(m, L / 2, 0.0, H_RAIL - HR_R)
    m.soot = grime
    o = m.finish()
    return [o, ucx_box(name, (-0.04, 0.0, 0.0), (0.04, L, H_RAIL))]


def end_post(name):
    m = Mesh(name)
    m.lathe([(0.0, 0.0), (0.060, 0.0), (0.060, 0.008), (EP_R + 0.004, 0.012), (EP_R, 0.016), (EP_R, EP_H - 0.018),
             (EP_R + 0.003, EP_H - 0.016), (EP_R + 0.003, EP_H - 0.010), (0.028, EP_H - 0.004), (0.015, EP_H - 0.0005),
             (0.0, EP_H)], STEEL, seg=20)
    m.soot = grime
    o = m.finish()
    return [o, ucx_box(name, (-0.06, -0.06, 0.0), (0.06, 0.06, EP_H))]


PIECES = {
    "PipeRail_KitFlight": lambda: flight("SM_PipeRail_KitFlight"),
    "PipeRail_KitFlightHead": lambda: flight("SM_PipeRail_KitFlightHead", head=True),
    "PipeRail_Level_2m": lambda: level("SM_PipeRail_Level_2m", 2.0),
    "PipeRail_Level_1m": lambda: level("SM_PipeRail_Level_1m", 1.0),
    "PipeRail_Level_0_5m": lambda: level("SM_PipeRail_Level_0_5m", 0.5),
    "PipeRail_Post": lambda: end_post("SM_PipeRail_Post"),
}


def assembly(built):
    """Preview only: the bodega stair (three kit flights, traced treads), the rail on its open side, a corner post on the
    landing and a level run turning off it."""
    objs = []
    def put(key, loc, rz=0.0, sc=(1, 1, 1)):
        src = built[key][0]
        o = bpy.data.objects.new(src.name + "_A", src.data); bpy.context.scene.collection.objects.link(o)
        o.location = loc; o.rotation_euler = (0, 0, math.radians(rz)); o.scale = sc; objs.append(o)
    W = 1.85
    bm = bmesh.new()
    for f in range(3):
        for i, (y0, top) in enumerate(TREADS):
            y1 = FL if i == 5 else TREADS[i + 1][0]
            z = f * FH + top
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((-W / 2 + 0.07, f * FL + (y0 + y1) / 2, z / 2)) @
                                  Matrix.Diagonal((W, y1 - y0, z, 1)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((-1.0, 3 * FL + 1.0, 3 * FH / 2)) @ Matrix.Diagonal((3.0, 2.0, 3 * FH, 1)))
    me = bpy.data.meshes.new("stair"); bm.to_mesh(me); bm.free()
    mat = bpy.data.materials.new("Liquid_Concrete"); mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.54, 0.5, 1); me.materials.append(mat)
    s = bpy.data.objects.new("stair", me); bpy.context.scene.collection.objects.link(s); objs.append(s)
    put("PipeRail_Post", (0, 0.025, TREADS[0][1]), sc=(1, 1, 0.97))
    put("PipeRail_KitFlight", (0, 0, 0)); put("PipeRail_KitFlight", (0, FL, FH)); put("PipeRail_KitFlightHead", (0, 2 * FL, 2 * FH))
    put("PipeRail_Post", (0, 2 * FL + HEAD_END, 3 * FH))
    put("PipeRail_Level_2m", (0, 2 * FL + HEAD_END, 3 * FH), rz=90)          # turning off the corner toward -X
    return objs


def closeup(objs, out, shots):
    sc = bpy.context.scene
    co = sc.camera
    for o in sc.objects:
        if o.type == "MESH": o.hide_render = o not in objs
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
    blend = os.path.join(OUT, "CM_PipeRail.blend")
    for objs in built.values():
        o = objs[0]
        for x in bpy.context.scene.objects: x.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o
        t = o.modifiers.new("T", "TRIANGULATE"); t.min_vertices = 5; t.keep_custom_normals = True
        bpy.ops.object.modifier_apply(modifier="T")
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    bpy.ops.wm.open_mainfile(filepath=blend)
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
            shown["PipeRail_Assembly"] = assembly(built)
        cm_render.render_all(shown, OUT, tex_dir=tex, sheet=False)   # preview_sheet.png is the house banister's
        if "PipeRail_Assembly" in shown:
            yt = 2 * FL
            closeup(shown["PipeRail_Assembly"], OUT, {
                "pr_closeup_foot": (Vector((1.3, -0.9, 1.4)), Vector((0.0, 0.2, 0.95))),
                "pr_closeup_head": (Vector((1.6, yt + 0.6, 3 * FH + 1.5)), Vector((0.0, yt + 1.4, 3 * FH + 0.8))),
                "pr_closeup_join": (Vector((1.2, FL - 0.4, FH + 1.6)), Vector((0.0, FL, FH + 1.1)))})
    print("DONE")
