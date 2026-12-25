"""Floor Five Monolith: inverse-projected numeral aperture in a capped, tapered shade.

All coordinates are millimetres. The floor glyph and source are virtual design
assumptions, not measurements of a rechargeable lamp.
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
REV = int(os.environ.get('FIVE_REVISION', '0'))
SLUG = 'floor-five-monolith'
OUT = ROOT / 'designs/lanterns/2026-12-25'
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# A broad asymmetrical base narrows towards a sealed crown. The back has a
# shallow central crease; the front remains exactly on y=-75 for the ray map.
outer_bottom = [(-78,-75),(78,-75),(91,-18),(67,68),(8,79),(-61,62),(-88,3)]
outer_top    = [(-62,-75),(62,-75),(72,-20),(51,61),(15,68),(-49,52),(-70,2)]
inner_bottom = [(-72,-69),(72,-69),(84,-17),(62,62),(8,73),(-55,56),(-82,3)]
inner_top    = [(-56,-69),(56,-69),(66,-19),(46,55),(14,62),(-44,46),(-64,2)]
H = 152 if REV else 170
ROOF = 8
n = len(outer_bottom)
vertices=[]
for ring,z in ((outer_bottom,0),(outer_top,H),(inner_bottom,0),(inner_top,H-ROOF)):
    vertices.extend((x,y,z) for x,y in ring)
faces=[]
for i in range(n):
    j=(i+1)%n
    faces.extend(((i,j,n+j,n+i),
                  (2*n+j,2*n+i,3*n+i,3*n+j),
                  (2*n+i,2*n+j,j,i)))
faces.append(tuple(range(n,2*n)))
faces.append(tuple(range(4*n-1,3*n-1,-1)))
mesh=bpy.data.meshes.new('tapered sealed roof and open foot')
mesh.from_pydata(vertices,[],faces)
mesh.update()
body=bpy.data.objects.new(SLUG,mesh)
bpy.context.collection.objects.link(body)

# Single connected open stroke on the floor, viewed from the near side.
# Floor target: top -105, bottom -185 in y. A mitered 2D offset makes one
# closed continuous aperture, with no isolated numeral island or supports.
path=[(34,-105),(-33,-105),(-34,-140),(17,-140),(32,-151),(34,-166),
      (27,-179),(11,-185),(-32,-185)]
stroke=13 if REV == 0 else 17
def stroke_outline(points,width):
    directions=[]; normals=[]
    for a,b in zip(points,points[1:]):
        dx,dy=b[0]-a[0],b[1]-a[1]
        length=math.hypot(dx,dy)
        directions.append((dx/length,dy/length))
        normals.append((-dy/length,dx/length))
    left=[];right=[]
    for i,p in enumerate(points):
        if i==0 or i==len(points)-1:
            normal=normals[0] if i==0 else normals[-1]
            scale=width/2
        else:
            normal=(normals[i-1][0]+normals[i][0],normals[i-1][1]+normals[i][1])
            divisor=normal[0]*normals[i][0]+normal[1]*normals[i][1]
            scale=min(width/2/max(divisor,.25),width*1.25)
        left.append((p[0]+normal[0]*scale,p[1]+normal[1]*scale))
        right.append((p[0]-normal[0]*scale,p[1]-normal[1]*scale))
    return left+right[::-1]

floor_outline=stroke_outline(path,stroke)
source=(0,30,125)
def inverse_project(point):
    x,y=point
    t=(source[1]-(-75))/(source[1]-y)
    return (x*t,source[2]*(1-t))
mask_outline=[inverse_project(p) for p in floor_outline]
cut_vertices=[(x,y,z) for y in (-85,-59) for x,z in mask_outline]
m=len(mask_outline)
cut_faces=[]
for tri in tessellate_polygon([[Vector((x,z,0)) for x,z in mask_outline]]):
    ids=list(tri)
    cut_faces.append(tuple(ids))
    cut_faces.append(tuple(i+m for i in ids[::-1]))
for i in range(m):
    j=(i+1)%m
    cut_faces.append((i,j,m+j,m+i))
cut_mesh=bpy.data.meshes.new('inverse projected continuous five')
cut_mesh.from_pydata(cut_vertices,[],cut_faces)
cut_mesh.update()
cutter=bpy.data.objects.new('floor five mask volume',cut_mesh)
bpy.context.collection.objects.link(cutter)
bm=bmesh.new();bm.from_mesh(cut_mesh)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
bm.to_mesh(cut_mesh);bm.free()
bpy.context.view_layer.objects.active=body
mod=body.modifiers.new('inverse floor mask','BOOLEAN')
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
       'mask_bounds_xz_mm':[[round(min(p[k] for p in mask_outline),2),round(max(p[k] for p in mask_outline),2)] for k in (0,1)]}
bm.to_mesh(body.data);bm.free();body.data.update()
(OUT/('audit-final.json' if REV else 'audit-initial.json')).write_text(json.dumps(audit,indent=2))

mat=LIB['material']('warm ceramic graphite',(.66,.66,.61) if REV else (.38,.39,.38),roughness=.72)
body.data.materials.append(mat)
scene=LIB['setup_scene'](SLUG,H,(235,-310,215) if REV else (300,-260,220),300)
scene.cycles.samples=16
scene.render.resolution_x=1080;scene.render.resolution_y=960
scene.render.film_transparent=False
scene.view_settings.exposure=2.0 if REV else .8
bpy.ops.object.light_add(type='AREA',location=(-170,-160,260))
bpy.context.object.data.energy=105000
bpy.context.object.data.size=190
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
