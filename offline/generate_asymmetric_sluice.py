"""Asymmetric Sluice: two unequal diagonal apertures through an offset taper shell (mm)."""
import math, os, runpy, json
from pathlib import Path
import bpy,bmesh

ROOT=Path(__file__).resolve().parents[1]
LIB=runpy.run_path(str(ROOT/'designs/lanterns/2026-10-31/generate.py'),run_name='shade_mesh_library')
SLUG='asymmetric-sluice'; REV=int(os.environ.get('SLUICE_REVISION','0'))
H=132.; WALL=4.8; TAU=2*math.pi; LOBES=2

def radius(a,z):
    u=z/H
    # Leaning, broad-bottom shell with a sharp shoulder near the upper third.
    taper=80-31*u+13*math.exp(-((u-.67)/.13)**2)
    return taper+7*math.cos(a-.4)*u+3*math.cos(3*a+.6)*math.sin(math.pi*u)

def lens_cut(k):
    a=(-1.15 if k==0 else .55); n=(math.cos(a),math.sin(a)); t=(-n[1],n[0])
    zc=(72 if k==0 else 59); hh=(51 if k==0 else 39) if REV else 27; hw=(46 if k==0 else 36) if REV else 24
    count=64; outline=[]
    for i in range(count):
        q=TAU*i/count
        x=hw*math.sin(q)*(0.72+0.28*abs(math.cos(q)))
        z=zc+hh*math.cos(q)+(.54 if k==0 else -.42)*x
        outline.append((x,z))
    verts=[]
    for depth in (24.,110.):
        verts.extend([(depth*n[0]+x*t[0],depth*n[1]+x*t[1],z) for x,z in outline])
    faces=[tuple(range(count)),tuple(reversed(range(count,2*count)))]
    faces.extend([((i+1)%count,i,i+count,(i+1)%count+count) for i in range(count)])
    mesh=bpy.data.meshes.new('lens_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new('lens_'+str(k),mesh);bpy.context.collection.objects.link(ob)
    return ob

def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
    mat=LIB['material']('limestone_white',(.75,.79,.75) if REV else (.48,.52,.49),roughness=.76)
    N=300;M=100;verts=[];faces=[]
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
    for k in range(LOBES):
        cut=lens_cut(k);mod=ob.modifiers.new('lens_'+str(k),'BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
        bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cut,do_unlink=True)
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    audit={'vertices':len(bm.verts),'faces':len(bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'signed_volume_mm3':bm.calc_volume(signed=True),'bounds_mm':[round(max(v.co[i] for v in bm.verts)-min(v.co[i] for v in bm.verts),2) for i in range(3)]}
    bm.to_mesh(mesh);bm.free();mesh.update()
    out=ROOT/'designs/lanterns/2026-12-10';out.mkdir(parents=True,exist_ok=True);(out/'audit.json').write_text(json.dumps(audit,indent=2))
    scene=LIB['setup_scene'](SLUG,H,(330,-310,190) if REV else (300,-280,225),265)
    scene.cycles.samples=16;scene.render.resolution_x=1080;scene.render.resolution_y=960;scene.render.film_transparent=False
    scene.view_settings.exposure=2.0 if REV else .8
    bpy.ops.object.light_add(type='AREA',location=(170,-180,230));bpy.context.object.data.energy=100000;bpy.context.object.data.size=180
    LIB['add_led']((0,0,52))
    scene.render.filepath=str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')));bpy.ops.render.render(write_still=True)
    if REV:
        bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
        bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')),export_selected_objects=True,apply_modifiers=True)
        bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
        scene.render.film_transparent=True;scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'));bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(out/(SLUG+'.blend')))
if __name__=='__main__':main()
