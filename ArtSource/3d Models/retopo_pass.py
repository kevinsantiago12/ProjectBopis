"""Game-ready pass for any Tripo *retopologized* model (Tools/AssetGen/Tripo.ps1 lowpoly; already low-poly with its own UVs and
baked maps, so no reduce/bake from a high-poly). Generalised from GasStove/Retopo/stove_retopo.py.
  - scale so one axis measures SIZE metres (x, y or z), origin at the base centre, keep Tripo's UVs
  - colour to RES, normal flipped to DirectX (Tripo bakes OpenGL), AO baked on the mesh itself and packed with Tripo's
    roughness and metallic into ORM
  - writes <out>/T_<Name>_D/_N/_ORM.png, SM_<Name>.fbx and SM_<Name>.blend, ready for Tools/AssetGen/props_import_tripo_ue.py
  - optional yaw (degrees about Z) turns it first, so a front Tripo put on +X can face -Y like the other props (-90)
Run: blender --background --factory-startup --python retopo_pass.py -- <tripo.fbx> <out_dir> <Name> <x|y|z> <size m> [res] [yaw]"""
import bpy, sys, os, math, numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
src, out, NAME, AXIS, SIZE = a[0], a[1], a[2], "xyz".index(a[3]), float(a[4])
RES = int(a[5]) if len(a) > 5 else 2048
YAW = float(a[6]) if len(a) > 6 else 0.0
os.makedirs(out, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=src)
o = [x for x in bpy.data.objects if x.type == 'MESH'][0]; o.name = o.data.name = "SM_" + NAME
bpy.context.view_layer.objects.active = o; o.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
if YAW:
    o.rotation_euler = (0, 0, math.radians(YAW)); bpy.ops.object.transform_apply(rotation=True)
s = SIZE / o.dimensions[AXIS]; o.scale = (s, s, s); bpy.ops.object.transform_apply(scale=True)
bb = [Vector(c) for c in o.bound_box]
o.location = (-(min(v.x for v in bb) + max(v.x for v in bb)) / 2, -(min(v.y for v in bb) + max(v.y for v in bb)) / 2, -min(v.z for v in bb))
bpy.ops.object.transform_apply(location=True)
print("DIMS", tuple(round(d, 3) for d in o.dimensions), "tris", sum(len(p.vertices) - 2 for p in o.data.polygons))
mat = o.data.materials[0]; nt = mat.node_tree; bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')


def img_into(sock):
    if not sock.is_linked: return None
    n = sock.links[0].from_node
    while n.type != 'TEX_IMAGE':
        n = n.inputs[[i.name for i in n.inputs if i.is_linked][0]].links[0].from_node
    return n.image


bc, nm, ro, me = (img_into(bsdf.inputs[k]) for k in ("Base Color", "Normal", "Roughness", "Metallic"))
print("MAPS", *[(i.name, tuple(i.size)) if i else None for i in (bc, nm, ro, me)])


def px(im):
    im2 = im.copy()
    if tuple(im2.size) != (RES, RES): im2.scale(RES, RES)
    return np.array(im2.pixels[:], np.float32).reshape(RES * RES, -1)


def save(name, p, color):
    im = bpy.data.images.new(name, RES, RES, alpha=False); im.colorspace_settings.name = 'sRGB' if color else 'Non-Color'
    q = np.ones((RES * RES, 4), np.float32); q[:, :3] = p[:, :3]; im.pixels = q.ravel()
    im.filepath_raw = os.path.join(out, name + ".png"); im.file_format = 'PNG'; im.save(); print("SAVED", im.filepath_raw)


save("T_%s_D" % NAME, px(bc), True)
n = px(nm); n[:, 1] = 1.0 - n[:, 1]; save("T_%s_N" % NAME, n, False)
sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 64
aoi = bpy.data.images.new("ao", RES, RES, alpha=False); aoi.colorspace_settings.name = 'Non-Color'
tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = aoi
for x in nt.nodes: x.select = False
tn.select = True; nt.nodes.active = tn; sc.render.bake.margin = 8
bpy.ops.object.bake(type='AO'); print("BAKED AO")
orm = np.ones((RES * RES, 4), np.float32)
orm[:, 0] = np.array(aoi.pixels[:], np.float32).reshape(-1, 4)[:, 0]
orm[:, 1] = px(ro)[:, 0] if ro else bsdf.inputs["Roughness"].default_value
orm[:, 2] = px(me)[:, 0] if me else bsdf.inputs["Metallic"].default_value
save("T_%s_ORM" % NAME, orm, False)
print("ROUGH mean %.3f METAL mean %.3f AO mean %.3f" % (orm[:, 1].mean(), orm[:, 2].mean(), orm[:, 0].mean()))
nt.nodes.remove(tn)
mat.name = "M_" + NAME
for nd in list(nt.nodes):
    if nd.type == 'TEX_IMAGE': nt.nodes.remove(nd)
d = nt.nodes.new("ShaderNodeTexImage"); d.image = bpy.data.images.load(os.path.join(out, "T_%s_D.png" % NAME))
nt.links.new(d.outputs["Color"], bsdf.inputs["Base Color"])
nn = nt.nodes.new("ShaderNodeTexImage"); nn.image = bpy.data.images.load(os.path.join(out, "T_%s_N.png" % NAME))
nn.image.colorspace_settings.name = 'Non-Color'
nmap = next((x for x in nt.nodes if x.type == 'NORMAL_MAP'), None) or nt.nodes.new("ShaderNodeNormalMap")
nt.links.new(nn.outputs["Color"], nmap.inputs["Color"]); nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
bpy.ops.export_scene.fbx(filepath=os.path.join(out, "SM_%s.fbx" % NAME), use_selection=True, apply_scale_options='FBX_SCALE_UNITS',
                         mesh_smooth_type='FACE', path_mode='STRIP', add_leaf_bones=False, use_tspace=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "SM_%s.blend" % NAME)); print("DONE")
