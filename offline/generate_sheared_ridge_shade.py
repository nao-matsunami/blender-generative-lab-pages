"""Sheared Ridge Shade: a four-level sheared loft framing a floor 5.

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
REV = int(os.environ.get('RIDGE_REVISION', '0'))
SLUG = 'sheared-ridge-shade'
OUT = ROOT / 'designs/lanterns/2026-12-28'
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# Ten-sided ground plan, with a four-level shear field rather than repeated
# pleats. The planar front is held fixed for the optical aperture. The rear
# narrows and slides to the right; an inclined sealed crown forms the ridge.
footprint=[(-82,-75),(82,-75),(99,-42),(91,4),(50,61),
           (-28,67),(-91,38),(-106,-15),(-96,-51),(-82,-75)]
footprint=footprint[:-1]
H=158 if REV else 174
ROOF=9
n=len(footprint)
levels=(0,.30,.68,1)
def make_ring(u,inside=False):
    ring=[]
    for x,y in footprint:
        front=y==-75
        nx=x*(1-.22*u)+(0 if front else 16*u)
        ny=-75 if front else y*(1-.27*u)+5*u
        wave=(0 if front else 21*math.sin(u*math.pi)*math.sin((x+y)*.025))
        nx+=wave
        z=H*u-(0 if front else max(0,ny+75)*.09*u)+nx*.035*u
        if inside:
            nx-=6 if nx>0 else -6
            ny+=6 if front else (-6 if ny>0 else 6)
            if u==1:z-=ROOF
        ring.append((nx,ny,z))
    return ring
outer=[make_ring(u) for u in levels]
inner=[make_ring(u,True) for u in levels]
verts=[v for ring in outer+inner for v in ring]
crest_index=len(verts)
verts.append((24,-6,H+16 if REV else H+5))
faces=[]
for tier in range(3):
    for i in range(n):
        j=(i+1)%n
        a=tier*n;b=(tier+1)*n;c=(tier+4)*n;d=(tier+5)*n
        faces.extend(((a+i,a+j,b+j,b+i),(c+j,c+i,d+i,d+j)))
for i in range(n):
    j=(i+1)%n
    faces.append((4*n+i,4*n+j,j,i))
for i in range(n):
    faces.append((3*n+i,3*n+(i+1)%n,crest_index))
for tri in tessellate_polygon([[Vector((x,y,0)) for x,y,z in inner[-1]]]):
    faces.append(tuple(7*n+int(k) for k in tri[::-1]))
mesh=bpy.data.meshes.new('four-level sheared loft')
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

mat=LIB['material']('warm porcelain',(.79,.76,.65) if REV else (.49,.48,.43),roughness=.72)
body.data.materials.append(mat)
scene=LIB['setup_scene'](SLUG,H,(300,-265,210) if REV else (255,-325,245),315)
scene.cycles.samples=16
scene.render.resolution_x=1080;scene.render.resolution_y=960
scene.render.film_transparent=False
scene.view_settings.exposure=1.85 if REV else .75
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
