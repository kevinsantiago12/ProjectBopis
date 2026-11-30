"""Headless and read-only (editor can stay open). The Fab jeepney as imported (/Game/Fab/Pinoy_Jeep_DYIP_) and,
once it exists, our SM_Jeepney: per mesh its LODs (triangles, vertices), sections, Nanite, bounds, collision and
lightmap settings; per material its parent and colour. To Saved/AssetGen/import/jeepney/audit_ue.json, with a
summary in the log. The source FBX is used for the Blender work (jeepney_inspect_bl.py), not an export from here.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\jeepney_audit_ue.py"""
import os
import sys

import unreal

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "AnimAuthoring", "lib"))
import uelib  # noqa: E402

TAG = "JEEPNEY"
FAB = "/Game/Fab/Pinoy_Jeep_DYIP_"
OURS = "/Game/ThirdPerson/Vehicles/Jeepney"
eal = unreal.EditorAssetLibrary


def mesh_info(mesh):
    d = {}
    b = mesh.get_bounding_box()
    d["bounds"] = [uelib.vec(b.min), uelib.vec(b.max)]
    d["lods"] = [[mesh.get_num_triangles(i), mesh.get_num_vertices(i)] for i in range(mesh.get_num_lods())]
    d["sections"] = mesh.get_num_sections(0)
    d["slots"] = [[str(s.material_slot_name), uelib.path_of(s.material_interface)]
                  for s in mesh.get_editor_property("static_materials")]
    uelib.attempt(d, "nanite", lambda: mesh.get_editor_property("nanite_settings").enabled)
    bs = mesh.get_editor_property("body_setup")
    if bs:
        agg = bs.get_editor_property("agg_geom")
        d["collision"] = {"trace": str(bs.get_editor_property("collision_trace_flag")),
                          "boxes": len(agg.get_editor_property("box_elems")),
                          "convex": len(agg.get_editor_property("convex_elems")),
                          "spheres": len(agg.get_editor_property("sphere_elems")),
                          "capsules": len(agg.get_editor_property("sphyl_elems")),
                          "surface": uelib.path_of(bs.get_editor_property("phys_material"))}
    d["lightmap"] = [mesh.get_editor_property("light_map_coordinate_index"),
                     mesh.get_editor_property("light_map_resolution")]
    uelib.attempt(d, "min_lod", lambda: mesh.get_editor_property("min_lod"))
    return d


def material_info(mi):
    d = {"class": mi.get_class().get_name()}
    uelib.attempt(d, "parent", lambda: uelib.path_of(mi.get_editor_property("parent")))
    uelib.attempt(d, "vectors", lambda: {str(p.parameter_info.name): [round(c, 4) for c in (
        p.parameter_value.r, p.parameter_value.g, p.parameter_value.b, p.parameter_value.a)]
        for p in mi.get_editor_property("vector_parameter_values")})
    uelib.attempt(d, "scalars", lambda: {str(p.parameter_info.name): round(p.parameter_value, 4)
                                         for p in mi.get_editor_property("scalar_parameter_values")})
    uelib.attempt(d, "textures", lambda: {str(p.parameter_info.name): uelib.path_of(p.parameter_value)
                                          for p in mi.get_editor_property("texture_parameter_values")})
    uelib.attempt(d, "blend", lambda: str(mi.get_blend_mode()))
    return d


def audit(folder, out):
    meshes, mats, textures = {}, {}, {}
    for a in eal.list_assets(folder, recursive=True, include_folder=False):
        asset = unreal.load_asset(a)
        name = asset.get_name()
        if isinstance(asset, unreal.StaticMesh):
            meshes[name] = mesh_info(asset)
        elif isinstance(asset, unreal.MaterialInterface):
            mats[name] = material_info(asset)
        elif isinstance(asset, unreal.Texture2D):
            textures[name] = [asset.blueprint_get_size_x(), asset.blueprint_get_size_y(),
                              str(asset.get_editor_property("compression_settings"))]
    out["meshes"], out["materials"], out["textures"] = meshes, mats, textures
    tris = sum(m["lods"][0][0] for m in meshes.values())
    sections = sum(m["sections"] for m in meshes.values())
    lo = [min(m["bounds"][0][k] for m in meshes.values()) for k in range(3)] if meshes else None
    hi = [max(m["bounds"][1][k] for m in meshes.values()) for k in range(3)] if meshes else None
    out["summary"] = {"meshes": len(meshes), "materials": len(mats), "textures": len(textures),
                      "lod0_tris": tris, "sections": sections, "bounds": [lo, hi]}
    uelib.log(TAG, "%s: %s" % (folder, out["summary"]))
    for name, m in sorted(meshes.items(), key=lambda kv: -kv[1]["lods"][0][0]):
        uelib.log(TAG, "  %-12s lods %s sections %d nanite %s coll %s lightmap %s" % (
            name, m["lods"], m["sections"], m.get("nanite"), m.get("collision"), m["lightmap"]))


def body(info):
    audit(FAB, info.setdefault("fab", {}))
    if eal.does_directory_exist(OURS):
        audit(OURS, info.setdefault("ours", {}))


out = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "import", "jeepney")
os.makedirs(out, exist_ok=True)
uelib.run(TAG, os.path.join(out, "audit_ue.json"), body)
