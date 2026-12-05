"""Generic stage 2: fresh UVs on the chosen low, bake colour / normal / roughness / metallic / AO from the high,
pack ORM, export FBX + textures for UE (collision and lower LODs are made in UE).
args: -- <work.blend> <low_obj_name> <out_dir> <asset_name e.g. SM_GasStove> <tex_base e.g. T_GasStove> <res> <extrusion_m> <max_ray_m>"""
import bpy, sys, os, time, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
blend, low_name, out, asset, texb, res, ext, ray = a[0], a[1], a[2], a[3], a[4], int(a[5]), float(a[6]), float(a[7])
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
hi = bpy.data.objects["Prop_High"]; lo = bpy.data.objects[low_name]
for o in list(bpy.data.objects):
    if o not in (hi, lo): bpy.data.objects.remove(o, do_unlink=True)
lo.name = asset; lo.data.name = asset

def activate(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o

activate(lo)
while lo.data.uv_layers: lo.data.uv_layers.remove(lo.data.uv_layers[0])
lo.data.uv_layers.new(name="UVMap")
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.003, area_weight=0.0)
bpy.ops.uv.pack_islands(margin=0.003, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.object.shade_smooth()
try:
    lo.data.use_auto_smooth = True; lo.data.auto_smooth_angle = 1.05   # hard-surface: keep sharp edges sharp
except Exception:
    pass

lo.data.materials.clear()
mat = bpy.data.materials.new("M_" + asset[3:]); mat.use_nodes = True; lo.data.materials.append(mat)
nt = mat.node_tree; bsdf = nt.nodes["Principled BSDF"]
def img(name, color):
    im = bpy.data.images.new(name, res, res, alpha=False); im.colorspace_settings.name = 'sRGB' if color else 'Non-Color'
    n = nt.nodes.new("ShaderNodeTexImage"); n.image = im; return n, im
n_bc, im_bc = img(texb + "_D", True); n_n, im_n = img(texb + "_N", False)
n_r, im_r = img("bake_rough", False); n_m, im_m = img("bake_metal", False); n_ao, im_ao = img("bake_ao", False)

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
bk = sc.render.bake
bk.use_selected_to_active = True; bk.use_cage = False; bk.cage_extrusion = ext; bk.max_ray_distance = ray; bk.margin = 8
hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo

def bake(node, kind, samples, **kw):
    for n in nt.nodes: n.select = False
    node.select = True; nt.nodes.active = node; sc.cycles.samples = samples
    t0 = time.time(); bpy.ops.object.bake(type=kind, **kw); print(f"BAKED {node.image.name} {kind} {time.time()-t0:.0f}s")

bake(n_r, 'ROUGHNESS', 1)
bk.normal_space = 'TANGENT'; bake(n_n, 'NORMAL', 1)
bake(n_ao, 'AO', 32)
# colour and metallic: route whatever feeds the high's BSDF input through emission and bake EMIT.
# (A DIFFUSE colour bake scales base colour by (1 - metallic), which turns bare steel black.)
def emit_from(input_name):
    for m in hi.data.materials:
        hn = m.node_tree; out_node = next(n for n in hn.nodes if n.type == 'OUTPUT_MATERIAL')
        b = next(n for n in hn.nodes if n.type == 'BSDF_PRINCIPLED')
        em = next((n for n in hn.nodes if n.name == "BakeEmit"), None) or hn.nodes.new("ShaderNodeEmission")
        em.name = "BakeEmit"
        for l in list(em.inputs["Color"].links): hn.links.remove(l)
        s = b.inputs[input_name]
        if s.links: hn.links.new(s.links[0].from_socket, em.inputs["Color"])
        else:
            v = s.default_value; em.inputs["Color"].default_value = tuple(v) if hasattr(v, "__len__") else (v, v, v, 1)
        hn.links.new(em.outputs["Emission"], out_node.inputs["Surface"])
emit_from("Base Color"); bake(n_bc, 'EMIT', 1)
emit_from("Metallic"); bake(n_m, 'EMIT', 1)

def arr(im): return np.array(im.pixels[:], dtype=np.float32).reshape(-1, 4)
n = arr(im_n); n[:, 1] = 1.0 - n[:, 1]; im_n.pixels = n.ravel()
orm = bpy.data.images.new(texb + "_ORM", res, res, alpha=False); orm.colorspace_settings.name = 'Non-Color'
o = np.ones((res * res, 4), dtype=np.float32)
o[:, 0] = arr(im_ao)[:, 0]; o[:, 1] = arr(im_r)[:, 0]; o[:, 2] = arr(im_m)[:, 0]
orm.pixels = o.ravel()
print("METAL mean %.3f max %.3f | ROUGH mean %.3f" % (o[:, 2].mean(), o[:, 2].max(), o[:, 1].mean()))
for im in (im_bc, im_n, orm):
    im.filepath_raw = os.path.join(out, im.name + ".png"); im.file_format = 'PNG'; im.save(); print("SAVED", im.filepath_raw)

nt.links.new(n_bc.outputs["Color"], bsdf.inputs["Base Color"])
nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(n_n.outputs["Color"], nm.inputs["Color"])
nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
n_bc.image = bpy.data.images.load(os.path.join(out, texb + "_D.png"))
n_n.image = bpy.data.images.load(os.path.join(out, texb + "_N.png")); n_n.image.colorspace_settings.name = 'Non-Color'
for im in (im_r, im_ao, im_m): bpy.data.images.remove(im)

bpy.data.objects.remove(hi, do_unlink=True)
print("MESH", lo.name, "tris", sum(len(p.vertices) - 2 for p in lo.data.polygons), "dims", tuple(round(d, 3) for d in lo.dimensions))
activate(lo)
bpy.ops.export_scene.fbx(filepath=os.path.join(out, asset + ".fbx"), use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
                         mesh_smooth_type='FACE', path_mode='STRIP', add_leaf_bones=False, use_tspace=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, asset + ".blend"))
print("DONE")
