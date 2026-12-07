"""Headless, editor closed: reimports the ClaudeMade meshes in place after the rounded-edges pass (2026-12-06, Claude-Rules
section 9: "you should start learning to bezel the edges for these models", then "Yes, do them" for the older sets).
Same asset paths, so every placed copy keeps working. For each mesh it keeps what the editor holds:
  materials    by slot name (the FBX carries slot names only)
  lightmap     resolution
  LODs         count, screen sizes and triangle shares, re-reduced from the new LOD 0
  collision    UCX boxes from the FBX where it has them; otherwise the asset's own collision (made in the editor) is left
               alone, and the log says if its primitive count changed
Normals are imported, not recomputed, or the hardened bevel normals are lost.
Meshes: every StaticMesh under /Game/ThirdPerson/Props/ClaudeMade except Reduced/ (QA pack copies) and SKIP below; its FBX
is ArtSource/3d Models/ClaudeMade/<family>/<asset name>.fbx.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\claudemade_reimport_ue.py
     (env CM_ONLY=SM_A,SM_B limits it to those)"""
import os
import traceback

import unreal

ART = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "ArtSource", "3d Models", "ClaudeMade")
ROOT = "/Game/ThirdPerson/Props/ClaudeMade"
FAMILIES = ["Props", "SteelKit", "OfficeTech", "KitchenCounter", "SalaSet", "ToiletBowl", "Cubicle"]
# the plastic drawer keeps its approved 8 mm all-edge rounding (unchanged by this pass)
SKIP = {"SM_PlasticDrawer", "SM_PlasticDrawer_Body", "SM_PlasticDrawer_DrawerBig", "SM_PlasticDrawer_DrawerSmall"}
ONLY = set(filter(None, os.environ.get("CM_ONLY", "").split(",")))
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
sml = unreal.EditorStaticMeshLibrary                   # no StaticMeshEditorSubsystem in the commandlet


def say(msg):
    unreal.log_warning("[CMREIMPORT] " + msg)


def fbx_for(name):
    for fam in FAMILIES:
        p = os.path.join(ART, fam, name + ".fbx")
        if os.path.exists(p):
            return p
    return None


def has_ucx(path):
    with open(path, "rb") as f:
        return b"UCX_" in f.read()


def coll(m):
    bs = m.get_editor_property("body_setup")
    if not bs:
        return (0, 0, 0, 0)
    g = bs.get_editor_property("agg_geom")
    return tuple(len(g.get_editor_property(k)) for k in ("box_elems", "convex_elems", "sphyl_elems", "sphere_elems"))


def reimport(path):
    m = unreal.load_asset(path)
    name = m.get_name()
    src = fbx_for(name)
    if not src:
        say("%s: no FBX found, skipped" % name); return
    mats = {str(s.material_slot_name): s.material_interface for s in m.static_materials}
    lm = m.get_editor_property("light_map_resolution")
    n_lod = m.get_num_lods()
    tris0 = [m.get_num_triangles(i) for i in range(n_lod)]
    screens = list(sml.get_lod_screen_sizes(m)) if n_lod > 1 else []
    before = coll(m)
    ucx = has_ucx(src)

    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", False)
    ui.set_editor_property("import_materials", False)
    ui.set_editor_property("import_textures", False)
    sd = ui.get_editor_property("static_mesh_import_data")
    sd.set_editor_property("combine_meshes", True)
    sd.set_editor_property("auto_generate_collision", ucx)           # True also gates the UCX import
    sd.set_editor_property("one_convex_hull_per_ucx", True)
    sd.set_editor_property("generate_lightmap_u_vs", True)
    sd.set_editor_property("normal_import_method", unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    try:
        sd.set_editor_property("build_nanite", False)
    except Exception:
        pass
    task = unreal.AssetImportTask()
    folder = path.rsplit("/", 1)[0]
    for k, v in (("filename", src), ("destination_path", folder), ("destination_name", name), ("automated", True),
                 ("save", False), ("replace_existing", True), ("options", ui)):
        task.set_editor_property(k, v)
    tools.import_asset_tasks([task])
    m = unreal.load_asset(path)

    lost = []
    for i, s in enumerate(m.static_materials):
        sn = str(s.material_slot_name)
        if sn in mats and mats[sn]:
            m.set_material(i, mats[sn])
        else:
            lost.append(sn)
    m.set_editor_property("light_map_resolution", lm)
    if n_lod > 1:
        opts = unreal.EditorScriptingMeshReductionOptions()
        opts.set_editor_property("auto_compute_lod_screen_size", False)
        lods = []
        for i in range(n_lod):
            s = unreal.EditorScriptingMeshReductionSettings()
            s.set_editor_property("percent_triangles", 1.0 if i == 0 else max(0.05, tris0[i] / float(tris0[0])))
            s.set_editor_property("screen_size", screens[i] if i < len(screens) else 0.0)
            lods.append(s)
        opts.set_editor_property("reduction_settings", lods)
        try:
            sml.set_lods(m, opts)
        except Exception:
            say("%s: LODs failed %s" % (name, traceback.format_exc()))
    eal.save_loaded_asset(m, False)
    after = coll(m)
    b = m.get_bounding_box()
    note = ""
    if not ucx and after != before:
        note += " COLLISION CHANGED %s -> %s" % (before, after)
    if lost:
        note += " SLOTS WITHOUT A MATERIAL %s" % lost
    say("%s replaced: tris %s -> %s, collision %s%s, size %s cm%s" % (
        name, tris0, [m.get_num_triangles(i) for i in range(m.get_num_lods())], after, " (UCX)" if ucx else "",
        [round(v, 1) for v in (b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z)], note))


paths = [p.split(".")[0] for p in eal.list_assets(ROOT, recursive=True, include_folder=False)]
done = 0
for p in sorted(paths):
    if "/Reduced/" in p:
        continue
    n = p.rsplit("/", 1)[1]
    if not n.startswith("SM_") or n in SKIP or (ONLY and n not in ONLY):
        continue
    try:
        a = unreal.load_asset(p)
        if not isinstance(a, unreal.StaticMesh):
            continue
        reimport(p); done += 1
    except Exception:
        say("ERROR %s %s" % (p, traceback.format_exc()))
say("DONE %d meshes" % done)
