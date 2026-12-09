"""Shared by the Filipino cut scripts: loads the CC male head and the Side Part rig (exported by
Tools/AssetGen/hair_export_ue.py), and maps the head's skin UVs to 3D (a position per texel of the scalp map)."""
import os
import bpy
import numpy as np

PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", ".."))
EXP = os.path.join(PROJ, "Saved", "AssetGen", "hair")
HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PREVIEW = os.path.join(PROJ, "Saved", "AssetGen", "preview", "hair")


def import_fbx(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path, automatic_bone_orientation=False, ignore_leaf_bones=False)
    return [o for o in bpy.data.objects if o not in before]


def load(with_sidepart=True):
    """Empty scene with the head ('Head', its armature 'HeadRig') and, if asked, the Side Part's mesh and rig."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    out = {}
    for o in import_fbx(os.path.join(EXP, "fbx", "Head_Male.fbx")):
        if o.type == "MESH":
            o.name = "Head"; out["head"] = o
        elif o.type == "ARMATURE":
            o.name = "HeadRig"; out["head_rig"] = o
    if with_sidepart:
        for o in import_fbx(os.path.join(EXP, "fbx", "Side_Part_01.fbx")):
            if o.type == "MESH":
                o.name = "SidePart"; out["sidepart"] = o
            elif o.type == "ARMATURE":
                o.name = "HairRig"; out["rig"] = o
    return out


def load_image(path):
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = "Non-Color"
    w, h = im.size
    return np.array(im.pixels[:], np.float32).reshape(h, w, 4)   # row 0 = v 0 (bottom)


def save_image(arr, path):
    h, w = arr.shape[:2]
    im = bpy.data.images.new(os.path.basename(path), w, h, alpha=True)
    im.colorspace_settings.name = "Non-Color"
    im.pixels = np.ascontiguousarray(arr, np.float32).ravel()
    im.filepath_raw = path
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)


def skin_tris(head):
    """World positions, normals and UVs of the head's skin (slot 0) triangles: (T,3,3), (T,3,3), (T,3,2)."""
    me = head.data
    me.calc_loop_triangles()
    mw = head.matrix_world
    nm = mw.to_3x3().inverted().transposed()
    uv = me.uv_layers[0].data
    P, N, U = [], [], []
    for t in me.loop_triangles:
        if t.material_index != 0:
            continue
        P.append([tuple(mw @ me.vertices[v].co) for v in t.vertices])
        N.append([tuple((nm @ me.vertices[v].normal).normalized()) for v in t.vertices])
        U.append([tuple(uv[l].uv) for l in t.loops])
    return np.array(P), np.array(N), np.array(U)


def position_map(head, size):
    """(size, size, 3) world position and normal of every texel the skin covers, and a coverage mask. Row 0 = v 0."""
    P, N, U = skin_tris(head)
    pos = np.zeros((size, size, 3), np.float32)
    nor = np.zeros((size, size, 3), np.float32)
    cov = np.zeros((size, size), bool)
    for p, n, u in zip(P, N, U):
        uu = u * size - 0.5
        x0, y0 = np.floor(uu.min(0)).astype(int)
        x1, y1 = np.ceil(uu.max(0)).astype(int)
        x0, y0 = max(x0, 0), max(y0, 0)
        x1, y1 = min(x1, size - 1), min(y1, size - 1)
        if x1 < x0 or y1 < y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        a, b, c = uu
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-12:
            continue
        l0 = ((b[1] - c[1]) * (xs - c[0]) + (c[0] - b[0]) * (ys - c[1])) / d
        l1 = ((c[1] - a[1]) * (xs - c[0]) + (a[0] - c[0]) * (ys - c[1])) / d
        l2 = 1 - l0 - l1
        m = (l0 >= -1e-4) & (l1 >= -1e-4) & (l2 >= -1e-4)
        if not m.any():
            continue
        L = np.stack([l0[m], l1[m], l2[m]], 1)
        pos[ys[m], xs[m]] = L @ p
        nn = L @ n
        nor[ys[m], xs[m]] = nn / np.linalg.norm(nn, axis=1, keepdims=True)
        cov[ys[m], xs[m]] = True
    return pos, nor, cov
