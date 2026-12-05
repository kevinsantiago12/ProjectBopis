"""Facial animation plan, step 8: checks every Make Face Clip output for the Ranz Tagalog bark set (read only, so the open
editor can stay open). Per clip: length against its wave, skeleton, additive type, curve and bone-track counts, and the
strongest visemes.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AnimAuthoring\\FaceTest\\check_face_clips_ue.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import unreal  # noqa: E402
import uelib  # noqa: E402

TAG = "FaceClipCheck"
DIALOG = "/Game/Dialog/Tagalog"
SETS = {"Spotted": 6, "LostSight": 5, "Reloading": 5, "Hurt": 5, "AllyDown": 5, "Grenade": 4, "Death": 6}


def check(folder, i):
    line = "%s/%s/Ranz_%s_%02d" % (DIALOG, folder, folder, i)
    seq = unreal.load_asset(line + "_Face")
    wave = unreal.load_asset(line)
    if not seq:
        return {"error": "no clip"}
    c = uelib.curves(seq)
    peaks = {k: round(max(v for _, v in keys), 2) for k, keys in c.items()}
    top = sorted(((k, v) for k, v in peaks.items() if k != "sil"), key=lambda kv: -kv[1])[:4]
    length = round(seq.get_play_length(), 2)
    wave_len = round(wave.get_editor_property("duration"), 2) if wave else None
    problems = []
    if wave_len is not None and abs(length - wave_len) > 0.05:
        problems.append("length %.2f vs wave %.2f" % (length, wave_len))
    if seq.get_editor_property("skeleton").get_name() != "SK_Mannequin":
        problems.append("skeleton")
    if "LOCAL_SPACE_BASE" not in str(seq.get_editor_property("additive_anim_type")):
        problems.append("not additive")
    if len(c) != 17:
        problems.append("%d curves" % len(c))
    if len(uelib.lib.get_animation_track_names(seq)):
        problems.append("has bone tracks")
    if not top or top[0][1] < 0.2:
        problems.append("near silent")
    return {"length": length, "wave": wave_len, "top": top, "problems": problems}


def body(info):
    clips = {"%s_%02d" % (f, i): check(f, i) for f, n in SETS.items() for i in range(1, n + 1)}
    info["clips"] = clips
    info["bad"] = {k: v for k, v in clips.items() if v.get("error") or v.get("problems")}
    info["count"] = len(clips)


uelib.run(TAG, os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_face_clips_result.json"), body)
