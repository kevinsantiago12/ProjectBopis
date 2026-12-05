"""Stage 2: UV the 16k low, bake from the high, build LODs + UCX collision, export for UE.
args: -- <work_blend> <out_dir> <tex_res>"""
import bpy, bmesh, sys, os, time, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
work_blend, out, res = a[0], a[1], int(a[2])
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=work_blend)
sc = bpy.context.scene
hi = bpy.data.objects["Walis_High"]
lo = bpy.data.objects["Walis_16000"]
for o in list(bpy.data.objects):
    if o not in (hi, lo): bpy.data.objects.remove(o, do_unlink=True)
lo.name = "SM_WalisTingTing"; lo.data.name = "SM_WalisTingTing"

def activate(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o

# metallic: is there any?
for im in bpy.data.images:
    if "metallic" in im.name.lower():
        px = np.array(im.pixels[:], dtype=np.float32)[0::4]
        print("METALLIC mean", round(float(px.mean()), 4), "max", round(float(px.max()), 4))

# --- fresh UVs on the low ---------------------------------------------------
activate(lo)
while lo.data.uv_layers: lo.data.uv_layers.remove(lo.data.uv_layers[0])
lo.data.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.002, area_weight=0.0)
bpy.ops.uv.pack_islands(margin=0.002, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.shade_smooth()

# --- low material with bake targets ----------------------------------------
lo.data.materials.clear()
mat = bpy.data.materials.new("M_WalisTingTing"); mat.use_nodes = True; lo.data.materials.append(mat)
nt = mat.node_tree; bsdf = nt.nodes["Principled BSDF"]
def img(name, color):
    im = bpy.data.images.new(name, res, res, alpha=False, float_buffer=False)
    im.colorspace_settings.name = 'sRGB' if color else 'Non-Color'
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = im; return n, im
n_bc, im_bc = img("T_WalisTingTing_BaseColor", True)
n_n, im_n = img("T_WalisTingTing_Normal", False)
n_r, im_r = img("bake_rough", False)
n_ao, im_ao = img("bake_ao", False)

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
bk = sc.render.bake
bk.use_selected_to_active = True; bk.use_cage = False
bk.cage_extrusion = 0.004; bk.max_ray_distance = 0.012; bk.margin = 8
hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo

def bake(node, kind, samples, **kw):
    for n in nt.nodes: n.select = False
    node.select = True; nt.nodes.active = node
    sc.cycles.samples = samples
    t0 = time.time(); bpy.ops.object.bake(type=kind, **kw)
    print(f"BAKED {node.image.name} {kind} {time.time()-t0:.0f}s")

bk.use_pass_direct = False; bk.use_pass_indirect = False; bk.use_pass_color = True
bake(n_bc, 'DIFFUSE', 1, pass_filter={'COLOR'})
bake(n_r, 'ROUGHNESS', 1)
bk.normal_space = 'TANGENT'
bake(n_n, 'NORMAL', 1)
bake(n_ao, 'AO', 32)

# --- post: DirectX normal (flip G) for UE, pack ORM ------------------------
def arr(im): return np.array(im.pixels[:], dtype=np.float32).reshape(-1, 4)
n = arr(im_n); n[:, 1] = 1.0 - n[:, 1]; im_n.pixels = n.ravel()
orm = bpy.data.images.new("T_WalisTingTing_ORM", res, res, alpha=False)
orm.colorspace_settings.name = 'Non-Color'
o = np.ones((res * res, 4), dtype=np.float32)
o[:, 0] = arr(im_ao)[:, 0]; o[:, 1] = arr(im_r)[:, 0]; o[:, 2] = 0.0
orm.pixels = o.ravel()
for im in (im_bc, im_n, orm):
    im.filepath_raw = os.path.join(out, im.name + ".png"); im.file_format = 'PNG'; im.save()
    print("SAVED", im.filepath_raw)

# wire the low material so UE builds a sensible one on import
nt.links.new(n_bc.outputs["Color"], bsdf.inputs["Base Color"])
nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(n_n.outputs["Color"], nm.inputs["Color"])
nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
bsdf.inputs["Metallic"].default_value = 0.0
n_bc.image = bpy.data.images.load(os.path.join(out, "T_WalisTingTing_BaseColor.png"))
n_n.image = bpy.data.images.load(os.path.join(out, "T_WalisTingTing_Normal.png"))
n_n.image.colorspace_settings.name = 'Non-Color'
for im in (im_r, im_ao): bpy.data.images.remove(im)

# --- hide the high, build LODs and collision -------------------------------
bpy.data.objects.remove(hi, do_unlink=True)
def lod(src, target, name):
    c = src.copy(); c.data = src.data.copy(); c.name = name; bpy.context.collection.objects.link(c)
    m = c.modifiers.new("D", 'DECIMATE'); m.ratio = target / sum(len(p.vertices) - 2 for p in c.data.polygons)
    activate(c); bpy.ops.object.modifier_apply(modifier="D"); return c
lod1 = lod(lo, 8000, "SM_WalisTingTing_LOD1")
lod2 = lod(lod1, 3000, "SM_WalisTingTing_LOD2")

bm = bmesh.new(); bm.from_mesh(lo.data)
hull = bmesh.ops.convex_hull(bm, input=bm.verts)
bmesh.ops.delete(bm, geom=[g for g in hull["geom_interior"] + hull["geom_unused"] if isinstance(g, bmesh.types.BMVert)], context='VERTS')
cm = bpy.data.meshes.new("UCX_SM_WalisTingTing"); bm.to_mesh(cm); bm.free()
ucx = bpy.data.objects.new("UCX_SM_WalisTingTing", cm); bpy.context.collection.objects.link(ucx)
m = ucx.modifiers.new("D", 'DECIMATE'); m.ratio = min(1.0, 60 / max(1, len(cm.polygons)))
activate(ucx); bpy.ops.object.modifier_apply(modifier="D")
ucx.data.materials.clear()

for ob in (lo, lod1, lod2, ucx):
    print("MESH", ob.name, "tris", sum(len(p.vertices) - 2 for p in ob.data.polygons),
          "dims", tuple(round(d, 3) for d in ob.dimensions))

def export(objs, fname):
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objs: ob.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(out, fname), use_selection=True,
                             apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE',
                             path_mode='STRIP', add_leaf_bones=False, use_tspace=True)
    print("EXPORTED", fname)
export([lo, ucx], "SM_WalisTingTing.fbx")
export([lod1], "SM_WalisTingTing_LOD1.fbx")
export([lod2], "SM_WalisTingTing_LOD2.fbx")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "SM_WalisTingTing.blend"))
print("DONE")
