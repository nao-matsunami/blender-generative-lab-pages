"""Folded Saddle: six ruled, alternating-depth planes with triangular cuts (mm)."""
import math, os, runpy, json
from pathlib import Path
import bpy, bmesh

ROOT=Path(__file__).resolve().parents[1]
LIB=runpy.run_path(str(ROOT/'designs/lanterns/2026-10-31/generate.py'),run_name='shade_mesh_library')
SLUG='folded-saddle'; REV=int(os.environ.get('SADDLE_REVISION','0'))
H=136.; SIDES=6; WALL=4.6; TAU=2*math.pi

def contour(a,z):
    u=z/H; sector=(a%(TAU/SIDES))/(TAU/SIDES); local=(sector-.5)*TAU/SIDES
    # Alternating corner heights and a saddle waist, with a ruled section between rings.
    base=68+8*math.cos(math.pi*u)+9*math.sin(math.pi*u)**2
    fold=10*math.cos(3*a)*(1-0.55*u)
    return base*math.cos(math.pi/SIDES)/math.cos(local)+fold

def triangle_cut(k):
    a=TAU*(k+.5)/SIDES; n=(math.cos(a),math.sin(a));t=(-n[1],n[0])
    zc=65+(10 if k%2 else -7); w=(36 if REV else 26); h=(44 if REV else 30)
    outline=[(-w,zc-h*.72),(w*.9,zc-h), (w*.52,zc+h*.92),(-w*.18,zc+h)]
    count=len(outline); verts=[]
    for depth in (18.,110.):
        verts.extend([(depth*n[0]+x*t[0],depth*n[1]+x*t[1],z) for x,z in outline])
    faces=[tuple(reversed(range(count))),tuple(range(count,2*count))]
    faces.extend([(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)])
    mesh=bpy.data.meshes.new('cut_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new('cut_'+str(k),mesh);bpy.context.collection.objects.link(ob)
    return ob

def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
    mat=LIB['material']('porcelain_graphite',(.65,.68,.66) if REV else (.37,.4,.4),roughness=.72)
    N=SIDES*32; M=80; verts=[];faces=[]
    for side in (0,1):
        for j in range(M+1):
            z=H*j/M;u=z/H
            for i in range(N):
                a=TAU*i/N;r=contour(a,z)-WALL*side
                verts.append((r*math.cos(a)+10*u,r*math.sin(a)-5*u,z))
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
    for k in (0,2,3,5):
        cut=triangle_cut(k);mod=ob.modifiers.new('window_'+str(k),'BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
        bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cut,do_unlink=True)
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    audit={'vertices':len(bm.verts),'faces':len(bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'signed_volume_mm3':bm.calc_volume(signed=True),'bounds_mm':[round(max(v.co[i] for v in bm.verts)-min(v.co[i] for v in bm.verts),2) for i in range(3)]}
    bm.to_mesh(mesh);bm.free();mesh.update()
    out=ROOT/'designs/lanterns/2026-12-11';out.mkdir(parents=True,exist_ok=True);(out/'audit.json').write_text(json.dumps(audit,indent=2))
    scene=LIB['setup_scene'](SLUG,H,(300,-260,202) if REV else (285,-285,235),260)
    scene.cycles.samples=16;scene.render.resolution_x=1080;scene.render.resolution_y=960;scene.render.film_transparent=False
    scene.view_settings.exposure=1.9 if REV else 1.0
    bpy.ops.object.light_add(type='AREA',location=(175,-160,225));bpy.context.object.data.energy=100000;bpy.context.object.data.size=180
    LIB['add_led']((0,0,58))
    scene.render.filepath=str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')));bpy.ops.render.render(write_still=True)
    if REV:
        bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
        bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')),export_selected_objects=True,apply_modifiers=True)
        bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
        scene.render.film_transparent=True;scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'));bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(out/(SLUG+'.blend')))
if __name__=='__main__':main()
