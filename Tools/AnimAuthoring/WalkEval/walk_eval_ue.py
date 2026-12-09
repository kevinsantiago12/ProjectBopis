"""Measures the project's walk clips: skeleton, length, root motion, and the speed the feet travel
at (a planted foot slides back at the walk's speed, so this works for in-place clips too).
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AnimAuthoring\\WalkEval\\walk_eval_ue.py
Read-only: loads assets, saves nothing."""
import unreal

CLIPS = [
    "/Game/Characters/Heroes/Mannequin/Animations/Locomotion/Unarmed/MM_Unarmed_Walk_Fwd",
    "/Game/Characters/Heroes/Mannequin/Animations/Locomotion/Unarmed/MM_Unarmed_Walk_Bwd",
    "/Game/Characters/Heroes/Mannequin/Animations/Locomotion/Unarmed/MM_Unarmed_Walk_Left",
    "/Game/Characters/Heroes/Mannequin/Animations/Locomotion/Unarmed/MM_Unarmed_Jog_Fwd",
    "/Game/Characters/Heroes/Mannequin/Animations/Locomotion/Unarmed/MF_Unarmed_Walk_Fwd",
    "/Game/CharacterCustomizer/Components/SLS/Animations/Walking/Walk_Fwd",
    "/Game/CharacterCustomizer/Components/SLS/Animations/Walking/Walk_Bwd",
    "/Game/Characters/Mannequins/Anims/Unarmed/Walk/MF_Unarmed_Walk_Fwd",
    "/Game/Dodge_Animations/Demo/Characters/Mannequins/Animations/MM_Walk_InPlace",
]
SPACES = [
    "/Game/Characters/Heroes/Mannequin/Animations/Locomotion/Unarmed/BS_MM_Unarmed_Jog_Walk",
    "/Game/Characters/Mannequins/Anims/Unarmed/BS_Idle_Walk_Run",
    "/Game/Dodge_Animations/Demo/Characters/Mannequins/Animations/BS_MM_WalkRun",
]


def say(msg):
    unreal.log_warning("[WALK] " + msg)


def world_pos(pose, bone):
    t = unreal.AnimPoseExtensions.get_bone_pose(pose, bone, unreal.AnimPoseSpaces.WORLD)
    return t.translation


def measure(path):
    seq = unreal.load_asset(path)
    if not seq:
        say(f"{path}: not found")
        return
    length = seq.get_play_length()
    skel = seq.get_editor_property("skeleton")
    skel_name = skel.get_path_name() if skel else "?"
    try:
        root_motion = seq.get_editor_property("enable_root_motion")
    except Exception:
        root_motion = "?"
    opts = unreal.AnimPoseEvaluationOptions()
    opts.set_editor_property("evaluation_type", unreal.AnimDataEvalType.RAW)
    try:
        opts.set_editor_property("extract_root_motion", False)
    except Exception:
        pass

    steps = 120
    roots, feet = [], {"foot_l": [], "foot_r": []}
    for i in range(steps + 1):
        t = length * i / steps
        pose = unreal.AnimPoseExtensions.get_anim_pose_at_time(seq, t, opts)
        roots.append(world_pos(pose, "root"))
        for b in feet:
            feet[b].append(world_pos(pose, b))

    r0, r1 = roots[0], roots[-1]
    root_dist = ((r1.x - r0.x) ** 2 + (r1.y - r0.y) ** 2) ** 0.5
    root_speed = root_dist / length if length > 0 else 0

    # Foot speed relative to the root while planted (the lowest 15% of its height range).
    dt = length / steps
    plant_speeds = []
    for b, pts in feet.items():
        zs = [p.z for p in pts]
        lo, hi = min(zs), max(zs)
        cut = lo + 0.15 * (hi - lo)
        for i in range(steps):
            if pts[i].z <= cut and pts[i + 1].z <= cut:
                dx = (pts[i + 1].x - roots[i + 1].x) - (pts[i].x - roots[i].x)
                dy = (pts[i + 1].y - roots[i + 1].y) - (pts[i].y - roots[i].y)
                plant_speeds.append(((dx * dx + dy * dy) ** 0.5) / dt)
    plant_speeds.sort()
    foot_speed = plant_speeds[len(plant_speeds) // 2] if plant_speeds else 0
    # Steps per second: count foot_l plants.
    zs = [p.z for p in feet["foot_l"]]
    lo, hi = min(zs), max(zs)
    cut = lo + 0.15 * (hi - lo)
    plants = sum(1 for i in range(steps) if zs[i] > cut and zs[i + 1] <= cut)
    cadence = (2 * max(plants, 1)) / length * 60 if length > 0 else 0
    pelvis = [world_pos(unreal.AnimPoseExtensions.get_anim_pose_at_time(seq, length * i / 8, opts), "pelvis").z for i in range(9)]
    say(f"{path.split('/')[-1]} | skel {skel_name.split('.')[-1]} | {length:.2f}s | rootmotion {root_motion} | "
        f"root {root_speed:.0f} cm/s | planted foot {foot_speed:.0f} cm/s | ~{cadence:.0f} steps/min | "
        f"pelvis bob {max(pelvis) - min(pelvis):.1f} cm | folder {'/'.join(path.split('/')[2:4])}")


def spaces(path):
    bs = unreal.load_asset(path)
    if not bs:
        say(f"{path}: not found")
        return
    try:
        params = bs.get_editor_property("blend_parameters")
        axes = [f"{p.get_editor_property('display_name')} {p.get_editor_property('min')}-{p.get_editor_property('max')}" for p in params if p.get_editor_property('display_name') != 'None']
    except Exception as e:
        axes = [f"? {e}"]
    try:
        samples = bs.get_editor_property("sample_data")
        rows = []
        for s in samples:
            a = s.get_editor_property("animation")
            v = s.get_editor_property("sample_value")
            rows.append(f"{a.get_name() if a else 'None'}@({v.x:.0f},{v.y:.0f})")
    except Exception as e:
        rows = [f"? {e}"]
    say(f"BS {path.split('/')[-1]} | axes {axes} | " + ", ".join(rows))


for c in CLIPS:
    try:
        measure(c)
    except Exception as e:
        say(f"{c}: error {e}")
for s in SPACES:
    try:
        spaces(s)
    except Exception as e:
        say(f"{s}: error {e}")
say("done")
