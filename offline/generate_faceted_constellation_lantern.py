"""Faceted Constellation Lantern: staggered polygonal apertures on a six-plane shade (mm)."""
import math, os, runpy, json
from pathlib import Path
import bpy, bmesh

ROOT=Path(__file__).resolve().parents[1]
LIB=runpy.run_path(str(ROOT/'designs/lanterns/2026-10-31/generate.py'),run_name='shade_mesh_library')
SLUG='faceted-constellation-lantern'; REV=int(os.environ.get('CONSTELLATION_REVISION','0'))
H=158.; WALL=5.5; SIDES=6; N=144; M=64; TAU=2*math.pi

def apothem(z): return 65+12*z/H
def radius(a,z):
    local=(a+math.pi/SIDES)%(TAU/SIDES)-math.pi/SIDES
    return apothem(z)/math.cos(local)

def cutter(face,t,z,width,height):
    a=TAU*face/SIDES; ca,sa=math.cos(a),math.sin(a)
    # Polygon in each planar face: six straight sides, pointed shoulders.
    p=[(-width*.5,z-height*.29),(-width*.3,z-height*.5),(width*.3,z-height*.5),
       (width*.5,z-height*.29),(width*.5,z+height*.29),(width*.3,z+height*.5),
       (-width*.3,z+height*.5),(-width*.5,z+height*.29)]
    verts=[]
    for d in (42.,105.):
        verts.extend([(ca*d-sa*x,sa*d+ca*x,y) for x,y in p])
    n=len(p);faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    mesh=bpy.data.meshes.new('window_cutter');mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new('window_cutter',mesh);bpy.context.collection.objects.link(obj)
    return obj

def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
    mat=LIB['material']('chalk_graphite',(.73,.76,.73) if REV else (.48,.52,.52),roughness=.7)
    verts=[];faces=[]
    for side in (0,1):
        for j in range(M+1):
            z=H*j/M
            for i in range(N):
                a=TAU*i/N; r=radius(a,z)-side*WALL/math.cos((a+math.pi/SIDES)%(TAU/SIDES)-math.pi/SIDES)
                verts.append((r*math.cos(a),r*math.sin(a),z))
    def v(s,j,i):return s*(M+1)*N+j*N+i%N
    for j in range(M):
        for i in range(N):
            q=(i+1)%N
            faces.extend(((v(0,j,i),v(0,j,q),v(0,j+1,q),v(0,j+1,i)),
                          (v(1,j+1,i),v(1,j+1,q),v(1,j,q),v(1,j,i))))
    for i in range(N):
        q=(i+1)%N
        faces.extend(((v(0,0,q),v(0,0,i),v(1,0,i),v(1,0,q)),
                      (v(0,M,i),v(0,M,q),v(1,M,q),v(1,M,i))))
    mesh=bpy.data.meshes.new(SLUG+'_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(SLUG,mesh);bpy.context.collection.objects.link(ob);mesh.materials.append(mat)
    # One asymmetric cluster per visible face. Leave one full face as a solid counterweight.
    pattern=[(0,-16,50,30,43),(0,17,108,30,40),(1,0,78,39,66),
             (2,-17,105,26,37),(2,16,50,29,43),(3,0,79,37,62),
             (4,-15,53,28,40),(4,17,109,26,37)]
    for f,t,z,w,h in pattern:
        cut=cutter(f,t,z,w*(1.17 if REV else 1),h*(1.1 if REV else 1))
        mod=ob.modifiers.new('polygon_window','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
        bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cut,do_unlink=True)
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    audit={'vertices':len(bm.verts),'faces':len(bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),
           'signed_volume_mm3':bm.calc_volume(signed=True),
           'bounds_mm':[round(max(v.co[i] for v in bm.verts)-min(v.co[i] for v in bm.verts),2) for i in range(3)]}
    bm.to_mesh(mesh);bm.free();mesh.update()
    out=ROOT/'designs/lanterns/2026-12-17';out.mkdir(parents=True,exist_ok=True)
    (out/('audit-final.json' if REV else 'audit-initial.json')).write_text(json.dumps(audit,indent=2))
    scene=LIB['setup_scene'](SLUG,H,(245,95,175) if REV else (265,-275,210),285)
    scene.cycles.samples=16;scene.render.resolution_x=1080;scene.render.resolution_y=960
    scene.render.film_transparent=False;scene.view_settings.exposure=1.55 if REV else .5
    bpy.ops.object.light_add(type='AREA',location=(-160,-145,225));bpy.context.object.data.energy=85000;bpy.context.object.data.size=170
    LIB['add_led']((0,0,67))
    scene.render.filepath=str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')))
    bpy.ops.render.render(write_still=True)
    if REV:
        bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
        bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')),export_selected_objects=True,apply_modifiers=True)
        bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
        scene.render.film_transparent=True;scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'))
        bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(out/(SLUG+'.blend')))
if __name__=='__main__':main()
