"""Low asymmetrical basin with a sequence of inclined elliptical apertures, mm."""
import math, os, runpy, json
from pathlib import Path
import bpy, bmesh
ROOT=Path(__file__).resolve().parents[1]
LIB=runpy.run_path(str(ROOT/'designs/lanterns/2026-10-31/generate.py'),run_name='shade_mesh_library')
SLUG='crescent-basin'; REV=int(os.environ.get('BASIN_REVISION','0'))
H=112.; N=320; M=96; TAU=2*math.pi; WALL=4.2

def radius(a,z):
    u=z/H
    return 57+31*u**1.35+5*math.cos(3*a+.65*u)*u**1.4+3*math.cos(a-.7)*u

def ellipsoid_cutter(name,angle,zmid,twist,halfwidth,halfheight):
    ca,sa=math.cos(angle),math.sin(angle); n=96
    outline=[]
    for k in range(n):
        t=TAU*k/n; zz=zmid+halfheight*math.sin(t)
        tangent=halfwidth*math.cos(t)+twist*math.sin(t)
        outline.append((tangent,zz))
    verts=[]
    for rr in (15.,115.):verts += [(rr*ca-t*sa,rr*sa+t*ca,z) for t,z in outline]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    mesh=bpy.data.meshes.new(name+'_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob);return ob

def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
    mat=LIB['material']('pale_limestone',(.62,.60,.53) if REV else (.43,.45,.42),roughness=.83)
    verts=[];faces=[]
    for side in (0,1):
        for j in range(M+1):
            z=H*j/M
            for i in range(N):
                a=TAU*i/N;r=radius(a,z)-WALL*side
                verts.append((r*math.cos(a),r*math.sin(a),z))
    def v(s,j,i):return s*(M+1)*N+j*N+i%N
    for j in range(M):
        for i in range(N):
            k=(i+1)%N
            faces.extend(((v(0,j,i),v(0,j,k),v(0,j+1,k),v(0,j+1,i)),(v(1,j+1,i),v(1,j+1,k),v(1,j,k),v(1,j,i))))
    for i in range(N):
        k=(i+1)%N
        faces.extend(((v(0,0,k),v(0,0,i),v(1,0,i),v(1,0,k)),(v(0,M,i),v(0,M,k),v(1,M,k),v(1,M,i))))
    mesh=bpy.data.meshes.new(SLUG+'_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(SLUG,mesh);bpy.context.collection.objects.link(ob);mesh.materials.append(mat)
    for k in range(5):
        angle=TAU*k/5+.12
        cut=ellipsoid_cutter('inclined_ellipse_'+str(k),angle,60+(k%2)*8,14 if REV else 9,25 if REV else 19,21 if REV else 16)
        mod=ob.modifiers.new('aperture_'+str(k),'BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
        bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cut,do_unlink=True)
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    audit={'vertices':len(bm.verts),'faces':len(bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'signed_volume_mm3':bm.calc_volume(signed=True),'bounds_mm':[max(v.co[i] for v in bm.verts)-min(v.co[i] for v in bm.verts) for i in range(3)]}
    bm.to_mesh(mesh);bm.free();mesh.update()
    if REV:
        out=ROOT/'designs/lanterns/2026-12-04';out.mkdir(parents=True,exist_ok=True);(out/'audit.json').write_text(json.dumps(audit,indent=2))
    scene=LIB['setup_scene'](SLUG,H,(315,-340,255) if REV else (285,-285,265),260)
    scene.cycles.samples=16;scene.render.resolution_x=1080;scene.render.resolution_y=960;scene.render.film_transparent=False
    scene.view_settings.exposure=2.0 if REV else 1.4
    bpy.ops.object.light_add(type='AREA',location=(180,-160,220));bpy.context.object.data.energy=100000;bpy.context.object.data.size=185
    LIB['add_led']((0,0,48))
    scene.render.filepath=str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')));bpy.ops.render.render(write_still=True)
    if REV:
        bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
        bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')),export_selected_objects=True,apply_modifiers=True)
        bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
        scene.render.film_transparent=True;scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'));bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'designs/lanterns/2026-12-04'/(SLUG+'.blend')))
if __name__=='__main__':main()
