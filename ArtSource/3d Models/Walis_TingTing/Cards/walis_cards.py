"""Card broom: capture radial slices of the high-poly walis into an atlas (colour+alpha, normal, AO),
then build silhouette-trimmed cross cards through the axis, UV'd to the atlas. Export FBX + textures.
args: -- <oriented_high_blend> <out_dir> <tripo_roughness_jpg> [cards] [atlas]"""
import bpy, bmesh, sys, os, glob, math, numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
high_blend, out, rough_src = a[0], a[1], a[2]
CARDS = int(a[3]) if len(a) > 3 else 6
ATLAS = int(a[4]) if len(a) > 4 else 2048
os.makedirs(out, exist_ok=True)
tmp = os.path.join(out, "_capture"); os.makedirs(tmp, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=high_blend)
sc = bpy.context.scene
hi = bpy.data.objects["Walis_High"]
sc.view_layers[0].update()

# ---- broom extents --------------------------------------------------------
me = hi.data
co = np.empty(len(me.vertices) * 3, dtype=np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
R = float(np.sqrt(co[:, 0] ** 2 + co[:, 1] ** 2).max())
ZMIN, ZMAX = float(co[:, 2].min()), float(co[:, 2].max())
PAD = 0.01
W = 2 * R + 2 * PAD                      # card width (full diameter)
H = (ZMAX - ZMIN) + 2 * PAD              # captured height
Z0 = ZMIN - PAD
RES_Y = ATLAS
RES_X = int(round(RES_Y * W / H))
STRIP = ATLAS // CARDS
SLAB = R * math.sin(math.pi / (2 * CARDS)) + 0.004   # half-thickness: every stick lands in a slab
print(f"R {R:.4f} H {H:.4f} W {W:.4f} render {RES_X}x{RES_Y} strip {STRIP} slab +-{SLAB:.4f}")

# ---- render setup: passes to EXR via compositor ---------------------------
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 32; sc.cycles.use_denoising = False
sc.render.film_transparent = True
sc.render.resolution_x, sc.render.resolution_y = RES_X, RES_Y
sc.render.resolution_percentage = 100
vl = sc.view_layers[0]
vl.use_pass_normal = True; vl.use_pass_diffuse_color = True; vl.use_pass_ambient_occlusion = True
if sc.world is None: sc.world = bpy.data.worlds.new("W")
sc.world.light_settings.distance = 0.04
sc.use_nodes = True
nt = sc.node_tree; nt.nodes.clear()
rl = nt.nodes.new("CompositorNodeRLayers")
comp = nt.nodes.new("CompositorNodeComposite"); nt.links.new(rl.outputs["Image"], comp.inputs["Image"])
fo = nt.nodes.new("CompositorNodeOutputFile"); fo.base_path = tmp
fo.format.file_format = 'OPEN_EXR'; fo.format.color_depth = '32'; fo.format.color_mode = 'RGBA'
fo.file_slots.clear()
for slot, sock in (("img_", "Image"), ("diff_", "DiffCol"), ("nrm_", "Normal"), ("ao_", "AO")):
    fo.file_slots.new(slot); nt.links.new(rl.outputs[sock], fo.inputs[slot])

cam = bpy.data.objects.new("Cap", bpy.data.cameras.new("Cap")); sc.collection.objects.link(cam)
cam.data.type = 'ORTHO'; cam.data.sensor_fit = 'VERTICAL'; cam.data.ortho_scale = H
sc.camera = cam
D = 1.0

def load(path):
    im = bpy.data.images.load(path)
    px = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
    bpy.data.images.remove(im); return px

def resample_x(arr, new_w):
    h, w, c = arr.shape
    xs = (np.arange(new_w) + 0.5) * w / new_w - 0.5
    x0 = np.clip(np.floor(xs).astype(int), 0, w - 1); x1 = np.clip(x0 + 1, 0, w - 1)
    f = (xs - x0)[None, :, None]
    return arr[:, x0] * (1 - f) + arr[:, x1] * f

atlas_c = np.zeros((ATLAS, ATLAS, 4), np.float32)   # linear albedo + alpha
atlas_n = np.zeros((ATLAS, ATLAS, 3), np.float32)   # tangent-space normal (-1..1)
atlas_n[..., 2] = 1
atlas_ao = np.ones((ATLAS, ATLAS), np.float32)
cards = []
for i in range(CARDS):
    th = math.pi * i / CARDS
    n = Vector((math.cos(th), math.sin(th), 0)); t = Vector((-math.sin(th), math.cos(th), 0))
    cam.location = Vector((0, 0, Z0 + H / 2)) + n * D
    cam.rotation_euler = (-n).to_track_quat('-Z', 'Y').to_euler()
    cam.data.clip_start = D - SLAB; cam.data.clip_end = D + SLAB
    for f in glob.glob(os.path.join(tmp, "*.exr")): os.remove(f)
    bpy.ops.render.render(write_still=False)
    img = load(glob.glob(os.path.join(tmp, "img_*.exr"))[0])
    dif = load(glob.glob(os.path.join(tmp, "diff_*.exr"))[0])
    nrm = load(glob.glob(os.path.join(tmp, "nrm_*.exr"))[0])
    ao = load(glob.glob(os.path.join(tmp, "ao_*.exr"))[0])
    alpha = img[..., 3]
    nw = nrm[..., :3]
    ts = np.stack([nw @ np.array(t), nw[..., 2], nw @ np.array(n)], -1)
    ts /= np.maximum(np.linalg.norm(ts, axis=-1, keepdims=True), 1e-6)
    # unpremultiply nothing needed: passes are per-sample averages; weight by alpha
    safe = np.maximum(alpha, 1e-4)[..., None]
    col = np.concatenate([dif[..., :3] / safe * (alpha[..., None] > 0), alpha[..., None]], -1)
    aov = ao[..., :1] / safe
    stack = np.concatenate([col, ts, aov], -1)
    stack = resample_x(stack, STRIP)
    x0 = i * STRIP
    atlas_c[:, x0:x0 + STRIP] = stack[..., :4]
    atlas_n[:, x0:x0 + STRIP] = stack[..., 4:7]
    atlas_ao[:, x0:x0 + STRIP] = np.clip(stack[..., 7], 0, 1)
    cards.append((t, n, x0))
    print(f"CARD {i} theta {math.degrees(th):.0f} coverage {(alpha > 0.5).mean():.3f}")

# ---- dilate colour/normal/AO into the transparent texels (no halos on mips) ---
mask = atlas_c[..., 3] > 0.5
def dilate(arr, mask, iters=24):
    arr = arr.copy(); m = mask.copy()
    for _ in range(iters):
        s = np.zeros_like(arr); cnt = np.zeros(m.shape, np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            mm = np.roll(m, (dy, dx), (0, 1)); s += np.roll(arr, (dy, dx), (0, 1)) * mm[..., None]; cnt += mm
        fill = (~m) & (cnt > 0)
        arr[fill] = s[fill] / cnt[fill][:, None]; m |= fill
        if m.all(): break
    return arr
rgb = dilate(atlas_c[..., :3], mask)
nn = dilate(atlas_n, mask); nn /= np.maximum(np.linalg.norm(nn, axis=-1, keepdims=True), 1e-6)
aoo = dilate(atlas_ao[..., None], mask)[..., 0]

def to_srgb(x):
    x = np.clip(x, 0, 1); return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)

# roughness: Tripo's map averaged (a broom is one material)
rim = bpy.data.images.load(rough_src); rim.scale(256, 256)
rough = float(np.array(rim.pixels[:], np.float32)[0::4].mean()); bpy.data.images.remove(rim)
print("ROUGHNESS", round(rough, 3))

def save(name, rgba, color):
    im = bpy.data.images.new(name, ATLAS, ATLAS, alpha=True)
    im.colorspace_settings.name = 'sRGB' if color else 'Non-Color'
    im.pixels = rgba.astype(np.float32).ravel()
    im.filepath_raw = os.path.join(out, name + ".png"); im.file_format = 'PNG'
    im.alpha_mode = 'STRAIGHT'; im.save(); print("SAVED", im.filepath_raw); return im
bc = np.concatenate([to_srgb(rgb), atlas_c[..., 3:4]], -1)
save("T_WalisTingTing_Cards_BaseColor", bc, True)
nrm_png = np.concatenate([nn * 0.5 + 0.5, np.ones((ATLAS, ATLAS, 1), np.float32)], -1)
nrm_png[..., 1] = 1 - nrm_png[..., 1]          # DirectX green for UE
save("T_WalisTingTing_Cards_Normal", nrm_png, False)
orm = np.stack([aoo, np.full_like(aoo, rough), np.zeros_like(aoo), np.ones_like(aoo)], -1)
save("T_WalisTingTing_Cards_ORM", orm, False)

# ---- card mesh, trimmed to each slice's silhouette -------------------------
bpy.data.objects.remove(hi, do_unlink=True)
BANDS = 10
bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
alpha_atlas = atlas_c[..., 3]
for (t, n, x0) in cards:
    al = alpha_atlas[:, x0:x0 + STRIP] > 0.05
    rows = np.where(al.any(1))[0]
    r0, r1 = max(rows.min() - 3, 0), min(rows.max() + 3, ATLAS - 1)
    edges = np.linspace(r0, r1 + 1, BANDS + 1).astype(int)
    ext = []
    for b in range(BANDS):
        cols = np.where(al[edges[b]:edges[b + 1]].any(0))[0]
        ext.append((cols.min(), cols.max()) if len(cols) else None)
    verts = []
    for k in range(BANDS + 1):
        nb = [ext[j] for j in (k - 1, k) if 0 <= j < BANDS and ext[j]]
        c0 = max(min(e[0] for e in nb) - 3, 0) if nb else STRIP // 2 - 2
        c1 = min(max(e[1] for e in nb) + 4, STRIP) if nb else STRIP // 2 + 2
        v = edges[k] / ATLAS; z = Z0 + v * H
        row = []
        for c in (c0, c1):
            x = (c / STRIP - 0.5) * W
            p = t * x; row.append((bm.verts.new((p.x, p.y, z)), ((x0 + c) / ATLAS, v)))
        verts.append(row)
    for k in range(BANDS):
        (a0, ua0), (a1, ua1) = verts[k]; (b0, ub0), (b1, ub1) = verts[k + 1]
        f = bm.faces.new((a0, a1, b1, b0))
        for loop, uv in zip(f.loops, (ua0, ua1, ub1, ub0)): loop[uvl].uv = uv
# ---- cap over the cut end of the handle (hides the star where the cards cross) ----
tops, halfw = [], []
for (t, n, x0) in cards:
    al = alpha_atlas[:, x0:x0 + STRIP] > 0.5
    tops.append(np.where(al.any(1))[0].max())
cap_row = int(min(tops)) - 4
for (t, n, x0) in cards:
    cols = np.where(alpha_atlas[cap_row, x0:x0 + STRIP] > 0.5)[0]
    if len(cols): halfw.append((cols.max() - cols.min() + 1) / 2 / STRIP * W)
r_cap = float(np.median(halfw)) * 1.02
z_cap = Z0 + cap_row / ATLAS * H
# UV patch: solid stick texture just below the cap on card 0
x0 = cards[0][2]
band = alpha_atlas[cap_row - int(0.05 / H * ATLAS):cap_row - int(0.01 / H * ATLAS), x0:x0 + STRIP]
solid = np.where((band > 0.9).all(0))[0]
uc = (x0 + np.median(solid)) / ATLAS
du = max(2, (solid.max() - solid.min()) / 2 * 0.8) / ATLAS
vb0 = (cap_row - int(0.05 / H * ATLAS)) / ATLAS; vb1 = (cap_row - int(0.01 / H * ATLAS)) / ATLAS
vm, dv = (vb0 + vb1) / 2, (vb1 - vb0) / 2
ring = []
for k in range(8):
    ph = 2 * math.pi * k / 8
    ring.append((bm.verts.new((r_cap * math.cos(ph), r_cap * math.sin(ph), z_cap)),
                 (uc + du * math.cos(ph), vm + dv * math.sin(ph))))
f = bm.faces.new([v for v, _ in ring])
for loop, (_, uv) in zip(f.loops, ring): loop[uvl].uv = uv
print(f"CAP z {z_cap:.4f} r {r_cap:.4f}")
bmesh.ops.triangulate(bm, faces=bm.faces)
mesh = bpy.data.meshes.new("SM_WalisTingTing_Cards"); bm.to_mesh(mesh); bm.free()
ob = bpy.data.objects.new("SM_WalisTingTing_Cards", mesh); sc.collection.objects.link(ob)

mat = bpy.data.materials.new("M_WalisTingTing_Cards"); mat.use_nodes = True
mat.blend_method = 'CLIP'; mat.alpha_threshold = 0.5; mat.use_backface_culling = False
mn = mat.node_tree; bsdf = mn.nodes["Principled BSDF"]
tbc = mn.nodes.new("ShaderNodeTexImage"); tbc.image = bpy.data.images.load(os.path.join(out, "T_WalisTingTing_Cards_BaseColor.png"))
tn = mn.nodes.new("ShaderNodeTexImage"); tn.image = bpy.data.images.load(os.path.join(out, "T_WalisTingTing_Cards_Normal.png"))
tn.image.colorspace_settings.name = 'Non-Color'
mn.links.new(tbc.outputs["Color"], bsdf.inputs["Base Color"]); mn.links.new(tbc.outputs["Alpha"], bsdf.inputs["Alpha"])
nmn = mn.nodes.new("ShaderNodeNormalMap"); mn.links.new(tn.outputs["Color"], nmn.inputs["Color"])
mn.links.new(nmn.outputs["Normal"], bsdf.inputs["Normal"])
bsdf.inputs["Roughness"].default_value = rough; bsdf.inputs["Metallic"].default_value = 0
ob.data.materials.append(mat)

# collision: convex hull of the card silhouette
bm = bmesh.new(); bm.from_mesh(mesh)
h = bmesh.ops.convex_hull(bm, input=bm.verts)
bmesh.ops.delete(bm, geom=[g for g in h["geom_interior"] + h["geom_unused"] if isinstance(g, bmesh.types.BMVert)], context='VERTS')
cm = bpy.data.meshes.new("UCX_SM_WalisTingTing_Cards"); bm.to_mesh(cm); bm.free()
ucx = bpy.data.objects.new("UCX_SM_WalisTingTing_Cards", cm); sc.collection.objects.link(ucx)

for o in (ob, ucx):
    print("MESH", o.name, "tris", sum(len(p.vertices) - 2 for p in o.data.polygons), "dims", tuple(round(d, 3) for d in o.dimensions))
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); ucx.select_set(True)
bpy.context.view_layer.objects.active = ob
bpy.ops.export_scene.fbx(filepath=os.path.join(out, "SM_WalisTingTing_Cards.fbx"), use_selection=True,
                         apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE', path_mode='STRIP',
                         add_leaf_bones=False, use_tspace=True)
for f in glob.glob(os.path.join(tmp, "*")): os.remove(f)
os.rmdir(tmp)
cam.data.clip_start = 0.01; cam.data.clip_end = 100
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "SM_WalisTingTing_Cards.blend"))
print("DONE")
