"""Headless, read-only on the pack: counts triangles and LODs of every QAPoliceStation static mesh (writes
ArtSource/3d Models/ClaudeMade/Reduced/QAPoliceStation/counts.csv) and exports the heavy ones we'd use to
.../source/SM_<name>.fbx for a Blender reduction pass. Skips pieces the pack check ruled out (US flags, flat screens).
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\qa_heavy_export_ue.py"""
import os

import unreal

OUT = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), "ArtSource", "3d Models",
                   "ClaudeMade", "Reduced", "QAPoliceStation")
HEAVY = 4000                     # export anything over this many LOD0 triangles
SKIP = ("Flag", "Banner", "PC", "Laptop", "TV", "WaterCoolerModern", "CapSheriff", "PoliceBadge", "Map")


def say(msg):
    unreal.log_warning("[QAEXPORT] " + msg)


os.makedirs(os.path.join(OUT, "source"), exist_ok=True)
ar = unreal.AssetRegistryHelpers.get_asset_registry()
assets = ar.get_assets_by_path("/Game/QAPoliceStation/Meshes", recursive=True)
rows = []
for a in assets:
    if str(a.asset_class_path.asset_name) != "StaticMesh":
        continue
    m = a.get_asset()
    rows.append((m.get_num_triangles(0), m.get_num_lods(), str(a.package_name), m))
rows.sort(key=lambda r: -r[0])
with open(os.path.join(OUT, "counts.csv"), "w") as f:
    f.write("tris_lod0,lods,asset\n")
    for t, l, p, _ in rows:
        f.write("%d,%d,%s\n" % (t, l, p))
say("counted %d meshes" % len(rows))
for t, l, p, m in rows:
    name = p.rsplit("/", 1)[1]
    if t < HEAVY or any(s in name[3:] for s in SKIP):
        continue
    task = unreal.AssetExportTask()
    task.set_editor_property("object", m)
    task.set_editor_property("filename", os.path.join(OUT, "source", name + ".fbx"))
    task.set_editor_property("exporter", unreal.StaticMeshExporterFBX())
    task.set_editor_property("automated", True)
    task.set_editor_property("prompt", False)
    task.set_editor_property("replace_identical", True)
    ok = unreal.Exporter.run_asset_export_task(task)
    say("%s tris %d lods %d exported %s slots %s" % (name, t, l, ok, [str(s.material_slot_name) for s in m.static_materials]))
say("DONE")
