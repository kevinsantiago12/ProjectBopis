"""Blender 4.0 (background): exaggerates the normal maps we generate (2026-12-07, user: "I think your normal maps are not
"deep" enough, since we are not using lumen or any ray tracing stuff, we may need to exagerrate the normal map details",
"this goes for most of the generated stuff actually").

Each *_N.png under ROOTS gets its surface slopes multiplied by BOOST and renormalised: n' = normalize(BOOST * n.xy, n.z).
That is the same map the generator would have made at BOOST x its strength (normal_from in every texture script), so it
works on any source: ClaudeMade sets, Tripo bakes, level textures. Alpha is kept.

Idempotent: the first time a file is seen its original goes to Saved/NormalBoost/orig/<same relative path>, and the
boosted file's hash goes to Saved/NormalBoost/manifest.json. Later runs boost from the kept original, so maps never
compound. If a file's hash no longer matches the manifest, a generator has written it fresh: that becomes the new
original. Excluded: the user's hollow-block texture, vehicle-pack sources, pack exports (ground_tex, poles, tex...), the
Favela door copy, and the jeepney (baked from its own high poly, so its depth is already real).

Wood is inverted as well (2026-12-07, user: "flip the wood normals so the grain goes inward"): the wood recipes raise the
latewood, so the grain stood proud of the board. Files in INVERT get n.xy negated, so the grain reads cut in.

Run:  blender --background --factory-startup --python Tools/AssetGen/boost_normals_bl.py
Then: the textures in UE are reimported by Tools/AssetGen/boost_normals_reimport_ue.py (headless, editor CLOSED)."""
import hashlib
import json
import os
import shutil
import time

import bpy
import numpy as np

PROJ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
BOOST = 2.5
ROOTS = ["ArtSource/3d Models/ClaudeMade", "ArtSource/3d Models/FishballCart", "ArtSource/3d Models/GasStove",
         "ArtSource/3d Models/GravelHeap", "ArtSource/3d Models/SandHeap", "ArtSource/3d Models/SantoNino",
         "ArtSource/3d Models/TahoBuckets", "ArtSource/3d Models/Walis_TingTing",
         "Saved/LevelGen/import"]
INVERT = ("T_CM_Wood_N.png", "T_SalaWood_N.png", "T_BackAlleys_Plywood_N.png")   # wood: grain cut in, not raised
SKIP = ("/Tripo/", "/Reference/", "hollow_blocks", "motorcab", "door01")
ORIG = os.path.join(PROJ, "Saved", "NormalBoost", "orig")
MAN = os.path.join(PROJ, "Saved", "NormalBoost", "manifest.json")


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()


def boost(src, dst, invert=False):
    img = bpy.data.images.load(src, check_existing=False)
    img.colorspace_settings.name = "Non-Color"
    w, h = img.size
    px = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    n = px[:, :3] * 2.0 - 1.0
    n[:, :2] *= -BOOST if invert else BOOST
    n[:, 2] = np.clip(n[:, 2], 0.05, 1.0)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    px[:, :3] = n * 0.5 + 0.5
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = dst
    img.file_format = "PNG"
    for tries in range(8):        # Windows sometimes refuses a write for a moment ("Invalid argument"): try again
        try:
            img.save()
            break
        except RuntimeError:
            if tries == 7:
                raise
            time.sleep(1.0)
    bpy.data.images.remove(img)


man = json.load(open(MAN)) if os.path.exists(MAN) else {}
done, fresh = 0, 0
for root in ROOTS:
    for d, _, files in os.walk(os.path.join(PROJ, root)):
        for f in files:
            if not f.lower().endswith("_n.png"):
                continue
            p = os.path.join(d, f)
            rel = os.path.relpath(p, PROJ).replace("\\", "/")
            if any(s in "/" + rel for s in SKIP):
                continue
            keep = os.path.join(ORIG, rel)
            if rel not in man or man[rel] != sha(p):      # new, or written fresh by its generator: that's the original
                os.makedirs(os.path.dirname(keep), exist_ok=True)
                shutil.copy2(p, keep)
                fresh += 1
            boost(keep, p, f in INVERT)
            man[rel] = sha(p)
            done += 1
            print("BOOSTED", rel, "(inverted)" if f in INVERT else "")
os.makedirs(os.path.dirname(MAN), exist_ok=True)
json.dump(man, open(MAN, "w"), indent=1)
print("DONE boosted %d (new originals %d), x%.1f" % (done, fresh, BOOST))
