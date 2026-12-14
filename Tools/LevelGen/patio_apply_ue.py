# Bridge-side: applies one Saved/LinearSlums/patio_<house>.json (patio_job.py) to the open Lvl_01_Slum. The body of one
# ProgrammaticToolset.execute_tool_script call (paste it whole, set HOUSE). Touches only the actors the job names. Doesn't save.
import json
HOUSE = 'M28h3'
S = 'editor_toolset.toolsets.scene.SceneTools.'
A = 'editor_toolset.toolsets.actor.ActorTools.'
O = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
L = '/Game/ThirdPerson/Lvl_01_Slum.Lvl_01_Slum:PersistentLevel.'


def rv(r):
    r = r['returnValue'] if isinstance(r, dict) and 'returnValue' in r else r
    return json.loads(r) if isinstance(r, str) and r[:1] in '[{' else r


def call(n, args):
    return rv(execute_tool(n, json.dumps(args)))


def obj(p):
    return {'refPath': p + '.' + p.split('/')[-1]}


def xform(loc, rot, sc):
    return {'location': {'x': loc[0], 'y': loc[1], 'z': loc[2]}, 'rotation': {'pitch': rot[0], 'yaw': rot[1], 'roll': rot[2]},
            'scale': {'x': sc[0], 'y': sc[1], 'z': sc[2]}}


def run():
    out = {'level': call(S + 'get_current_level', {}), 'errors': []}
    if 'Lvl_01_Slum' not in str(out['level']):
        out['stop'] = 'wrong level'
        return out
    job = call(AS + 'read_file', {'file_path': 'C:/Users/kevin/Documents/Unreal Projects/ProjectBopis/Saved/LinearSlums/patio_' + HOUSE + '.json'})
    if isinstance(job, str):
        job = json.loads(job)
    n = 0
    for m in job['move']:
        try:
            x = m['xf']
            call(A + 'set_actor_transform', {'actor': {'refPath': L + m['actor']}, 'xform': xform(x[0:3], x[3:6], x[6:9])})
            n += 1
        except Exception as e:
            out['errors'].append('move ' + m['actor'] + ': ' + str(e)[:150])
    out['moved'] = n
    n = 0
    for p in job['props']:
        try:
            call(O + 'set_properties', {'instance': {'refPath': L + p['comp']}, 'values': json.dumps(p['values'])})
            n += 1
        except Exception as e:
            out['errors'].append('props ' + p['comp'] + ': ' + str(e)[:150])
    out['changed'] = n
    n = 0
    for name in job['remove']:
        try:
            if call(S + 'remove_from_scene', {'actor': {'refPath': L + name}}):
                n += 1
        except Exception as e:
            out['errors'].append('remove ' + name + ': ' + str(e)[:150])
    out['removed'] = n
    n = 0
    for p in job['spawn']:
        try:
            a = call(S + 'add_to_scene_from_asset', {'asset_path': p['asset'], 'name': p['label'], 'xform': xform(p['loc'], p['rot'], p['scale'])})
            call(A + 'set_label', {'actor': a, 'label': p['label']})
            call(S + 'set_actor_folder', {'actor': a, 'folder_path': p['folder']})
            call(O + 'set_properties', {'instance': a, 'values': json.dumps({'Tags': [p['tag']]})})
            vals = {}
            if p['mats']:
                vals['OverrideMaterials'] = [obj(m) for m in p['mats']]
            if 'nocoll' in p and p['nocoll']:
                vals['BodyInstance'] = {'collisionProfileName': 'NoCollision'}
                vals['bUseDefaultCollision'] = False
            if vals:
                comp = [c for c in call(A + 'get_components', {'actor': a}) if 'StaticMesh' in c['refPath']][0]
                call(O + 'set_properties', {'instance': comp, 'values': json.dumps(vals)})
            n += 1
        except Exception as e:
            out['errors'].append('spawn ' + p['label'] + ': ' + str(e)[:200])
    out['placed'] = n
    return out
