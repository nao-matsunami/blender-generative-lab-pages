"""Arc Projection Shade: a folded closed skin with three deliberate wall apertures (mm)."""
import math, os, json, runpy
from pathlib import Path
import bpy, bmesh
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
LIB=runpy.run_path(str(ROOT/'designs/lanterns/2026-10-31/generate.py'),run_name='shade_mesh_library')
REV=int(os.environ.get('ARC_REVISION','0'))
SLUG='arc-projection-shade'
OUT=ROOT/'designs/lanterns/2026-12-23';OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)

# Six irregular folded planes; the front plane is flat for a controlled projection.
outer=[(-72,-75),(72,-75),(84,-37),(73,42),(27,68),(-52,58),(-81,9)]
inner=[(-66,-69),(66,-69),(78,-35),(67,37),(26,62),(-47,52),(-75,7)]
height=170
v=[];f=[]
for ring in (outer,inner):
 for z in (0,height):
  v.extend([(x,y,z) for x,y in ring])
n=len(outer)
def idx(s,z,i):return s*2*n+z*n+i%n
for i in range(n):
 j=(i+1)%n
 f.extend([(idx(0,0,i),idx(0,0,j),idx(0,1,j),idx(0,1,i)),
           (idx(1,1,i),idx(1,1,j),idx(1,0,j),idx(1,0,i)),
           (idx(0,1,i),idx(0,1,j),idx(1,1,j),idx(1,1,i)),
           (idx(1,0,i),idx(1,0,j),idx(0,0,j),idx(0,0,i))])
mesh=bpy.data.meshes.new('folded seven-plane body');mesh.from_pydata(v,[],f);mesh.update()
body=bpy.data.objects.new(SLUG,mesh);bpy.context.collection.objects.link(body)

def arc_cutter(number,center,half_width,amplitude,tilt,slot):
    # A sealed ribbon prism cuts the front wall. Each segment follows an analytic parabola.
    count=48;vertices=[];faces=[]
    for y in (-83,-61):
      for side in (-1,1):
       for k in range(count+1):
        u=-1+2*k/count;x=half_width*u
        z=center+amplitude*(1-u*u)+tilt*u+side*slot/2
        vertices.append((x,y,z))
    for k in range(count):
      a=k; b=k+1; c=(count+1)+k; d=c+1; offset=2*(count+1)
      faces.extend([(a,b,d,c),(a+offset,c+offset,d+offset,b+offset),
                    (a,a+offset,b+offset,b),(c,d,d+offset,c+offset)])
    back=2*(count+1)
    faces.append((0,count+1,back+count+1,back))
    faces.append((count,back+count,back+2*count+1,2*count+1))
    m=bpy.data.meshes.new(f'arc-{number}');m.from_pydata(vertices,[],faces);m.update()
    o=bpy.data.objects.new(f'arc aperture {number}',m);bpy.context.collection.objects.link(o)
    return o

widths=[55,49,42] if REV else [46,42,37]
for i,(center,hw,amp,tilt) in enumerate(zip((49,91,132),widths,(10,-6,8),(6,-7,4))):
 cutter=arc_cutter(i,center,hw,amp,tilt,10 if REV else 8)
 bpy.context.view_layer.objects.active=body
 mod=body.modifiers.new(f'arc_{i}','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
 bpy.ops.object.modifier_apply(modifier=mod.name)
 bpy.data.objects.remove(cutter,do_unlink=True)

bm=bmesh.new();bm.from_mesh(body.data)
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
audit={'vertices':len(bm.verts),'faces':len(bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'signed_volume_mm3':bm.calc_volume(signed=True),'bounds_mm':[round(max(v.co[k] for v in bm.verts)-min(v.co[k] for v in bm.verts),2) for k in range(3)]}
bm.to_mesh(body.data);bm.free();body.data.update()
(OUT/('audit-final.json' if REV else 'audit-initial.json')).write_text(json.dumps(audit,indent=2))
mat=LIB['material']('chalk aluminium',(.73,.76,.73) if REV else (.48,.52,.52),roughness=.63);body.data.materials.append(mat)
scene=LIB['setup_scene'](SLUG,height,(105,-345,175) if REV else (290,-280,220),290)
scene.cycles.samples=16;scene.render.resolution_x=1080;scene.render.resolution_y=960
scene.render.film_transparent=False;scene.view_settings.exposure=2.15 if REV else 1.0
bpy.ops.object.light_add(type='AREA',location=(-180,-150,240));bpy.context.object.data.energy=100000;bpy.context.object.data.size=190
LIB['add_led']((0,20,85))
scene.render.filepath=str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')))
bpy.ops.render.render(write_still=True)
if REV:
 bpy.ops.object.select_all(action='DESELECT');body.select_set(True);bpy.context.view_layer.objects.active=body
 bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')),export_selected_objects=True,apply_modifiers=True)
 bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
 scene.render.film_transparent=True;scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'));bpy.ops.render.render(write_still=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(OUT/(SLUG+'.blend')))
