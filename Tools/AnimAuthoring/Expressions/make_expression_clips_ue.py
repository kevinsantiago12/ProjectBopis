"""Makes the expression clips for the FaceBase slot from expressions.json (the tuned weights): curve-only, additive
(local space, ref pose) clips on SK_Mannequin, 4 s loops. Each curve holds its weight with a small seeded drift
(two inner keys within +-10%), first and last keys equal so the loop point doesn't jump; keys are cubic (auto),
so the drift eases. New assets only, so the open editor can stay open.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AnimAuthoring\\Expressions\\make_expression_clips_ue.py
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import unreal  # noqa: E402
import uelib  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SKELETON = "/Game/Characters/Mannequins/Meshes/SK_Mannequin"
DEST = "/Game/Characters/CC/Face/Expressions"
FPS, SECONDS = 30, 4.0
DRIFT = 0.10
INNER = (1.3, 2.7)


def controller_of(seq):
    for get in (lambda: seq.get_editor_property("controller"), lambda: seq.controller, lambda: seq.get_controller()):
        try:
            c = get()
            if c:
                return c
        except Exception:
            pass
    raise RuntimeError("no AnimDataController on %s" % seq.get_path_name())


def make(name, weights, info):
    asset = "AS_Expr_" + name
    path = DEST + "/" + asset
    if uelib.eal.does_asset_exist(path):
        info[name] = "exists, left alone"
        return
    factory = unreal.AnimSequenceFactory()
    factory.set_editor_property("target_skeleton", unreal.load_asset(SKELETON))
    seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset(asset, DEST, unreal.AnimSequence, factory)
    ctrl = controller_of(seq)
    ctrl.set_frame_rate(unreal.FrameRate(FPS, 1))
    ctrl.set_number_of_frames(unreal.FrameNumber(int(FPS * SECONDS)))
    rng = random.Random(name)   # the same drift every time it's made
    for curve, w in sorted(weights.items()):
        keys = [(0.0, w)] + [(t, min(1.0, w * (1.0 + rng.uniform(-DRIFT, DRIFT)))) for t in INNER] + [(SECONDS, w)]
        uelib.set_curve(seq, curve, keys)
    seq.set_editor_property("additive_anim_type", unreal.AdditiveAnimationType.AAT_LOCAL_SPACE_BASE)
    seq.set_editor_property("ref_pose_type", unreal.AdditiveBasePoseType.ABPT_REF_POSE)
    uelib.save(seq)
    info[name] = uelib.anim_info(seq)


def body(info):
    data = json.load(open(os.path.join(HERE, "expressions.json"), encoding="utf-8-sig"))
    for name, weights in data.items():
        if name.startswith("_") or not weights:
            continue
        make(name, weights, info)


uelib.run("ExprClips", os.path.join(HERE, "make_expression_clips_result.json"), body)
