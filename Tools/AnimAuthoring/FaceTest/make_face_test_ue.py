"""Facial animation plan, step 4 test: a curve-only, additive clip on the body skeleton (SK_Mannequin) with JawOpen
keyed, and a montage of it on the 'Face' slot. ABP_Player's Face slot sits just before Output Pose; an additive
clip with no bone tracks leaves every bone as it is and adds its curves, which the CC head copies (Copy Curves)
and turns into a jaw pose. New assets only, so the open editor can stay open.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AnimAuthoring\\FaceTest\\make_face_test_ue.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import unreal  # noqa: E402
import uelib  # noqa: E402

TAG = "FaceTest"
SKELETON = "/Game/Characters/Mannequins/Meshes/SK_Mannequin"
DEST = "/Game/Characters/CC/Face/Test"
SEQ_NAME = "AS_Face_Test_JawOpen"
MONTAGE_NAME = "AM_Face_Test_JawOpen"
FPS = 30
FRAMES = 60  # 2 s

# Three open-close cycles over 2 s, roughly a spoken phrase.
JAW_KEYS = [(0.0, 0.0), (0.15, 0.8), (0.35, 0.1), (0.55, 1.0), (0.8, 0.2), (1.0, 0.6), (1.3, 0.0),
            (1.5, 0.9), (1.75, 0.0), (2.0, 0.0)]


def controller_of(seq):
    for get in (lambda: seq.get_editor_property("controller"), lambda: seq.controller, lambda: seq.get_controller()):
        try:
            c = get()
            if c:
                return c
        except Exception:
            pass
    raise RuntimeError("no AnimDataController on %s" % seq.get_path_name())


def make_sequence(info):
    path = DEST + "/" + SEQ_NAME
    if uelib.eal.does_asset_exist(path):
        info["sequence"] = "exists"
        return unreal.load_asset(path)
    factory = unreal.AnimSequenceFactory()
    factory.set_editor_property("target_skeleton", unreal.load_asset(SKELETON))
    seq = unreal.AssetToolsHelpers.get_asset_tools().create_asset(SEQ_NAME, DEST, unreal.AnimSequence, factory)
    ctrl = controller_of(seq)
    ctrl.set_frame_rate(unreal.FrameRate(FPS, 1))
    ctrl.set_number_of_frames(unreal.FrameNumber(FRAMES))
    uelib.set_curve(seq, "JawOpen", JAW_KEYS)
    # Additive from the reference pose: no bone tracks means a zero delta, so only the curve reaches the body.
    seq.set_editor_property("additive_anim_type", unreal.AdditiveAnimationType.AAT_LOCAL_SPACE_BASE)
    seq.set_editor_property("ref_pose_type", unreal.AdditiveBasePoseType.ABPT_REF_POSE)
    uelib.save(seq)
    info["sequence"] = "created"
    return seq


def make_montage(info, seq):
    montage, created = uelib.create_montage(seq, DEST, MONTAGE_NAME)
    tracks = []
    for track in montage.get_editor_property("slot_anim_tracks"):
        track.set_editor_property("slot_name", "Face")
        tracks.append(track)
    montage.set_editor_property("slot_anim_tracks", tracks)
    for prop in ("blend_in", "blend_out"):
        b = montage.get_editor_property(prop)
        b.set_editor_property("blend_time", 0.1)
        montage.set_editor_property(prop, b)
    uelib.save(montage)
    info["montage"] = "created" if created else "updated"
    return montage


def body(info):
    seq = make_sequence(info)
    info["sequence_info"] = uelib.anim_info(seq)
    info["montage_info"] = uelib.montage_info(make_montage(info, seq))


uelib.run(TAG, os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_face_test_result.json"), body)
