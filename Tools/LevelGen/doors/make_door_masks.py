"""Colour masks for the picture doors (user 2026-12-10: "replace the doors that are not interactable to be textures of a
door or door behind a grille, use color maps to make color variations of the grille and door").

The pictures (ArtSource/Generated/<date>/door_*.png, grille_*.png, from Tools/ImageGen) are painted off-white and are
never edited. This writes, beside them in derived/, one mask per picture and a preview sheet:
  <name>_M.png   R = where the paint is (white paint: bright and unsaturated; rust, bare metal and timber stay out)
                 G = where the piece is (door: inside its frame; grille: its alpha)
  doors.json     the crop of each picture that holds the piece (u0, v0, u1, v1), for the material's UVs
A material tints with  colour = lerp(picture, picture * tint * GAIN, R).

Run: py -3 Tools/LevelGen/doors/make_door_masks.py [folder]"""
import json, os, sys
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "ArtSource", "Generated", "2026-12-10")
OUT = os.path.join(SRC, "derived")
GAIN = 1.25                      # white paint photographs at about 0.8, so a tint is lifted back to its own value
DOOR_TINTS = {"green": (0.36, 0.55, 0.42), "blue": (0.35, 0.50, 0.68), "cream": (0.86, 0.78, 0.58), "red": (0.60, 0.22, 0.18),
              "brown": (0.42, 0.29, 0.20), "white": (0.88, 0.88, 0.84), "teal": (0.30, 0.58, 0.56), "yellow": (0.84, 0.68, 0.28)}
GRILLE_TINTS = {"white": (0.9, 0.9, 0.86), "black": (0.12, 0.12, 0.12), "green": (0.20, 0.40, 0.30), "oxide": (0.50, 0.20, 0.14),
                "blue": (0.24, 0.36, 0.56), "silver": (0.62, 0.64, 0.66)}


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mask_of(path):
    im = Image.open(path).convert("RGBA")
    a = np.asarray(im).astype(np.float32) / 255
    rgb, alpha = a[..., :3], a[..., 3]
    mx, mn = rgb.max(-1), rgb.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-4)
    paint = (1 - smooth(sat, 0.16, 0.30)) * smooth(mx, 0.30, 0.48)
    if alpha.min() < 0.5:                                    # a grille: its own alpha
        piece = alpha
    else:                                                    # a door on black: everything inside its outline
        solid = mx > 0.10
        cols = np.where(solid.mean(0) > 0.5)[0]
        rows = np.where(solid.mean(1) > 0.3)[0]
        piece = np.zeros_like(mx)
        piece[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1] = 1
    paint = paint * piece
    ys, xs = np.where(piece > 0.5)
    h, w = piece.shape
    box = [float(xs.min()) / w, float(ys.min()) / h, float(xs.max() + 1) / w, float(ys.max() + 1) / h]
    m = np.zeros((h, w, 3), np.uint8)
    m[..., 0] = (paint * 255).astype(np.uint8)
    m[..., 1] = (piece * 255).astype(np.uint8)
    return im, Image.fromarray(m), box


def tinted(im, m, tint):
    a = np.asarray(im).astype(np.float32) / 255
    k = (np.asarray(m)[..., 0:1].astype(np.float32) / 255)
    rgb = a[..., :3] * (1 - k) + np.clip(a[..., :3] * np.array(tint, np.float32) * GAIN, 0, 1) * k
    out = np.dstack([rgb, np.asarray(m)[..., 1:2].astype(np.float32) / 255])
    return Image.fromarray((out * 255).astype(np.uint8), "RGBA")


def main():
    os.makedirs(OUT, exist_ok=True)
    info, doors, grilles = {}, [], []
    for f in sorted(os.listdir(SRC)):
        if not f.endswith(".png") or not f.startswith(("door_", "grille_")):
            continue
        name = f[:-4]
        im, m, box = mask_of(os.path.join(SRC, f))
        m.save(os.path.join(OUT, name + "_M.png"))
        info[name] = dict(crop=[round(v, 4) for v in box], paint=round(float(np.asarray(m)[..., 0].mean() / max(np.asarray(m)[..., 1].mean(), 1)), 3))
        (doors if f.startswith("door_") else grilles).append((name, im, m, box))
        print("[DOORS] %s crop %s, %d%% of it paint" % (name, info[name]["crop"], info[name]["paint"] * 100))
    with open(os.path.join(OUT, "doors.json"), "w", encoding="utf-8") as fh:
        json.dump(dict(gain=GAIN, door_tints=DOOR_TINTS, grille_tints=GRILLE_TINTS, pictures=info), fh, indent=2)

    # the preview: each door in two colours, bare and behind a grille, as the material would draw it
    W, H = 300, 600

    def cut(im, box):
        w, h = im.size
        return im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h))).resize((W, H), Image.LANCZOS)
    dt, gt = list(DOOR_TINTS.items()), list(GRILLE_TINTS.items())
    cols = len(doors) * 3
    sheet = Image.new("RGB", (cols * (W + 12) + 12, 2 * (H + 12) + 12), (58, 56, 54))
    i = 0
    for row in range(2):
        for d, (name, im, m, box) in enumerate(doors):
            for v in range(3):
                tint = dt[(d * 3 + v + row * 5) % len(dt)][1]
                tile = cut(tinted(im, m, tint), box).convert("RGB")
                if v or row:                                   # behind a grille, with its shadow thrown on the door
                    gname, gim, gm, gbox = grilles[(d + v + row) % len(grilles)]
                    g = cut(tinted(gim, gm, gt[(i * 5 + 1) % len(gt)][1]), gbox)
                    sh = g.getchannel("A").filter(ImageFilter.GaussianBlur(3))
                    dark = Image.new("RGB", (W, H), (0, 0, 0))
                    off = Image.new("L", (W, H), 0); off.paste(sh.point(lambda p: int(p * 0.45)), (5, 7))
                    tile = Image.composite(dark, tile, off)
                    tile.paste(g, (0, 0), g)
                sheet.paste(tile, (12 + (d * 3 + v) * (W + 12), 12 + row * (H + 12)))
                i += 1
    sheet.save(os.path.join(OUT, "_preview.jpg"), quality=90)
    print("[DOORS] preview: %s" % os.path.join(OUT, "_preview.jpg"))


if __name__ == "__main__":
    main()
