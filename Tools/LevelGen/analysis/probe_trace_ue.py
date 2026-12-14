"""Read-only probe, in a windowless FULL editor (traces need physics): line traces in a map, to see what stops a sightline.
Named probe_ so its path has no "\t" (UE reads a backslash path's \t as a tab). Reads Saved/LevelGen/trace_probe.json: {"map": "/Game/...", "segments": [[[x, y, z], [x, y, z]], ...]} (world cm), writes each
segment's first hit (label, mesh, distance) on the Visibility channel, complex, to Saved/LevelGen/trace_probe_out.json. Never saves.
  & "<UnrealEditor.exe>" "<project>.uproject" -ExecutePythonScript="<this file>" -nullrhi -unattended -nosplash -nop4 -NoSound"""
import json
import os

import unreal

SAVED = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())
try:
    job = json.load(open(os.path.join(SAVED, 'LevelGen', 'trace_probe.json'), encoding='utf-8'))
    unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(job['map'])
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    out = []
    info = {}
    if job.get('swap_cubes'):                       # the prototyping cube (corner pivot) for the engine's (centre pivot), in this run only
        eng = unreal.load_asset('/Engine/BasicShapes/Cube')
        n_sw = 0
        for act in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
            if isinstance(act, unreal.StaticMeshActor) and act.static_mesh_component.static_mesh and \
                    act.static_mesh_component.static_mesh.get_path_name().startswith('/Game/LevelPrototyping/Meshes/SM_Cube.'):
                sc = act.get_actor_scale3d()
                off = act.get_actor_rotation().rotate_vector(unreal.Vector(sc.x * 50.0, sc.y * 50.0, sc.z * 50.0)) if hasattr(unreal.Rotator, 'rotate_vector') else \
                    unreal.MathLibrary.greater_greater_vector_rotator(unreal.Vector(sc.x * 50.0, sc.y * 50.0, sc.z * 50.0), act.get_actor_rotation())
                act.static_mesh_component.set_static_mesh(eng)
                act.set_actor_location(act.get_actor_location() + off, False, False)
                n_sw += 1
        unreal.log('[PROBE] swapped %d cubes' % n_sw)
    for nm in job.get('actors', []):                # how these actors' meshes collide
        for act in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
            if act.get_actor_label() == nm and isinstance(act, unreal.StaticMeshActor):
                c = act.static_mesh_component
                bs = c.static_mesh.get_editor_property('body_setup')
                info[nm] = {'mesh': c.static_mesh.get_path_name(), 'enabled': str(c.get_collision_enabled()), 'profile': str(c.get_collision_profile_name()),
                            'vis': str(c.get_collision_response_to_channel(unreal.CollisionChannel.ECC_VISIBILITY)),
                            'use_default': c.get_editor_property('use_default_collision'),
                            'trace_flag': str(bs.get_editor_property('collision_trace_flag')) if bs else None,
                            'scale': [round(v, 3) for v in act.get_actor_scale3d().to_tuple()]}
                break
    out.append({'actors': info})
    for a, b in [s_ for s_ in job['segments'] for _ in (0, 1)]:
        cx = len(out) % 2 == 1                      # each segment twice: complex, then simple
        r = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(*a), unreal.Vector(*b), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, cx, [],
                                                    unreal.DrawDebugTrace.NONE, True)
        hr = r[1] if isinstance(r, tuple) else r
        row = {'a': a, 'b': b, 'complex': cx, 'hit': None}
        if hr is not None:
            t = hr.to_tuple()
            if t[0]:
                act = next((x for x in t if isinstance(x, unreal.Actor)), None)
                comp = next((x for x in t if isinstance(x, unreal.PrimitiveComponent)), None)
                vecs = [x for x in t if isinstance(x, unreal.Vector)]
                row['hit'] = {'label': act.get_actor_label() if act else None, 'folder': str(act.get_folder_path()) if act else None,
                              'mesh': comp.static_mesh.get_name() if isinstance(comp, unreal.StaticMeshComponent) and comp.static_mesh else None,
                              'at': [round(vecs[0].x), round(vecs[0].y), round(vecs[0].z)] if vecs else None,
                              'floats': [round(x, 2) for x in t if isinstance(x, float)][:3]}
        out.append(row)
    json.dump(out, open(os.path.join(SAVED, 'LevelGen', 'trace_probe_out.json'), 'w'), indent=1)
    unreal.log('[PROBE] %d segments' % len(out))
except Exception:      # noqa: BLE001
    import traceback
    unreal.log_error('[PROBE] FAILED ' + traceback.format_exc())
finally:
    unreal.SystemLibrary.quit_editor()
