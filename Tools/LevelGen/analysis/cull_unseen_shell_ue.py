"""Which generated pieces of a dressed shell level can be seen in gameplay (2026-12-14, Lvl_02_Restaurant). User: "remove any objects
inside the external houses (the background backdrop buildings) and make sure those that are not visible at all are deleted". Level
1's rule (2026-11-09: "If you cant see it in gameplay, remove it from the level"), and its tool (cull_unseen_ue.py) with one change:
a shell has no nav mesh and no stairs yet, so where the player can be comes from the paper layout itself.

Run it in a windowless FULL editor, not RunUnreal.ps1: a commandlet world has no physics, so no trace hits anything.
  & "C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "<project>/ProjectBopis.uproject"
    -ExecutePythonScript="<project>/Tools/LevelGen/analysis/cull_unseen_shell_ue.py" -nullrhi -unattended -nosplash -nop4 -NoSound -abslog="<log>"
READ-ONLY: it never saves, and quits when done. dress_cull_ue.py removes what it lists.

1. Where the player can be: every area of the layout that has a floor (rooms, streets, alleys, yards, the walked roofs and balcony;
   not the voids), both sheets, on a 2 m grid 35 cm in from its edges, at its floor's height.
2. Where the camera can be: from each point, the camera pivot (1.66 m up) and the camera at arm length (3 m, 0.5 m right) for 4 yaws
   at pitch 0 and -70 (up to about 4.5 m high), pulled in where the arm hits something, as the spring arm does.
3. Pass A: 160 rays from every camera; whatever a ray hits first is seen.
4. Pass B, for the rest (and everything without collision, which rays can't hit): lines from cameras within 50 m to points 4 cm
   outside each face of its bounds. Any line that gets there clear, or reaches the piece, means seen. A decal is tested by lines to
   points 6 cm either side of it.
Occluders are collision (complex). Movable pieces (the loose props) and hidden ones don't occlude and are never listed.
Only pieces dress_shell_ue.py placed (tag GenDress) are listed for removal; the shell's own pieces only occlude. Kept whatever the
result: unseen pieces that block pawns within 50 cm of where the player can be (they may be what stops the player).
Writes <plan folder>/vis_report.json."""
import importlib.util
import json
import math
import os
import time

import unreal

ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
HERE = os.path.join(ROOT, 'Tools', 'LevelGen')
LEVEL_NAME = os.environ.get('DRESS_LEVEL', 'linear_restaurant')
_spec = importlib.util.spec_from_file_location('level_' + LEVEL_NAME, os.path.join(HERE, 'levels', LEVEL_NAME + '.py'))
LEVEL = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(LEVEL)
MAP = LEVEL.MAP
LAYOUT = os.path.join(ROOT, LEVEL.LAYOUT)
OUT = os.path.join(ROOT, *LEVEL.OUT.split('/'), 'vis_report.json')
TAG = 'GenDress'
GRID, INSET, PIVOT, ARM, RIGHT = 200.0, 35.0, 166.0, 300.0, 50.0
NRAYS, RAYLEN, PB_RANGE = 160, 8000.0, 5000.0
T0 = time.time()


def log(s):
    unreal.log('[VIS %5.0fs] %s' % (time.time() - T0, s))


def V(x, y, z):
    return unreal.Vector(x, y, z)


def main():
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(MAP)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1        # Visibility

    def trace(a, b):
        """The first blocking hit between a and b: (actor, distance) or None."""
        r = unreal.SystemLibrary.line_trace_single(world, a, b, CH, True, [], unreal.DrawDebugTrace.NONE, True)
        hr = r[1] if isinstance(r, tuple) else r
        if hr is None:
            return None
        t = hr.to_tuple()
        if not t[0]:
            return None
        act = next((x for x in t if isinstance(x, unreal.Actor)), None)
        dist = t[3] if isinstance(t[3], float) else None
        if dist is None:
            loc = next((x for x in t if isinstance(x, unreal.Vector)), None)
            dist = (loc - a).length() if loc is not None else 0.0
        return act, dist

    # The prototyping cube (/Game/LevelPrototyping/Meshes/SM_Cube: every box of the shell and of the houses' cores, lids and floors)
    # stops no trace in a windowless editor's world, simple or complex, though its component is BlockAll (probed 2026-12-14 with
    # probe_trace_ue.py: a line down onto the workshop's roof slab, and through the restaurant's walls, hit nothing). The first run
    # therefore saw through every box and found 45 pieces unseen. In this run only (nothing is saved) each one takes the engine's
    # cube, which does stop traces: same size, centred pivot, so the actor moves by half its size along its own axes.
    eng_cube = unreal.load_asset('/Engine/BasicShapes/Cube')
    n_sw = 0
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if isinstance(a, unreal.StaticMeshActor) and a.static_mesh_component.static_mesh and \
                a.static_mesh_component.static_mesh.get_path_name().startswith('/Game/LevelPrototyping/Meshes/SM_Cube.'):
            sc = a.get_actor_scale3d()
            off = unreal.MathLibrary.greater_greater_vector_rotator(unreal.Vector(sc.x * 50.0, sc.y * 50.0, sc.z * 50.0), a.get_actor_rotation())
            a.static_mesh_component.set_static_mesh(eng_cube)
            a.set_actor_location(a.get_actor_location() + off, False, False)
            n_sw += 1
    log('%d prototyping cubes stood in for by the engine cube (this run only)' % n_sw)
    # The houses' windows and doors are opaque to the eye (opaque glass, a picture door) but not to a trace: a line at head height went
    # through a window tile's hole and its glass insert and stopped on the house's core 1.5 m behind. Nobody goes into these houses, so
    # each window and door tile gets a blocker inside its own body (a 2 cm slab through the middle of its 20 cm, as wide and high as the
    # tile, in this run only); a ray that stops on it has seen the tile.
    alias = {}
    for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
        if not (isinstance(a, unreal.StaticMeshActor) and any(str(t) == TAG for t in a.tags)):
            continue
        c = a.static_mesh_component
        if c.static_mesh is None or c.static_mesh.get_name() not in ('SM_Wall_Windows_01', 'SM_WallDoor_01'):
            continue
        o, e, _r = unreal.SystemLibrary.get_component_bounds(c)
        thin_x = e.x < e.y
        b = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(unreal.StaticMeshActor, o)
        b.static_mesh_component.set_static_mesh(eng_cube)
        b.set_actor_scale3d(unreal.Vector(0.02 if thin_x else e.x / 50.0, e.y / 50.0 if thin_x else 0.02, e.z / 50.0))
        alias[b.get_name()] = a.get_name()
    log('%d window and door tiles closed with a blocker (this run only)' % len(alias))

    # --- what's in the level ------------------------------------------------------------------------------------------------------
    pieces, kept_reason, all_actors = {}, {}, unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)
    n_shell = 0
    for a in all_actors:
        cls = a.get_class().get_name()
        gen = any(str(t) == TAG for t in a.tags)
        for c in a.get_components_by_class(unreal.PrimitiveComponent):
            hidden = (not c.get_editor_property('visible')) or c.get_editor_property('hidden_in_game')
            movable = c.mobility != unreal.ComponentMobility.STATIC
            if cls != 'StaticMeshActor' or hidden or movable:
                try:
                    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)    # not an occluder (never saved)
                except Exception:       # noqa: BLE001
                    pass
        if not gen:
            n_shell += 1
            continue
        if cls == 'DecalActor':
            loc, fwd = a.get_actor_location(), a.get_actor_forward_vector()
            pieces[a.get_name()] = {'label': a.get_actor_label(), 'mesh': 'decal', 'o': (loc.x, loc.y, loc.z), 'e': (0.0, 0.0, 0.0),
                                    'blocks_pawn': False, 'points': [loc + fwd * 6.0, loc - fwd * 6.0],
                                    'folder': str(a.get_folder_path())}
            continue
        if cls != 'StaticMeshActor':
            kept_reason[a.get_name()] = cls
            continue
        c = a.static_mesh_component
        if c is None or c.static_mesh is None:
            continue
        if (not c.get_editor_property('visible')) or c.get_editor_property('hidden_in_game'):
            kept_reason[a.get_name()] = 'hidden on purpose'
            continue
        if c.mobility != unreal.ComponentMobility.STATIC:
            kept_reason[a.get_name()] = 'movable'
            continue
        o, e, _r = unreal.SystemLibrary.get_component_bounds(c)
        blocks_pawn = c.get_collision_enabled() in (unreal.CollisionEnabled.QUERY_AND_PHYSICS, unreal.CollisionEnabled.PHYSICS_ONLY) and \
            c.get_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN) == unreal.CollisionResponseType.ECR_BLOCK
        pieces[a.get_name()] = {'label': a.get_actor_label(), 'mesh': c.static_mesh.get_name(), 'o': (o.x, o.y, o.z), 'e': (e.x, e.y, e.z),
                                'blocks_pawn': blocks_pawn, 'folder': str(a.get_folder_path())}
    log('%d generated pieces to test, %d kept as they are, %d other actors (the shell: occluders only)' % (len(pieces), len(kept_reason), n_shell))

    # --- 1. where the player can be: the layout's floors (the shell's frame: X = lx * 100, Y = ly * 100) ------------------------------
    L = json.load(open(LAYOUT, encoding='utf-8'))
    storey = float(L.get('storey_m', 3.5)) * 100.0
    floors = [(a['x0'] * 100.0, a['y0'] * 100.0, a['x1'] * 100.0, a['y1'] * 100.0, a['f'] * storey) for a in L['areas'] if a['kind'] != 'void']
    reach = []
    for x0, y0, x1, y1, z in floors:
        nx = max(1, int(math.ceil((x1 - x0 - 2 * INSET) / GRID)))
        ny = max(1, int(math.ceil((y1 - y0 - 2 * INSET) / GRID)))
        for i in range(nx + 1):
            for j in range(ny + 1):
                reach.append(V(x0 + INSET + (x1 - x0 - 2 * INSET) * i / nx, y0 + INSET + (y1 - y0 - 2 * INSET) * j / ny, z))
    log('%d points on %d floors' % (len(reach), len(floors)))

    # --- 2. camera positions -------------------------------------------------------------------------------------------------------
    cams = []
    for q in reach:
        piv = V(q.x, q.y, q.z + PIVOT)
        cams.append(piv)
        for yaw in (0.0, 90.0, 180.0, 270.0):
            for pitch in (0.0, -70.0):
                cy_, sy_, cp_, sp_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
                fwd = V(cp_ * cy_, cp_ * sy_, sp_)
                right = V(-sy_, cy_, 0.0)
                want = piv - fwd * ARM + right * RIGHT
                h = trace(piv, want)
                if h:
                    d = (want - piv)
                    n = d.length()
                    want = piv + d * (max(0.0, h[1] - 12.0) / n)
                cams.append(want)
    log('%d cameras' % len(cams))

    # --- 3. pass A: rays ------------------------------------------------------------------------------------------------------------
    dirs = []
    ga = math.pi * (3.0 - math.sqrt(5.0))
    for i in range(NRAYS):
        zz = 1.0 - 2.0 * (i + 0.5) / NRAYS
        r_ = math.sqrt(1.0 - zz * zz)
        dirs.append(V(math.cos(ga * i) * r_, math.sin(ga * i) * r_, zz))
    seen = set()
    for k, cpos in enumerate(cams):
        for d in dirs:
            h = trace(cpos, cpos + d * RAYLEN)
            if h and h[0] is not None:
                seen.add(alias.get(h[0].get_name(), h[0].get_name()))
        if k % 2000 == 0:
            log('pass A %d/%d cameras, %d pieces seen' % (k, len(cams), len(seen & set(pieces))))
    log('pass A done: %d of %d pieces seen' % (len(seen & set(pieces)), len(pieces)))
    if not seen:
        raise RuntimeError('no ray hit anything: not a full editor (a commandlet world has no physics)?')

    # --- 4. pass B: lines to the rest ---------------------------------------------------------------------------------------------------
    cell = 1000.0
    cgrid = {}
    for cpos in cams:
        cgrid.setdefault((int(cpos.x // cell), int(cpos.y // cell)), []).append(cpos)

    def targets(o, e):
        out = []
        for ax in range(3):
            for sgn in (-1.0, 1.0):
                n = [0.0, 0.0, 0.0]
                n[ax] = sgn
                u, w = [i for i in range(3) if i != ax]
                nu, nw = max(1, int(2 * e[u] // 150)), max(1, int(2 * e[w] // 150))
                for iu in range(nu + 1):
                    for iw in range(nw + 1):
                        p = [0.0, 0.0, 0.0]
                        p[ax] = o[ax] + sgn * (e[ax] + 4.0)
                        p[u] = o[u] - e[u] + 2 * e[u] * iu / nu if nu > 0 else o[u]
                        p[w] = o[w] - e[w] + 2 * e[w] * iw / nw if nw > 0 else o[w]
                        out.append((V(*p), n))
        return out

    rest = [n for n in pieces if n not in seen]
    unseen = []
    for k, name in enumerate(rest):
        pc = pieces[name]
        o, e = pc['o'], pc['e']
        tg = [(p, None) for p in pc['points']] if 'points' in pc else targets(o, e)
        gx, gy = int(o[0] // cell), int(o[1] // cell)
        span = int(PB_RANGE // cell) + 1
        near = []
        for ix in range(gx - span, gx + span + 1):
            for iy in range(gy - span, gy + span + 1):
                near.extend(cgrid.get((ix, iy), []))
        near.sort(key=lambda c: (c.x - o[0]) ** 2 + (c.y - o[1]) ** 2 + (c.z - o[2]) ** 2)
        vis = False
        for cpos in near[:900]:
            for p, n in tg:
                if n is not None and (cpos.x - p.x) * n[0] + (cpos.y - p.y) * n[1] + (cpos.z - p.z) * n[2] <= 0.0:
                    continue        # the camera is behind this face
                h = trace(cpos, p)
                if h is None or (h[0] is not None and alias.get(h[0].get_name(), h[0].get_name()) == name):
                    vis = True
                    break
            if vis:
                break
        if not vis:
            unseen.append(name)
        if k % 500 == 0:
            log('pass B %d/%d, %d unseen so far' % (k, len(rest), len(unseen)))

    # --- 5. keep unseen pawn blockers at the walkable edge -------------------------------------------------------------------------------
    remove, edge = [], []
    for name in unseen:
        pc = pieces[name]
        o, e = pc['o'], pc['e']
        close = False
        if pc['blocks_pawn']:
            for x0, y0, x1, y1, z in floors:
                dx = max(x0 - (o[0] + e[0]), (o[0] - e[0]) - x1, 0.0)
                dy = max(y0 - (o[1] + e[1]), (o[1] - e[1]) - y1, 0.0)
                if math.hypot(dx, dy) < 50.0 and o[2] - e[2] < z + 200.0 and o[2] + e[2] > z - 5.0:
                    close = True
                    break
        (edge if close else remove).append(name)

    by_folder = {}
    for n in remove:
        f = pieces[n]['folder']
        by_folder[f] = by_folder.get(f, 0) + 1
    rep = {'map': MAP, 'pieces': len(pieces), 'kept_as_is': len(kept_reason), 'points': len(reach), 'cameras': len(cams),
           'seen_pass_a': len(seen & set(pieces)), 'unseen': len(unseen), 'edge_kept': len(edge), 'remove_n': len(remove),
           'remove_by_folder': dict(sorted(by_folder.items())),
           'remove': [[n, pieces[n]['label'], pieces[n]['mesh'], [round(v) for v in pieces[n]['o']], [round(v) for v in pieces[n]['e']], pieces[n]['folder']] for n in remove],
           'edge': [[n, pieces[n]['label'], pieces[n]['mesh']] for n in edge]}
    json.dump(rep, open(OUT, 'w'), indent=0)
    log('DONE ' + json.dumps({k: v for k, v in rep.items() if not isinstance(v, list)}))


try:
    main()
except Exception as _e:      # noqa: BLE001
    import traceback
    unreal.log_error('[VIS] FAILED ' + traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
