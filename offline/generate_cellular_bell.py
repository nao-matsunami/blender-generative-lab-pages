"""Cellular Bell: graded polygon apertures on an eccentric bell shell, millimetres."""
import math, os, runpy, json
from pathlib import Path
import bpy, bmesh

ROOT=Path(__file__).resolve().parents[1]
LIB=runpy.run_path(str(ROOT/'designs/lanterns/2026-10-31/generate.py'),run_name='shade_mesh_library')
SLUG='cellular-bell'; REV=int(os.environ.get('BELL_REVISION','0'))
H=150.; SIDES=9; WALL=4.8; TAU=2*math.pi

def contour(a,z):
    u=z/H; local=((a+math.pi/SIDES)%(TAU/SIDES))-math.pi/SIDES
    radius=71+9*(1-u)**2-11*u+3*math.sin(2*math.pi*u)
    return radius*math.cos(math.pi/SIDES)/math.cos(local)

def polygon_cut(k,row):
    a=TAU*(k+(0.5 if row else 0))/SIDES
    n=(math.cos(a),math.sin(a)); t=(-n[1],n[0]); zc=49 if row==0 else 104
    w=(19 if row==0 else 15) if REV else (13 if row==0 else 10)
    h=(19 if row==0 else 17) if REV else (14 if row==0 else 12)
    outline=[(w*math.cos(TAU*i/6),zc+h*math.sin(TAU*i/6)) for i in range(6)]
    verts=[];count=len(outline)
    for depth in (12.,112.):
        verts.extend([(depth*n[0]+x*t[0],depth*n[1]+x*t[1],z) for x,z in outline])
    faces=[tuple(reversed(range(count))),tuple(range(count,2*count))]
    faces.extend([(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)])
    mesh=bpy.data.meshes.new('cell_cut');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new('cell_cut',mesh);bpy.context.collection.objects.link(ob)
    return ob

def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
    mat=LIB['material']('pale_mineral',(.72,.74,.70) if REV else (.42,.45,.44),roughness=.78)
    N=SIDES*24;M=80;verts=[];faces=[]
    for side in (0,1):
        for j in range(M+1):
            z=H*j/M;u=z/H
            for i in range(N):
                a=TAU*i/N;r=contour(a,z)-WALL*side
                verts.append((r*math.cos(a)+8*u,r*math.sin(a)-4*u,z))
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
    for row in (0,1):
        for k in range(SIDES):
            cut=polygon_cut(k,row);mod=ob.modifiers.new('cell','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
            bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(cut,do_unlink=True)
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    audit={'vertices':len(bm.verts),'faces':len(bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'signed_volume_mm3':bm.calc_volume(signed=True),'bounds_mm':[round(max(v.co[i] for v in bm.verts)-min(v.co[i] for v in bm.verts),2) for i in range(3)]}
    bm.to_mesh(mesh);bm.free();mesh.update()
    out=ROOT/'designs/lanterns/2026-12-12';out.mkdir(parents=True,exist_ok=True);(out/'audit.json').write_text(json.dumps(audit,indent=2))
    scene=LIB['setup_scene'](SLUG,H,(315,-280,215) if REV else (290,-270,240),270)
    scene.cycles.samples=16;scene.render.resolution_x=1080;scene.render.resolution_y=960;scene.render.film_transparent=False
    scene.view_settings.exposure=1.8 if REV else .8
    bpy.ops.object.light_add(type='AREA',location=(175,-165,230));bpy.context.object.data.energy=100000;bpy.context.object.data.size=180
    LIB['add_led']((0,0,54))
    scene.render.filepath=str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')));bpy.ops.render.render(write_still=True)
    if REV:
        bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
        bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')),export_selected_objects=True,apply_modifiers=True)
        bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
        scene.render.film_transparent=True;scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'));bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(out/(SLUG+'.blend')))
if __name__=='__main__':main()
