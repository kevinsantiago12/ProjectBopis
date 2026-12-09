"""Preview renders for cm_props.py: each prop alone, framed to its bounds, then one contact sheet (preview_sheet.png).
Materials approximate the UE master material: family textures, plastic tint, liquids as flat colours, soot from the
vertex colour."""
import bpy, os, math, numpy as np
from mathutils import Vector

TINT = {"Blue": (0.16, 0.38, 0.75), "Red": (0.72, 0.12, 0.08), "White": (0.9, 0.88, 0.82), "Green": (0.2, 0.55, 0.25),
        "LightBlue": (0.34, 0.6, 0.9), "Putty": (0.8, 0.79, 0.75), "Teal": (0.16, 0.66, 0.64), "Brass": (0.8, 0.58, 0.26),
        "Grey": (0.42, 0.44, 0.45), "Yellow": (0.85, 0.6, 0.05), "Oxide": (0.42, 0.12, 0.07),
        "Beige": (0.74, 0.68, 0.54), "BeigeDark": (0.64, 0.59, 0.47), "Black": (0.05, 0.05, 0.05), "Olive": (0.3, 0.33, 0.25)}
TEXFAM = {"Casing": "Plastic", "Painted": "Plastic"}       # slot families that borrow another family's textures
LIQ = {"Water": ((0.06, 0.07, 0.06), 0.05), "Oil": ((0.55, 0.35, 0.06), 0.05), "Vinegar": ((0.12, 0.07, 0.03), 0.06),
       "Ash": ((0.35, 0.34, 0.32), 0.95), "Coal": ((0.03, 0.03, 0.03), 0.8)}
SOOT = (0.03, 0.025, 0.02)
SOOT_FAM = {"Steel": (0.09, 0.04, 0.02), "Grating": (0.09, 0.04, 0.02)}   # rust, not soot


def setup_material(m, tex_dir):
    m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    fam, _, inst = m.name.partition("_")
    if fam == "Liquid":
        col, r = LIQ.get(inst, ((0.2, 0.2, 0.2), 0.5))
        b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = r
        return
    if m.name == "Plastic_Clear":                                             # frosted clear plastic, as MI_CM_Plastic_Clear
        b.inputs["Base Color"].default_value = (0.8, 0.84, 0.86, 1); b.inputs["Roughness"].default_value = 0.35
        b.inputs["Alpha"].default_value = 0.35; m.blend_method = "BLEND"; m.show_transparent_back = True
        return
    if fam == "Screen":                                                       # CRT glass, switched off
        b.inputs["Base Color"].default_value = (0.018, 0.024, 0.022, 1); b.inputs["Roughness"].default_value = 0.08
        return
    fam = TEXFAM.get(fam, fam)
    d = nt.nodes.new("ShaderNodeTexImage"); d.image = bpy.data.images.load(os.path.join(tex_dir, "T_CM_%s_D.png" % fam), check_existing=True)
    o = nt.nodes.new("ShaderNodeTexImage"); o.image = bpy.data.images.load(os.path.join(tex_dir, "T_CM_%s_ORM.png" % fam), check_existing=True)
    o.image.colorspace_settings.name = "Non-Color"
    d.image.alpha_mode = "CHANNEL_PACKED"
    sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(o.outputs[0], sp.inputs[0])
    col = d.outputs[0]
    if inst in TINT:
        mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs[0].default_value = 1
        if fam == "Steel": nt.links.new(d.outputs[1], mul.inputs[0])     # D alpha = paint mask
        nt.links.new(col, mul.inputs[6]); mul.inputs[7].default_value = (*TINT[inst], 1); col = mul.outputs[2]
    vc = nt.nodes.new("ShaderNodeVertexColor"); vc.layer_name = "Col"
    sep = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(vc.outputs[0], sep.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    nt.links.new(sep.outputs[0], mix.inputs[0]); mix.inputs[6].default_value = (*SOOT_FAM.get(fam, SOOT), 1); nt.links.new(col, mix.inputs[7])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    nt.links.new(sp.outputs[1], b.inputs["Roughness"]); nt.links.new(sp.outputs[2], b.inputs["Metallic"])
    if fam == "Grating":                                                     # D alpha = opacity mask
        nt.links.new(d.outputs[1], b.inputs["Alpha"]); m.blend_method = "CLIP"


def render_all(built, out, tex_dir=None, sheet=True):
    tex_dir = tex_dir or os.path.join(out, "Textures")
    for m in bpy.data.materials:
        setup_material(m, tex_dir)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.samples = 32; sc.cycles.device = "CPU"
    sc.render.resolution_x = sc.render.resolution_y = 420
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
    sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.0
    so = bpy.data.objects.new("sun", sun); so.rotation_euler = (math.radians(45), 0, math.radians(-30)); sc.collection.objects.link(so)
    fl = bpy.data.meshes.new("fl"); fl.from_pydata([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)])
    fm = bpy.data.materials.new("floor"); fm.use_nodes = True
    fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.3, 0.3, 0.28, 1); fl.materials.append(fm)
    fo = bpy.data.objects.new("fl", fl); sc.collection.objects.link(fo)
    cam = bpy.data.cameras.new("cam"); cam.lens = 50
    co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
    allobjs = [o for objs in built.values() for o in objs]
    files = []
    for key, objs in built.items():
        for o in allobjs: o.hide_render = o not in objs
        pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
        lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
        hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
        ctr = (lo + hi) / 2; rad = (hi - lo).length / 2
        dist = rad / math.tan(math.radians(18)) * 1.05
        d = Vector((0.55, -1.0, 0.75)).normalized()
        co.location = ctr + d * dist
        co.rotation_euler = (ctr - co.location).to_track_quat("-Z", "Y").to_euler()
        f = os.path.join(out, "preview_%s.png" % key)
        sc.render.filepath = f; bpy.ops.render.render(write_still=True); files.append(f)
        print("RENDERED", key)
    if not sheet:                                  # an only= run: leave the full set's preview_sheet.png alone
        return
    T, cols = 420, 5
    rows = (len(files) + cols - 1) // cols
    sheet = np.zeros((rows * T, cols * T, 4), np.float32); sheet[..., 3] = 1
    for i, f in enumerate(files):
        im = bpy.data.images.load(f); p = np.array(im.pixels[:], np.float32).reshape(T, T, 4)
        r, c = rows - 1 - i // cols, i % cols
        sheet[r * T:(r + 1) * T, c * T:(c + 1) * T] = p
    img = bpy.data.images.new("sheet", cols * T, rows * T); img.pixels = sheet.ravel()
    img.filepath_raw = os.path.join(out, "preview_sheet.png"); img.file_format = "PNG"; img.save()
