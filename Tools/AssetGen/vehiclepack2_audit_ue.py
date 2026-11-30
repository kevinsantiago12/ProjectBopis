"""Headless, read-only: VehicleVarietyPack Volume 2, run against its own side project. Its master materials'
parameters and what feeds Base Color, each material instance's values, each mesh's LODs and slots, texture sizes,
and each mesh's dependencies (what to copy into Bopis). To <that project>/Saved/vehiclepack2_audit.txt.

Run: .\\Tools\\AnimAuthoring\\RunUnreal.ps1 .\\Tools\\AssetGen\\vehiclepack2_audit_ue.py
         -Project "..\\VehicleVarietyPackVolume2\\VehicleVarietyPackVolume2.uproject\""""
import os

import unreal

PACK = "/Game/VehicleVarietyVol2"
OUT = os.path.join(unreal.Paths.project_saved_dir(), "vehiclepack2_audit.txt")
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
reg = unreal.AssetRegistryHelpers.get_asset_registry()
lines = []


def out(s=""):
    lines.append(s)


def enum(v):
    return str(v).split(".")[-1].split(":")[0].strip("<> ")


def prop(o, name, default=None):
    try:
        return o.get_editor_property(name)
    except Exception:
        return default


def tex_line(t):
    return "%dx%d %s %s %s" % (t.blueprint_get_size_x(), t.blueprint_get_size_y(),
                               enum(t.get_editor_property("compression_settings")),
                               "sRGB" if t.get_editor_property("srgb") else "linear",
                               enum(t.get_editor_property("lod_group")))


def describe_expr(e):
    cls = type(e).__name__.replace("MaterialExpression", "")
    bits = [cls]
    for p in ("parameter_name", "input_name", "function_name"):
        v = prop(e, p)
        if v:
            bits.append("'%s'" % v)
    t = prop(e, "texture")
    if t:
        bits.append(t.get_name())
    for p in ("default_value", "r", "const_a", "const_b"):
        v = prop(e, p)
        if v is not None and not isinstance(v, (unreal.Object,)):
            bits.append("%s=%s" % (p, v))
    if cls == "Custom":
        bits.append("code: " + (prop(e, "code") or "").replace("\n", " ")[:200])
    mf = prop(e, "material_function")
    if mf:
        bits.append("fn " + mf.get_name())
    return " ".join(str(b) for b in bits)


def walk(m, e, depth, seen):
    if e is None or depth > 14:
        return
    key = e.get_name()
    if key in seen:
        out("  " * depth + "-> (again) " + describe_expr(e))
        return
    seen.add(key)
    out("  " * depth + "-> " + describe_expr(e))
    try:
        ins = mel.get_inputs_for_material_expression(m, e) or []
    except Exception:
        ins = []
    for i in ins:
        walk(m, i, depth + 1, seen)


def params(m):
    rows = []
    for kind, fn in (("scalar", mel.get_scalar_parameter_names), ("vector", mel.get_vector_parameter_names),
                     ("texture", mel.get_texture_parameter_names),
                     ("switch", mel.get_static_switch_parameter_names)):
        try:
            names = fn(m) or []
        except Exception as e:
            names = ["? %s" % e]
        rows.append("  %s: %s" % (kind, ", ".join(str(n) for n in names)))
    return rows


out("== Master materials ==")
for a in sorted(eal.list_assets(PACK + "/Materials/Master", recursive=True)):
    m = unreal.load_asset(a)
    if not isinstance(m, unreal.Material):
        continue
    out("\n%s  blend %s, shading %s, two-sided %s" % (m.get_name(), enum(m.get_editor_property("blend_mode")),
                                                      enum(m.get_editor_property("shading_model")),
                                                      m.get_editor_property("two_sided")))
    lines.extend(params(m))
    for prop_name in ("MP_BASE_COLOR", "MP_METALLIC", "MP_ROUGHNESS", "MP_EMISSIVE_COLOR", "MP_NORMAL",
                      "MP_AMBIENT_OCCLUSION", "MP_OPACITY"):
        try:
            node = mel.get_material_property_input_node(m, getattr(unreal.MaterialProperty, prop_name))
        except Exception as e:
            node = None
        if node:
            out(" %s:" % prop_name)
            walk(m, node, 1, set())

out("\n== Material instances ==")
for a in sorted(eal.list_assets(PACK + "/Materials", recursive=True)):
    mi = unreal.load_asset(a)
    if not isinstance(mi, unreal.MaterialInstance):
        continue
    parent = mi.get_editor_property("parent")
    out("\n%s  (parent %s)" % (a.split(".")[0].replace(PACK + "/Materials/", ""), parent.get_name() if parent else "-"))
    for p in mi.get_editor_property("scalar_parameter_values") or []:
        out("  scalar %s = %.4g" % (p.parameter_info.name, p.parameter_value))
    for p in mi.get_editor_property("vector_parameter_values") or []:
        c = p.parameter_value
        out("  vector %s = (%.3f, %.3f, %.3f, %.3f)" % (p.parameter_info.name, c.r, c.g, c.b, c.a))
    for p in mi.get_editor_property("texture_parameter_values") or []:
        t = p.parameter_value
        out("  texture %s = %s%s" % (p.parameter_info.name, t.get_name() if t else "-",
                                     ("  [" + tex_line(t) + "]") if isinstance(t, unreal.Texture2D) else ""))
    try:
        sp = mi.get_editor_property("static_parameters_runtime") or mi.get_editor_property("static_parameters")
        for s in prop(sp, "static_switch_parameters", []) or []:
            out("  switch %s = %s" % (s.parameter_info.name, s.value))
    except Exception:
        pass

out("\n== Meshes ==")
for a in sorted(eal.list_assets(PACK + "/Meshes", recursive=True)):
    m = unreal.load_asset(a)
    if not isinstance(m, unreal.StaticMesh):
        continue
    b = m.get_bounding_box()
    out("\n%s  %d LODs, size %.0f x %.0f x %.0f cm, auto LOD %s, lightmap res %s idx %s" % (
        m.get_name(), m.get_num_lods(), b.max.x - b.min.x, b.max.y - b.min.y, b.max.z - b.min.z,
        m.is_lod_screen_size_auto_computed(), prop(m, "light_map_resolution"), prop(m, "light_map_coordinate_index")))
    for i in range(m.get_num_lods()):
        out("  LOD%d %7d tris %7d verts" % (i, m.get_num_triangles(i), m.get_num_vertices(i)))
    bs = prop(m, "body_setup")
    if bs:
        agg = prop(bs, "agg_geom")
        out("  collision %s; convex %d, box %d" % (enum(prop(bs, "collision_trace_flag")),
                                                   len(prop(agg, "convex_elems", []) or []),
                                                   len(prop(agg, "box_elems", []) or [])))
    for s in m.get_editor_property("static_materials"):
        mi = s.get_editor_property("material_interface")
        out("  slot %-28s %s" % (s.get_editor_property("material_slot_name"), mi.get_name() if mi else "-"))
    deps, todo = set(), [m.get_outermost().get_name()]
    opts = unreal.AssetRegistryDependencyOptions(True, True, True, True, True)
    while todo:
        p = todo.pop()
        for d in reg.get_dependencies(p, opts) or []:
            d = str(d)
            if d.startswith(PACK) and d not in deps:
                deps.add(d)
                todo.append(d)
    out("  depends on %d pack packages:" % len(deps))
    for d in sorted(deps):
        out("    " + d)

out("\n== Textures ==")
for a in sorted(eal.list_assets(PACK + "/Textures", recursive=True)):
    t = unreal.load_asset(a)
    if isinstance(t, unreal.Texture2D):
        out("  %-40s %s" % (a.split(".")[0].replace(PACK + "/Textures/", ""), tex_line(t)))

with open(OUT, "w") as f:
    f.write("\n".join(lines) + "\n")
unreal.log_warning("[VEHPACK2] wrote %s (%d lines)" % (OUT, len(lines)))
