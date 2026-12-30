"""Keel Aperture: swept oval shell with one inverse-projected floor 5.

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
REV = int(os.environ.get('KEEL_REVISION', '0'))
SLUG = 'keel-aperture'
OUT = ROOT / 'designs/lanterns/2026-12-30'
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# A twelve-vertex plan sweeps through three unequal levels. The front mask
# remains planar; the side and rear rails bow and lean to form a keel silhouette.
# The inner skin follows the same rule and is joined by the top and bottom rims.
base=[(-78,-75),(78,-75),(99,-58),(111,-24),(102,23),(69,65),
      (18,79),(-42,75),(-87,48),(-110,9),(-103,-36),(-91,-62)]
H=157 if REV else 170
n=len(base)
def ring(level,inner=False):
    points=[]
    for x,y in base:
        front=y==-75
        if level==0:
            xx,yy=x,y
        elif level==1:
            xx=x*(1.08 if not front else 1.0)+(0 if front else 8)
            yy=y if front else y*1.05+5
        else:
            xx=x*(.79 if not front else .93)+(0 if front else 15)
            yy=y if front else y*.76+5
        if inner:
            xx+=-7 if xx>0 else 7
            yy=-68 if front else yy+(-7 if yy>0 else 7)
        points.append((xx,yy))
    return points
outer=[ring(i) for i in range(3)]
inner=[ring(i,True) for i in range(3)]
levels=[0,H*.48,H]
verts=[]
for shells,zs in ((outer,levels),(inner,[0,H*.48,H-10])):
    for level,(rr,z) in enumerate(zip(shells,zs)):
        verts.extend((x,y,z + ((18*(y+75)/155) if REV and level==2 else 0)) for x,y in rr)
faces=[]
for shell in range(2):
    start=shell*3*n
    for level in range(2):
        a=start+level*n;b=a+n
        for i in range(n):
            j=(i+1)%n
            face=(a+i,a+j,b+j,b+i)
            faces.append(face if shell==0 else face[::-1])
for i in range(n):
    j=(i+1)%n
    faces.append((i,3*n+i,3*n+j,j))
for tri in tessellate_polygon([[Vector((x,y,0)) for x,y in outer[2]]]):
    faces.append(tuple(2*n+int(k) for k in tri))
for tri in tessellate_polygon([[Vector((x,y,0)) for x,y in inner[2]]]):
    faces.append(tuple(5*n+int(k) for k in tri[::-1]))
mesh=bpy.data.meshes.new('three-level swept keel')
mesh.from_pydata(verts,[],faces);mesh.update()
body=bpy.data.objects.new(SLUG,mesh);bpy.context.collection.objects.link(body)

# A continuous thick open stroke is traced on the floor then ray-mapped to
# the planar front. No typographic overlay appears in the public viewer.
path=[(34,-105),(-33,-105),(-34,-140),(17,-140),(32,-151),
      (34,-166),(27,-179),(11,-185),(-32,-185)]
stroke=14 if not REV else 17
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
outline=stroke_outline(path,stroke)
cut_verts=[]
for plane_y in (-85,-58):
    for x,y in outline:
        t=(30-plane_y)/(30-y)
        cut_verts.append((x*t,plane_y,125*(1-t)))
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
       'mask_bounds_xz_mm':[[round(min(p[k] for p in mask),2),round(max(p[k] for p in mask),2)] for k in (0,1)],
       'rule':'three-level bowed perimeter, planar front, open bottom, 7 mm nominal wall, 10 mm crown'}
bm.to_mesh(body.data);bm.free();body.data.update()
(OUT/('audit-final.json' if REV else 'audit-initial.json')).write_text(json.dumps(audit,indent=2))

mat=LIB['material']('limestone silver',(.71,.68,.58) if REV else (.42,.40,.34),roughness=.72)
body.data.materials.append(mat)
scene=LIB['setup_scene'](SLUG,H,(290,-250,205) if REV else (325,-290,270),325)
scene.cycles.samples=16
scene.render.resolution_x=1080;scene.render.resolution_y=960
scene.render.film_transparent=False
scene.view_settings.exposure=1.8 if REV else .75
bpy.ops.object.light_add(type='AREA',location=(-170,-160,260))
bpy.context.object.data.energy=150000;bpy.context.object.data.size=190
bpy.ops.object.light_add(type='AREA',location=(220,-70,210))
bpy.context.object.data.energy=105000;bpy.context.object.data.size=170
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
