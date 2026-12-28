"""Blender 4.5. Prepare the standalone, single-material GLBs and check round trips."""

import json
import struct
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

sys.dont_write_bytecode = True
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
root = here.parents[3]
blends = root / "art/models/castles"
images = root / "art/concepts/castles"
exports = root / "public/assets/models/castles"
exports.mkdir(exist_ok=True, parents=True)
import kit
from forts import alpine as alpine_castle


def support():
    # Fill in the upper levels where a bare castle would lose the mountain under it.
    kit.batches.clear()
    alpine_castle.prism(alpine_castle.upper, -0.19, 8.22, "stone:807567")
    vs, fs, _, _ = kit.batches["Model"]
    extra = bpy.data.meshes.new("Retaining wall")
    extra.from_pydata(vs, [], fs)
    extra.materials.append(bpy.data.materials["stone:807567"])
    addition = bpy.data.objects.new("Footing", extra)
    bpy.context.scene.collection.objects.link(addition)
    addition.select_set(True)
    bpy.ops.object.join()


def export(asset):
    scene = bpy.context.scene
    obj = scene.objects["Fortress"]
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    if asset == "alpine":
        support()
    geo = obj.data
    # Remove the buried portions of the walls while preserving a thin ground plinth.
    v = np.empty(len(geo.vertices) * 3, dtype="f")
    geo.vertices.foreach_get("co", v)
    v = v.reshape(-1, 3)
    if asset == "alpine":
        v[:, 2] = np.maximum(v[:, 2], -0.19)
    else:
        # In the landscape each tower, stair and threshold has a different buried depth.
        # Extend their lower faces to meet the flat ground under the standalone model.
        v[v[:, 2] < -0.001, 2] = v[:, 2].min()
    v[:, :2] -= 0.5 * (v[:, :2].min(0) + v[:, :2].max(0))
    v[:, 2] -= v[:, 2].min()
    geo.vertices.foreach_set("co", v.ravel())
    geo.update()
    palette = np.array([list(m.diffuse_color) for m in geo.materials], dtype="f")
    idx = np.empty(len(geo.polygons), dtype=np.int32)
    geo.polygons.foreach_get("material_index", idx)
    lengths = np.empty(len(geo.polygons), dtype=np.int32)
    geo.polygons.foreach_get("loop_total", lengths)
    colors = geo.color_attributes.new(name="Pigment", type="BYTE_COLOR", domain="CORNER")
    colors.data.foreach_set("color", np.repeat(palette[idx], lengths, axis=0).ravel())
    geo.color_attributes.active_color = colors
    geo.materials.clear()
    mat = bpy.data.materials.new("Painted stone and timber")
    mat.diffuse_color = (1, 1, 1, 1)
    mat.use_nodes = True
    p = mat.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (1, 1, 1, 1)
    p.inputs["Roughness"].default_value = 0.77
    attr = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    attr.layer_name = "Pigment"
    mat.node_tree.links.new(attr.outputs[0], p.inputs["Base Color"])
    geo.materials.append(mat)
    obj.name = geo.name = "castle-" + asset
    # Suppress degenerate triangles where clipped foundations meet the ground plane.
    bm = bmesh.new()
    bm.from_mesh(geo)
    bmesh.ops.dissolve_degenerate(bm, dist=0.00001, edges=list(bm.edges))
    bad = [f for f in bm.faces if f.calc_area() < 1e-7]
    if bad:
        bmesh.ops.delete(bm, geom=bad, context="FACES_ONLY")
    bm.to_mesh(geo)
    bm.free()
    geo.update()
    path = exports / (obj.name + ".glb")
    bpy.ops.export_scene.gltf(
        filepath=str(path),
        export_format="GLB",
        use_selection=True,
        export_yup=True,
        export_vertex_color="ACTIVE",
        export_normals=True,
        export_materials="EXPORT",
        export_animations=False,
        export_cameras=False,
        export_lights=False,
        export_texcoords=False,
        export_skins=False,
        export_morph=False,
    )
    with path.open("rb") as file:
        magic, version, total, n, kind = struct.unpack("<4sIIII", file.read(20))
        data = json.loads(file.read(n))
    assert kind == 0x4E4F534A and magic == b"glTF" and version == 2 and total == path.stat().st_size
    assert not data.get("images") and len(data["meshes"]) == 1 and len(data["materials"]) == 1
    [prim] = data["meshes"][0]["primitives"]
    assert "COLOR_0" in prim["attributes"]
    pos = data["accessors"][prim["attributes"]["POSITION"]]
    a, b = pos["min"], pos["max"]
    assert abs(a[1]) < 1e-5 and all(abs(a[i] + b[i]) < 1e-4 for i in [0, 2])
    triangles = data["accessors"][prim["indices"]]["count"] // 3
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    assert len(meshes) == 1
    check = meshes[0].data
    assert len(check.polygons) == triangles and len(check.color_attributes) > 0
    color = check.color_attributes[0]
    out = np.empty(len(color.data) * 4, dtype="f")
    color.data.foreach_get("color", out)
    assert np.ptp(out.reshape(-1, 4)[:, 0]) > 0.28
    print(
        "GLB OK",
        asset,
        triangles,
        "triangles",
        len(check.vertices),
        "vertices",
        a,
        b,
        path.stat().st_size,
        flush=True,
    )


for key in ("river", "coast", "alpine"):
    base = "castle-" + key
    source = blends / (base + ".blend")
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=True)
    scene = bpy.context.scene
    assert scene.camera and scene.objects.get("Fortress") and not bpy.data.libraries
    assert not [
        im.name for im in bpy.data.images if im.source == "FILE" and not im.packed_file and im.filepath
    ]
    assert Path(bpy.path.abspath(bpy.context.scene.render.filepath)).resolve() == images / (
        base + ".png"
    )
    print("BLEND OK", key, len(bpy.context.scene.objects), "objects", flush=True)
    export(key)
