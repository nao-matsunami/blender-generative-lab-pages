"""Pleated Wing Beacon: a folded perimeter framing an inverse-projected floor 5.

All dimensions are millimetres. The source is an ideal point, not a measured LED.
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
REV = int(os.environ.get('BEACON_REVISION', '0'))
SLUG = 'pleated-wing-beacon'
OUT = ROOT / 'designs/lanterns/2026-12-27'
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# The front stays on the optical plane. Alternating side folds produce a
# tapered, scalloped perimeter; the sealed cap and bottom lip are continuous.
outer_bottom = [(-70,-75),(70,-75),(78,-52),(101,-29),(72,-6),(107,18),
                (72,41),(87,70),(31,65),(-34,68),(-84,71),(-73,40),
                (-107,18),(-72,-6),(-101,-29),(-78,-52)]
outer_top = [(x*(.76 if abs(x)<95 else .70), y if y==-75 else y*.78)
             for x,y in outer_bottom]
def inner_ring(outer):
    return [(x-(6 if x>0 else -6), -69 if y==-75 else y-(6 if y>0 else -6))
            for x,y in outer]
inner_bottom = inner_ring(outer_bottom)
inner_top = inner_ring(outer_top)
H = 170 if REV else 182
ROOF = 9
n=len(outer_bottom)
verts=[]
for ring,z in ((outer_bottom,0),(outer_top,H),(inner_bottom,0),(inner_top,H-ROOF)):
    verts.extend((x,y,z) for x,y in ring)
faces=[]
for i in range(n):
    j=(i+1)%n
    faces.extend(((i,j,n+j,n+i),(2*n+j,2*n+i,3*n+i,3*n+j),
                  (2*n+i,2*n+j,j,i)))
for tri in tessellate_polygon([[Vector((x,y,0)) for x,y in outer_top]]):
    faces.append(tuple(n+int(k) for k in tri))
for tri in tessellate_polygon([[Vector((x,y,0)) for x,y in inner_top]]):
    faces.append(tuple(3*n+int(k) for k in tri[::-1]))
mesh=bpy.data.meshes.new('sixteen-point folding rule')
mesh.from_pydata(verts,[],faces);mesh.update()
body=bpy.data.objects.new(SLUG,mesh);bpy.context.collection.objects.link(body)

# A continuous thick open stroke is traced on the floor then ray-mapped to
# the planar front. No typographic overlay appears in the public viewer.
path=[(34,-105),(-33,-105),(-34,-140),(17,-140),(32,-151),
      (34,-166),(27,-179),(11,-185),(-32,-185)]
stroke=15 if not REV else 18
def stroke_outline(points,width):
    normals=[]
    for a,b in zip(points,points[1:]):
        dx,dy=b[0]-a[0],b[1]-a[1];length=math.hypot(dx,dy)
        normals.append((-dy/length,dx/length))
    left=[];right=[]
    for i,p in enumerate(points):
        if i in (0,len(points)-1):
            normal=normals[0 if i==0 else -1];scale=width/2
        else:
            normal=(normals[i-1][0]+normals[i][0],normals[i-1][1]+normals[i][1])
            divisor=normal[0]*normals[i][0]+normal[1]*normals[i][1]
            scale=min(width/2/max(divisor,.25),width*1.25)
        left.append((p[0]+normal[0]*scale,p[1]+normal[1]*scale))
        right.append((p[0]-normal[0]*scale,p[1]-normal[1]*scale))
    return left+right[::-1]
source=(0,30,125)
def inverse_project(point):
    x,y=point;t=105/(30-y)
    return (x*t,125*(1-t))
mask=[inverse_project(p) for p in stroke_outline(path,stroke)]
m=len(mask)
cut_verts=[(x,y,z) for y in (-85,-59) for x,z in mask]
cut_faces=[]
for tri in tessellate_polygon([[Vector((x,z,0)) for x,z in mask]]):
    ids=[int(k) for k in tri]
    cut_faces.extend((tuple(ids),tuple(k+m for k in ids[::-1])))
for i in range(m):
    j=(i+1)%m;cut_faces.append((i,j,m+j,m+i))
cut_mesh=bpy.data.meshes.new('floor five cutting solid')
cut_mesh.from_pydata(cut_verts,[],cut_faces);cut_mesh.update()
cutter=bpy.data.objects.new('floor five cutter',cut_mesh)
bpy.context.collection.objects.link(cutter)
bm=bmesh.new();bm.from_mesh(cut_mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
bm.to_mesh(cut_mesh);bm.free()
bpy.context.view_layer.objects.active=body
mod=body.modifiers.new('inverse projected numeral','BOOLEAN')
mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.data.objects.remove(cutter,do_unlink=True)

bm=bmesh.new();bm.from_mesh(body.data)
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
audit={'vertices':len(bm.verts),'faces':len(bm.faces),
       'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),
       'signed_volume_mm3':bm.calc_volume(signed=True),
       'bounds_mm':[round(max(v.co[k] for v in bm.verts)-min(v.co[k] for v in bm.verts),2) for k in range(3)],
       'source_mm':source,'target_path_xy_mm':path,'target_stroke_mm':stroke,
       'mask_bounds_xz_mm':[[round(min(p[k] for p in mask),2),round(max(p[k] for p in mask),2)] for k in (0,1)]}
bm.to_mesh(body.data);bm.free();body.data.update()
(OUT/('audit-final.json' if REV else 'audit-initial.json')).write_text(json.dumps(audit,indent=2))

mat=LIB['material']('chalked celadon',(.62,.72,.69) if REV else (.33,.40,.40),roughness=.78)
body.data.materials.append(mat)
scene=LIB['setup_scene'](SLUG,H,(245,-300,210) if REV else (300,-250,235),315)
scene.cycles.samples=16
scene.render.resolution_x=1080;scene.render.resolution_y=960
scene.render.film_transparent=False
scene.view_settings.exposure=2.05 if REV else .85
bpy.ops.object.light_add(type='AREA',location=(-170,-160,260))
bpy.context.object.data.energy=105000;bpy.context.object.data.size=190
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
