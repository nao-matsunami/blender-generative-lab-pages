"""Staggered Cell Lantern: a continuous tapered shell with graded polygonal windows."""
import math, os, runpy
from pathlib import Path
import bpy, bmesh

ROOT=Path(__file__).resolve().parents[1]
LIB=runpy.run_path(str(ROOT/'designs/lanterns/2026-10-31/generate.py'),run_name='shade_mesh_library')
SLUG='staggered-cell-lantern'
REV=int(os.environ.get('CELL_REVISION','0'))
H,N,M,T=162.0,256,96,4.0
TAU=2*math.pi
def wrap(x):return (x+math.pi)%TAU-math.pi
def radius(a,z):
    u=z/H
    return 62+(17 if REV else 9)*u+2.5*math.cos(3*a+.25*u)
ROWS=((49,3,.42,17),(91,4,.34,20),(132,3,.43,16))
def window_cutter(row,k):
    """Closed radial prism whose angular outline has exact polygonal shoulders."""
    height,count,half,span=ROWS[row]
    axis=TAU*(k+.19*(row%2))/count+.14
    narrow=.48*half
    profile=(
        (height-span,-narrow),(height-.4*span,-half),
        (height+.4*span,-half),(height+span,-narrow),
        (height+span,narrow),(height+.4*span,half),
        (height-.4*span,half),(height-span,narrow),
    )
    verts=[]
    for rr in (18.,112.):
        for z,da in profile:
            a=axis+da
            verts.append((rr*math.cos(a),rr*math.sin(a),z))
    n=len(profile)
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    for i in range(n):
        j=(i+1)%n
        faces.append((i,j,j+n,i+n))
    faces=[tuple(reversed(f)) for f in faces]
    mesh=bpy.data.meshes.new(f'window_{row}_{k}_mesh')
    mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(f'window_{row}_{k}',mesh)
    bpy.context.collection.objects.link(ob)
    return ob
def make_object(face,edge):
    verts=[];faces=[]
    for side in (0,1):
        for j in range(M+1):
            z=H*j/M
            for i in range(N):
                a=TAU*i/N;r=radius(a,z)-T*side
                verts.append((r*math.cos(a),r*math.sin(a),z))
    def v(s,j,i):return s*(M+1)*N+j*N+i%N
    for j in range(M):
        for i in range(N):
            k=(i+1)%N
            a,b,c,d=v(0,j,i),v(0,j,k),v(0,j+1,k),v(0,j+1,i)
            e,f,g,h=v(1,j,i),v(1,j,k),v(1,j+1,k),v(1,j+1,i)
            faces.append((a,b,c,d));faces.append((h,g,f,e))
    for i in range(N):
        k=(i+1)%N
        faces.append((v(0,0,k),v(0,0,i),v(1,0,i),v(1,0,k)))
        faces.append((v(0,M,i),v(0,M,k),v(1,M,k),v(1,M,i)))
    mesh=bpy.data.meshes.new(SLUG+'_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(SLUG,mesh);bpy.context.collection.objects.link(ob)
    mesh.materials.append(face);mesh.materials.append(edge)
    for row,(_,count,_,_) in enumerate(ROWS):
        for k in range(count):
            cutter=window_cutter(row,k)
            mod=ob.modifiers.new(f'clean_window_{row}_{k}','BOOLEAN')
            mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
            bpy.context.view_layer.objects.active=ob
            bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(cutter,do_unlink=True)
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[p for p in bm.verts if not p.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);bm.free();mesh.update()
    return ob
def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
    if bpy.context.scene.world is None:bpy.context.scene.world=bpy.data.worlds.new('World')
    face=LIB['material']('graphite_ceramic',(.48,.51,.50) if REV else (.34,.37,.37),roughness=.76)
    edge=LIB['material']('cut_section',(.24,.27,.27),roughness=.8)
    shade=make_object(face,edge)
    scene=LIB['setup_scene'](SLUG,H,(285,-270,220) if REV else (280,-310,250),250)
    scene.cycles.samples=16;scene.render.resolution_x=1080;scene.render.resolution_y=960
    scene.render.film_transparent=False;scene.view_settings.exposure=2.2 if REV else 1.6
    bpy.ops.object.light_add(type='AREA',location=(190,-170,190))
    bpy.context.object.data.energy=100000;bpy.context.object.data.size=190
    LIB['add_led']((0,0,55))
    scene.render.filepath=str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')))
    bpy.ops.render.render(write_still=True)
    if REV:
        bpy.ops.object.select_all(action='DESELECT');shade.select_set(True);bpy.context.view_layer.objects.active=shade
        bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')),export_selected_objects=True,apply_modifiers=True)
        bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
        scene.render.film_transparent=True;scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'))
        bpy.ops.render.render(write_still=True)
        target=ROOT/'designs/lanterns/2026-11-29'/(SLUG+'.blend');target.parent.mkdir(parents=True,exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(target))
if __name__=='__main__':main()
