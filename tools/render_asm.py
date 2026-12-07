"""Assembly renders: blender -b --factory-startup -P render_asm.py -- OUTDIR BUILDDIR (asm_*.stl)"""
import math, sys, os
import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
out, src = a[0], a[1]
VIEWS = {  # name: (elev, azim, parts, lid z-offset)
    "assembled": (35, -60, ["base", "lid", "board", "plungers"], 0),
    "exploded": (30, -60, ["base", "lid", "board", "plungers"], 28),
    "base_with_board": (50, -60, ["base", "board"], 0),
}
COL = {"base": (0.12, 0.3, 0.6, 1), "lid": (0.85, 0.45, 0.1, 1),
       "board": (0.05, 0.05, 0.05, 1), "plungers": (0.9, 0.9, 0.9, 1)}
for name, (el, az, parts, dz) in VIEWS.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = []
    for p in parts:
        bpy.ops.wm.stl_import(filepath=os.path.join(src, f"asm_{p}.stl"))
        ob = bpy.context.selected_objects[0]
        m = bpy.data.materials.new(p); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = COL[p]; b.inputs["Roughness"].default_value = 0.6
        ob.data.materials.append(m)
        if p == "lid": ob.location.z += dz
        if p == "plungers": ob.location.z += dz * 0.55
        obs.append(ob)
    bb = [o.matrix_world @ Vector(c) for o in obs for c in o.bound_box]
    ctr = Vector(((min(v.x for v in bb) + max(v.x for v in bb)) / 2, (min(v.y for v in bb) + max(v.y for v in bb)) / 2, (min(v.z for v in bb) + max(v.z for v in bb)) / 2))
    size = max((max(v[i] for v in bb) - min(v[i] for v in bb)) for i in range(3))
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"; cam.ortho_scale = size * (1.25 if dz == 0 else 1.6)
    co = bpy.data.objects.new("c", cam); bpy.context.scene.collection.objects.link(co)
    e, z = math.radians(el), math.radians(az)
    d = Vector((math.cos(e) * math.cos(z), math.cos(e) * math.sin(z), math.sin(e)))
    co.location = ctr + d * size * 3
    co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    co.data.clip_end = size * 10
    bpy.context.scene.camera = co
    for loc, en in (((1, -1, 2), 3.0), ((-2, 1, 1), 1.2)):
        li = bpy.data.lights.new("l", "SUN"); li.energy = en
        lo = bpy.data.objects.new("l", li); bpy.context.scene.collection.objects.link(lo)
        lo.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    w = bpy.data.worlds.new("w"); w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.3
    sc = bpy.context.scene; sc.world = w
    engines = [x.identifier for x in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items]
    sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
    sc.render.resolution_x, sc.render.resolution_y = 1100, 800
    sc.view_settings.view_transform = "Standard"
    sc.render.filepath = os.path.join(out, f"{name}.png")
    bpy.ops.render.render(write_still=True)
