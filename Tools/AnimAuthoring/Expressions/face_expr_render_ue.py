"""Headless with -Render. Renders each expression in expressions.json on the CC2 male head, for tuning by eye, to
Saved/AnimAuthoring/Expressions/<round>/<expr>_<shot>.png. Nothing is saved: a throwaway map.

How the face is posed without an AnimBP: the ARKit pose asset is additive, built from its source animation
(ARKit_Mapping_Pose, one frame per pose, frame 0 the neutral 'Default'). Each pose's delta is that frame against
frame 0, per bone, and an expression is the weighted sum of its curves' deltas on the reference pose, the same
maths the PoseBlend node does (FTransform::BlendFromIdentityAndAccumulate). The result goes on a
PoseableMeshComponent, bone by bone, parents first.
EXPR_ROUND=<name> picks the output folder (default r1); EXPR_ONLY=<name> renders one expression.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AnimAuthoring\\Expressions\\render_expressions_ue.py -Render
"""
import json
import math
import os

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
ROUND = os.environ.get("EXPR_ROUND", "r1")
ONLY = os.environ.get("EXPR_ONLY", "")
OUT = os.path.join(unreal.Paths.project_saved_dir(), "AnimAuthoring", "Expressions", ROUND)
CC = "/Game/CharacterCustomizer/Characters/CCMH"
HEAD = CC + "/Meshes/CCMH_Head_Male"
POSES = [CC + "/Animation/ARKit_Mapping_Pose_PoseAsset", CC + "/Animation/Viseme_Mapping_Pose_PoseAsset"]
EXPOSURE = 10.0
# (name, camera yaw around the face (0 = straight on), pitch)
SHOTS = [("front", 0, 0), ("three_q", 25, 4)]
DIST, FOV = 48.0, 30.0


def say(msg):
    unreal.log_warning("[EXPR] " + msg)


# ---- quaternion and transform maths (x, y, z, w tuples; UE conventions) ----

def qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw,
            aw * bw - ax * bx - ay * by - az * bz)


def qinv(q):
    return (-q[0], -q[1], -q[2], q[3])


def qnorm(q):
    n = math.sqrt(sum(c * c for c in q)) or 1.0
    return tuple(c / n for c in q)


def q_from_identity(q, w):
    """Identity blended toward q by w (shortest way), normalised: FQuat lerp from identity."""
    if q[3] < 0:
        q = tuple(-c for c in q)
    return qnorm((q[0] * w, q[1] * w, q[2] * w, 1.0 - w + q[3] * w))


def tq(t):
    r = t.rotation
    return (r.x, r.y, r.z, r.w)


def tv(v):
    return (v.x, v.y, v.z)


def make_t(rot, loc, scale):
    return unreal.Transform(unreal.Vector(*loc), unreal.Quat(*rot).rotator(), unreal.Vector(*scale))


# ---- the poses ----

def load_deltas(path):
    """Per pose name, per bone: the pose's additive delta against the asset's base pose (its source animation's frames,
    one per pose, in the pose asset's order)."""
    pa = unreal.load_asset(path)
    names = [str(n) for n in pa.get_pose_names()]
    src = pa.get_editor_property("source_animation")
    lib = unreal.AnimationLibrary
    bones = [str(b) for b in lib.get_animation_track_names(src)]
    frames = lib.get_num_keys(src) if hasattr(lib, "get_num_keys") else lib.get_num_frames(src) + 1
    base_name = str(pa.get_base_pose_name())
    base_i = names.index(base_name) if base_name in names else 0
    say("%s: poses %d (base %s at %d), source keys %d, bones %d" % (path.split("/")[-1], len(names), base_name, base_i,
                                                                    frames, len(bones)))
    base = {b: lib.get_bone_pose_for_frame(src, b, base_i, False) for b in bones}
    deltas = {}
    for i, name in enumerate(names):
        if i == base_i or i >= frames:
            continue
        d = {}
        for b in bones:
            p = lib.get_bone_pose_for_frame(src, b, i, False)
            bt = base[b]
            rot = qmul(tq(p), qinv(tq(bt)))
            loc = tuple(x - y for x, y in zip(tv(p.translation), tv(bt.translation)))
            scl = tuple(x / y if y else 1.0 for x, y in zip(tv(p.scale3d), tv(bt.scale3d)))
            if abs(rot[3]) < 0.999999 or max(abs(c) for c in loc) > 1e-4 or max(abs(c - 1) for c in scl) > 1e-4:
                d[b] = (rot, loc, scl)
        deltas[name] = d
    return deltas, bones


def local_pose(ref_local, deltas, weights):
    """Every face bone's local transform: the reference pose plus the weighted deltas."""
    out = {}
    for b, (rot, loc, scl) in ref_local.items():
        for curve, w in weights.items():
            d = deltas.get(curve, {}).get(b)
            if not d or w == 0:
                continue
            rot = qmul(q_from_identity(d[0], w), rot)
            loc = tuple(x + dx * w for x, dx in zip(loc, d[1]))
            scl = tuple(x * (1.0 + (ds - 1.0) * w) for x, ds in zip(scl, d[2]))
        out[b] = (qnorm(rot), loc, scl)
    return out


def controller_of(seq):
    for get in (lambda: seq.get_editor_property("controller"), lambda: seq.controller, lambda: seq.get_controller()):
        try:
            c = get()
            if c:
                return c
        except Exception:
            pass
    raise RuntimeError("no AnimDataController")


def pose_sequence(skeleton, name, pose):
    """A throwaway two-key sequence holding pose (never saved)."""
    factory = unreal.AnimSequenceFactory()
    factory.set_editor_property("target_skeleton", skeleton)
    seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, "/Game/__ExprPreview", unreal.AnimSequence, factory)
    ctrl = controller_of(seq)
    ctrl.set_frame_rate(unreal.FrameRate(30, 1))
    ctrl.set_number_of_frames(unreal.FrameNumber(1))
    for b, (rot, loc, scl) in pose.items():
        for add in ("add_bone_curve", "add_bone_track"):
            if hasattr(ctrl, add):
                try:
                    getattr(ctrl, add)(b)
                    break
                except Exception:
                    pass
        p, r, s = unreal.Vector(*loc), unreal.Quat(*rot), unreal.Vector(*scl)
        ctrl.set_bone_track_keys(b, [p, p], [r, r], [s, s])
    return seq


# ---- the scene ----

def textures_of(mat, out):
    while mat is not None:
        if isinstance(mat, unreal.MaterialInstance):
            for t in mat.get_editor_property("texture_parameter_values"):
                v = t.get_editor_property("parameter_value")
                if v:
                    out.add(v)
            mat = mat.get_editor_property("parent")
        else:
            try:
                for v in unreal.MaterialEditingLibrary.get_used_textures(mat):
                    out.add(v)
            except Exception:
                pass
            mat = None


def main():
    os.makedirs(OUT, exist_ok=True)
    expressions = {k: v for k, v in json.load(open(os.path.join(HERE, os.environ.get("EXPR_FILE", "expressions.json")), encoding="utf-8-sig")).items() if not k.startswith("_")}
    # EXPR_SPEECH=PP,aa: each expression again with that viseme on top at full weight (<Expr>_<Viseme>), to check the
    # lips still close and open over it.
    for vis in [v for v in os.environ.get("EXPR_SPEECH", "").split(",") if v]:
        for name, weights in list(expressions.items()):
            if "_" not in name:
                expressions["%s_%s" % (name, vis)] = dict(weights, **{vis: 1.0})
    for cvar in ("Editor.AsyncTextureCompilation 0", "Editor.AsyncStaticMeshCompilation 0", "Editor.AsyncSkeletalMeshCompilation 0",
                 "a.ForceEvalRawData 1"):
        unreal.SystemLibrary.execute_console_command(None, cvar)
    mesh = unreal.load_asset(HEAD)
    deltas, bones = {}, []
    for path in POSES:   # ARKit for the expressions, visemes to check them under speech
        d, b = load_deltas(path)
        deltas.update(d)
        bones += [x for x in b if x not in bones]
    unknown = sorted({c for e in expressions.values() for c in e if c not in deltas})
    if unknown:
        say("UNKNOWN curves: %s" % unknown)

    mats, texs = set(), set()
    for sm in mesh.get_editor_property("materials"):
        mi = sm.get_editor_property("material_interface")
        if mi:
            mats.add(mi)
    for mi in mats:
        textures_of(mi, texs)
    for t in texs:
        try:
            t.set_editor_property("never_stream", True)
        except Exception:
            pass
    for mi in mats:
        unreal.MaterialEditingLibrary.get_statistics(mi)

    unreal.EditorLoadingAndSavingUtils.new_blank_map(False)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ell = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

    def light(pitch, yaw, intensity):
        a = ell.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 2000), unreal.Rotator(0, pitch, yaw))
        c = a.get_component_by_class(unreal.DirectionalLightComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_editor_property("intensity", intensity)

    light(-35, -150, 5.0)   # key from the front-left (the face looks down +X)
    light(-15, 150, 2.0)    # fill from the front-right
    light(-20, 0, 2.5)      # rim from behind
    cm = unreal.load_asset("/Engine/MapTemplates/Sky/DaylightAmbientCubemap")
    if cm:
        sky = ell.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 500))
        sc = sky.get_component_by_class(unreal.SkyLightComponent)
        sc.set_mobility(unreal.ComponentMobility.MOVABLE)
        sc.set_editor_property("source_type", unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
        sc.set_editor_property("cubemap", cm)
        sc.set_editor_property("intensity", 1.0)
        sc.recapture_sky()

    holder = ell.spawn_actor_from_class(unreal.SkeletalMeshActor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, -90))
    comp = holder.skeletal_mesh_component
    try:
        comp.set_skeletal_mesh_asset(mesh)
    except Exception:
        comp.set_skinned_asset_and_update(mesh)
    comp.set_editor_property("forced_lod_model", 1)
    comp.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    comp.set_update_animation_in_editor(True)
    skeleton = mesh.get_editor_property("skeleton")

    # Reference pose per face bone (local), as the mesh has it.
    ref_local = {}
    for b in bones:
        i = comp.get_bone_index(b)
        if i >= 0:
            lt = comp.get_ref_pose_transform(i)
            ref_local[b] = (tq(lt), tv(lt.translation), tv(lt.scale3d))
    target = comp.get_socket_location("head")
    target = unreal.Vector(target.x, target.y, target.z + 7.0)
    say("face bones %d, head at %s" % (len(ref_local), target))

    rt = unreal.RenderingLibrary.create_render_target2d(world, 640, 760, unreal.TextureRenderTargetFormat.RTF_RGBA8)
    cam = ell.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
    c = cam.capture_component2d
    c.set_editor_property("texture_target", rt)
    c.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    c.set_editor_property("fov_angle", FOV)
    pp = c.get_editor_property("post_process_settings")
    pp.set_editor_property("override_auto_exposure_method", True)
    pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
    pp.set_editor_property("override_auto_exposure_bias", True)
    pp.set_editor_property("auto_exposure_bias", EXPOSURE)
    c.set_editor_property("post_process_settings", pp)
    c.set_editor_property("post_process_blend_weight", 1.0)

    # All poses first: a sequence compresses asynchronously, and creating the next asset finishes the last one's, so
    # one more throwaway after them leaves every pose ready to play.
    seqs = {name: pose_sequence(skeleton, "Expr_" + name, local_pose(ref_local, deltas, weights))
            for name, weights in expressions.items() if not ONLY or name == ONLY}
    pose_sequence(skeleton, "Expr__Flush", {})
    for name, seq in seqs.items():
        # The override only takes its animation when it switches the component into single-node mode (the first
        # time); after that it just ticks and refreshes whatever is set, so set this pose first.
        comp.override_animation_data(seq, False, False, 0.0, 0.0)
        comp.set_animation(seq)
        comp.override_animation_data(seq, False, False, 0.0, 0.0)
        # Aimed at the head as posed (the sequence's skeleton puts it a little off the bare mesh's).
        h = comp.get_socket_location("head")
        target = unreal.Vector(h.x, h.y, h.z + 1.0)
        for shot, yaw, pitch in SHOTS:
            y, p = math.radians(yaw), math.radians(pitch)
            loc = unreal.Vector(target.x + DIST * math.cos(p) * math.cos(y), target.y + DIST * math.cos(p) * math.sin(y),
                                target.z + DIST * math.sin(p))
            cam.set_actor_location_and_rotation(loc, unreal.Rotator(0, -pitch, yaw + 180), False, False)
            for _ in range(4):
                c.capture_scene()
            unreal.RenderingLibrary.export_render_target(world, rt, OUT, "%s_%s.png" % (name, shot))
        say("%s rendered" % name)
    say("done")


try:
    main()
except Exception:
    import traceback
    say("FAILED " + traceback.format_exc())
