"""Preview renders of the Filipino cut on the CC head (EEVEE): the cards cut out with T_Hair_Long's red channel, the
head's skin darkened by the new scalp map. To Saved/AssetGen/preview/hair/fcut_<lod>_<view>.png and a sheet per LOD."""
import math
import os

import bpy
import numpy as np
from mathutils import Vector

import fc_head as H

HAIR = (0.018, 0.013, 0.010)
SKIN = (0.36, 0.21, 0.135)
VIEWS = {"front": (0, -1, 0.05), "q34": (0.7, -0.7, 0.25), "side": (1, 0, 0.05), "back34": (0.55, 0.8, 0.3),
         "back": (0, 1, 0.1), "top": (0.0, -0.35, 1)}


def _img(path):
    im = bpy.data.images.load(path, check_existing=True)
    im.colorspace_settings.name = "Non-Color"
    return im


def hair_mat():
    m = bpy.data.materials.new("prev_cards")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*HAIR, 1)
    b.inputs["Roughness"].default_value = 0.45
    b.inputs["Specular IOR Level"].default_value = 0.35
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = _img(os.path.join(H.EXP, "tex", "T_Hair_Long.png"))
    sp = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(t.outputs["Color"], sp.inputs[0])
    nt.links.new(sp.outputs[0], b.inputs["Alpha"])
    m.blend_method = "CLIP"
    m.alpha_threshold = 0.35
    m.shadow_method = "CLIP"
    m.use_backface_culling = False
    return m


def skin_mat(scalp_png):
    m = bpy.data.materials.new("prev_skin")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.55
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = _img(scalp_png)
    sp = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(t.outputs["Color"], sp.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*HAIR, 1)
    mix.inputs[7].default_value = (*SKIN, 1)
    # CC darkens the scalp by the map; R is the strand pattern, G the coverage
    mm = nt.nodes.new("ShaderNodeMath")
    mm.operation = "MINIMUM"
    nt.links.new(sp.outputs[0], mm.inputs[0])
    nt.links.new(sp.outputs[1], mm.inputs[1])
    nt.links.new(mm.outputs[0], mix.inputs[0])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m


def plain(col):
    m = bpy.data.materials.new("prev_plain")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*col, 1)
    return m


def scene():
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = sc.render.resolution_y = 560
    sc.eevee.taa_render_samples = 48
    sc.eevee.use_soft_shadows = True
    sc.view_settings.view_transform = "Filmic"
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.5, 0.52, 0.55, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.7
    for rot, e in (((40, 0, 35), 3.5), ((65, 0, 210), 1.3), ((100, 0, 120), 0.8)):
        lamp = bpy.data.lights.new("sun", "SUN")
        lamp.energy = e
        lamp.angle = math.radians(4)
        ob = bpy.data.objects.new("sun", lamp)
        ob.rotation_euler = [math.radians(a) for a in rot]
        sc.collection.objects.link(ob)
    cam = bpy.data.cameras.new("cam")
    cam.type = "ORTHO"
    cam.ortho_scale = 0.33
    co = bpy.data.objects.new("cam", cam)
    sc.collection.objects.link(co)
    sc.camera = co
    return co


def shoot(co, prefix, centre=(0, -0.015, 1.70)):
    files = []
    for k, d in VIEWS.items():
        d = Vector(d).normalized()
        co.location = Vector(centre) + d * 1.5
        co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        f = prefix + "_" + k + ".png"
        bpy.context.scene.render.filepath = f
        bpy.ops.render.render(write_still=True)
        files.append(f)
    return files


def sheet(files, out, cols=3):
    ims = [np.array(_img(f).pixels[:]).reshape(_img(f).size[1], _img(f).size[0], 4) for f in files]
    rows = [np.concatenate(ims[i:i + cols], axis=1) for i in range(0, len(ims), cols)]
    s = np.concatenate(rows[::-1], axis=0)     # first row on top
    H.save_image(s, out)


def render_all(s, lods=(0, 2)):
    os.makedirs(H.PREVIEW, exist_ok=True)
    head = s["head"]
    scalp = os.path.join(H.HERE, "T_FilipinoCut_AO.png")
    head.data.materials[0] = skin_mat(scalp)
    for i in range(1, len(head.data.materials)):
        head.data.materials[i] = plain(SKIN if i != 5 else (0.8, 0.8, 0.75))
    hm = hair_mat()
    co = scene()
    cards = {o.name: o for o in bpy.data.objects if o.name.startswith("SK_FilipinoCut")}
    for o in cards.values():
        o.data.materials[0] = hm
    for lod in lods:
        name = "SK_FilipinoCut" + ("_LOD%d" % lod if lod else "")
        for n, o in cards.items():
            o.hide_render = n != name
        files = shoot(co, os.path.join(H.PREVIEW, "fcut_lod%d" % lod))
        sheet(files, os.path.join(H.PREVIEW, "fcut_sheet_lod%d.png" % lod))
    # the fade alone
    for o in cards.values():
        o.hide_render = True
    files = shoot(co, os.path.join(H.PREVIEW, "fcut_scalp"))
    sheet(files, os.path.join(H.PREVIEW, "fcut_sheet_scalp.png"))
