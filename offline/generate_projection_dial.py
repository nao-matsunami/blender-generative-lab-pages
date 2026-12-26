"""Projection Dial: two indexed inverse-projected openings in a broad shade.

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
REV = int(os.environ.get('DIAL_REVISION', '0'))
SLUG = 'projection-dial'
OUT = ROOT / 'designs/lanterns/2026-12-26'
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# Broad opposed optical panels are joined by four angled return faces.
# The flattened, low crown and flared ends distinguish the preceding monolith.
outer_bottom = [(-84,-75),(84,-75),(107,-43),(103,37),(82,75),(-82,75),(-105,35),(-110,-40)]
outer_top    = [(-70,-75),(70,-75),(94,-43),(90,34),(68,75),(-68,75),(-91,32),(-98,-40)]
inner_bottom = [(-78,-69),(78,-69),(100,-40),(97,34),(77,69),(-77,69),(-99,32),(-103,-38)]
inner_top    = [(-64,-69),(64,-69),(87,-40),(84,31),(63,69),(-63,69),(-85,29),(-91,-38)]
H = 146 if REV else 144
ROOF = 9
n = len(outer_bottom)
outer_rings = [(outer_bottom,0)]
if REV:
    grip=[(x*1.07, y if abs(y)==75 else y*1.05) for x,y in outer_bottom]
    outer_rings += [(grip,5),(grip,16),(outer_bottom,23)]
outer_rings += [(outer_top,H)]
vertices=[]
for ring,z in outer_rings+[(inner_bottom,0),(inner_top,H-ROOF)]:
    vertices.extend((x,y,z) for x,y in ring)
faces=[]
for ring_index in range(len(outer_rings)-1):
    for i in range(n):
        j=(i+1)%n
        a=ring_index*n;b=(ring_index+1)*n
        faces.append((a+i,a+j,b+j,b+i))
last_outer=(len(outer_rings)-1)*n
first_inner=len(outer_rings)*n
last_inner=(len(outer_rings)+1)*n
for i in range(n):
    j=(i+1)%n
    faces.append((first_inner+j,first_inner+i,last_inner+i,last_inner+j))
    faces.append((first_inner+i,first_inner+j,j,i))
faces.append(tuple(range(last_outer,last_outer+n)))
faces.append(tuple(range(last_inner+n-1,last_inner-1,-1)))
mesh=bpy.data.meshes.new('opposed panel shade and open foot')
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

source=(0,30,125)
def inverse_project(point):
    x,y=point
    t=(source[1]-(-75))/(source[1]-y)
    return (x*t,source[2]*(1-t))
five_outline=stroke_outline(path,15 if not REV else 17)
# One continuous polygon makes the arrow; its shape is a deliberate second
# state rather than a separately painted projection.
arrow_outline=[(-37,-151),(8,-151),(8,-169),(39,-143),(8,-117),(8,-135),(-37,-135)]
def cut_target(name, target, reverse=False):
    mask=[inverse_project(p) for p in target]
    if reverse:
        cut_vertices=[(-x,y,z) for y in (59,85) for x,z in mask]
    else:
        cut_vertices=[(x,y,z) for y in (-85,-59) for x,z in mask]
    m=len(mask);cut_faces=[]
    for tri in tessellate_polygon([[Vector((x,z,0)) for x,z in mask]]):
        ids=list(tri)
        cut_faces.append(tuple(ids));cut_faces.append(tuple(i+m for i in ids[::-1]))
    for i in range(m):
        j=(i+1)%m;cut_faces.append((i,j,m+j,m+i))
    cut_mesh=bpy.data.meshes.new(name+' cutting solid')
    cut_mesh.from_pydata(cut_vertices,[],cut_faces);cut_mesh.update()
    cutter=bpy.data.objects.new(name+' cutting solid',cut_mesh)
    bpy.context.collection.objects.link(cutter)
    bm=bmesh.new();bm.from_mesh(cut_mesh);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(cut_mesh);bm.free()
    bpy.context.view_layer.objects.active=body
    mod=body.modifiers.new(name,'BOOLEAN')
    mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
    return mask
five_mask=cut_target('floor five',five_outline)
arrow_mask=cut_target('floor arrow',arrow_outline,True)

# A separate stationary rear cowl stays aligned with the light core while the
# outer shade turns. It blocks the aperture facing away from the reading zone.
# Its location is an optical study; no commercial LED fit or attachment is set.
cowl_profile=[(47,0),(65,0),(65,130),(59,130),(59,14),(47,14)]
cowl_half_width=45
cowl_vertices=[(x,y,z) for x in (-cowl_half_width,cowl_half_width) for y,z in cowl_profile]
cowl_count=len(cowl_profile)
cowl_faces=[]
for tri in tessellate_polygon([[Vector((y,z,0)) for y,z in cowl_profile]]):
    ids=list(tri)
    cowl_faces.append(tuple(ids))
    cowl_faces.append(tuple(i+cowl_count for i in ids[::-1]))
for i in range(cowl_count):
    j=(i+1)%cowl_count
    cowl_faces.append((i,j,cowl_count+j,cowl_count+i))
cowl_mesh=bpy.data.meshes.new('stationary L-section rear cowl')
cowl_mesh.from_pydata(cowl_vertices,[],cowl_faces);cowl_mesh.update()
cowl=bpy.data.objects.new('rear-baffle',cowl_mesh)
bpy.context.collection.objects.link(cowl)
cowl_bm=bmesh.new();cowl_bm.from_mesh(cowl_mesh)
bmesh.ops.recalc_face_normals(cowl_bm,faces=cowl_bm.faces)
cowl_audit={'vertices':len(cowl_bm.verts),'faces':len(cowl_bm.faces),
            'nonmanifold_edges':sum(not e.is_manifold for e in cowl_bm.edges),
            'signed_volume_mm3':cowl_bm.calc_volume(signed=True),
            'bounds_mm':[round(max(v.co[k] for v in cowl_bm.verts)-min(v.co[k] for v in cowl_bm.verts),2) for k in range(3)]}
cowl_bm.to_mesh(cowl_mesh);cowl_bm.free();cowl_mesh.update()

bm=bmesh.new();bm.from_mesh(body.data)
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
audit={'vertices':len(bm.verts),'faces':len(bm.faces),
       'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),
       'signed_volume_mm3':bm.calc_volume(signed=True),
       'bounds_mm':[round(max(v.co[k] for v in bm.verts)-min(v.co[k] for v in bm.verts),2) for k in range(3)],
       'source_mm':source,'target_path_xy_mm':path,'target_stroke_mm':17 if REV else 15,
       'states_deg':{'five':0,'arrow':180},
       'stationary_rear_baffle':cowl_audit,
       'five_mask_bounds_xz_mm':[[round(min(p[k] for p in five_mask),2),round(max(p[k] for p in five_mask),2)] for k in (0,1)],
       'arrow_mask_bounds_xz_mm':[[round(min(p[k] for p in arrow_mask),2),round(max(p[k] for p in arrow_mask),2)] for k in (0,1)]}
bm.to_mesh(body.data);bm.free();body.data.update()
(OUT/('audit-final.json' if REV else 'audit-initial.json')).write_text(json.dumps(audit,indent=2))

mat=LIB['material']('pale mineral dial',(.70,.72,.68) if REV else (.45,.48,.48),roughness=.66)
body.data.materials.append(mat)
cowl.data.materials.append(LIB['material']('stationary graphite cowl',(.13,.15,.14),roughness=.85))
scene=LIB['setup_scene'](SLUG,H,(260,-290,205) if REV else (290,-260,220),310)
scene.cycles.samples=16
scene.render.resolution_x=1080;scene.render.resolution_y=960
scene.render.film_transparent=False
scene.view_settings.exposure=1.9 if REV else .9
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
    bpy.ops.object.select_all(action='DESELECT')
    cowl.select_set(True);bpy.context.view_layer.objects.active=cowl
    bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'-baffle.stl')),export_selected_objects=True,apply_modifiers=True)
    body.select_set(True);bpy.context.view_layer.objects.active=body
    bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
    scene.render.film_transparent=True
    scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'))
    bpy.ops.render.render(write_still=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(SLUG+'.blend')))
