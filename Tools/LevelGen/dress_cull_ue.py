"""Headless: removes from a dressed shell level the generated pieces analysis/cull_unseen_shell_ue.py found nobody can see
(2026-12-14, Lvl_02_Restaurant). User: "remove any objects inside the external houses (the background backdrop buildings) and
make sure those that are not visible at all are deleted".

Reads <plan folder>/vis_report.json (run the analysis first, on the map as it is now: it lists actors by object name), removes
each listed actor that still carries the tag GenDress and the label the report gave it, saves the map, and writes
<plan folder>/culled.json: every removed piece's label and place, which dress_shell_ue.py reads so a later re-run doesn't put
them back (while the plan is unchanged; after a plan change, run the analysis and this again).

Run with the map NOT open in the editor:
    $env:DRESS_LEVEL = 'linear_restaurant'; .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\LevelGen\\dress_cull_ue.py
DRESS_DRY=1 reports without saving. Back the .umap up first.
"""
import importlib.util
import json
import os

import unreal

ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
HERE = os.path.join(ROOT, "Tools", "LevelGen")
LEVEL_NAME = os.environ.get("DRESS_LEVEL", "linear_restaurant")
DRY = os.environ.get("DRESS_DRY", "") == "1"
TAG = "GenDress"
_spec = importlib.util.spec_from_file_location("level_" + LEVEL_NAME, os.path.join(HERE, "levels", LEVEL_NAME + ".py"))
LEVEL = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LEVEL)
PLAN_DIR = os.path.join(ROOT, *LEVEL.OUT.split("/"))

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def log(s):
    unreal.log_warning("[CULL] " + s)


def key(label, loc):
    return "%s|%d,%d,%d" % (label, round(loc[0]), round(loc[1]), round(loc[2]))


def run():
    rep = json.load(open(os.path.join(PLAN_DIR, "vis_report.json"), encoding="utf-8"))
    want = {r[0]: r[1] for r in rep["remove"]}
    if rep["map"] != LEVEL.MAP or not les.load_level(LEVEL.MAP):
        log("ABORT: the report is for %s; could not load %s" % (rep["map"], LEVEL.MAP))
        return
    gen = [a for a in eas.get_all_level_actors() if any(str(t) == TAG for t in a.tags)]
    out, miss, by_folder = [], 0, {}
    for a in gen:
        lab = want.get(a.get_name())
        if lab is None:
            continue
        if lab != a.get_actor_label():
            miss += 1                       # the map changed since the analysis: leave it
            continue
        loc = a.get_actor_location()
        f = str(a.get_folder_path())
        by_folder[f] = by_folder.get(f, 0) + 1
        out.append(key(lab, (loc.x, loc.y, loc.z)))
        if not DRY:
            a.destroy_actor()
    log("%d generated pieces in the map; %d listed, %d removed%s, %d no longer match" % (len(gen), len(want), len(out), " (DRY)" if DRY else "", miss))
    log("by folder: %s" % dict(sorted(by_folder.items())))
    if DRY:
        return
    saved = les.save_current_level()
    log("saved: %s; %d generated pieces left" % (saved, len(gen) - len(out)))
    prev = []
    cf = os.path.join(PLAN_DIR, "culled.json")
    if os.path.exists(cf):
        prev = json.load(open(cf, encoding="utf-8")).get("keys", [])
    json.dump({"map": LEVEL.MAP, "keys": sorted(set(prev) | set(out)), "by_folder_last_run": by_folder},
              open(cf, "w"), indent=0)


run()
