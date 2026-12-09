"""declick.py - removes plosive pops, mouth clicks, saliva ticks and lip smacks
from voice takes.

Usage:  py -3.11 declick.py IN.wav OUT.wav [--strength 1.0] [--report]

Plosives (P/B pops)
  The band under 100 Hz is split off (zero-phase, adds back exactly). Its level
  is tracked in 10 ms slices; wherever it rises more than 8 dB above the take's
  usual low-end level, only that band is turned down to the ceiling. A male
  voice's own pitch (85-150 Hz) sits mostly above the split and is never touched.

Clicks
  1. Split the take at ~1.5 kHz into a low band and a high band (zero-phase, the
     two add back to the exact original, so untouched parts are bit-identical).
  2. Track the high band's level in short (0.5 ms) slices, and its level just
     BEFORE and just AFTER each moment (3-25 ms away on each side).
  3. A click is a burst that stands well above BOTH sides and lasts under 8 ms.
     - an S (sibilant) is long, so its own sides are loud too -> left alone
     - a T/K/P release is followed by breath or a vowel, so the sound after
       it is louder than the sound before it               -> left alone
  4. Only the high band of a click is turned down, with a smooth fade in and
     out, to roughly the level around it. The low band (voice body) is kept.

--strength scales how eager it is: 1.0 default, 1.5 catches softer clicks,
0.7 only the obvious ones.
"""
import argparse
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt
from scipy.signal.windows import tukey

CROSSOVER_HZ = 1500.0
SHORT_MS = 0.5        # click detector slice
GUARD_MS = 3.0        # gap between the slice and its "sides"
SIDE_MS = 22.0        # length of each side window
MAX_CLICK_MS = 8.0    # anything longer is speech, not a click
PAD_MS = 1.5          # repair margin each side of a click
ONSET_DB = 6.0        # after-side this much louder than before-side = a consonant
                      # starting (T/K/P release + breath), never a click
FLOOR_DB = -65.0      # ignore events quieter than this (room noise)
RATIO_DB = 12.0       # how far above both sides a burst must be (strength 1.0)

PLOSIVE_HZ = 100.0    # plosive band: everything under this
PLOSIVE_MS = 10.0     # level slice for the plosive band
PLOSIVE_DB = 8.0      # ceiling above the take's usual low-end level


def moving_mean(x, n):
    """Centered moving mean of x over n samples (same length as x)."""
    n = max(1, int(n))
    c = np.concatenate(([0.0], np.cumsum(x, dtype=np.float64)))
    half = n // 2
    idx = np.arange(len(x))
    lo = np.clip(idx - half, 0, len(x))
    hi = np.clip(idx - half + n, 0, len(x))
    return (c[hi] - c[lo]) / np.maximum(hi - lo, 1)


def window_mean(c, lo, hi, length):
    lo = np.clip(lo, 0, length)
    hi = np.clip(hi, 0, length)
    cnt = hi - lo
    out = np.zeros(len(lo))
    ok = cnt > 0
    out[ok] = (c[hi[ok]] - c[lo[ok]]) / cnt[ok]
    return out, ok


def declick(x, sr, strength=1.0):
    sos = butter(4, CROSSOVER_HZ, btype="highpass", fs=sr, output="sos")
    hf = sosfiltfilt(sos, x)
    lf = x - hf                         # exact complement

    p = hf * hf
    short = moving_mean(p, SHORT_MS * sr / 1000)

    # power in the windows before and after each sample (excluding the guard gap)
    c = np.concatenate(([0.0], np.cumsum(p, dtype=np.float64)))
    n = len(p)
    i = np.arange(n)
    g = int(GUARD_MS * sr / 1000)
    w = int(SIDE_MS * sr / 1000)
    before, okb = window_mean(c, i - g - w, i - g, n)
    after, oka = window_mean(c, i + g, i + g + w, n)
    # at the file edges only one side exists: use that side
    before[~okb] = after[~okb]
    after[~oka] = before[~oka]
    side = np.maximum(before, after) + 1e-20

    ratio = 10 ** ((RATIO_DB / strength) / 10)
    floor = 10 ** (FLOOR_DB / 10)
    hit = (short > ratio * side) & (short > floor)

    # group flagged samples into events
    edges = np.diff(np.concatenate(([0], hit.astype(np.int8), [0])))
    starts = np.flatnonzero(edges == 1)
    ends = np.flatnonzero(edges == -1)

    gain = np.ones(n)
    pad = int(PAD_MS * sr / 1000)
    max_len = int(MAX_CLICK_MS * sr / 1000)
    fixed = []
    for s, e in zip(starts, ends):
        if e - s > max_len:
            continue
        a, b = max(0, s - pad), min(n, e + pad)
        if after[s:e].max() > 10 ** (ONSET_DB / 10) * (before[s:e].min() + 1e-20):
            continue                                # a consonant starting
        peak = short[s:e].max()
        bg = side[s:e].min()
        gmin = min(1.0, np.sqrt(2.0 * bg / peak))   # down to ~3 dB above the sides
        fade = tukey(b - a + 2, 0.5)[1:-1]          # flat top, smooth in/out
        gain[a:b] = np.minimum(gain[a:b], 1.0 - (1.0 - gmin) * fade)
        fixed.append((s / sr, 10 * np.log10(peak / bg), -20 * np.log10(max(gmin, 1e-6))))

    return lf + hf * gain, fixed


def deplosive(x, sr):
    sos = butter(4, PLOSIVE_HZ, btype="lowpass", fs=sr, output="sos")
    lo = sosfiltfilt(sos, x)
    rest = x - lo                       # exact complement
    env = np.sqrt(moving_mean(lo * lo, PLOSIVE_MS * sr / 1000)) + 1e-12
    active = env > 10 ** (-50 / 20)
    if active.sum() < sr * 0.05:
        return x, 0
    ceiling = np.median(env[active]) * 10 ** (PLOSIVE_DB / 20)
    gain = np.minimum(1.0, ceiling / env)
    # widen each dip a little, then smooth it so the low band never "clicks"
    n = int(0.008 * sr)
    from scipy.ndimage import minimum_filter1d
    gain = minimum_filter1d(gain, n)
    gain = moving_mean(gain, n)
    pops = np.diff(np.concatenate(([0], (gain < 0.7).astype(np.int8)))) == 1
    return rest + lo * gain, int(pops.sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--strength", type=float, default=1.0)
    ap.add_argument("--report", action="store_true", help="list each click fixed")
    a = ap.parse_args()

    x, sr = sf.read(a.src, dtype="float64", always_2d=True)
    x = x.mean(axis=1)
    x, pops = deplosive(x, sr)
    y, fixed = declick(x, sr, a.strength)
    sf.write(a.dst, y, sr, subtype="FLOAT")

    print(f"  {pops} plosive pops tamed, {len(fixed)} clicks fixed")
    if a.report:
        for t, over, cut in fixed:
            print(f"    {t:8.3f}s  {over:5.1f} dB over its sides, cut {cut:4.1f} dB")


if __name__ == "__main__":
    sys.exit(main())
