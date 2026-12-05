"""Facial animation plan, step 6 test: checks the Make Face Clip output for the Ranz Death and Spotted lines, and makes
two test montages on the 'Face' slot that play their voice line from a PlaySound notify at 0 s, so mouth and voice
start together. New assets only, so the open editor can stay open.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AnimAuthoring\\FaceTest\\make_voiced_tests_ue.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import unreal  # noqa: E402
import uelib  # noqa: E402

TAG = "FaceVoiced"
DIALOG = "/Game/Dialog/Tagalog"
DEST = "/Game/Characters/CC/Face/Test"
LINES = ["Death/Ranz_Death_0%d" % i for i in range(1, 7)] + ["Spotted/Ranz_Spotted_0%d" % i for i in range(1, 7)]
TESTS = {"AM_Face_Test_Spotted_03": "Spotted/Ranz_Spotted_03", "AM_Face_Test_Death_01": "Death/Ranz_Death_01"}


def clip_summary(path):
    seq = unreal.load_asset(path)
    if not seq:
        return "MISSING"
    c = uelib.curves(seq)
    peaks = {k: round(max(v for _, v in keys), 2) for k, keys in c.items()}
    top = sorted(peaks.items(), key=lambda kv: -kv[1])[:5]
    return {"length": round(seq.get_play_length(), 2), "skeleton": seq.get_editor_property("skeleton").get_name(),
            "additive": str(seq.get_editor_property("additive_anim_type")), "curves": len(c),
            "bone_tracks": len(uelib.lib.get_animation_track_names(seq)), "top_peaks": top}


def make_test(name, line):
    seq = unreal.load_asset("%s/%s_Face" % (DIALOG, line))
    sound = unreal.load_asset("%s/%s" % (DIALOG, line))
    montage, created = uelib.create_montage(seq, DEST, name)
    tracks = []
    for track in montage.get_editor_property("slot_anim_tracks"):
        track.set_editor_property("slot_name", "Face")
        tracks.append(track)
    montage.set_editor_property("slot_anim_tracks", tracks)
    for prop in ("blend_in", "blend_out"):
        b = montage.get_editor_property(prop)
        b.set_editor_property("blend_time", 0.1)
        montage.set_editor_property(prop, b)
    uelib.lib.remove_all_animation_notify_tracks(montage)
    uelib.lib.add_animation_notify_track(montage, "Voice")
    n = uelib.lib.add_animation_notify_event(montage, "Voice", 0.0, unreal.AnimNotify_PlaySound)
    n.set_editor_property("sound", sound)
    n.set_editor_property("follow", True)
    n.set_editor_property("attach_name", "head")
    uelib.save(montage)
    return {"created": created, "info": uelib.montage_info(montage)}


def body(info):
    info["clips"] = {line: clip_summary("%s/%s_Face" % (DIALOG, line)) for line in LINES}
    info["tests"] = {name: make_test(name, line) for name, line in TESTS.items()}


uelib.run(TAG, os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_voiced_tests_result.json"), body)
