"""Single tapered saddle shell with four unequal parabolic portals, millimetres."""
import math, os, runpy
from pathlib import Path
import bpy, bmesh
ROOT=Path(__file__).resolve().parents[1]
LIB=runpy.run_path(str(ROOT/'designs/lanterns/2026-10-31/generate.py'),run_name='shade_mesh_library')
SLUG='saddle-portal-shade'; REV=int(os.environ.get('SADDLE_REVISION','0'))
H=160.; N=256; M=96; TAU=2*math.pi

def radial(a,z):
    u=z/H
    # A rounded-square plan shrinks toward a skewed saddle crown.
    r=76-19*u+5*math.cos(2*a)*(u**2)+3*math.sin(4*a+1.4*u)
    return r*(1+.105*math.cos(4*a))
def cut_oval(name, angle, bottom, top, half_width):
    """Closed radial prism: a smooth analytic profile cuts through both shell walls."""
    count=160
    ca,sa=math.cos(angle),math.sin(angle)
    verts=[]
    for rr in (18.,112.):
        for i in range(count):
            phase=TAU*i/count
            tangent=half_width*math.sin(phase)
            z=(bottom+top)/2+(top-bottom)/2*math.cos(phase)
            verts.append((rr*ca-tangent*sa,rr*sa+tangent*ca,z))
    faces=[tuple(reversed(range(count))),tuple(range(count,2*count))]
    for i in range(count):
        j=(i+1)%count
        faces.append((i,j,j+count,i+count))
    faces=[tuple(reversed(face)) for face in faces]
    mesh=bpy.data.meshes.new(name+'_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
    return obj

def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
    pale=LIB['material']('warm_porcelain',(.76,.72,.63) if REV else (.48,.49,.47),roughness=.79)
    cut=LIB['material']('cut_terracotta',(.39,.36,.30),roughness=.83)
    verts=[];faces=[];t=4.4
    for side in (0,1):
        for j in range(M+1):
            z=H*j/M
            for i in range(N):
                a=TAU*i/N
                r=radial(a,z)-t*side
                verts.append((r*math.cos(a),r*math.sin(a),z))
    def v(s,j,i):return s*(M+1)*N+j*N+i%N
    for j in range(M):
        for i in range(N):
            k=(i+1)%N
            faces.append((v(0,j,i),v(0,j,k),v(0,j+1,k),v(0,j+1,i)))
            faces.append((v(1,j+1,i),v(1,j+1,k),v(1,j,k),v(1,j,i)))
    for i in range(N):
        k=(i+1)%N
        faces.append((v(0,0,k),v(0,0,i),v(1,0,i),v(1,0,k)))
        faces.append((v(0,M,i),v(0,M,k),v(1,M,k),v(1,M,i)))
    mesh=bpy.data.meshes.new(SLUG+'_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(SLUG,mesh);bpy.context.collection.objects.link(ob)
    mesh.materials.append(pale);mesh.materials.append(cut)
    for k in range(4):
        cutter=cut_oval(f'portal_{k}',k*math.pi/2,22.,(140. if k%2==0 else 124.),(35. if k%2==0 else 31.))
        mod=ob.modifiers.new(f'analytic_portal_{k}','BOOLEAN')
        mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter,do_unlink=True)
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);bm.free();mesh.update()
    scene=LIB['setup_scene'](SLUG,H,(400,-185,175) if REV else (295,-300,275),275)
    scene.cycles.samples=16;scene.render.resolution_x=1080;scene.render.resolution_y=960
    scene.render.film_transparent=False;scene.view_settings.exposure=2.1 if REV else 1.45
    bpy.ops.object.light_add(type='AREA',location=(180,-160,220));bpy.context.object.data.energy=105000;bpy.context.object.data.size=175
    LIB['add_led']((0,0,55))
    scene.render.filepath=str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')))
    bpy.ops.render.render(write_still=True)
    if REV:
        bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
        bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')),export_selected_objects=True,apply_modifiers=True)
        mod=ob.modifiers.new('Web decimation','DECIMATE');mod.ratio=.45
        bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
        ob.modifiers.remove(mod)
        scene.render.film_transparent=True;scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'));bpy.ops.render.render(write_still=True)
        target=ROOT/'designs/lanterns/2026-12-02'/(SLUG+'.blend');target.parent.mkdir(parents=True,exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(target))
if __name__=='__main__':main()
