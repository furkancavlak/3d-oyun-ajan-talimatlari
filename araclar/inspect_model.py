"""Inspect a 3D model (GLB/GLTF/FBX/OBJ) with Blender and print a JSON report.

Usage:
    blender -b --factory-startup --python-exit-code 1 \
        --python araclar/inspect_model.py -- path/to/model.glb [report.json]

Reports triangle/vertex counts, parts, materials, texture sizes, UV layers per mesh,
world-space bounding box (Blender is Z-up; glTF Y-up becomes Blender Z-up on import),
origins, file size and basic geometry health (zero-area faces, non-manifold and
boundary edges). It does not modify the model.
"""
import json
import pathlib
import sys

import bmesh
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if not argv:
    raise SystemExit("usage: blender -b --python inspect_model.py -- model.glb [report.json]")

src = pathlib.Path(argv[0]).resolve()
out = pathlib.Path(argv[1]).resolve() if len(argv) > 1 else None
if not src.exists():
    raise SystemExit(f"file not found: {src}")
if out is not None and (out == src or out.suffix.lower() != ".json"):
    raise SystemExit("choose a new .json report path, separate from the input model")
if out is not None and out.exists():
    raise SystemExit(f"report already exists, choose a new name: {out}")

bpy.ops.wm.read_factory_settings(use_empty=True)
ext = src.suffix.lower()
if ext in {".glb", ".gltf"}:
    bpy.ops.import_scene.gltf(filepath=str(src))
elif ext == ".fbx":
    bpy.ops.import_scene.fbx(filepath=str(src))
elif ext == ".obj":
    bpy.ops.wm.obj_import(filepath=str(src))
else:
    raise SystemExit(f"unsupported format: {ext}")

meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
if not meshes:
    raise SystemExit("no mesh in file")

mins = Vector((float("inf"),) * 3)
maxs = Vector((float("-inf"),) * 3)
triangles = vertices = 0
zero_area = non_manifold = boundary = 0
materials, textures, parts = set(), {}, []
negative_scale = []

for obj in meshes:
    me = obj.data
    me.calc_loop_triangles()
    tri = len(me.loop_triangles)
    triangles += tri
    vertices += len(me.vertices)

    mw = obj.matrix_world
    for vertex in me.vertices:
        p = mw @ vertex.co
        mins = Vector(map(min, mins, p))
        maxs = Vector(map(max, maxs, p))

    if obj.matrix_world.determinant() < 0:
        negative_scale.append(obj.name)

    bm = bmesh.new()
    bm.from_mesh(me)
    zero_area += sum(1 for f in bm.faces if f.calc_area() < 1e-12)
    for e in bm.edges:
        if e.is_boundary:
            boundary += 1
        elif not e.is_manifold:
            non_manifold += 1
    bm.free()

    mats = []
    for slot in obj.material_slots:
        mat = slot.material
        if not mat:
            continue
        mats.append(mat.name)
        materials.add(mat.name)
        if mat.use_nodes:
            for node in mat.node_tree.nodes:
                if node.type == "TEX_IMAGE" and node.image:
                    textures[node.image.name] = list(node.image.size)

    parts.append({
        "name": obj.name,
        "triangles": tri,
        "materials": mats,
        "uv_layers": [uv.name for uv in me.uv_layers],
        "origin": [round(v, 4) for v in obj.matrix_world.translation],
    })

size = maxs - mins
report = {
    "file": src.name,
    "format": ext,
    "file_bytes": src.stat().st_size,
    "axis_note": "Blender Z-up after import; the original axis depends on format and import settings",
    "unit_note": "glTF units are meters; for FBX/OBJ verify scale against a known measurement "
                 "before treating Blender units as meters",
    "mesh_count": len(meshes),
    "vertex_count": vertices,
    "triangle_count": triangles,
    "materials": sorted(materials),
    "texture_sizes": textures,
    "meshes_without_uv": [p["name"] for p in parts if not p["uv_layers"]],
    "meshes_with_second_uv": [p["name"] for p in parts if len(p["uv_layers"]) >= 2],
    "bbox_min": [round(v, 4) for v in mins],
    "bbox_max": [round(v, 4) for v in maxs],
    "bbox_size_blender_units": [round(v, 4) for v in size],
    "bbox_floor_center_blender_units": [round((mins.x + maxs.x) / 2, 4), round((mins.y + maxs.y) / 2, 4), round(mins.z, 4)],
    "negative_scale_objects": negative_scale,
    "health": {
        "zero_area_faces": zero_area,
        "non_manifold_edges": non_manifold,
        "boundary_edges": boundary,
        "note": "glTF import splits vertices at UV seams, so boundary_edges is inflated "
                "for textured models; judge open edges on a copy after Merge by Distance",
    },
    "parts": parts,
}

text = json.dumps(report, ensure_ascii=False, indent=2)
if out:
    with out.open("x", encoding="utf-8") as report_file:
        report_file.write(text)
print("REPORT " + json.dumps(report, ensure_ascii=False))
