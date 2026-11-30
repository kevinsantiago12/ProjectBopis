# Headless (2026-11-29): makes the story levels' shells from shell_plans.mjs's plans, one map each, as Lvl_01_Slum is laid out
# (one map, not World Partition, each piece tagged with its section S1..Sn).
#   node Tools/LevelGen/shell_plans.mjs                      first, for Saved/Shells/<key>/plan.json
#   .\Tools\AnimAuthoring\RunUnreal.ps1 .\Tools\LevelGen\build_shells_ue.py
# Only makes NEW maps: a map that exists is skipped, never rebuilt (Lvl_01_Slum is hand-made; a shell the user has started
# working in must not be wiped). To rebuild one, delete its map in the editor first. ONLY: limit the run to some plan keys.
# Lights are Movable (a shell is seen without a lighting build); the levels' real lighting comes later.
import json
import os
import glob
import sys
import unreal

PLANS = 'C:/Users/kevin/Documents/Unreal Projects/ProjectBopis/Saved/Shells/'
ONLY = [k for k in os.environ.get('SHELL_ONLY', '').split(',') if k]   # e.g. $env:SHELL_ONLY='hotel'; unset: every plan
sys.path.insert(0, 'C:/Users/kevin/Documents/Unreal Projects/ProjectBopis/Tools/LevelGen')
import ue_place  # noqa: E402

eal = unreal.EditorAssetLibrary
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
setp = ue_place.setp


def log(s):
    unreal.log_warning('[SHELL] ' + s)


def spawn(cls, loc, rot=(0.0, 0.0, 0.0)):
    return eas.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(roll=rot[2], pitch=rot[0], yaw=rot[1]))


def sky(folder):
    sun = spawn(unreal.DirectionalLight, (0, 0, 3000), (-42.0, 35.0, 0.0))
    lc = sun.light_component
    setp(lc, 'mobility', unreal.ComponentMobility.MOVABLE)
    setp(lc, 'intensity', 8.0)
    setp(lc, 'atmosphere_sun_light', True)
    sun.set_actor_label('Sun')
    sl = spawn(unreal.SkyLight, (0, 0, 2800))
    sc = sl.light_component
    setp(sc, 'mobility', unreal.ComponentMobility.MOVABLE)
    setp(sc, 'real_time_capture', True)
    sl.set_actor_label('SkyLight')
    atm = spawn(unreal.SkyAtmosphere, (0, 0, 0))
    atm.set_actor_label('SkyAtmosphere')
    fog = spawn(unreal.ExponentialHeightFog, (0, 0, -200))
    setp(fog.component, 'fog_density', 0.01)
    fog.set_actor_label('HeightFog')
    for a in (sun, sl, atm, fog):
        a.set_folder_path(folder)


def build(plan):
    m = plan['map']
    if eal.does_asset_exist(m):
        log('SKIP %s: it exists (delete it in the editor to rebuild)' % m)
        return
    try:
        ok = les.new_level(m, False)
    except TypeError:
        ok = les.new_level(m)
    if not ok:
        log('ABORT %s: new_level failed' % m)
        return
    ue_place.n.update({'placed': 0, 'failed': 0, 'props failed': 0})
    del ue_place.fail[:]
    for p in plan['pieces']:
        p.setdefault('decal', False)
        ue_place.try_place(p)
    s = plan['start']
    ps = spawn(unreal.PlayerStart, s['loc'])
    ps.set_actor_label('PlayerStart')
    ps.set_folder_path('Shell/Gameplay')
    ps.set_editor_property('tags', [unreal.Name('S%d' % s['sec'])])
    sky('Shell/Lighting')
    n = ue_place.n
    log('%s: placed %d, failed %d, property sets failed %d' % (m, n['placed'], n['failed'], n['props failed']))
    for f in ue_place.fail:
        log('  ' + f)
    log('%s saved: %s' % (m, les.save_current_level()))


def run():
    for f in sorted(glob.glob(PLANS + '*/plan.json')):
        key = os.path.basename(os.path.dirname(f))
        if ONLY and key not in ONLY:
            continue
        build(json.load(open(f, encoding='utf-8')))


run()
