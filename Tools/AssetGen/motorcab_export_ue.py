"""Headless and read-only. Exports the Fab Philippines motorcab to FBX for the Blender cleanup
(motorcab_clean_bl.py) and writes what the import needs to know: slots, build settings, materials and their
textures. Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\motorcab_export_ue.py (editor can stay open)."""
import os
import sys

import unreal

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "AnimAuthoring", "lib"))
import uelib  # noqa: E402

TAG = "MOTORCAB"
MESH = "/Game/Fab/Philippines_Motorcab/philippines_motorcab/StaticMeshes/philippines_motorcab"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "export", "motorcab")


def material_info(mi):
    d = {"path": uelib.path_of(mi), "class": mi.get_class().get_name() if mi else None}
    if mi is None:
        return d
    uelib.attempt(d, "parent", lambda: uelib.path_of(mi.get_editor_property("parent")))
    uelib.attempt(d, "textures", lambda: [
        [p.parameter_info.name, uelib.path_of(p.parameter_value)] for p in mi.get_editor_property("texture_parameter_values")])
    uelib.attempt(d, "scalars", lambda: [
        [p.parameter_info.name, p.parameter_value] for p in mi.get_editor_property("scalar_parameter_values")])
    uelib.attempt(d, "vectors", lambda: [
        [p.parameter_info.name, [p.parameter_value.r, p.parameter_value.g, p.parameter_value.b, p.parameter_value.a]]
        for p in mi.get_editor_property("vector_parameter_values")])
    uelib.attempt(d, "used_textures", lambda: [uelib.path_of(t) for t in
                                              unreal.MaterialEditingLibrary.get_used_textures(mi)])
    uelib.attempt(d, "two_sided", lambda: mi.get_editor_property("two_sided"))
    uelib.attempt(d, "blend", lambda: str(mi.get_editor_property("blend_mode")))
    return d


def body(info):
    mesh = unreal.load_asset(MESH)
    sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
    info["mesh"] = MESH
    uelib.attempt(info, "bounds", lambda: [uelib.vec(mesh.get_bounding_box().min), uelib.vec(mesh.get_bounding_box().max)])
    uelib.attempt(info, "lods", lambda: mesh.get_num_lods())
    uelib.attempt(info, "verts_lod0", lambda: sms.get_number_verts(mesh, 0))
    uelib.attempt(info, "nanite", lambda: mesh.get_editor_property("nanite_settings").enabled)
    uelib.attempt(info, "sections", lambda: mesh.get_num_sections(0))
    slots = []
    for i, sm in enumerate(mesh.get_editor_property("static_materials")):
        slots.append({"index": i, "name": str(sm.material_slot_name), "material": material_info(sm.material_interface)})
    info["slots"] = slots

    def build():
        b = sms.get_lod_build_settings(mesh, 0)
        return {k: str(b.get_editor_property(k)) for k in (
            "recompute_normals", "recompute_tangents", "use_mikk_t_space", "remove_degenerates",
            "use_full_precision_u_vs", "generate_lightmap_u_vs", "build_scale3d")}
    uelib.attempt(info, "build", build)
    uelib.attempt(info, "import_data", lambda: {
        k: str(mesh.get_editor_property("asset_import_data").get_editor_property(k))
        for k in ("source_data",)})
    uelib.attempt(info, "source_file", lambda: mesh.get_editor_property("asset_import_data").get_first_filename())

    fbx = os.path.join(OUT, "philippines_motorcab.fbx")
    if os.path.exists(fbx):
        os.remove(fbx)
    uelib.export_asset(mesh, fbx, info)
    uelib.log(TAG, "exported %s, %d slots" % (fbx, len(slots)))


os.makedirs(OUT, exist_ok=True)
uelib.run(TAG, os.path.join(OUT, "motorcab_ue.json"), body)
