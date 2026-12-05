"""Texture fixes after retopo_pass.py for the Tripo office set (CRTMonitor, PCTower, Keyboard), 2026-12-05:
  - ORM blue (metallic) to 0: Tripo left ~10% speckled metal on plain plastic
  - PCTower base colour shifted from Tripo's yellow-orange to the monitor's aged beige: each channel scaled so the
    tower's mean colour matches the monitor's (shading and grime kept)
Overwrites T_<Name>_ORM.png and T_PCTower_D.png in place (originals stay in Tripo/<task>/), and writes
preview_office_tripo.png in ArtSource/3d Models/PCTower/ (the three side by side).
Run: blender --background --factory-startup --python office_tripo_fix.py -- <ArtSource/3d Models dir> [nofix]"""
import bpy, sys, os, math, numpy as np
from mathutils import Vector

ROOT = sys.argv[sys.argv.index("--") + 1]
NAMES = ["CRTMonitor", "PCTower", "Keyboard"]


def load(path):
    im = bpy.data.images.load(path); w, h = im.size
    return im, np.array(im.pixels[:], np.float32).reshape(h, w, 4)


def write(im, px):
    im.pixels = px.ravel(); im.filepath_raw = bpy.path.abspath(im.filepath); im.file_format = 'PNG'; im.save()


if "nofix" not in sys.argv:
    for n in NAMES:
        im, p = load(os.path.join(ROOT, n, "T_%s_ORM.png" % n)); im.colorspace_settings.name = 'Non-Color'
        p[..., 2] = 0.0; write(im, p); print("ORM metal 0", n)
    _, mon = load(os.path.join(ROOT, "CRTMonitor", "T_CRTMonitor_D.png"))
    im, tow = load(os.path.join(ROOT, "PCTower", "T_PCTower_D.png"))
    def mean_lit(p):
        lum = p[..., :3].mean(-1); m = (lum > 0.25) & (lum < 0.95)          # body colour, not shadows or highlights
        return p[..., :3][m].mean(0)
    a, b = mean_lit(mon), mean_lit(tow)
    gain = a / b
    tow[..., :3] = np.clip(tow[..., :3] * gain, 0, 1)
    write(im, tow); print("PCTower D gain", np.round(gain, 3), "monitor mean", np.round(a, 3), "tower mean", np.round(b, 3))

# preview: the three FBX with their textures, monitor on the tower's right, keyboard in front
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
place = {"CRTMonitor": (0.0, 0.1, 0.0), "PCTower": (-0.42, 0.05, 0.0), "Keyboard": (0.0, -0.3, 0.0)}
for n in NAMES:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(ROOT, n, "SM_%s.fbx" % n))
    o = [x for x in bpy.data.objects if x not in before and x.type == 'MESH'][0]
    o.location = place[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; bsdf = nt.nodes["Principled BSDF"]
    d = nt.nodes.new("ShaderNodeTexImage"); d.image = bpy.data.images.load(os.path.join(ROOT, n, "T_%s_D.png" % n))
    nt.links.new(d.outputs[0], bsdf.inputs["Base Color"])
    r = nt.nodes.new("ShaderNodeTexImage"); r.image = bpy.data.images.load(os.path.join(ROOT, n, "T_%s_ORM.png" % n))
    r.image.colorspace_settings.name = 'Non-Color'
    sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(r.outputs[0], sp.inputs[0])
    nt.links.new(sp.outputs[1], bsdf.inputs["Roughness"]); nt.links.new(sp.outputs[2], bsdf.inputs["Metallic"])
    o.data.materials.clear(); o.data.materials.append(m)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.render.resolution_x, sc.render.resolution_y = 1000, 700
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = 0.8
sun = bpy.data.lights.new("s", "SUN"); sun.energy = 3; so = bpy.data.objects.new("s", sun)
so.rotation_euler = (math.radians(45), 0, math.radians(-30)); sc.collection.objects.link(so)
fl = bpy.data.meshes.new("fl"); fl.from_pydata([(-5, -5, 0), (5, -5, 0), (5, 5, 0), (-5, 5, 0)], [], [(0, 1, 2, 3)])
fo = bpy.data.objects.new("fl", fl); sc.collection.objects.link(fo)
cd = bpy.data.cameras.new("c"); cd.lens = 40; co = bpy.data.objects.new("c", cd); sc.collection.objects.link(co); sc.camera = co
ctr = Vector((-0.12, -0.05, 0.18))
for i, d in enumerate((Vector((0.45, -1, 0.55)), Vector((-0.6, -1, 0.45)))):
    co.location = ctr + d.normalized() * 1.35
    co.rotation_euler = (ctr - co.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(ROOT, "PCTower", "preview_office_tripo_%d.png" % i); bpy.ops.render.render(write_still=True)
print("DONE")
