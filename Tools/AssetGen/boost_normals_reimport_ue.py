"""Headless, editor CLOSED: reimports the normal maps boost_normals_bl.py exaggerated (Saved/NormalBoost/manifest.json
lists them) into the Texture2D assets made from them, so UE picks up the deeper detail (2026-12-07).

A texture is matched by its import source: first the exact file, then (for textures whose recorded source has moved or
was a copy) the same file name, but only if that name is one of the boosted maps and unique among them. Each reimport
keeps the asset's own settings (compression, sRGB off, flip green, LOD group), which are read before and set back after
in case the reimport resets any. Textures with no match are left alone. Saves every reimported asset.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\boost_normals_reimport_ue.py"""
import json
import os

import unreal

PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
MAN = os.path.join(PROJ, "Saved", "NormalBoost", "manifest.json")
KEEP = ["compression_settings", "srgb", "flip_green_channel", "lod_group", "mip_gen_settings", "never_stream",
        "compression_quality", "lod_bias", "max_texture_size"]
eal = unreal.EditorAssetLibrary


def say(msg):
    unreal.log_warning("[NORMALBOOST] " + msg)


def norm(p):
    return os.path.normcase(os.path.abspath(p))


boosted = [os.path.join(PROJ, r) for r in json.load(open(MAN))]
by_path = {norm(p): p for p in boosted}
by_name = {}
for p in boosted:
    by_name.setdefault(os.path.basename(p).lower(), []).append(p)

reg = unreal.AssetRegistryHelpers.get_asset_registry()
flt = unreal.ARFilter(class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Texture2D")],
                      package_paths=["/Game"], recursive_paths=True)
done, missed = [], set(by_path)
for ad in reg.get_assets(flt):
    path = str(ad.package_name)
    if not path.startswith("/Game/"):
        continue
    tex = ad.get_asset()
    aid = tex.get_editor_property("asset_import_data")
    if aid is None:
        continue
    srcs = aid.extract_filenames()
    if not srcs:
        continue
    src = None
    if norm(srcs[0]) in by_path:
        src = by_path[norm(srcs[0])]
    else:
        cands = by_name.get(os.path.basename(srcs[0]).lower(), [])
        if len(cands) == 1:
            src = cands[0]
    if src is None:
        continue
    keep = {k: tex.get_editor_property(k) for k in KEEP}
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", src)
    task.set_editor_property("destination_path", path.rsplit("/", 1)[0])
    task.set_editor_property("destination_name", path.rsplit("/", 1)[1])
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("replace_existing_settings", False)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", False)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    tex = unreal.load_asset(path)
    for k, v in keep.items():
        tex.set_editor_property(k, v)
    eal.save_asset(path, only_if_is_dirty=False)
    missed.discard(norm(src))
    done.append(path)
    say("REIMPORTED %s <- %s" % (path, os.path.relpath(src, PROJ)))
for m in sorted(missed):
    say("NO ASSET for %s" % os.path.relpath(by_path[m], PROJ))
say("DONE %d reimported, %d boosted maps with no asset" % (len(done), len(missed)))
