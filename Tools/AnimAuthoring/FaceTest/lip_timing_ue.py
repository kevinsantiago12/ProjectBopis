"""Lip sync timing check (read only, the open editor can stay open). For a few Ranz lines: exports the wave, dumps the
face clip's viseme curves, then compares the voice's loudness envelope with how open the mouth is: the lag between them
(cross-correlation), how many syllable peaks each has per second, and how fast the mouth opens and closes.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AnimAuthoring\\FaceTest\\lip_timing_ue.py
"""
import array
import math
import os
import sys
import wave

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import unreal  # noqa: E402
import uelib  # noqa: E402

TAG = "LipTiming"
DIALOG = "/Game/Dialog/Tagalog"
SETS = {"Spotted": 6, "LostSight": 5, "Reloading": 5, "Hurt": 5, "AllyDown": 5, "Grenade": 4, "Death": 6}
LINES = ["%s_%02d" % (f, i) for f, n in SETS.items() for i in range(1, n + 1)]
OUT = os.path.join(unreal.Paths.project_saved_dir(), "AnimAuthoring", "LipTiming")
FPS = 100
# How open each viseme leaves the mouth (rough, for an "openness" signal).
OPEN = {"aa": 1.0, "E": 0.7, "ih": 0.5, "oh": 0.8, "ou": 0.5, "CH": 0.3, "DD": 0.3, "kk": 0.4, "nn": 0.2, "RR": 0.4,
        "SS": 0.2, "TH": 0.3, "FF": 0.1, "PP": 0.0, "sil": 0.0}


def export_wav(wave_asset, path):
    task = unreal.AssetExportTask()
    task.object = wave_asset
    task.filename = path
    task.automated = True
    task.prompt = False
    task.replace_identical = True
    unreal.Exporter.run_asset_export_task(task)
    return os.path.exists(path)


def envelope(path):
    with wave.open(path, "rb") as w:
        ch, rate, n = w.getnchannels(), w.getframerate(), w.getnframes()
        data = array.array("h", w.readframes(n))
    mono = data[::ch]
    hop = rate // FPS
    env = []
    for i in range(0, len(mono) - hop + 1, hop):
        s = sum(x * x for x in mono[i:i + hop]) / hop
        env.append(math.sqrt(s) / 32768.0)
    return env


def sample(keys, t):
    if not keys:
        return 0.0
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * (t - t0) / max(t1 - t0, 1e-6)
    return keys[-1][1]


def norm(x):
    m = sum(x) / len(x)
    d = [v - m for v in x]
    s = math.sqrt(sum(v * v for v in d)) or 1.0
    return [v / s for v in d]


def best_lag(a, b, max_lag=40):
    """Frames b trails a by (positive = mouth late)."""
    a, b = norm(a), norm(b)
    best = (0, -2.0)
    for lag in range(-max_lag, max_lag + 1):
        s = 0.0
        for i in range(len(a)):
            j = i + lag
            if 0 <= j < len(b):
                s += a[i] * b[j]
        if s > best[1]:
            best = (lag, s)
    return best


def cosine(a, b, lag):
    a, b = norm(a), norm(b)
    pairs = [(a[i], b[i + lag]) for i in range(len(a)) if 0 <= i + lag < len(b)]
    sa = math.sqrt(sum(x * x for x, _ in pairs)) or 1.0
    sb = math.sqrt(sum(y * y for _, y in pairs)) or 1.0
    return sum(x * y for x, y in pairs) / (sa * sb)


def peaks(x, rel=0.25):
    top = max(x) or 1.0
    count, last = 0, -100
    for i in range(1, len(x) - 1):
        if x[i] >= x[i - 1] and x[i] > x[i + 1] and x[i] > rel * top and i - last > 6:
            # needs a dip of 20% of the peak since the last peak to count as a new syllable
            count += 1
            last = i
    return count


def speed(x):
    """95th percentile of the per-frame change, in units per second."""
    d = sorted(abs(b - a) * FPS for a, b in zip(x, x[1:]))
    return d[int(len(d) * 0.95)] if d else 0.0


def body(info):
    os.makedirs(OUT, exist_ok=True)
    res = {}
    for name in LINES:
        folder = name.split("_")[0]
        path = "%s/%s/Ranz_%s" % (DIALOG, folder, name)
        wav_path = os.path.join(unreal.Paths.project_content_dir(), "Dialog", "Tagalog", folder, "Ranz_%s.wav" % name)
        r = {}
        if not os.path.exists(wav_path) and not export_wav(unreal.load_asset(path), wav_path):
            res[name] = {"error": "export failed"}
            continue
        env = envelope(wav_path)
        c = uelib.curves(unreal.load_asset(path + "_Face"))
        n = len(env)
        mouth = [sum(w * sample(c.get(k, []), i / FPS) for k, w in OPEN.items()) for i in range(n)]
        lag, corr = best_lag(env, mouth)
        dur = n / FPS
        r["seconds"] = round(dur, 2)
        r["lag_ms"] = lag * 1000 // FPS
        r["corr"] = round(corr / n, 3)
        r["voice_peaks_per_s"] = round(peaks(env) / dur, 1)
        r["mouth_peaks_per_s"] = round(peaks(mouth) / dur, 1)
        r["voice_speed"] = round(speed([v / (max(env) or 1) for v in env]), 1)
        r["mouth_speed"] = round(speed([v / (max(mouth) or 1) for v in mouth]), 1)
        r["mouth_max"] = round(max(mouth), 2)
        r["profile"] = {str(L * 10): round(cosine(env, mouth, L), 2) for L in range(-40, 11, 5)}
        res[name] = r
        uelib.write_json(os.path.join(OUT, "%s_signals.json" % name),
                         {"env": [round(v, 4) for v in env], "mouth": [round(v, 4) for v in mouth]})
    info["lines"] = res


uelib.run(TAG, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lip_timing_result.json"), body)
