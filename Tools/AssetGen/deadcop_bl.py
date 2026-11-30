"""Background Blender 4.0. The dead cop's pose and tarp, from deadcop_export_ue.py's FBX (Saved/AssetGen/deadcop/fbx/).

The pose: a shootdodge landing's last frame (lying on the back, on the floor; the Lyra death clips end mid-fall, as the
game hands over to ragdoll) put on the CC body's own skeleton the way Unreal plays a clip on a compatible skeleton
(each bone takes the clip's parent-relative rotation, bone lengths stay the CC body's, the pelvis takes the clip's
place). Then made to read dead (relax): the arms laid limp on the floor, one out, one along the body, the head turned
to one side. Then raised or lowered so the lowest point rests on the floor. It goes back to Unreal as a one-frame clip
on CCMH_Skeleton, so the game shows exactly the pose the tarp lies on.
The tarp: a cloth-simulated sheet dropped over the legs and hips (user: "Legs and hips"; the face and shirt stay out),
written in the character mesh's own space, so it sits right when attached to the mesh with no offset.

  .\\Tools\\AnimAuthoring\\RunBlender.ps1 .\\Tools\\AssetGen\\deadcop_bl.py poses            # every base clip, relaxed
  .\\Tools\\AnimAuthoring\\RunBlender.ps1 .\\Tools\\AssetGen\\deadcop_bl.py build anim_Dodge_End_Bwd_P

Writes to Saved/AssetGen/deadcop/: poses.png; build: A_DeadCop_Pose.fbx, SM_DeadCop_Tarp.fbx, deadcop.blend,
build_*.png, build.json."""
import json
import math
import os
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "AnimAuthoring", "lib"))
import animlib as A  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
WORK = os.path.join(ROOT, "Saved", "AssetGen", "deadcop")
FBX = os.path.join(WORK, "fbx")
CLIPS = ["anim_Dodge_End_Bwd_P", "anim_Dodge_End_Bwd_Left_P", "anim_Dodge_End_Bwd_Right_P", "anim_Dodge_Idle_P",
         "anim_Prone_Bwd_Aim_Mid_P"]
PARTS = ["Body", "Head", "Shirt", "Pants", "Boots"]
COLOURS = {"Body": (0.62, 0.45, 0.36, 1), "Head": (0.62, 0.45, 0.36, 1), "Shirt": (0.45, 0.50, 0.65, 1),
           "Pants": (0.10, 0.11, 0.18, 1), "Boots": (0.05, 0.05, 0.05, 1), "Tarp": (0.12, 0.25, 0.62, 1),
           "Floor": (0.5, 0.5, 0.5, 1)}
FLOOR_GAP = 0.004        # m between the lowest point and the floor
ARM_FLOOR = 0.055        # m: elbows and wrists come to rest this high (the arm's own thickness)
HEAD_TURN = 0.0          # degrees the head rolls to the body's left (0: straight; user, "neck is twisted")
LEG_FLOOR = 0.105        # m: knees and ankles come to rest this high (the leg's thickness, back of the calf down)
LEG_SPREAD = 0.12        # sideways share of each leg's direction (the feet end about 40 cm apart)
FOOT_ROLL = 25.0         # degrees each foot falls outward
HEAD_REST_Z = 0.11      # m: the head bone's height with the back of the skull on the floor
HEAD_NOD_MAX = 22.0      # degrees the neck may nod to bring the head down to the floor
# The tarp: from this far up the body (0 = pelvis, 1 = head) to past the feet; dropped from above, then simulated.
TARP_FROM, TARP_PAST_FEET, TARP_WIDTH, TARP_DROP, TARP_YAW = 0.16, 0.32, 1.6, 0.12, 7.0   # -, m, m, m, degrees
TARP_CELL = 0.03         # m between the sheet's vertices
TARP_LIFT = 0.012        # m off the body where it rests on it
TARP_SAG, TARP_RELAX = 0.0028, 2500   # m of sag per relax step (more = it falls away faster), and the steps
TARP_UV_METRES = 2.0     # m of tarp per texture repeat (the AsiaSlum tarp's sheet is about 2 x 2.8 m)
SIM_FRAMES = 80


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return a[0] if a else "poses", (a[1] if len(a) > 1 else CLIPS[0])


def load_character():
    """The CC body's armature with every part skinned to it. The head keeps its own armature (it has the face bones
    the body lacks), each shared bone copying the body's, as CCMH_Head_AnimBP's copy pose does in the game."""
    A.clear_scene()
    objs = A.import_fbx(os.path.join(FBX, "Body.fbx"))
    arm = next(o for o in objs if o.type == "ARMATURE")
    meshes = {}
    for part in PARTS:
        objs = objs if part == "Body" else A.import_fbx(os.path.join(FBX, part + ".fbx"))
        own = next((o for o in objs if o.type == "ARMATURE"), None)
        for o in objs:
            if o.type != "MESH":
                continue
            if part != "Head":
                o.parent = arm
                o.matrix_parent_inverse = Matrix.Identity(4)
                for mod in o.modifiers:
                    if mod.type == "ARMATURE":
                        mod.object = arm
            o.name = part if part not in meshes else part + "_" + o.name
            meshes.setdefault(part, []).append(o)
            o.color = COLOURS[part]
        if part == "Head":
            for pb in own.pose.bones:
                if pb.name in arm.pose.bones:
                    c = pb.constraints.new("COPY_TRANSFORMS")
                    c.target, c.subtarget = arm, pb.name
        elif own is not None and own is not arm:
            bpy.data.objects.remove(own, do_unlink=True)
    MESHES.clear()
    MESHES.update(meshes)
    return arm, meshes


def depth(b):
    n = 0
    while b.parent:
        b, n = b.parent, n + 1
    return n


def put_clip(arm, clip, lift=Vector()):
    """The clip's last frame on arm, as Unreal plays it on a compatible skeleton. lift: added to the pelvis
    (armature space)."""
    rig = next(o for o in A.import_fbx(os.path.join(FBX, clip + ".fbx")) if o.type == "ARMATURE")
    act = rig.animation_data.action
    bpy.context.scene.frame_set(int(act.frame_range[1]))
    bpy.context.view_layer.update()
    to_arm = arm.matrix_world.inverted() @ rig.matrix_world
    for pb in sorted(arm.pose.bones, key=lambda p: depth(p.bone)):
        b = pb.bone
        rest_rel = (b.parent.matrix_local.inverted() @ b.matrix_local) if b.parent else b.matrix_local
        src = rig.pose.bones.get(pb.name)
        if src is None:
            pb.matrix_basis = Matrix.Identity(4)
            continue
        if src.parent:
            rel = src.parent.matrix.inverted() @ src.matrix
            want = Matrix.Translation(rest_rel.translation) @ rel.to_quaternion().to_matrix().to_4x4()
        else:   # the pelvis: the clip's place and turn
            m = to_arm @ src.matrix
            want = Matrix.Translation(m.translation + lift) @ m.to_quaternion().to_matrix().to_4x4()
        pb.matrix_basis = rest_rel.inverted() @ want
    bpy.data.objects.remove(rig, do_unlink=True)
    for a in list(bpy.data.actions):
        if a.users == 0:
            bpy.data.actions.remove(a)
    bpy.context.view_layer.update()


def world(arm, name):
    return arm.matrix_world @ arm.pose.bones[name].head


def flat(v):
    return Vector((v.x, v.y, 0.0))


def turn_bone(arm, name, q_world, pivot_world):
    """Turns a bone (and so everything under it) by a world rotation about a world point."""
    pb = arm.pose.bones[name]
    inv = arm.matrix_world.inverted()
    q = (inv.to_3x3().normalized() @ q_world.to_matrix() @ arm.matrix_world.to_3x3().normalized()).to_4x4()
    p = inv @ pivot_world
    pb.matrix = Matrix.Translation(p) @ q @ Matrix.Translation(-p) @ pb.matrix
    bpy.context.view_layer.update()


def aim(arm, name, child, d_world):
    """Turns a bone so the line from it to its child points along d_world."""
    cur = (world(arm, child) - world(arm, name)).normalized()
    turn_bone(arm, name, cur.rotation_difference(d_world.normalized()), world(arm, name))


def lay(arm, name, child, horizontal, rest_z):
    """Aims a limb segment along `horizontal` (flat) and down onto rest_z, as far as its length allows."""
    base = world(arm, name)
    length = (world(arm, child) - base).length
    dz = max(-length * 0.95, min(length * 0.95, rest_z - base.z))
    h = math.sqrt(max(0.0, length ** 2 - dz ** 2))
    aim(arm, name, child, horizontal.normalized() * h + Vector((0, 0, dz)))


MESHES = {}   # set by load_character, for level_torso


def level_torso(arm, side):
    """Tips the spine about the waist until the shoulder blades are as low as the seat, so the whole back lies on
    the floor (user: "make him lie flat, his hips are up": the back dipped through the floor, and resting the lowest
    point on the floor lifted the hips)."""
    from mathutils import Quaternion
    pel = world(arm, "pelvis")
    up = flat(world(arm, "head") - pel).normalized()
    for _ in range(7):
        pts = world_points(MESHES, ("Body", "Shirt", "Pants"))
        torso = [p for p in pts if (flat(p) - flat(pel)).dot(up) > 0.25]     # from the lower back up
        seat = [p for p in pts if -0.15 < (flat(p) - flat(pel)).dot(up) < 0.1]
        t, s = min(p.z for p in torso), min(p.z for p in seat)
        base = world(arm, "spine_01")
        reach = max(0.2, (flat(min(torso, key=lambda p: p.z)) - flat(base)).length)
        turn_bone(arm, "spine_01", Quaternion(side, math.atan2(s - t, reach)), base)
        print("LEVEL torso low %.3f seat low %.3f" % (t, s))


def relax(arm):
    """Makes the landing read dead: limp arms on the floor and the head rolled to one side."""
    from mathutils import Quaternion
    up = flat(world(arm, "head") - world(arm, "pelvis")).normalized()          # towards the head
    left = flat(world(arm, "upperarm_l") - world(arm, "upperarm_r")).normalized()
    # the spine straight (the landing curls the chest and neck forward, looking up as it lands), then flat
    for bone in ("spine_02", "spine_03", "spine_04", "spine_05", "neck_01", "neck_02", "head"):
        if bone in arm.pose.bones:
            arm.pose.bones[bone].matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    # the back flat on the floor: the spine tips back until the head is down (the landing keeps the chest up)
    side = up.cross(Vector((0, 0, 1))).normalized()
    for bone, share in (("spine_01", 0.5), ("spine_03", 0.5)):
        base, head = world(arm, bone), world(arm, "head")
        v = head - base
        want = math.asin(max(-1.0, min(1.0, (HEAD_REST_Z - base.z) / v.length)))
        have = math.asin(max(-1.0, min(1.0, v.z / v.length)))
        turn_bone(arm, bone, Quaternion(side, (want - have) * (1.0 if bone == "spine_03" else share)), base)
    up = flat(world(arm, "head") - world(arm, "pelvis")).normalized()
    level_torso(arm, side)
    # legs out straight along the floor, a little apart and turned out (user: "the knees are bent")
    for side_sign, s in ((1, "l"), (-1, "r")):
        lay(arm, "thigh_" + s, "calf_" + s, -up + left * (side_sign * LEG_SPREAD), LEG_FLOOR)
        lay(arm, "calf_" + s, "foot_" + s, -up + left * (side_sign * LEG_SPREAD * 1.3), LEG_FLOOR)
        foot = world(arm, "foot_" + s)   # the foot falls outward, toes up and out
        turn_bone(arm, "foot_" + s, __import__("mathutils").Quaternion(up, math.radians(side_sign * -FOOT_ROLL)), foot)
    lay(arm, "upperarm_l", "lowerarm_l", left * 0.9 - up * 0.45, ARM_FLOOR)      # thrown out to the side
    lay(arm, "lowerarm_l", "hand_l", left * 0.55 - up * 0.85, ARM_FLOOR)
    lay(arm, "hand_l", "middle_01_l", left * 0.25 - up * 0.95, ARM_FLOOR + 0.01)
    lay(arm, "upperarm_r", "lowerarm_r", -left * 0.42 - up * 0.9, ARM_FLOOR)     # along the body, a little out
    lay(arm, "lowerarm_r", "hand_r", -left * 0.28 - up * 0.96, ARM_FLOOR)
    lay(arm, "hand_r", "middle_01_r", -left * 0.1 - up * 1.0, ARM_FLOOR + 0.01)
    # the head rolls to the left about the body's length; the neck takes some of it
    # the neck straight in line with the spine (user: "neck is twisted, please, just make him lie down flat"):
    # the landing's neck turn is dropped, the bones go back to their rest pose under the chest
    from mathutils import Quaternion
    for bone in ("neck_01", "neck_02", "head"):
        if bone in arm.pose.bones:
            arm.pose.bones[bone].matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    if HEAD_TURN:
        for bone, share in (("neck_01", 0.35), ("head", 0.65)):
            turn_bone(arm, bone, Quaternion(up, math.radians(HEAD_TURN * share)), world(arm, bone))
    # and the back of the head down on the floor, as low as the back
    side = up.cross(Vector((0, 0, 1))).normalized()
    nod = 0.0   # a straight nod only, capped (more tips the chin up)
    for _ in range(7):
        back = min(p.z for p in world_points(MESHES, ("Shirt",)))
        h = min(p.z for p in world_points(MESHES, ("Head",)))
        base = world(arm, "neck_01")
        reach = max(0.1, (flat(world(arm, "head")) - flat(base)).length + 0.08)
        step = math.atan2(back - h, reach)
        step = max(-math.radians(HEAD_NOD_MAX) - nod, min(math.radians(HEAD_NOD_MAX) - nod, step))
        nod += step
        for bone, share in (("neck_01", 0.5), ("neck_02", 0.3), ("head", 0.2)):   # spread, so no joint kinks
            if bone in arm.pose.bones:
                turn_bone(arm, bone, Quaternion(side, step * share), world(arm, bone))
        print("HEAD low %.3f back low %.3f nod %.1f" % (h, back, math.degrees(nod)))


def pose(arm, clip, lift=Vector(), dead=True):
    put_clip(arm, clip, lift)
    if dead:
        relax(arm)


def world_points(meshes, parts=None):
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for part, objs in meshes.items():
        if parts and part not in parts:
            continue
        for o in objs:
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            mw = ev.matrix_world
            pts += [mw @ v.co for v in me.vertices]
            ev.to_mesh_clear()
    return pts


def rest_on_floor(arm, clip, meshes, dead=True):
    """...and centred: the pelvis over the actor's origin, so the body lies where the asset is placed."""
    pose(arm, clip, dead=dead)
    for part in meshes:
        pts = world_points(meshes, (part,))
        lowest = min(pts, key=lambda p: p.z)
        print("LOW %s %.3f at %s" % (part, lowest.z, tuple(round(c, 2) for c in lowest)))
    for b in ("pelvis", "spine_01", "spine_03", "head", "thigh_l", "calf_l", "foot_l", "hand_l", "hand_r"):
        print("BONE %s %s" % (b, tuple(round(c, 3) for c in world(arm, b))))
    low = min(p.z for p in world_points(meshes))
    pel = world(arm, "pelvis")
    lift = arm.matrix_world.inverted().to_3x3() @ Vector((-pel.x, -pel.y, FLOOR_GAP - low))   # world m -> armature
    pose(arm, clip, lift, dead)
    return low


def floor_plane(size=8.0):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, 0))
    f = bpy.context.active_object
    f.name = "Floor"
    f.color = COLOURS["Floor"]
    return f


def frame_camera(cam, arm, yaw=35.0, pitch=50.0, dist=3.4):
    c = (world(arm, "pelvis") + world(arm, "head")) / 2
    c.z = 0.15
    y, p = math.radians(yaw), math.radians(pitch)
    eye = c + Vector((math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p))) * dist
    A.look_at(cam, eye, c)


def poses():
    tiles = []
    for dead in (False, True):
        for clip in CLIPS:
            arm, meshes = load_character()
            low = rest_on_floor(arm, clip, meshes, dead)
            floor_plane()
            cam = A.setup_render((640, 480))
            frame_camera(cam, arm, 60, 55, 3.2)
            tiles.append(A.render_tile(os.path.join(WORK, "pose_%s%s.png" % (clip, "_dead" if dead else ""))))
            print("POSE %s dead=%s lowest point was %.3f m, pelvis %.3f m" % (clip, dead, low, world(arm, "pelvis").z))
    A.contact_sheet(tiles, os.path.join(WORK, "poses.png"), per_row=len(CLIPS))
    print("WROTE", os.path.join(WORK, "poses.png"))


def make_tarp(arm, meshes):
    """A sheet over the legs and hips. Each point is cast straight down onto the body or the floor (plus a few mm),
    then relaxed: it sags between what holds it up (a mean of its neighbours less a little, many times over) but
    never below it. Deterministic, keeps its whole footprint, and can't go into the body. (A cloth simulation slid
    off the raised knee and bunched at the shins.)"""
    import numpy as np
    from mathutils.bvhtree import BVHTree
    pel, head = world(arm, "pelvis"), world(arm, "head")
    feet = (world(arm, "foot_l") + world(arm, "foot_r")) / 2
    start = flat(pel.lerp(head, TARP_FROM))
    axis = flat(feet) - start
    length = axis.length + TARP_PAST_FEET
    axis.normalize()
    yaw = math.atan2(axis.y, axis.x) + math.radians(TARP_YAW)
    ax = Vector((math.cos(yaw), math.sin(yaw), 0))
    sd = Vector((-ax.y, ax.x, 0))
    centre = start + axis * (length / 2) - axis * 0.04
    nx, ny = max(2, int(length / TARP_CELL)) + 1, max(2, int(TARP_WIDTH / TARP_CELL)) + 1
    dg = bpy.context.evaluated_depsgraph_get()
    bm = bmesh.new()
    for objs in meshes.values():
        for o in objs:
            ev = o.evaluated_get(dg)
            part = bmesh.new()
            part.from_mesh(ev.to_mesh())
            part.transform(ev.matrix_world)
            me = bpy.data.meshes.new("tmp")
            part.to_mesh(me)
            bm.from_mesh(me)
            bpy.data.meshes.remove(me)
            part.free()
            ev.to_mesh_clear()
    tree = BVHTree.FromBMesh(bm)
    bm.free()
    xy = np.zeros((nx, ny, 2))
    hit = np.zeros((nx, ny))
    for i in range(nx):
        for j in range(ny):
            p = centre + ax * ((i / (nx - 1) - 0.5) * length) + sd * ((j / (ny - 1) - 0.5) * TARP_WIDTH)
            xy[i, j] = (p.x, p.y)
            loc, _, _, _ = tree.ray_cast(Vector((p.x, p.y, 3.0)), Vector((0, 0, -1)))
            # a few mm off what it lies on, and a little crumple
            crumple = 0.006 * math.sin(i * 0.9 + 1.7 * math.cos(j * 0.6)) * math.cos(j * 0.7)
            hit[i, j] = max(0.004, (loc.z + TARP_LIFT) if loc else 0.004) + max(0.0, crumple)
    for _ in range(2):   # widen every support by a cell, so thin bits (pouches, fingers) can't poke between vertices
        p = np.pad(hit, 1, mode="edge")
        hit = np.max([p[a:a + nx, b:b + ny] for a in range(3) for b in range(3)], axis=0)
    h = hit.copy()
    for _ in range(TARP_RELAX):
        p = np.pad(h, 1, mode="constant", constant_values=0.004)   # past the edge is floor: the edges fall to it
        mean = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4
        h = np.maximum(hit, mean - TARP_SAG)
    me = bpy.data.meshes.new("Tarp")
    verts = [(xy[i, j, 0], xy[i, j, 1], h[i, j]) for i in range(nx) for j in range(ny)]
    faces = [(i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1) for i in range(nx - 1) for j in range(ny - 1)]
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            uv.data[li].uv = ((vi // ny) / (nx - 1) * length / TARP_UV_METRES, (vi % ny) / (ny - 1) * TARP_WIDTH / TARP_UV_METRES)
    tarp = bpy.data.objects.new("Tarp", me)
    bpy.context.scene.collection.objects.link(tarp)
    tarp.color = COLOURS["Tarp"]
    bpy.context.view_layer.objects.active = tarp
    tarp.select_set(True)
    sol = tarp.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.003
    sol.offset = 1.0
    bpy.ops.object.modifier_apply(modifier="Solidify")
    bpy.ops.object.shade_smooth()
    return tarp


def make_tarp_cloth(arm, meshes):
    """(Unused, kept for reference.) A sheet simulated as cloth onto the posed body and the floor."""
    pel, head = world(arm, "pelvis"), world(arm, "head")
    feet = (world(arm, "foot_l") + world(arm, "foot_r")) / 2
    start = flat(pel.lerp(head, TARP_FROM))
    axis = flat(feet) - start
    length = axis.length + TARP_PAST_FEET
    axis.normalize()
    top = max(p.z for p in world_points(meshes, ("Body", "Pants", "Boots", "Shirt")))
    centre = start + axis * (length / 2)
    nx, ny = max(2, int(length / TARP_CELL)), max(2, int(TARP_WIDTH / TARP_CELL))
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=nx, y_subdivisions=ny, size=1.0,
                                    location=(centre.x, centre.y, top + TARP_DROP))
    tarp = bpy.context.active_object
    tarp.name = "Tarp"
    tarp.scale = (length, TARP_WIDTH, 1)
    tarp.rotation_euler = (0, 0, math.atan2(axis.y, axis.x) + math.radians(TARP_YAW))
    for v in tarp.data.vertices:   # a little unevenness, so it doesn't land as a perfect sheet
        v.co.z += 0.03 * math.sin(v.co.x * 9.0 + 1.3) * math.cos(v.co.y * 7.0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    tarp.color = COLOURS["Tarp"]
    for objs in meshes.values():
        for o in objs:
            o.modifiers.new("Collision", "COLLISION")
            o.collision.thickness_outer = 0.012
            o.collision.cloth_friction = 8.0
    fl = floor_plane()
    fl.modifiers.new("Collision", "COLLISION")
    fl.collision.thickness_outer = 0.004
    fl.collision.cloth_friction = 10.0
    cloth = tarp.modifiers.new("Cloth", "CLOTH")
    s = cloth.settings
    s.quality = 8
    s.mass = 0.25
    s.tension_stiffness = s.compression_stiffness = 20.0
    s.shear_stiffness = 8.0
    s.bending_stiffness = 1.5
    s.air_damping = 2.0
    cc = cloth.collision_settings
    cc.distance_min = 0.008
    cc.collision_quality = 4
    cc.use_self_collision = False
    pc = cloth.point_cache
    pc.frame_start, pc.frame_end = 1, SIM_FRAMES
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, SIM_FRAMES
    for f in range(1, SIM_FRAMES + 1):
        scene.frame_set(f)
    bpy.context.view_layer.objects.active = tarp
    bpy.ops.object.modifier_apply(modifier="Cloth")
    for objs in meshes.values():
        for o in objs:
            o.modifiers.remove(o.modifiers["Collision"])
    bpy.data.objects.remove(fl, do_unlink=True)
    sol = tarp.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = 0.003
    sol.offset = 1.0
    bpy.ops.object.modifier_apply(modifier="Solidify")
    bpy.ops.object.shade_smooth()
    return tarp


def tarp_inside(tarp, meshes):
    """How far tarp vertices sit inside the body or clothes (negative = inside), and how many are more than 4 mm in."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    trees = []
    for objs in meshes.values():
        for o in objs:
            ev = o.evaluated_get(dg)
            bm = bmesh.new()
            bm.from_mesh(ev.to_mesh())
            bm.transform(ev.matrix_world)
            trees.append(BVHTree.FromBMesh(bm))
            bm.free()
            ev.to_mesh_clear()
    worst, inside = 1.0, 0
    for v in tarp.data.vertices:
        p = tarp.matrix_world @ v.co
        for t in trees:
            loc, nrm, _, dist = t.find_nearest(p)
            if loc is None or dist > 0.05:
                continue
            d = (p - loc).dot(nrm)
            worst = min(worst, d)
            if d < -0.004:
                inside += 1
    return worst, inside


def export_tarp(tarp, arm, path):
    """Written in the character mesh's space: armature space / 100 as metres (FBX space: cm, Unreal's axes with Y
    negated), which the FBX import turns back into the mesh's own centimetres."""
    to_mesh = Matrix.Scale(0.01, 4) @ arm.matrix_world.inverted() if arm.matrix_world.to_scale().x < 0.1 else \
        Matrix.Scale(1.0, 4) @ arm.matrix_world.inverted()
    out = tarp.copy()
    out.data = tarp.data.copy()
    bpy.context.scene.collection.objects.link(out)
    out.parent = None
    out.data.transform(to_mesh @ tarp.matrix_world)
    out.matrix_world = Matrix.Identity(4)
    out.name = "SM_DeadCop_Tarp"
    bpy.ops.object.select_all(action="DESELECT")
    out.select_set(True)
    bpy.context.view_layer.objects.active = out
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE",
                             use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False, use_tspace=True,
                             apply_scale_options="FBX_SCALE_NONE")
    co = [v.co for v in out.data.vertices]
    lo = [round(min(c[i] for c in co) * 100, 1) for i in range(3)]
    hi = [round(max(c[i] for c in co) * 100, 1) for i in range(3)]
    bpy.data.objects.remove(out, do_unlink=True)
    return lo, hi


def build(clip):
    arm, meshes = load_character()
    low = rest_on_floor(arm, clip, meshes)
    s = arm.matrix_world.to_scale()
    info = {"clip": clip, "lowest_point_before_m": round(low, 4), "armature_world_scale": [round(c, 4) for c in s],
            "pelvis_world_m": [round(c, 3) for c in world(arm, "pelvis")],
            "pelvis_armature_space": [round(c, 2) for c in arm.pose.bones["pelvis"].matrix.translation]}
    tarp = make_tarp(arm, meshes)
    worst, inside = tarp_inside(tarp, meshes)
    info.update({"tarp_vertices": len(tarp.data.vertices), "tarp_triangles": sum(len(p.vertices) - 2 for p in tarp.data.polygons),
                 "tarp_worst_depth_into_body_m": round(worst, 4), "tarp_vertices_inside_body": inside})
    fl = floor_plane()
    cam = A.setup_render((800, 600))
    for name, yaw, pitch, dist in (("34", 35, 45, 3.4), ("side", 100, 25, 3.0), ("top", 0, 85, 3.6), ("low", -30, 12, 2.6),
                                   ("head", 160, 30, 1.8)):
        frame_camera(cam, arm, yaw, pitch, dist)
        A.render_tile(os.path.join(WORK, "build_%s.png" % name))
    bpy.data.objects.remove(fl, do_unlink=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, "deadcop.blend"))
    info["tarp_bounds_mesh_space_cm"] = export_tarp(tarp, arm, os.path.join(WORK, "SM_DeadCop_Tarp.fbx"))
    # the pose, as a one-frame clip (frames 1 and 2 the same) on the CC skeleton
    for objs in meshes.values():
        for o in objs:
            bpy.data.objects.remove(o, do_unlink=True)
    for o in [o for o in bpy.data.objects if o.type == "ARMATURE" and o is not arm]:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.objects.remove(tarp, do_unlink=True)
    arm.animation_data_create()
    arm.animation_data.action = bpy.data.actions.new("A_DeadCop_Pose")
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        for path in ("location", "rotation_quaternion", "scale"):
            pb.keyframe_insert(path, frame=1)
            pb.keyframe_insert(path, frame=2)
    A.export_armature(arm, "root", os.path.join(WORK, "A_DeadCop_Pose.fbx"), frame_end=2)
    with open(os.path.join(WORK, "build.json"), "w") as f:
        json.dump(info, f, indent=1)
    print("BUILD", json.dumps(info))


mode, clip = args()
os.makedirs(WORK, exist_ok=True)
poses() if mode == "poses" else build(clip)
