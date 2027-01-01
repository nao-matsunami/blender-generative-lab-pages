"""Torsion Crescent Shade: a twisted elliptical shell with one ray-mapped arc.

Coordinates are millimetres. Optical source is an ideal geometry probe only.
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
REV = int(os.environ.get('CRESCENT_REVISION', '0'))
SLUG = 'torsion-crescent-shade'
OUT = ROOT / 'designs/lanterns/2027-01-01'
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# A continuous floor annulus becomes an elliptical sixteen-sided shell. Each
# rise twists and contracts by a different amount; the crown is closed.
N = 24
height = 170 if not REV else 158
levels = [(0, 1.0, 0), (54, .96, 12 if REV else 6),
          (108, .86, 27 if REV else 17), (height, .72 if REV else .75, 47 if REV else 31)]
def ring(z, scale, twist, inset=0):
    rx, ry = 99*scale-inset, 78*scale-inset
    return [((rx*math.cos(a)+7*scale*math.sin(3*a)),
             ry*math.sin(a), z)
            for i in range(N) for a in [2*math.pi*i/N+math.radians(twist)]]
outer = [ring(*level) for level in levels]
inner = [ring(z if k<3 else z-10, scale, twist, 7) for k,(z,scale,twist) in enumerate(levels)]
rings = outer+inner
verts = [v for rr in rings for v in rr]
faces = []
for offset, reverse in ((0,False),(4,True)):
    for k in range(3):
        for i in range(N):
            j=(i+1)%N
            f=(N*(offset+k)+i,N*(offset+k)+j,N*(offset+k+1)+j,N*(offset+k+1)+i)
            faces.append(f[::-1] if reverse else f)
for i in range(N):
    j=(i+1)%N
    faces.append((i,4*N+i,4*N+j,j))
for k,reverse in ((3,False),(7,True)):
    vv=[Vector(p) for p in rings[k]]
    for tri in tessellate_polygon([vv]):
        f=tuple(k*N+int(v) for v in tri)
        faces.append(f[::-1] if reverse else f)
mesh=bpy.data.meshes.new('four-level torsion shell')
mesh.from_pydata(verts,[],faces);mesh.update()
body=bpy.data.objects.new(SLUG,mesh);bpy.context.collection.objects.link(body)

# The bright floor crescent is defined first, then every edge is mapped along
# a source ray to a cutter. The aperture is one continuous curved ribbon.
source=(0,30,125)
width=13 if not REV else 21
outer_r=42 if not REV else 50
inner_r=outer_r-width
angles=[math.radians(35+(290*i/24)) for i in range(25)]
target_y=-153 if not REV else -165
target=[(outer_r*math.cos(a),target_y+outer_r*math.sin(a)) for a in angles]
target += [(inner_r*math.cos(a),target_y+inner_r*math.sin(a)) for a in reversed(angles)]
def ray_at(p,plane_y):
    x,y=p
    t=(source[1]-plane_y)/(source[1]-y)
    return (x*t,plane_y,source[2]*(1-t))
front=[ray_at(p,-75) for p in target]
m=len(target)
cutverts=[ray_at(p,plane) for plane in (-96,-42) for p in target]
cutfaces=[]
for tri in tessellate_polygon([[Vector((x,z,0)) for x,y,z in front]]):
    ids=[int(v) for v in tri]
    cutfaces.extend((tuple(ids),tuple(v+m for v in ids[::-1])))
for i in range(m):
    j=(i+1)%m
    cutfaces.append((i,j,m+j,m+i))
cm=bpy.data.meshes.new('ray aperture cutter')
cm.from_pydata(cutverts,[],cutfaces);cm.update()
cut=bpy.data.objects.new('ray aperture cutter',cm);bpy.context.collection.objects.link(cut)
bm=bmesh.new();bm.from_mesh(cm);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(cm);bm.free()
bpy.context.view_layer.objects.active=body
mod=body.modifiers.new('floor crescent','BOOLEAN')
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
       'source_mm':source,'floor_crescent':{'center_xy_mm':[0,target_y],'outer_radius_mm':outer_r,'ribbon_width_mm':width,'angles_deg':[35,325]},
       'rule':'24-sector ellipse; four rising rings twisted 0/12/27/47 deg and contracted 1/.96/.86/.72 in final; 7 mm nominal radial wall, 10 mm crown, open continuous ground rim'}
bm.to_mesh(body.data);bm.free();body.data.update()
(OUT/('audit-final.json' if REV else 'audit-initial.json')).write_text(json.dumps(audit,indent=2))

mat=LIB['material']('chalk ceramic',(.58,.65,.65) if REV else (.29,.39,.40),roughness=.71)
body.data.materials.append(mat)
scene=LIB['setup_scene'](SLUG,height,(270,-315,225) if REV else (360,-300,260),350)
scene.cycles.samples=16
scene.render.resolution_x=1080;scene.render.resolution_y=960
scene.render.film_transparent=False
scene.view_settings.exposure=1.45 if REV else .8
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
