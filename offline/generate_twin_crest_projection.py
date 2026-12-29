"""Twin Crest Projection: two floor fives cut through one profiled prism.

Millimetres. The lamp is an ideal point for a geometry study, not an LED model.
Run in Blender GUI through offline/gui_job_watcher.py.
"""
import json
import math
import os
import runpy
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

ROOT = Path(__file__).resolve().parents[1]
LIB = runpy.run_path(str(ROOT / 'designs/lanterns/2026-10-31/generate.py'), run_name='shade_mesh_library')
OUT = ROOT / 'designs/lanterns/2026-12-29'
OUT.mkdir(parents=True, exist_ok=True)
SLUG = 'twin-crest-projection'
REV = int(os.environ.get('CREST_REVISION', '0'))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# A profiled section is extruded in depth. The two uneven crests and central
# saddle are the primary unlit geometry. The inner prism opens through the base.
outer = [(-112, 0), (112, 0), (112, 145), (70, 195),
         (13, 154 if REV else 166), (-51, 187), (-112, 143)]
inner = [(-106, -3), (106, -3), (106, 142), (68, 184),
         (13, 144 if REV else 156), (-50, 177), (-106, 140)]

def prism(name, profile, front, rear):
    count = len(profile)
    verts = [(x, front, z) for x, z in profile] + [(x, rear, z) for x, z in profile]
    faces = []
    for tri in tessellate_polygon([[Vector((x, z, 0)) for x, z in profile]]):
        ids = [int(v) for v in tri]
        faces.extend((tuple(ids), tuple(v + count for v in ids[::-1])))
    for i in range(count):
        j = (i + 1) % count
        faces.append((i, j, j + count, i + count))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new(); bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    return obj

body = prism(SLUG, outer, -75, 70)
void = prism('open underside', inner, -68, 63)

def difference(cutter, name):
    bpy.context.view_layer.objects.active = body
    mod = body.modifiers.new(name, 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.solver = 'EXACT'
    mod.object = cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter, do_unlink=True)

difference(void, '7 mm front and rear / 6 mm side / 10 mm roof')

# Floor targets are separate thick open strokes. Their stagger is intentional:
# one roof section covers each, while their cast images have clear spacing.
base_path = [(27, -105), (-26, -105), (-27, -137), (13, -137),
             (26, -148), (27, -164), (19, -177), (4, -182), (-25, -182)]
targets = []
for offset_x, offset_y in [(-45, 0), (45, -9)]:
    targets.append([(x * .82 + offset_x, y + offset_y) for x, y in base_path])
stroke = 12 if REV else 10
source = (0, 30, 125)

def stroke_outline(points, width):
    normals = []
    for a, b in zip(points, points[1:]):
        dx, dy = b[0]-a[0], b[1]-a[1]
        length = math.hypot(dx, dy)
        normals.append((-dy/length, dx/length))
    left, right = [], []
    for i, p in enumerate(points):
        if i in (0, len(points)-1):
            normal = normals[0 if i == 0 else -1]
            scale = width/2
        else:
            normal = (normals[i-1][0]+normals[i][0], normals[i-1][1]+normals[i][1])
            divisor = normal[0]*normals[i][0]+normal[1]*normals[i][1]
            scale = min(width/2/max(divisor, .25), width*1.25)
        left.append((p[0]+normal[0]*scale, p[1]+normal[1]*scale))
        right.append((p[0]-normal[0]*scale, p[1]-normal[1]*scale))
    return left + right[::-1]

mask_bounds = []
for number, path in enumerate(targets, 1):
    outline = stroke_outline(path, stroke)
    mask = []
    for x, y in outline:
        t = 105/(30-y)
        mask.append((x*t, 125*(1-t)))
    mask_bounds.append([[round(min(p[k] for p in mask), 2), round(max(p[k] for p in mask), 2)] for k in (0, 1)])
    count = len(mask)
    # The cutter follows rays from the source to the floor. A straight
    # extrusion through a thick wall clips the lower edge of the cast glyph.
    verts = []
    for plane_y in (-85, -58):
        for x, y in outline:
            t = (30-plane_y)/(30-y)
            verts.append((x*t, plane_y, 125*(1-t)))
    faces = []
    for tri in tessellate_polygon([[Vector((x, z, 0)) for x, z in mask]]):
        ids = [int(v) for v in tri]
        faces.extend((tuple(ids), tuple(v+count for v in ids[::-1])))
    for i in range(count):
        j = (i+1) % count
        faces.append((i, j, count+j, count+i))
    mesh = bpy.data.meshes.new(f'five {number} solid')
    mesh.from_pydata(verts, [], faces); mesh.update()
    cutter = bpy.data.objects.new(f'five {number} solid', mesh)
    bpy.context.collection.objects.link(cutter)
    bm = bmesh.new(); bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh); bm.free()
    difference(cutter, f'floor five {number}')

bm = bmesh.new(); bm.from_mesh(body.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0001)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
audit = {
    'vertices': len(bm.verts), 'faces': len(bm.faces),
    'nonmanifold_edges': sum(not e.is_manifold for e in bm.edges),
    'signed_volume_mm3': bm.calc_volume(signed=True),
    'bounds_mm': [round(max(v.co[k] for v in bm.verts)-min(v.co[k] for v in bm.verts), 2) for k in range(3)],
    'source_mm': source, 'target_paths_xy_mm': targets,
    'target_stroke_mm': stroke, 'mask_bounds_xz_mm': mask_bounds,
    'nominal_access_mm': [212, 131],
}
bm.to_mesh(body.data); bm.free(); body.data.update()
(OUT/('audit-final.json' if REV else 'audit-initial.json')).write_text(json.dumps(audit, indent=2))

mat = LIB['material']('slate mineral', (.44, .56, .57) if REV else (.30, .41, .43), roughness=.68)
body.data.materials.append(mat)
scene = LIB['setup_scene'](SLUG, 195, (310, -245, 245) if REV else (260, -315, 250), 330)
scene.cycles.samples = 16
scene.render.resolution_x = 1080; scene.render.resolution_y = 960
scene.render.film_transparent = False
scene.view_settings.exposure = 1.6 if REV else .8
bpy.ops.object.light_add(type='AREA', location=(-160, -180, 270))
bpy.context.object.data.energy = 115000; bpy.context.object.data.size = 200
LIB['add_led'](source)
scene.render.filepath = str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')))
bpy.ops.render.render(write_still=True)
if REV:
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True); bpy.context.view_layer.objects.active = body
    bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')), export_selected_objects=True, apply_modifiers=True)
    bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')), export_format='GLB', use_selection=True, export_apply=True)
    scene.render.film_transparent = True
    scene.render.filepath = str(ROOT/'renders'/(SLUG+'.png'))
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(SLUG+'.blend')))
