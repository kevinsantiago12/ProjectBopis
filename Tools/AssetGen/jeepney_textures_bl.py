"""Blender 4.0. Textures for SM_Jeepney in the vehicle packs' style (a diffuse with the grime in it, ORM, a normal map,
and a paint mask for M_VehiclePaint's recolour), one set per UV set of jeepney_uv_bl.py (Body, Trim, Interior: the
body on its own map, the two sides sharing texture space, the five wheels sharing one wheel's). Writes to
Saved/AssetGen/import/jeepney_tex/, for each set <Set> at its size:
  T_Jeepney_<Set>_D.png     diffuse, sRGB: each palette cell's part given a role (CELL_ROLE, ROLES: paint, cream band,
                            stainless, chrome, rubber, chassis, seats...), then sun fade on the paint, scuffed and
                            chipped edges, grime in the crevices (AO), road dirt from the ground up and round the wheels,
                            dust on top, streaks down the sides. All from the baked maps and 3D noise on the surface
                            position, so nothing breaks at a UV seam.
  T_Jeepney_<Set>_ORM.png   R ambient occlusion (ray-cast, below), G roughness, B metallic
  T_Jeepney_<Set>_N.png     tangent-space normal baked from SM_Jeepney_HighPoly.fbx (rays from CAGE out to RAY in),
                            DirectX (green down, as UE reads it). A texel tilted far off LOD0's own normal is a ray that
                            hit the wrong surface and fades to flat.
  T_Jeepney_Body_PaintMask.png  R = paint (the paint role less its chips), half the Body set's size
  jeepney_tex.json          PaintRef (the clean paint's median max(R,G,B), linear, as M_VehiclePaint wants it), the
                            stock colour, roles, numbers
  SM_Jeepney_Textured.fbx   LOD0-3 in an FBX LOD group, slots as before. UV0: the texture UV (LOD0's; LOD1-3 get it from
                            LOD0's faces of the same set, each face from the one island under it, so no face spans two
                            islands). UV1: LightMapUV. The palette UV is dropped.
Only the originals are baked (a copy's texels are its original's); AO is cast against the whole LOD0.
Optional args: "render" writes workbench views with the diffuse to Saved/AssetGen/preview/jeepney/tex_<view>.png;
"cached" reuses the last run's bakes and AO (bake_cache.npz; ~6 minutes saved) for changes to the composing only.
Then jeepney_textures_ue.py and jeepney_textures_preview_ue.py.
Run: .\\Tools\\AnimAuthoring\\RunBlender.ps1 .\\Tools\\AssetGen\\jeepney_textures_bl.py [render] [cached]"""
import json
import math
import os
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
EXPORT = os.path.join(ROOT, "Saved", "AssetGen", "export", "jeepney")
IMPORT = os.path.join(ROOT, "Saved", "AssetGen", "import", "jeepney")
OUT = os.path.join(ROOT, "Saved", "AssetGen", "import", "jeepney_tex")
PREVIEW = os.path.join(ROOT, "Saved", "AssetGen", "preview", "jeepney")
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
SLOTS = ["Body", "Metal", "Interior", "Dark", "Glass", "Stainless"]   # Stainless: the pipes, plain metal, no texture
SETS = [("Body", ("Body",), 2048), ("Trim", ("Metal", "Dark"), 2048), ("Interior", ("Interior", "Glass"), 1024)]   # as jeepney_uv_bl.py
CAGE, RAY = 0.012, 0.04       # m: bake rays start this far out from LOD0 and reach this far past it
AO_DIST = 0.6                 # m: how far an occluder counts (the ray-cast AO below)
AO_STEP, AO_RAYS = 2, 16      # AO on every other texel, 16 rays each
LOD_TOL = 0.02                # m: an LOD1-3 face with a corner further off its LOD0 island takes one flat colour
PALETTE_CELLS = 16
# role: (sRGB colour, roughness, metallic, dirt weight, dust weight)
ROLES = {
    "paint": ((150, 46, 42), 0.32, 0.0, 1.0, 1.0),        # the stock paint, a sun-faded red; M_VehiclePaint recolours it
    "cream": ((214, 204, 178), 0.42, 0.0, 1.0, 1.0),      # the window band, kept when the paint changes
    "stainless": ((198, 198, 196), 0.30, 1.0, 0.8, 0.8),  # rear fenders, side trim, rails, the rear frame
    "chrome": ((228, 228, 228), 0.16, 1.0, 0.6, 0.6),     # grille, hood strips, mirrors, hub caps, badge
    "steel": ((150, 150, 148), 0.45, 0.8, 0.9, 0.8),      # wheel rims
    "chassis": ((36, 35, 33), 0.70, 0.0, 1.0, 0.5),       # underside, frame
    "black": ((24, 24, 24), 0.55, 0.0, 0.8, 0.6),         # rubber trim, small black parts
    "rubber": ((46, 45, 43), 0.85, 0.0, 0.7, 0.5),        # tyres (sRGB 30 was too black to show the tread)
    "seat": ((112, 30, 28), 0.55, 0.0, 0.25, 0.1),        # vinyl benches
    "floor": ((62, 60, 56), 0.80, 0.0, 0.8, 0.3),
    "ceiling": ((172, 168, 158), 0.70, 0.0, 0.2, 0.0),
    "dash": ((42, 41, 40), 0.65, 0.0, 0.3, 0.1),
    "lamp_red": ((150, 18, 14), 0.20, 0.0, 0.3, 0.3),
    "lamp_amber": ((205, 120, 22), 0.20, 0.0, 0.3, 0.3),
    "glass": ((40, 44, 46), 0.05, 0.0, 0.0, 0.0),
}
# palette cell (jeepney.json) -> role, from renders of each cell on the model; cell 0 is the lamps (front: amber)
CELL_ROLE = {0: "lamp", 1: "stainless", 2: "glass", 3: "chrome", 5: "black", 10: "cream", 11: "stainless",
             12: "chrome", 13: "cream", 14: "paint", 15: "cream", 16: "chrome", 17: "ceiling", 18: "paint",
             19: "stainless", 20: "paint", 21: "chrome", 22: "black", 23: "paint", 24: "paint", 25: "dash",
             26: "paint", 27: "paint", 28: "black", 30: "chassis", 31: "chassis", 32: "chrome", 33: "floor",
             34: "rubber", 35: "steel", 36: "chrome", 37: "black", 38: "floor", 41: "seat", 42: "chassis",
             43: "stainless"}
DEFAULT_ROLE = "stainless"
DIRT = (88, 78, 64)       # sRGB: road dirt
DUST = (150, 138, 118)    # sRGB: dust settled on top
PRIMER = (118, 116, 110)  # sRGB: what shows where paint is chipped (grey primer)
WHEELS = [(2.13, 0.40), (-1.76, 0.40)]   # (x, z) m: wheel centres (front, rear), for the spray round them
STREAK_FREQ, STREAK_DARK = 7.0, 0.25     # 1/m across, darkening: soft vertical streaks (22 and 0.4 read as ribbing)
# The high-poly's curvature (pointiness) in the diffuse: worn edges lighter, crevices darker, the pack's crisp look.
# Rubber much more, so the tread's lugs and grooves read (the normal map alone hardly shows on dark rough rubber).
EDGE_LIGHT, CAV_DARK = 0.12, 0.30
# Shiny metal (stainless, chrome, steel) shows every bad normal as a glint or a dark spot, and the AO on thin rails is
# noisy (its rays hit the next rail): there the normal map is trusted only near flat, at SHINY_NORMAL strength, and
# smoothed within its islands; AO adds little dirt, and dirt takes less of the metal away.
SHINY_NORMAL, SHINY_AO_DIRT, SHINY_DIRT_METAL = 0.5, 0.12, 0.5
ROOF_AO = 0.35
AO_BLUR, SHINY_NORMAL_BLUR = 2, 2   # rounds of 4-neighbour smoothing, inside the islands only
RUBBER_EDGE_LIGHT, RUBBER_CAV_DARK = 0.7, 0.55
info = {}
t0 = time.time()


def p(*a):
    print("[JEEPNEY %5.0fs]" % (time.time() - t0), *a, flush=True)


def srgb_to_lin(c):
    c = np.asarray(c, np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def import_fbx(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:   # world space into the mesh, no parents
        if o.type == "MESH":
            mw = o.matrix_world.copy()
            o.parent = None
            if o.data.users > 1:
                o.data = o.data.copy()
            o.data.transform(mw)
            o.matrix_world = Matrix.Identity(4)
    meshes = [o for o in new if o.type == "MESH"]
    for o in [o for o in new if o.type != "MESH"]:
        bpy.data.objects.remove(o, do_unlink=True)
    return meshes


def pixels(img):
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(img.size[1], img.size[0], 4)


def new_image(name, size):
    img = bpy.data.images.new(name, size, size, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.generated_color = (0, 0, 0, 0)
    return img


def save(arr, name, srgb=False):
    """arr (H, W, 3 or 1) in 0-1, already in the file's encoding; 8-bit PNG"""
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False)
    img.colorspace_settings.name = "sRGB" if srgb else "Non-Color"
    px = np.ones((h, w, 4), np.float32)
    px[:, :, :arr.shape[2]] = arr[:, :, :4]
    if arr.shape[2] == 1:
        px[:, :, 1] = px[:, :, 2] = arr[:, :, 0]
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = os.path.join(OUT, name + ".png")
    img.file_format = "PNG"
    img.save()
    p("wrote %s.png (%d px)" % (name, w))


# --- Load: SM_Jeepney.fbx (LOD1-3), LOD0 from jeepney_uv.blend, the high-poly ------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
lods_old = {o.name.split(".")[0]: o for o in import_fbx(os.path.join(IMPORT, "SM_Jeepney.fbx"))}
bpy.data.objects.remove(lods_old.pop("SM_Jeepney_LOD0"), do_unlink=True)
with bpy.data.libraries.load(os.path.join(OUT, "jeepney_uv.blend")) as (src_, dst_):
    dst_.objects = ["SM_Jeepney_LOD0"]
l0 = dst_.objects[0]
scn.collection.objects.link(l0)
hp = import_fbx(os.path.join(EXPORT, "SM_Jeepney_HighPoly.fbx"))
for m in list(bpy.data.materials):   # the slots' own materials, made once, so every LOD exports the same names
    m.name = "old_" + m.name
slot_mat = {}
for s in SLOTS:
    m = bpy.data.materials.new(s)
    m.use_nodes = True
    slot_mat[s] = m
for o in [l0] + list(lods_old.values()):
    for i, m in enumerate(o.data.materials):
        o.data.materials[i] = slot_mat[m.name[4:].split(".")[0]]
l0.name = l0.data.name = "SM_Jeepney_LOD0"
me = l0.data
nf0 = len(me.polygons)
copies = np.empty(nf0, np.int32)
me.attributes["uv_instance"].data.foreach_get("value", copies)
set_of_slot = {s: next((i for i, (_, slots, _) in enumerate(SETS) if s in slots), len(SETS)) for s in SLOTS}
STAINLESS = SLOTS.index("Stainless")
fslot0 = np.empty(nf0, np.int32)
me.polygons.foreach_get("material_index", fslot0)
is_stainless0 = fslot0 == STAINLESS
p("LOD0 %d triangles (%d copies), UVs %s; LOD1-3 %s; high-poly %d parts" % (
    nf0, copies.sum(), [u.name for u in me.uv_layers], sorted(lods_old), len(hp)))

# The bake target: LOD0's originals only (a copy shares its original's texels), and no stainless pipes (no texture)
bake_obj = l0.copy()
bake_obj.data = me.copy()
bake_obj.name = "bake_target"
scn.collection.objects.link(bake_obj)
bm = bmesh.new()
bm.from_mesh(bake_obj.data)
bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.faces[int(i)] for i in np.nonzero(copies.astype(bool) | is_stainless0)[0]],
                 context="FACES")
bm.to_mesh(bake_obj.data)
bm.free()
bake_obj.data.update()

# --- Bakes --------------------------------------------------------------------------------------------------------
scn.render.engine = "CYCLES"
scn.cycles.device = "CPU"
scn.cycles.samples = 1
scn.render.bake.margin = 0
scn.render.bake.use_selected_to_active = False


def set_output(build, imgs):
    """every slot: its surface from build(node_tree, output), its set's bake image active"""
    for s in SLOTS:
        nt = slot_mat[s].node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        build(nt, out)
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = imgs[set_of_slot[s]] if set_of_slot[s] < len(imgs) else dummy_img   # (no faces: the bake checks it)
        nt.nodes.active = t


dummy_img = bpy.data.images.new("bake_dummy", 4, 4, alpha=True, float_buffer=True)


def emit(nt, out, colour_socket_fn):
    em = nt.nodes.new("ShaderNodeEmission")
    colour_socket_fn(nt, em.inputs["Color"])
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])


def diffuse_surface(nt, out):
    nt.links.new(nt.nodes.new("ShaderNodeBsdfDiffuse").outputs[0], out.inputs["Surface"])


def geo(out_name):
    def f(nt, sock):
        g = nt.nodes.new("ShaderNodeNewGeometry")
        nt.links.new(g.outputs[out_name], sock)
    return f


def palette_uv(nt, sock):
    u = nt.nodes.new("ShaderNodeUVMap")
    u.uv_map = "PaletteUV"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    comb.inputs["Z"].default_value = 1.0   # coverage
    nt.links.new(u.outputs["UV"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], comb.inputs["X"])
    nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
    nt.links.new(comb.outputs["Vector"], sock)


def bake(kind, build, key, selected=False, **kw):
    imgs = [new_image("bake_%s_%s" % (key, n), size) for n, _, size in SETS]
    set_output(build, imgs)
    bpy.ops.object.select_all(action="DESELECT")
    if selected:
        for o in hp_bake:
            o.select_set(True)
    bake_obj.select_set(True)
    bpy.context.view_layer.objects.active = bake_obj
    bpy.ops.object.bake(type=kind, uv_layer="UVMap", target="IMAGE_TEXTURES", use_clear=True, margin=0,
                        use_selected_to_active=selected, cage_extrusion=CAGE if selected else 0.0,
                        max_ray_distance=RAY if selected else 0.0, **kw)
    p("baked %s %s" % (kind, key))
    return [pixels(i) for i in imgs]


CACHE = os.path.join(OUT, "bake_cache.npz")
CACHED_KEYS = (("cell", 3), ("pos", 3), ("nrm", 3), ("normal", 3), ("point", 1), ("ao", 1))
maps = {k: [None] * len(SETS) for k, _ in CACHED_KEYS}
if "cached" in args and os.path.exists(CACHE):
    z = np.load(CACHE)
    for s, (n, _, size) in enumerate(SETS):
        for key, ch in CACHED_KEYS:
            a = np.zeros((size, size, ch), np.float32)
            a[z["%s_ys" % n], z["%s_xs" % n]] = z["%s_%s" % (n, key)]
            maps[key][s] = a
    p("bakes from %s" % CACHE)
else:
    # LOD0's own data: palette cell (and coverage), position, shading normal
    for key, fn in (("cell", palette_uv), ("pos", geo("Position")), ("nrm", geo("Normal"))):
        maps[key] = bake("EMIT", (lambda f_: (lambda nt, out: emit(nt, out, f_)))(fn), key)
    # From the high-poly (its glass left out: it isn't baked from)
    hp_bake = [o for o in hp if o.name.split(".")[0] != "Glass"]
    for o in hp:
        if o not in hp_bake:
            o.hide_render = True
    for attr in ("visible_camera", "visible_diffuse", "visible_glossy", "visible_transmission", "visible_shadow",
                 "visible_volume_scatter"):
        setattr(bake_obj, attr, False)   # LOD0 sits on the high-poly's surface: it mustn't shade it
    l0.hide_render = True
    hp_mat = bpy.data.materials.new("hp_pointiness")
    hp_mat.use_nodes = True
    nt = hp_mat.node_tree
    nt.nodes.clear()
    emit(nt, nt.nodes.new("ShaderNodeOutputMaterial"), geo("Pointiness"))
    for o in hp_bake:
        o.data.materials.clear()
        o.data.materials.append(hp_mat)
    maps["normal"] = bake("NORMAL", diffuse_surface, "normal", selected=True, normal_space="TANGENT")
    maps["point"] = bake("EMIT", diffuse_surface, "point", selected=True)

    # Ambient occlusion by ray casts, not a Cycles AO bake: the source's panels are stacked (trim a few cm in front of
    # the paint, double shells) and an AO bake counts their backs as cover (whole body sides came out black). A ray
    # here passes through a face it meets from behind and through the glass. Against the whole LOD0, copies too.
    def nearest_source(known, iters):
        h, w = known.shape
        src = np.full((h, w), -1, np.int64)
        src[known] = np.flatnonzero(known)
        for _ in range(iters):
            new = src.copy()
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nb = np.roll(src, (dy, dx), (0, 1))
                take = (new < 0) & (nb >= 0)
                new[take] = nb[take]
            src = new
        return src

    bvh = BVHTree.FromObject(l0, bpy.context.evaluated_depsgraph_get())
    puv_f = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers["PaletteUV"].data.foreach_get("uv", puv_f)
    puv_f = puv_f.reshape(-1, 3, 2).mean(1)
    glass_cell = [c for c, r in CELL_ROLE.items() if r == "glass"][0]
    face_glass = (np.floor(puv_f[:, 1] * PALETTE_CELLS).astype(int) * PALETTE_CELLS
                  + np.floor(puv_f[:, 0] * PALETTE_CELLS).astype(int)) == glass_cell
    k_ = (np.arange(AO_RAYS) + 0.5) / AO_RAYS
    phi = 2 * np.pi * ((np.arange(AO_RAYS) * 0.618034) % 1.0)
    local = np.stack([np.sqrt(k_) * np.cos(phi), np.sqrt(k_) * np.sin(phi), np.sqrt(1 - k_)], 1)   # cosine-weighted
    rng = np.random.default_rng(7)
    for s, (n, _, size) in enumerate(SETS):
        cov = maps["cell"][s][:, :, 2] > 0.5
        grid = np.zeros_like(cov)
        grid[::AO_STEP, ::AO_STEP] = True
        grid &= cov
        gy, gx = np.nonzero(grid)
        gpos = maps["pos"][s][gy, gx, :3].astype(np.float64)
        gnrm = maps["nrm"][s][gy, gx, :3].astype(np.float64)
        gnrm /= np.linalg.norm(gnrm, axis=1, keepdims=True).clip(1e-9)
        helper = np.where(np.abs(gnrm[:, 2:3]) < 0.9, [[0, 0, 1]], [[1, 0, 0]])
        t1 = np.cross(gnrm, helper)
        t1 /= np.linalg.norm(t1, axis=1, keepdims=True)
        t2 = np.cross(gnrm, t1)
        spin = rng.uniform(0, 2 * np.pi, len(gpos))   # each texel's rays turned at random, so no banding
        cs, sn = np.cos(spin)[:, None], np.sin(spin)[:, None]
        a1, a2 = t1 * cs + t2 * sn, -t1 * sn + t2 * cs
        gao = np.empty(len(gpos))
        for i in range(len(gpos)):
            o_ = Vector(gpos[i] + gnrm[i] * 0.003)
            free = 0
            for lx, ly, lz in local:
                d = Vector(a1[i] * lx + a2[i] * ly + gnrm[i] * lz)
                start, left = o_, AO_DIST
                while True:
                    loc, hn, fi, dist = bvh.ray_cast(start, d, left)
                    if loc is None:
                        free += 1
                        break
                    if hn.dot(d) < 0 and not face_glass[fi]:   # a face met from the front: occluded
                        break
                    left -= dist + 0.001
                    if left <= 0:
                        free += 1
                        break
                    start = loc + d * 0.001
            gao[i] = free / AO_RAYS
        src = nearest_source(grid, AO_STEP * 2)
        ao_grid = np.zeros(cov.size)
        ao_grid[np.flatnonzero(grid)] = gao
        maps["ao"][s] = np.where(src >= 0, ao_grid[np.maximum(src, 0)], 1.0)[:, :, None]
        p("AO %s: %d texels x %d rays" % (n, len(gpos), AO_RAYS))
    save_kw = {}
    for s, (n, _, size) in enumerate(SETS):
        cy, cx = np.nonzero(maps["cell"][s][:, :, 2] > 0.5)
        save_kw["%s_ys" % n], save_kw["%s_xs" % n] = cy, cx
        for key, ch in CACHED_KEYS:
            save_kw["%s_%s" % (n, key)] = maps[key][s][cy, cx, :ch]
    os.makedirs(OUT, exist_ok=True)
    np.savez_compressed(CACHE, **save_kw)
    p("bakes cached to %s" % CACHE)


# --- Compose, set by set ------------------------------------------------------------------------------------------
def hash3(i):
    """(N, 3) int64 lattice points -> 0-1"""
    u = (i + (1 << 20)).astype(np.uint64)
    n = (u[:, 0] * np.uint64(0x9E3779B1)) ^ (u[:, 1] * np.uint64(0x85EBCA77)) ^ (u[:, 2] * np.uint64(0xC2B2AE3D))
    n ^= n >> np.uint64(15)
    n *= np.uint64(0x2C1B3C6D)
    n ^= n >> np.uint64(12)
    return (n & np.uint64(0xFFFFFF)).astype(np.float64) / float(0xFFFFFF)


def vnoise(q):
    i = np.floor(q).astype(np.int64)
    f = q - i
    u = f * f * (3 - 2 * f)
    out = np.zeros(len(q))
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
                out += w * hash3(i + np.array([dx, dy, dz]))
    return out


def fbm(q, octaves=4):
    tot, amp, norm = np.zeros(len(q)), 1.0, 0.0
    for k in range(octaves):
        tot += amp * vnoise(q * (2.0 ** k) + 17.3 * k)
        norm += amp
        amp *= 0.5
    return tot / norm


def masked_blur(img, mask, rounds):
    """4-neighbour average over masked texels only (an island never takes from the next: the margins are unmasked)"""
    m = mask.astype(np.float32)
    v = np.where(mask[..., None], img, 0).astype(np.float32)
    for _ in range(rounds):
        acc, w = v.copy(), m.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            acc += np.roll(v, (dy, dx), (0, 1))
            w += np.roll(m, (dy, dx), (0, 1))
        v = np.where(mask[..., None], acc / np.maximum(w, 1e-6)[..., None], 0)
    return np.where(mask[..., None], v, img)


names = list(ROLES)
paint_ref = None
os.makedirs(OUT, exist_ok=True)
for s, (set_name, _, size) in enumerate(SETS):
    cov = maps["cell"][s][:, :, 2] > 0.5
    ys, xs = np.nonzero(cov)
    N = len(ys)
    cellf = maps["cell"][s][ys, xs, :2]
    cell = (np.floor(cellf[:, 1] * PALETTE_CELLS).astype(int) * PALETTE_CELLS
            + np.floor(cellf[:, 0] * PALETTE_CELLS).astype(int))
    pos = maps["pos"][s][ys, xs, :3].astype(np.float64)
    nrm = maps["nrm"][s][ys, xs, :3].astype(np.float64)
    ao = np.clip(masked_blur(maps["ao"][s], cov, AO_BLUR)[ys, xs, 0].astype(np.float64), 0, 1)
    pt = maps["point"][s][ys, xs, 0].astype(np.float64)
    pt[pt <= 0.0] = 0.5   # no high-poly in reach: neutral
    nmap = maps["normal"][s][ys, xs, :3].astype(np.float64)
    # A baked normal tilted far off LOD0's own is a ray that hit the wrong surface (a part behind, or the inside of a
    # thin one), not detail: tangent-space z under ~0.4 (66 deg) fades to flat by ~0.7 (45 deg).
    trust = smoothstep(0.35, 0.7, nmap[:, 2] * 2 - 1)
    role_of_cell = {c: CELL_ROLE.get(c, DEFAULT_ROLE) for c in np.unique(cell).tolist()}
    role = np.array([names.index("lamp_amber" if r == "lamp" else r) for r in (role_of_cell[c] for c in cell.tolist())])
    lamp = np.array([role_of_cell[c] == "lamp" for c in cell.tolist()])
    role[lamp & (pos[:, 0] < 0)] = names.index("lamp_red")
    base = np.stack([srgb_to_lin(np.array(ROLES[n][0]) / 255.0) for n in names])[role]
    rough0 = np.array([ROLES[n][1] for n in names])[role]
    metal0 = np.array([ROLES[n][2] for n in names])[role]
    w_dirt = np.array([ROLES[n][3] for n in names])[role]
    w_dust = np.array([ROLES[n][4] for n in names])[role]
    is_paint = role == names.index("paint")
    painted = is_paint | (role == names.index("cream"))
    shiny = np.isin(role, [names.index(n) for n in ("stainless", "chrome", "steel")])
    glass = role == names.index("glass")
    shiny_full = np.zeros(cov.shape, bool)
    shiny_full[ys[shiny], xs[shiny]] = True
    nmap = np.where(shiny[:, None], masked_blur(maps["normal"][s][:, :, :3], shiny_full, SHINY_NORMAL_BLUR)[ys, xs],
                    nmap)
    trust = np.where(shiny, smoothstep(0.6, 0.85, nmap[:, 2] * 2 - 1) * SHINY_NORMAL, trust)

    n_big = fbm(pos * 2.5)
    n_mid = fbm(pos * 10.0)
    n_fine = fbm(pos * 40.0, 3)
    n_streak = fbm(pos * np.array([STREAK_FREQ, STREAK_FREQ, 1.2]), 3)
    nz = nrm[:, 2]
    zz = pos[:, 2]
    occl = 1 - ao
    up = np.clip((nz - 0.5) / 0.5, 0, 1)
    # the roof top: the rack a few cm above casts AO that read as a dark oval stain; little of it there
    occl = np.where((up > 0.7) & (zz > 1.9), occl * ROOF_AO, occl)
    edge = smoothstep(0.53, 0.62, pt)
    cav = smoothstep(0.47, 0.38, pt)
    low = smoothstep(1.0, 0.2, zz)
    wheel = np.zeros(N)
    for wx, wz in WHEELS:
        wheel = np.maximum(wheel, smoothstep(0.95, 0.45, np.hypot(pos[:, 0] - wx, zz - wz)))
    dirt = (np.clip(low * 0.75 + wheel * 0.45, 0, 1) * (0.55 + 0.6 * n_mid) + occl * np.where(shiny, SHINY_AO_DIRT, 0.35)
            + cav * 0.25)
    dirt = np.clip(dirt * (0.6 + 0.6 * n_big), 0, 1) * w_dirt
    up = np.clip((nz - 0.5) / 0.5, 0, 1)
    dust = up * (0.25 + 0.35 * n_big) * 0.35 * w_dust
    streak = np.clip((n_streak - 0.55) * 4, 0, 1) * (1 - np.abs(nz)) * smoothstep(0.4, 0.8, zz) * 0.35 * w_dirt
    wear = np.where(painted, edge * (0.35 + 0.65 * n_fine) * 0.55, 0.0)
    # Chips are all or nothing: a texel is paint (in the mask) or bare primer (out of it). Half-chipped texels kept the
    # stock red with the mask half off, which showed as red specks on a repaint. Lighter wear only scuffs the paint.
    chip = smoothstep(0.40, 0.48, wear)

    c = base * (0.94 + 0.12 * n_mid)[:, None]
    grey = c.mean(1, keepdims=True)
    fade = (up * 0.25 + 0.08)[:, None] * painted[:, None]
    c = c * (1 - fade) + (grey * 1.1 + 0.03) * fade                                      # sun-faded paint
    c = c * (1 + 0.25 * wear * (1 - chip))[:, None]                                        # scuffed edges
    c = c * (1 - chip[:, None]) + srgb_to_lin(np.array(PRIMER) / 255.0) * chip[:, None]    # chipped to primer
    c = np.where(shiny[:, None], c * (1 + 0.12 * edge)[:, None], c)                        # rubbed-bright metal edges
    rubber = role == names.index("rubber")
    el, cd = np.where(rubber, RUBBER_EDGE_LIGHT, EDGE_LIGHT), np.where(rubber, RUBBER_CAV_DARK, CAV_DARK)
    c *= np.clip(1 + el * edge - cd * cav, 0.2, 2.0)[:, None]                             # curvature
    c *= (1 - 0.45 * occl)[:, None]
    c = c * (1 - 0.85 * dirt[:, None]) + srgb_to_lin(np.array(DIRT) / 255.0) * 0.85 * dirt[:, None]
    c = c * (1 - dust[:, None]) + srgb_to_lin(np.array(DUST) / 255.0) * dust[:, None]
    c *= (1 - STREAK_DARK * streak)[:, None]
    c[glass] = base[glass]
    rough = rough0 + (n_fine - 0.5) * 0.06
    rough = rough * (1 - 0.9 * dirt) + 0.85 * 0.9 * dirt
    rough = rough * (1 - dust) + 0.75 * dust
    rough = np.clip(rough + wear * 0.15 + chip * 0.25 + cav * 0.08, 0.05, 1)
    metal = np.clip(metal0 * (1 - np.clip(dirt * 1.2, 0, 1) * np.where(shiny, SHINY_DIRT_METAL, 1.0)) * (1 - dust), 0, 1)
    ao_out = np.where(glass, 1.0, 0.25 + 0.75 * ao)
    # The mask covers the paint dirty or not (only the chips show primer): M_VehiclePaint keeps a texel's own
    # brightness, so grime on a repaint is darker paint, as on the pack's cars. PaintRef from the clean paint.
    mask = np.clip(is_paint * (1 - chip), 0, 1)
    clean = (mask > 0.5) & (dirt < 0.2) & (dust < 0.05)
    if set_name == "Body":
        paint_ref = float(np.median(c[clean].max(1))) if clean.any() else 0.5
    flatn = np.array([0.5, 0.5, 1.0])
    nm = nmap * trust[:, None] + flatn * (1 - trust[:, None])
    v = nm * 2 - 1
    v /= np.linalg.norm(v, axis=1, keepdims=True).clip(1e-6)
    nm = v * 0.5 + 0.5
    nm[glass] = flatn
    nm[:, 1] = 1 - nm[:, 1]   # DirectX
    info.setdefault("sets", {})[set_name] = {
        "size": size, "covered_px": int(N), "normal_flattened": round(float((trust < 0.5).mean()), 4),
        "ao_pct": [round(float(x), 3) for x in np.percentile(ao, [10, 50, 90])],
        "dirt_mean": round(float(dirt.mean()), 3), "mask_share": round(float((mask > 0.5).mean()), 4),
        "cells_without_role": sorted(c_ for c_ in role_of_cell if c_ not in CELL_ROLE)}
    p("%s composed: %s" % (set_name, info["sets"][set_name]))

    # Into images; every empty texel takes its nearest island's value (32 px out, then the mean)
    H = W = size
    stack = np.zeros((H * W, 10), np.float32)
    lin = ys * W + xs
    stack[lin, 0:3] = lin_to_srgb(c)
    stack[lin, 3] = ao_out
    stack[lin, 4] = rough
    stack[lin, 5] = metal
    stack[lin, 6:9] = nm
    stack[lin, 9] = mask
    src = np.full((H, W), -1, np.int64)
    src[cov] = lin
    for _ in range(32):
        new_src = src.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = np.roll(src, (dy, dx), (0, 1))
            take = (new_src < 0) & (nb >= 0)
            new_src[take] = nb[take]
        src = new_src
    flat = stack[lin].mean(0)
    out = np.where((src >= 0).ravel()[:, None], stack[np.maximum(src, 0).ravel()], flat[None, :]).reshape(H, W, 10)
    save(out[:, :, 0:3], "T_Jeepney_%s_D" % set_name, srgb=True)
    save(out[:, :, 3:6], "T_Jeepney_%s_ORM" % set_name)
    save(out[:, :, 6:9], "T_Jeepney_%s_N" % set_name)
    if set_name == "Body":
        m2 = out[:, :, 9].reshape(H // 2, 2, W // 2, 2).mean((1, 3))
        save(m2[:, :, None], "T_Jeepney_Body_PaintMask")
info["paint_ref"] = round(paint_ref, 4)
info["stock_paint_linear"] = [round(float(x), 4) for x in srgb_to_lin(np.array(ROLES["paint"][0]) / 255.0)]
p("PaintRef %.4f" % paint_ref)


# --- LOD0's lightmap UV; LOD1-3's UV0 from LOD0's faces of the same set, island by island ----------------------------
def lightmap(o):
    lm = o.data.uv_layers.new(name="LightMapUV")
    o.data.uv_layers.active = lm
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.006, area_weight=0.0, correct_aspect=True,
                             scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")


for o in [bake_obj] + hp:
    bpy.data.objects.remove(o, do_unlink=True)
me.uv_layers.remove(me.uv_layers["PaletteUV"])
lightmap(l0)
nl = len(me.loops)
uv0 = np.empty(nl * 2, np.float32)
me.uv_layers["UVMap"].data.foreach_get("uv", uv0)
uv0 = uv0.reshape(-1, 2)
lv = np.empty(nl, np.int32)
me.loops.foreach_get("vertex_index", lv)
co = np.empty(len(me.vertices) * 3, np.float32)
me.vertices.foreach_get("co", co)
co = co.reshape(-1, 3)
fslot = np.empty(nf0, np.int32)
me.polygons.foreach_get("material_index", fslot)
fset = np.array([set_of_slot[SLOTS[i]] for i in fslot])
par = list(range(nf0))


def find(a):
    while par[a] != a:
        par[a] = par[par[a]]
        a = par[a]
    return a


seen_corner = {}
q = np.round(uv0 * 1e6).astype(np.int64)
for l in range(nl):
    f = l // 3
    key = (int(fset[f]), int(lv[l]), int(q[l, 0]), int(q[l, 1]))
    if key in seen_corner:
        ra, rb = find(f), find(seen_corner[key])
        if ra != rb:
            par[ra] = rb
    else:
        seen_corner[key] = f
island = np.array([find(f) for f in range(nf0)])
tri_v = lv.reshape(-1, 3)
tri_uv = uv0.reshape(-1, 3, 2)


def tree_of(faces):
    vs, inv = np.unique(tri_v[faces], return_inverse=True)
    return BVHTree.FromPolygons([Vector(v) for v in co[vs]], inv.reshape(-1, 3).tolist()), faces


set_trees = {s: tree_of(np.nonzero(fset == s)[0]) for s in range(len(SETS) + 1) if (fset == s).any()}
all_tree = tree_of(np.arange(nf0))
island_trees = {}
info["lod_uv"] = {}
for name in sorted(lods_old):
    o = lods_old[name]
    om = o.data
    ouv = om.uv_layers[0]   # was the palette UV: becomes the texture UV
    ouv.name = "UVMap"
    # a face on a stainless pipe of LOD0 (its middle within 3 cm of one) goes to the Stainless slot
    if "Stainless" not in [m.name.split(".")[0] for m in om.materials]:
        om.materials.append(slot_mat["Stainless"])
    st_index = [m.name.split(".")[0] for m in om.materials].index("Stainless")
    moved = 0
    for poly in om.polygons:
        ctr = Vector(np.mean([om.vertices[v].co for v in poly.vertices], 0))
        _, _, k, dist = all_tree[0].find_nearest(ctr)
        if dist is not None and dist < 0.03 and is_stainless0[all_tree[1][k]] and poly.material_index != st_index:
            poly.material_index = st_index
            moved += 1
    vals = np.empty(len(om.loops) * 2, np.float32)
    clamped = degenerate = collapsed = 0
    for poly in om.polygons:
        s = set_of_slot[om.materials[poly.material_index].name.split(".")[0]]
        ctr = Vector(np.mean([om.vertices[v].co for v in poly.vertices], 0))
        t_, faces_ = set_trees[s]
        # the nearest LOD0 face facing the same way (not the stacked sheet just under it)
        hits = [h for h in t_.find_nearest_range(ctr, 0.05) if h[1].dot(poly.normal) > 0.5]
        k = min(hits, key=lambda h: h[3])[2] if hits else t_.find_nearest(ctr)[2]
        isl = int(island[faces_[k]])
        if isl not in island_trees:
            island_trees[isl] = tree_of(np.nonzero(island == isl)[0])
        tree, fs = island_trees[isl]

        def uv_at(point):
            loc, _, kk, dist = tree.find_nearest(point)
            g = fs[kk]
            a, b, cc = (Vector(co[v]) for v in tri_v[g])
            ua, ub, uc = (Vector((t[0], t[1], 0.0)) for t in tri_uv[g])
            uvp = barycentric_transform(loc, a, b, cc, ua, ub, uc)
            if not (math.isfinite(uvp.x) and math.isfinite(uvp.y)):   # a degenerate LOD0 triangle: its middle
                return (ua + ub + uc) / 3, dist, True
            return uvp, dist, False
        corners = []
        for li in poly.loop_indices:
            uvp, dist, deg = uv_at(om.vertices[om.loops[li].vertex_index].co)
            corners.append((li, uvp))
            degenerate += deg
            clamped += dist > 0.02
            worst_ = dist if len(corners) == 1 else max(worst_, dist)
        if worst_ > LOD_TOL:   # a corner off its island: the face would smear the next part's texture across itself
            uvp, _, _ = uv_at(ctr)   # one flat colour from its middle instead (it's at 7 m and further)
            corners = [(li, uvp) for li, _ in corners]
            collapsed += 1
        for li, uvp in corners:
            vals[2 * li], vals[2 * li + 1] = uvp.x, uvp.y
    ouv.data.foreach_set("uv", vals)
    info["lod_uv"][name] = {"faces": len(om.polygons), "to_stainless": moved,
                            "corners_over_2cm_from_their_island": int(clamped),
                            "corners_on_degenerate": int(degenerate), "faces_flat": int(collapsed)}
    p("%s: UV0 from LOD0, %d corners more than 2 cm off their island, %d on degenerate triangles, %d faces flat" % (
        name, clamped, degenerate, collapsed))
for o in [l0] + [lods_old[k] for k in sorted(lods_old)]:
    o.data.uv_layers.active = o.data.uv_layers["UVMap"]
    o.data.uv_layers["UVMap"].active_render = True
    info.setdefault("uv_layers", {})[o.name] = [u.name for u in o.data.uv_layers]
for a in ("uv_set", "uv_instance"):
    if a in me.attributes:
        me.attributes.remove(me.attributes[a])

# --- Export: the LOD group, as jeepney_clean_bl.py writes it ------------------------------------------------------
group = bpy.data.objects.new("SM_Jeepney", None)
group["fbx_type"] = "LodGroup"
scn.collection.objects.link(group)
lods = [l0] + [lods_old["SM_Jeepney_LOD%d" % i] for i in (1, 2, 3)]
for o in lods:   # the FBX lists a group's children in the order they were linked, and UE numbers the LODs by it
    for col in list(o.users_collection):
        col.objects.unlink(o)
for i, o in enumerate(lods):
    scn.collection.objects.link(o)
    o.name = o.data.name = "SM_Jeepney_LOD%d" % i
    o.parent = group
bpy.ops.object.select_all(action="DESELECT")
group.select_set(True)
for o in lods:
    o.select_set(True)
fbx = os.path.join(OUT, "SM_Jeepney_Textured.fbx")
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={"EMPTY", "MESH"}, mesh_smooth_type="OFF",
                         use_mesh_modifiers=False, add_leaf_bones=False, bake_anim=False, use_tspace=False,
                         apply_scale_options="FBX_SCALE_NONE", path_mode="STRIP", embed_textures=False)
info["lod_tris"] = [sum(len(f.vertices) - 2 for f in o.data.polygons) for o in lods]
p("wrote %s, LODs %s" % (fbx, info["lod_tris"]))

# --- Previews: the diffuse on LOD0 and LOD1 -------------------------------------------------------------------------
if "render" in args:
    os.makedirs(PREVIEW, exist_ok=True)
    dimgs = [bpy.data.images.load(os.path.join(OUT, "T_Jeepney_%s_D.png" % n)) for n, _, _ in SETS]
    for s in SLOTS:
        nt = slot_mat[s].node_tree
        nt.nodes.clear()
        o_ = nt.nodes.new("ShaderNodeOutputMaterial")
        b_ = nt.nodes.new("ShaderNodeBsdfPrincipled")
        if set_of_slot[s] >= len(dimgs):   # the stainless pipes: plain metal
            b_.inputs["Base Color"].default_value = (0.6, 0.6, 0.6, 1)
            nt.links.new(b_.outputs["BSDF"], o_.inputs["Surface"])
            continue
        t_ = nt.nodes.new("ShaderNodeTexImage")
        t_.image = dimgs[set_of_slot[s]]
        nt.links.new(t_.outputs["Color"], b_.inputs["Base Color"])
        nt.links.new(b_.outputs["BSDF"], o_.inputs["Surface"])
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scn.collection.objects.link(cam)
    scn.camera = cam
    cam.data.angle = math.radians(40)
    scn.render.engine = "BLENDER_WORKBENCH"
    sh = scn.display.shading
    sh.light, sh.color_type = "STUDIO", "TEXTURE"
    sh.show_backface_culling = True
    scn.display.render_aa = "8"
    scn.view_settings.view_transform = "Standard"
    scn.render.resolution_x, scn.render.resolution_y = 1400, 900
    for li, o in enumerate(lods[:2]):
        for o2 in lods:
            o2.hide_render = o2 is not o
        for name, yaw, pitch, dist in (("front34", 35, 12, 9.5), ("rear34", 215, 12, 9.5), ("right", -90, 3, 9.0),
                                       ("wheel", -60, 5, 3.2)):
            if li and name == "wheel":
                continue
            y, pt_ = math.radians(yaw), math.radians(pitch)
            d = Vector((math.cos(y) * math.cos(pt_), math.sin(y) * math.cos(pt_), math.sin(pt_)))
            ctr = Vector((2.0, -0.9, 0.5)) if name == "wheel" else Vector((0, 0, 1.0))
            cam.location = ctr + d * dist
            cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
            scn.render.filepath = os.path.join(PREVIEW, "tex_lod%d_%s.png" % (li, name))
            bpy.ops.render.render(write_still=True)
    p("rendered tex_*.png")

with open(os.path.join(OUT, "jeepney_tex.json"), "w") as f:
    json.dump({"roles": ROLES, "cell_role": CELL_ROLE, "sets": [[n, list(sl), sz] for n, sl, sz in SETS],
               "paint_ref": info["paint_ref"], "stock_paint_linear": info["stock_paint_linear"], "info": info}, f,
              indent=1)
p("wrote jeepney_tex.json")
