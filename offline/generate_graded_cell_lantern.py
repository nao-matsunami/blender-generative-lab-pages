"""Graded Cell Lantern: one continuous tapered shell with analytic cell apertures (mm)."""
import math, os, json, runpy
from pathlib import Path
import bpy, bmesh
ROOT=Path(__file__).resolve().parents[1]
LIB=runpy.run_path(str(ROOT/'designs/lanterns/2026-10-31/generate.py'),run_name='shade_mesh_library')
REV=int(os.environ.get('CELL_REVISION','0')); SLUG='graded-cell-lantern'
N=11; Z=[0,18,41,64,87,110,133,150]; WALL=5.; H=150.
verts=[]; faces=[]
def put(p):verts.append(p);return len(verts)-1
def point(u,z,side):
 t=z/H;a=2*math.pi*u/N+.12*math.sin(math.pi*t)
 r=80-8*t+3*math.sin(3*a+2*t)-WALL*side
 return (r*math.cos(a),r*math.sin(a),z)
grid=[[[put(point(i,Z[j],s)) for i in range(N)] for j in range(len(Z))] for s in (0,1)]
def g(s,j,i):return grid[s][j][i%N]
for j in range(len(Z)-1):
 for i in range(N):
  if j==0:
   for s in (0,1):faces.append((g(s,j,i),g(s,j,i+1),g(s,j+1,i+1),g(s,j+1,i)) if s==0 else (g(s,j+1,i),g(s,j+1,i+1),g(s,j,i+1),g(s,j,i)))
   continue
  # Cell's aperture is a tapered quadrilateral, with analytic edges.
  inset=(.19 if REV else .28)+.055*math.sin(.8*j+1.3*i)
  low=Z[j]; high=Z[j+1]
  holes=[]
  for s in (0,1):
   q=[put(point(i+inset,low+(high-low)*inset,s)),put(point(i+1-inset,low+(high-low)*inset,s)),put(point(i+1-inset,high-(high-low)*inset,s)),put(point(i+inset,high-(high-low)*inset,s))]
   holes.append(q)
   o=[g(s,j,i),g(s,j,i+1),g(s,j+1,i+1),g(s,j+1,i)]
   for k in range(4):
    f=(o[k],o[(k+1)%4],q[(k+1)%4],q[k]);faces.append(f if s==0 else tuple(reversed(f)))
  for k in range(4):faces.append((holes[0][k],holes[1][k],holes[1][(k+1)%4],holes[0][(k+1)%4]))
for i in range(N):
 faces.append((g(0,0,i+1),g(0,0,i),g(1,0,i),g(1,0,i+1)))
 faces.append((g(0,len(Z)-1,i),g(0,len(Z)-1,i+1),g(1,len(Z)-1,i+1),g(1,len(Z)-1,i)))
mesh=bpy.data.meshes.new(SLUG);mesh.from_pydata(verts,[],faces);mesh.update()
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
obj=bpy.data.objects.new(SLUG,mesh);bpy.context.collection.objects.link(obj)
bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.00001);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
audit={'vertices':len(bm.verts),'faces':len(bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'signed_volume_mm3':bm.calc_volume(signed=True),'bounds_mm':[round(max(v.co[k] for v in bm.verts)-min(v.co[k] for v in bm.verts),2) for k in range(3)]}
bm.to_mesh(mesh);bm.free();mesh.update()
out=ROOT/'designs/lanterns/2026-12-22';out.mkdir(parents=True,exist_ok=True)
(out/('audit-final.json' if REV else 'audit-initial.json')).write_text(json.dumps(audit,indent=2))
mat=LIB['material']('warm_porcelain',(.72,.75,.72) if REV else (.48,.51,.51),roughness=.55);obj.data.materials.append(mat)
scene=LIB['setup_scene'](SLUG,H,(240,-310,170) if REV else (290,-290,205),270)
scene.cycles.samples=16;scene.render.resolution_x=1080;scene.render.resolution_y=960
scene.render.film_transparent=False;scene.view_settings.exposure=2.3 if REV else 1.0
bpy.ops.object.light_add(type='AREA',location=(-170,-150,230));bpy.context.object.data.energy=100000;bpy.context.object.data.size=170
LIB['add_led']((0,0,70))
scene.render.filepath=str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')));bpy.ops.render.render(write_still=True)
if REV:
 bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
 bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')),export_selected_objects=True,apply_modifiers=True)
 bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
 scene.render.film_transparent=True;scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'));bpy.ops.render.render(write_still=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(SLUG+'.blend')))
