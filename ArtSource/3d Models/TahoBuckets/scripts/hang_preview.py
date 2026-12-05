"""Body + lid in the LidHang pose (rotate +90 about Y, then move by T metres, Blender axes), exported as one FBX.
args: -- <out.fbx> <body.fbx> <lid.fbx> <tx> <ty> <tz>"""
import bpy, sys, math
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=a[1]); bpy.ops.import_scene.fbx(filepath=a[2])
lid = next(o for o in bpy.data.objects if o.name.endswith("_Lid"))
lid.matrix_world = Matrix.Translation(Vector([float(v) for v in a[3:6]])) @ Matrix.Rotation(math.radians(90), 4, 'Y') @ lid.matrix_world
bpy.ops.object.select_all(action='SELECT'); bpy.ops.export_scene.fbx(filepath=a[0], use_selection=True, add_leaf_bones=False)
