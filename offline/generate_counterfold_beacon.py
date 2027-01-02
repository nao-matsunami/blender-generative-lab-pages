"""Counterfold Beacon: low polygonal shell with two inverse-rayed folded cuts.

All dimensions are mm. The source is an ideal point for geometry study only.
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
REV = int(os.environ.get('COUNTERFOLD_REVISION', '0'))
SLUG = 'counterfold-beacon'
OUT = ROOT / 'designs/lanterns/2027-01-02'
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# Twenty sectors create a continuous standing rim. Height and radius vary by
# sector and level; the folds are in the body itself, without applied ribs.
N = 20
height = 155 if not REV else 145
levels = [(0, 1.0), (34, 1.08), (88, .93), (height, .68)]
def ring(z, scale, inset=0):
    result=[]
    for i in range(N):
        a=2*math.pi*i/N
        fold=1+.095*math.cos(5*a+.35)+.055*math.sin(3*a+.7)
        x=(101*scale-inset)*fold*math.cos(a) + (z/height)*16
        y=(83*scale-inset)*fold*math.sin(a) + (z/height)*9
        result.append((x,y,z))
    return result
outer=[ring(z,s) for z,s in levels]
inner=[ring(z if k<3 else z-10,s,7) for k,(z,s) in enumerate(levels)]
rings=outer+inner
verts=[v for rr in rings for v in rr]
faces=[]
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
mesh=bpy.data.meshes.new('counterfold shell')
mesh.from_pydata(verts,[],faces);mesh.update()
body=bpy.data.objects.new(SLUG,mesh);bpy.context.collection.objects.link(body)

# Two distinct bent floor strokes, reverse projected through only the front
# wall. These are non-letter optical targets; no glyph overlay is used.
source=(0,30,125)
targets=[
    [(-63,-126),(-43,-105),(-22,-126),(-8,-111),(0,-122),(-23,-151),(-43,-130),(-55,-143)],
    [(13,-178),(33,-159),(48,-171),(67,-147),(75,-159),(48,-192),(32,-179),(22,-190)],
]
if REV:
    targets=[
        [(-63,-109),(-35,-109),(-31,-153),(-47,-204),(-68,-204),(-51,-153)],
        [(16,-115),(38,-115),(59,-169),(39,-217),(18,-217),(39,-166)],
    ]
def ray_at(p,plane_y):
    x,y=p
    t=(source[1]-plane_y)/(source[1]-y)
    return (x*t,plane_y,source[2]*(1-t))
for n,target in enumerate(targets):
    m=len(target)
    cutverts=[ray_at(p,plane) for plane in (-112,-34) for p in target]
    cutfaces=[]
    front=[ray_at(p,-75) for p in target]
    for tri in tessellate_polygon([[Vector((x,z,0)) for x,y,z in front]]):
        ids=[int(v) for v in tri]
        cutfaces.extend((tuple(ids),tuple(v+m for v in ids[::-1])))
    for i in range(m):
        j=(i+1)%m
        cutfaces.append((i,j,m+j,m+i))
    cm=bpy.data.meshes.new('ray cutter')
    cm.from_pydata(cutverts,[],cutfaces);cm.update()
    cut=bpy.data.objects.new('ray cutter',cm);bpy.context.collection.objects.link(cut)
    bm=bmesh.new();bm.from_mesh(cm);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(cm);bm.free()
    bpy.context.view_layer.objects.active=body
    mod=body.modifiers.new('folded floor stroke '+str(n+1),'BOOLEAN')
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
       'source_mm':source,'floor_targets_xy_mm':targets,
       'rule':'20-sector fivefold radial fold plus threefold bias; four height rings, two ray-cut bent apertures; 7 mm nominal radial inset, 10 mm crown depth, continuous open ground rim'}
bm.to_mesh(body.data);bm.free();body.data.update()
(OUT/('audit-final.json' if REV else 'audit-initial.json')).write_text(json.dumps(audit,indent=2))

mat=LIB['material']('pale basalt',(.54,.58,.55) if REV else (.28,.34,.33),roughness=.78)
body.data.materials.append(mat)
scene=LIB['setup_scene'](SLUG,height,(105,-355,205) if REV else (355,-300,245),350)
scene.cycles.samples=16
scene.render.resolution_x=1080;scene.render.resolution_y=960
scene.render.film_transparent=False
scene.view_settings.exposure=1.4 if REV else .85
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
