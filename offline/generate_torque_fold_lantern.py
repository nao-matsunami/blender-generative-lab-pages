"""Torque Fold Lantern: a five-fold turning shell with a belt of diamond voids (mm)."""
import math, os, runpy, json
from pathlib import Path
import bpy, bmesh

ROOT=Path(__file__).resolve().parents[1]
LIB=runpy.run_path(str(ROOT/'designs/lanterns/2026-10-31/generate.py'),run_name='shade_mesh_library')
SLUG='torque-fold-lantern'; REV=int(os.environ.get('TORQUE_REVISION','0'))
H=162.; WALL=5.2; TAU=2*math.pi; FOLDS=5

def radius(a,z):
    u=z/H
    return 67+16*u+5.5*math.cos(FOLDS*(a-.19*u))

def diamond(angle,half_width,lo,hi):
    ca,sa=math.cos(angle),math.sin(angle)
    profile=[(-half_width,(lo+hi)/2),(0,lo),(half_width,(lo+hi)/2),(0,hi)]
    verts=[]
    for r in (48.,115.):
        for t,z in profile:verts.append((ca*r-sa*t,sa*r+ca*t,z))
    faces=[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]
    mesh=bpy.data.meshes.new('diamond_cut');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new('diamond_cut',mesh);bpy.context.collection.objects.link(ob)
    return ob

def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
    mat=LIB['material']('warm_limestone',(.85,.83,.76) if REV else (.44,.45,.42),roughness=.76)
    N=240;M=100;verts=[];faces=[]
    for side in (0,1):
        for j in range(M+1):
            z=H*j/M
            for i in range(N):
                a=TAU*i/N;r=radius(a,z)-WALL*side
                verts.append((r*math.cos(a),r*math.sin(a),z))
    def v(s,j,i):return s*(M+1)*N+j*N+i%N
    for j in range(M):
        for i in range(N):
            q=(i+1)%N
            faces.extend(((v(0,j,i),v(0,j,q),v(0,j+1,q),v(0,j+1,i)),(v(1,j+1,i),v(1,j+1,q),v(1,j,q),v(1,j,i))))
    for i in range(N):
        q=(i+1)%N
        faces.extend(((v(0,0,q),v(0,0,i),v(1,0,i),v(1,0,q)),(v(0,M,i),v(0,M,q),v(1,M,q),v(1,M,i))))
    mesh=bpy.data.meshes.new(SLUG+'_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(SLUG,mesh);bpy.context.collection.objects.link(ob);mesh.materials.append(mat)
    for k in range(FOLDS):
        cut=diamond(TAU*(k+.12)/FOLDS,37 if REV else 27,26 if REV else 32,132 if REV else 121)
        mod=ob.modifiers.new('diamond_void','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
        bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cut,do_unlink=True)
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    audit={'vertices':len(bm.verts),'faces':len(bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'signed_volume_mm3':bm.calc_volume(signed=True),'bounds_mm':[round(max(v.co[i] for v in bm.verts)-min(v.co[i] for v in bm.verts),2) for i in range(3)]}
    bm.to_mesh(mesh);bm.free();mesh.update()
    out=ROOT/'designs/lanterns/2026-12-16';out.mkdir(parents=True,exist_ok=True);(out/'audit.json').write_text(json.dumps(audit,indent=2))
    scene=LIB['setup_scene'](SLUG,H,(215,-245,155) if REV else (250,-270,205),285)
    scene.cycles.samples=16;scene.render.resolution_x=1080;scene.render.resolution_y=960;scene.render.film_transparent=False
    scene.view_settings.exposure=1.9 if REV else .6
    bpy.ops.object.light_add(type='AREA',location=(-170,-150,230));bpy.context.object.data.energy=85000;bpy.context.object.data.size=170
    LIB['add_led']((0,0,65))
    scene.render.filepath=str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')));bpy.ops.render.render(write_still=True)
    if REV:
        bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
        bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')),export_selected_objects=True,apply_modifiers=True)
        bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
        scene.render.film_transparent=True;scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'));bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(out/(SLUG+'.blend')))
if __name__=='__main__':main()
