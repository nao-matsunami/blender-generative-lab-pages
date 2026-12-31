"""Facet Fan Shade: three ray-mapped fan apertures in a ruled polygon shell.

Millimetres. The ideal point source is a geometry probe, not an LED measurement.
"""
import json
import os
import runpy
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

ROOT = Path(__file__).resolve().parents[1]
LIB = runpy.run_path(str(ROOT / 'designs/lanterns/2026-10-31/generate.py'), run_name='shade_mesh_library')
REV = int(os.environ.get('FAN_REVISION', '0'))
SLUG = 'facet-fan-shade'
OUT = ROOT / 'designs/lanterns/2026-12-31'
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# One ruled rise connects a wide, nine-corner ground ring to a narrow crown.
# The straight front is the optical plane. Planar bottom ring is continuous.
base=[(-66,-75),(66,-75),(94,-54),(106,-12),(86,47),(39,78),
      (-26,85),(-82,53),(-107,-11),(-92,-53)]
n=len(base)
H=174 if not REV else 158
def profile(upper=False,inner=False):
    p=[]
    for x,y in base:
        front=y==-75
        xx=(x*(.75 if upper else 1))+(10 if upper and not front else 0)
        yy=(-75 if front else y*(.84 if upper else 1)+(11 if upper else 0))
        if inner:
            xx+=7 if xx<0 else -7
            yy+=7 if yy<0 else -7
        p.append((xx,yy))
    return p
outer0,outer1=profile(),profile(True)
inner0,inner1=profile(inner=True),profile(True,True)
verts=[(x,y,z) for points,z in ((outer0,0),(outer1,H),(inner0,0),(inner1,H-10)) for x,y in points]
faces=[]
for start,reverse in ((0,False),(2*n,True)):
    for i in range(n):
        j=(i+1)%n
        f=(start+i,start+j,start+n+j,start+n+i)
        faces.append(f[::-1] if reverse else f)
for i in range(n):
    j=(i+1)%n
    faces.append((i,2*n+i,2*n+j,j))
for tri in tessellate_polygon([[Vector((x,y,0)) for x,y in outer1]]):
    faces.append(tuple(n+int(k) for k in tri))
for tri in tessellate_polygon([[Vector((x,y,0)) for x,y in inner1]]):
    faces.append(tuple(3*n+int(k) for k in tri[::-1]))
mesh=bpy.data.meshes.new('ruled decagonal shade')
mesh.from_pydata(verts,[],faces);mesh.update()
body=bpy.data.objects.new(SLUG,mesh);bpy.context.collection.objects.link(body)

# Three independently drawn floor targets, each cut as a prism along rays
# from the same ideal source. They are slim offset kites, not font glyphs.
source=(0,30,125)
targets=[]
for c in (-58,0,58):
    span=18 if not REV else 21
    targets.append([(c-span/2,-107),(c+span/2,-107),
                    (c+16+span/2,-168),(c+13,-184),
                    (c+10-span/2,-168)])
def ray_at(point,plane_y):
    x,y=point
    t=(source[1]-plane_y)/(source[1]-y)
    return (x*t,plane_y,source[2]*(1-t))
mask_bounds=[]
for idx,poly in enumerate(targets):
    mask=[ray_at(p,-75) for p in poly]
    mask_bounds.append([[round(min(v[k] for v in mask),2),round(max(v[k] for v in mask),2)] for k in (0,2)])
    m=len(poly)
    cv=[ray_at(p,plane) for plane in (-86,-56) for p in poly]
    cf=[]
    for tri in tessellate_polygon([[Vector((x,z,0)) for x,y,z in mask]]):
        ids=[int(k) for k in tri]
        cf.extend((tuple(ids),tuple(k+m for k in ids[::-1])))
    for i in range(m):
        j=(i+1)%m;cf.append((i,j,m+j,m+i))
    cm=bpy.data.meshes.new(f'fan ray cutter {idx}')
    cm.from_pydata(cv,[],cf);cm.update()
    cut=bpy.data.objects.new(f'fan ray cutter {idx}',cm);bpy.context.collection.objects.link(cut)
    bm=bmesh.new();bm.from_mesh(cm);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(cm);bm.free()
    bpy.context.view_layer.objects.active=body
    mod=body.modifiers.new(f'floor fan {idx}','BOOLEAN')
    mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cut,do_unlink=True)

bm=bmesh.new();bm.from_mesh(body.data)
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
audit={'vertices':len(bm.verts),'faces':len(bm.faces),
       'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),
       'signed_volume_mm3':bm.calc_volume(signed=True),
       'bounds_mm':[round(max(v.co[k] for v in bm.verts)-min(v.co[k] for v in bm.verts),2) for k in range(3)],
       'source_mm':source,'target_polygons_xy_mm':targets,'mask_bounds_xz_mm':mask_bounds,
       'rule':'one-stage ruled decagonal taper; three ray-cut kite apertures; 7 mm nominal wall, 10 mm crown; open bottom'}
bm.to_mesh(body.data);bm.free();body.data.update()
(OUT/('audit-final.json' if REV else 'audit-initial.json')).write_text(json.dumps(audit,indent=2))

mat=LIB['material']('warm graphite',(.54,.58,.56) if REV else (.27,.31,.30),roughness=.67)
body.data.materials.append(mat)
scene=LIB['setup_scene'](SLUG,H,(245,-305,230) if REV else (335,-290,265),330)
scene.cycles.samples=16
scene.render.resolution_x=1080;scene.render.resolution_y=960
scene.render.film_transparent=False
scene.view_settings.exposure=1.55 if REV else .8
bpy.ops.object.light_add(type='AREA',location=(-190,-190,265))
bpy.context.object.data.energy=160000;bpy.context.object.data.size=185
bpy.ops.object.light_add(type='AREA',location=(190,45,240))
bpy.context.object.data.energy=115000;bpy.context.object.data.size=190
LIB['add_led'](source)
scene.render.filepath=str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')))
bpy.ops.render.render(write_still=True)
if REV:
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True);bpy.context.view_layer.objects.active=body
    bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')),export_selected_objects=True,apply_modifiers=True)
    bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
    scene.render.film_transparent=True
    scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'))
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(SLUG+'.blend')))
