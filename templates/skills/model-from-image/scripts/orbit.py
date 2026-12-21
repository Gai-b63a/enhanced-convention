"""Render a frozen top-level collection from matching orthographic cameras."""
import argparse
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

p = argparse.ArgumentParser()
p.add_argument("collection")
p.add_argument("output", type=Path)
p.add_argument("--target", nargs=3, type=float, required=True)
p.add_argument("--scale", type=float, required=True)
p.add_argument("--size", nargs=2, type=int, default=(540, 720))
p.add_argument("--elevation", type=float, default=0)
m = p.add_mutually_exclusive_group(required=True)
m.add_argument("--count", type=int)
m.add_argument("--angles", type=float, nargs="+")
a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
if a.scale <= 0 or min(a.size) <= 0 or (a.count is not None and a.count < 2):
    p.error("Invalid scale, size or frame count")
scene = bpy.context.scene
layers = bpy.context.view_layer.layer_collection.children
if a.collection not in layers.keys():
    p.error("Expected a top-level collection")
for layer in layers:
    layer.exclude = layer.name != a.collection
data = bpy.data.cameras.new("Comparison")
data.type = 'ORTHO'
data.ortho_scale = a.scale
data.clip_start = a.scale * .001
data.clip_end = a.scale * 20
camera = bpy.data.objects.new("Comparison", data)
scene.collection.objects.link(camera)
scene.camera = camera
r = scene.render
r.engine = 'BLENDER_WORKBENCH'
r.resolution_x, r.resolution_y = a.size
r.pixel_aspect_x = r.pixel_aspect_y = 1
r.resolution_percentage = 100
r.use_border = r.use_compositing = r.use_sequencer = False
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGB'
r.use_file_extension = True
scene.view_settings.view_transform = 'Standard'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'MATERIAL'
a.output.mkdir(parents=True, exist_ok=True)
e = math.radians(a.elevation)
angles = [360*i/a.count for i in range(a.count)] if a.count else a.angles
for i, angle in enumerate(angles):
    path = a.output / (f"{i:05}.png" if a.count else f"view-{angle%360:g}.png")
    if path.exists():
        raise FileExistsError(path)
    t = math.radians(angle)
    offset = Vector((math.sin(t)*math.cos(e), -math.cos(t)*math.cos(e), math.sin(e)))
    camera.location = Vector(a.target) + offset * a.scale * 3
    camera.rotation_euler = (math.pi/2-e, 0, t)
    r.filepath = str(path.resolve())
    bpy.ops.render.render(write_still=True)
