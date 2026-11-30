"""Headless. SM_Motorcab's simple collision and lightmap UVs, in place (placed cabs keep pointing at it).

User, 2026-11-15 ("Yes, do the collision and lightmap uv"), from the optimisation check of the vehicles in
Lvl_01_Slum:
- Collision: complex-as-simple made every simple trace in the game (bullets, sight, camera, footsteps) test the 12.5k
  render triangles, the see-through spoke discs too. Now 10 boxes (BOXES) and CTF_USE_SIMPLE_AS_COMPLEX, as the
  VehicleVarietyPack cars. The sidecar's outer side is left open between its back and its nose (the doorway), so a
  shot through it carries on; the wheels are solid boxes, so shots don't pass between the spokes.
- Lightmap UVs: generated from UV0 (the texture UVs) into UV1, light_map_coordinate_index 1, resolution 64 (128 if it
  bakes blotchy). Before, baked lighting used the texture UVs, which overlap and mirror.
LODs are left alone (editor-only; see the README).

The lightmap UVs only come from a build, and a commandlet doesn't rebuild a mesh whose build settings change: they're
made at import (motorcab_import_ue.py, generate_lightmap_u_vs), which calls apply() here after every mesh import, so a
reimport keeps the boxes too. Run on its own, this sets the boxes and the trace flag, and the lightmap settings for the
next build; it reports whether UV1 exists.
MOTORCAB_DRY=1 changes the loaded mesh in memory only and reads the result back, saving nothing (safe with the editor
open). Without it, save: run with the editor closed.
Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\motorcab_collision_ue.py"""
import os
import sys

import unreal

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "AnimAuthoring", "lib"))
import uelib  # noqa: E402

TAG = "MOTORCAB"
MESH = "/Game/ThirdPerson/Vehicles/Motorcab/SM_Motorcab"
LIGHTMAP_RES = 64
# (name, x0, x1, y0, y1, z0, z1): cm on the mesh at scale 1 (front +X, sidecar +Y, ground z = 0), measured from its
# parts in Blender (views: Saved/AssetGen/preview/motorcab_coll/)
BOXES = [
    ("bike body",          -109, 62, -63, -25, 18, 102),   # frame, engine, tank, seat, bars, lamp, the rear rack
    ("bike front wheel",     47, 113, -49, -34, 0, 73),    # with its fender
    ("bike rear wheel",     -97, -31, -48, -35, 0, 65),
    ("sidecar floor",       -89, 36, -18, 61, 19, 32),
    ("sidecar back",        -89, -56, -18, 61, 19, 98),
    ("sidecar nose",          3, 36, -18, 61, 19, 98),
    ("sidecar inner side",  -89, 36, -18, -10, 19, 98),
    ("sidecar roof",        -79, 20, -16, 58, 90, 112),
    ("sidecar wheel",      -113, -35, 58, 79, 0, 58),      # with its fender
    ("canopy",             -113, -5, -66, -15, 153, 169),
]
DRY = os.environ.get("MOTORCAB_DRY") == "1"


def say(msg):
    uelib.log(TAG, msg)


def apply(mesh, info):
    """the boxes, the trace flag and the lightmap settings on a loaded SM_Motorcab; doesn't save"""
    bs = mesh.get_editor_property("body_setup")
    agg = bs.get_editor_property("agg_geom")
    info["before"] = {"boxes": len(agg.get_editor_property("box_elems")),
                      "convex": len(agg.get_editor_property("convex_elems")),
                      "trace": str(bs.get_editor_property("collision_trace_flag")),
                      "lightmap_index": mesh.get_editor_property("light_map_coordinate_index"),
                      "lightmap_res": mesh.get_editor_property("light_map_resolution"),
                      "lods": mesh.get_num_lods()}
    say("before %s" % info["before"])

    boxes = []
    for name, x0, x1, y0, y1, z0, z1 in BOXES:
        b = unreal.KBoxElem()
        b.set_editor_property("center", unreal.Vector((x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0))
        b.set_editor_property("rotation", unreal.Rotator(0, 0, 0))
        b.set_editor_property("x", float(x1 - x0))
        b.set_editor_property("y", float(y1 - y0))
        b.set_editor_property("z", float(z1 - z0))
        uelib.attempt(info, "name_" + name, lambda: b.set_editor_property("name", name.replace(" ", "_")))
        boxes.append(b)
    agg.set_editor_property("box_elems", boxes)
    agg.set_editor_property("convex_elems", [])
    agg.set_editor_property("sphyl_elems", [])
    agg.set_editor_property("sphere_elems", [])
    bs.set_editor_property("agg_geom", agg)
    bs.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)

    def lightmap():
        lib = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem) or unreal.EditorStaticMeshLibrary
        s = lib.get_lod_build_settings(mesh, 0)
        s.set_editor_property("generate_lightmap_u_vs", True)
        s.set_editor_property("src_lightmap_index", 0)
        s.set_editor_property("dst_lightmap_index", 1)
        s.set_editor_property("min_lightmap_resolution", LIGHTMAP_RES)
        lib.set_lod_build_settings(mesh, 0, s)
        return "via %s" % lib.__name__ if hasattr(lib, "__name__") else "ok"
    # the import makes UV1 and sets index 1; touching the build settings or the index again headless would rebuild
    # without render data and clamp the index back to 0, so only when the import didn't
    if mesh.get_editor_property("light_map_coordinate_index") != 1:
        uelib.attempt(info, "lightmap_build", lightmap)
        mesh.set_editor_property("light_map_coordinate_index", 1)
    mesh.set_editor_property("light_map_resolution", LIGHTMAP_RES)

    bs2 = mesh.get_editor_property("body_setup")
    agg2 = bs2.get_editor_property("agg_geom")
    lib = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem) or unreal.EditorStaticMeshLibrary
    info["after"] = {"boxes": len(agg2.get_editor_property("box_elems")),
                     "trace": str(bs2.get_editor_property("collision_trace_flag")),
                     "lightmap_index": mesh.get_editor_property("light_map_coordinate_index"),
                     "lightmap_res": mesh.get_editor_property("light_map_resolution"),
                     "lods": mesh.get_num_lods()}
    uelib.attempt(info["after"], "uv_channels", lambda: lib.get_num_uv_channels(mesh, 0))
    uelib.attempt(info["after"], "build_lightmap", lambda: lib.get_lod_build_settings(mesh, 0)
                  .get_editor_property("generate_lightmap_u_vs"))
    say("after %s" % info["after"])


def body(info):
    mesh = unreal.load_asset(MESH)
    apply(mesh, info)
    if DRY:
        say("dry run: nothing saved")
        return
    info["saved"] = unreal.EditorAssetLibrary.save_loaded_asset(mesh, False)
    say("saved %s" % info["saved"])


if __name__ == "__main__":
    uelib.run(TAG, os.path.join(unreal.Paths.project_saved_dir(), "AssetGen", "motorcab_collision_ue.json"), body)
