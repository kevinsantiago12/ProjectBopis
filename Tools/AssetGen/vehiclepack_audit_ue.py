"""Headless, read-only: what the VehicleVarietyPack costs. Each mesh's LODs (triangles, vertices, screen sizes), each
material slot's textures (size, compression, max size, group), to Saved/AssetGen/vehiclepack_audit.txt.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\vehiclepack_audit_ue.py"""
import os

import unreal

PACK = "/Game/VehicleVarietyPack"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "vehiclepack_audit.txt")
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
sml = unreal.EditorStaticMeshLibrary
lines = []


def out(s):
    lines.append(s)


def textures_of(m):
    found = list(mel.get_material_used_textures(m) or [])
    while isinstance(m, unreal.MaterialInstance):   # a commandlet can come back empty: read the parameters too
        for p in m.get_editor_property("texture_parameter_values") or []:
            if p.parameter_value and p.parameter_value not in found:
                found.append(p.parameter_value)
        m = m.get_editor_property("parent")
    return found


def tex_line(t):
    return "%-34s %5dx%-5d %-22s max %4d bias %d %s %s" % (
        t.get_name(), t.blueprint_get_size_x(), t.blueprint_get_size_y(),
        str(t.get_editor_property("compression_settings")).split(".")[-1].split(":")[0],
        t.get_editor_property("max_texture_size"), t.get_editor_property("lod_bias"),
        str(t.get_editor_property("lod_group")).split(".")[-1].split(":")[0],
        "sRGB" if t.get_editor_property("srgb") else "linear")


seen = set()
for a in sorted(eal.list_assets(PACK, recursive=True)):
    o = unreal.load_asset(a)
    if isinstance(o, unreal.StaticMesh):
        n = o.get_num_lods()   # (EditorStaticMeshLibrary's LOD calls give -1 in a commandlet)
        nanite = o.get_editor_property("nanite_settings").get_editor_property("enabled")
        out("\n%s  (static, %d LODs, nanite %s)" % (o.get_name(), n, nanite))
        for i in range(n):
            out("  LOD%d  %7d tris  %7d verts" % (i, o.get_num_triangles(i), o.get_num_vertices(i)))
        mats = o.get_editor_property("static_materials")
    elif isinstance(o, unreal.SkeletalMesh):
        n = unreal.EditorSkeletalMeshLibrary.get_lod_count(o)
        out("\n%s  (skeletal, %d LODs)" % (o.get_name(), n))
        for i in range(n):
            out("  LOD%d  %7d verts" % (i, unreal.EditorSkeletalMeshLibrary.get_num_verts(o, i)))
        mats = o.get_editor_property("materials")
    else:
        continue
    for s in mats:
        m = s.get_editor_property("material_interface")
        out("  slot %-24s %s" % (s.get_editor_property("material_slot_name"), m.get_name() if m else "-"))
        if not m:
            continue
        for t in textures_of(m):
            if isinstance(t, unreal.Texture2D):
                out("      " + tex_line(t))
                seen.add(t.get_path_name())

# texture -> what uses it, from the asset registry (a commandlet's texture lists come back empty for base materials)
out("\nEvery texture and what uses it:")
reg = unreal.AssetRegistryHelpers.get_asset_registry()
opts = unreal.AssetRegistryDependencyOptions(True, True, True, True, True)
for a in sorted(eal.list_assets(PACK + "/Textures", recursive=True)):
    t = unreal.load_asset(a)
    if not isinstance(t, unreal.Texture2D):
        continue
    users = sorted(str(r).split("/")[-1] for r in reg.get_referencers(t.get_outermost().get_name(), opts) or [])
    out("      %s  <- %s" % (tex_line(t), ", ".join(users) or "nothing"))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    f.write("\n".join(lines) + "\n")
unreal.log_warning("[VEHAUDIT] wrote %s (%d lines)" % (OUT, len(lines)))
