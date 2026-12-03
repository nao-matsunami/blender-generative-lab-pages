"""Faceted sixfold folded spire with analytic kite apertures; dimensions in mm."""
import math, os, runpy, json
from pathlib import Path
import bpy, bmesh
ROOT=Path(__file__).resolve().parents[1]
LIB=runpy.run_path(str(ROOT/'designs/lanterns/2026-10-31/generate.py'),run_name='shade_mesh_library')
SLUG='folded-spire-shade'; REV=int(os.environ.get('SPIRE_REVISION','0'))
H=178.; N=240; M=100; TAU=2*math.pi; WALL=4.5

def radius(a,z):
    u=z/H
    # Six broad fold crests lean with height; a narrow waist opens to a flared crown.
    base=67-14*math.sin(math.pi*u)+11*u
    fold=7.5*math.cos(6*a-.52*u)
    return base+fold

def kite(name,angle,zmid,zhalf,width):
    """Diamond outline in a radial plane, closed for an exact Boolean subtraction."""
    ca,sa=math.cos(angle),math.sin(angle)
    outline=[(-width*.75,zmid),(-width*.22,zmid+zhalf),
             (0,zmid+zhalf*1.13),(width*.22,zmid+zhalf),
             (width*.75,zmid),(width*.22,zmid-zhalf),
             (0,zmid-zhalf*1.13),(-width*.22,zmid-zhalf)]
    verts=[]
    for rr in (20.,110.):
        verts += [(rr*ca-t*sa,rr*sa+t*ca,z) for t,z in outline]
    n=len(outline)
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    faces=[tuple(reversed(face)) for face in faces]
    mesh=bpy.data.meshes.new(name+'_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
    return ob

def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
    mat=LIB['material']('chalk_slate',(.47,.53,.52) if REV else (.30,.37,.37),roughness=.78)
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
            faces.extend(((v(0,j,i),v(0,j,k),v(0,j+1,k),v(0,j+1,i)),
                          (v(1,j+1,i),v(1,j+1,k),v(1,j,k),v(1,j,i))))
    for i in range(N):
        k=(i+1)%N
        faces.extend(((v(0,0,k),v(0,0,i),v(1,0,i),v(1,0,k)),
                      (v(0,M,i),v(0,M,k),v(1,M,k),v(1,M,i))))
    mesh=bpy.data.meshes.new(SLUG+'_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(SLUG,mesh);bpy.context.collection.objects.link(ob)
    mesh.materials.append(mat)
    for k in range(6):
        angle=TAU*(k+.5)/6
        cut=kite('kite_'+str(k),angle,89+(k%2)*8,49 if REV else 42,30 if REV else 25)
        mod=ob.modifiers.new('kite_boolean_'+str(k),'BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
        bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cut,do_unlink=True)
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    audit={'vertices':len(mesh.vertices),'faces':len(mesh.polygons),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'signed_volume_mm3':bm.calc_volume(signed=True),'bounds_mm':[max(v.co[i] for v in mesh.vertices)-min(v.co[i] for v in mesh.vertices) for i in range(3)]}
    bm.to_mesh(mesh);bm.free();mesh.update()
    if REV:
        out=ROOT/'designs/lanterns/2026-12-03';out.mkdir(parents=True,exist_ok=True)
        (out/'audit.json').write_text(json.dumps(audit,indent=2))
    scene=LIB['setup_scene'](SLUG,H,(310,-335,230) if REV else (300,-280,290),275)
    scene.cycles.samples=16;scene.render.resolution_x=1080;scene.render.resolution_y=960
    scene.render.film_transparent=False;scene.view_settings.exposure=2.15 if REV else 1.5
    bpy.ops.object.light_add(type='AREA',location=(180,-160,220));bpy.context.object.data.energy=105000;bpy.context.object.data.size=175
    LIB['add_led']((0,0,60))
    scene.render.filepath=str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')))
    bpy.ops.render.render(write_still=True)
    if REV:
        bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
        bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')),export_selected_objects=True,apply_modifiers=True)
        bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
        scene.render.film_transparent=True;scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'));bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'designs/lanterns/2026-12-03'/(SLUG+'.blend')))
if __name__=='__main__':main()
