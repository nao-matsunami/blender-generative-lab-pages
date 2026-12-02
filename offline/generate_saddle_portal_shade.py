"""Single tapered saddle shell with four unequal parabolic portals, millimetres."""
import math, os, runpy
from pathlib import Path
import bpy, bmesh
ROOT=Path(__file__).resolve().parents[1]
LIB=runpy.run_path(str(ROOT/'designs/lanterns/2026-10-31/generate.py'),run_name='shade_mesh_library')
SLUG='saddle-portal-shade'; REV=int(os.environ.get('SADDLE_REVISION','0'))
H=160.; N=480 if REV else 320; M=420 if REV else 240; TAU=2*math.pi

def radial(a,z):
    u=z/H
    # A rounded-square plan shrinks toward a skewed saddle crown.
    r=76-19*u+5*math.cos(2*a)*(u**2)+3*math.sin(4*a+1.4*u)
    return r*(1+.105*math.cos(4*a))
def solid(a,z):
    if z<20 or z>H-15:return True
    u=z/H
    for k in range(4):
        axis=k*math.pi/2+.18*u*(1 if k%2 else -1)
        d=abs((a-axis+math.pi)%TAU-math.pi)
        # Portal widens from its low spring to its high shoulder, then closes.
        top=.77 if k%2 else .91
        if u<top and d<(.13+.42*math.sin(math.pi*(u-.125)/(top-.125))**.75 if u>.125 else .13):return False
    return True

def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
    pale=LIB['material']('warm_porcelain',(.76,.72,.63) if REV else (.48,.49,.47),roughness=.79)
    cut=LIB['material']('cut_terracotta',(.39,.36,.30),roughness=.83)
    verts=[];faces=[];zones=[];t=4.4
    for side in (0,1):
        for j in range(M+1):
            z=H*j/M
            for i in range(N):
                a=TAU*i/N
                r=radial(a,z)-t*side
                verts.append((r*math.cos(a),r*math.sin(a),z))
    def v(s,j,i):return s*(M+1)*N+j*N+i%N
    mask=[[solid(TAU*(i+.5)/N,H*(j+.5)/M) for i in range(N)]for j in range(M)]
    def add(f,zone):faces.append(f);zones.append(zone)
    for j in range(M):
        for i in range(N):
            if not mask[j][i]:continue
            k=(i+1)%N
            a,b,c,d=v(0,j,i),v(0,j,k),v(0,j+1,k),v(0,j+1,i)
            e,f,g,h=v(1,j,i),v(1,j,k),v(1,j+1,k),v(1,j+1,i)
            add((a,b,c,d),0);add((h,g,f,e),0)
            if not mask[j][(i-1)%N]:add((a,d,h,e),1)
            if not mask[j][k]:add((c,b,f,g),1)
            if j==0 or not mask[j-1][i]:add((b,a,e,f),1)
            if j==M-1 or not mask[j+1][i]:add((d,c,g,h),1)
    mesh=bpy.data.meshes.new(SLUG+'_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(SLUG,mesh);bpy.context.collection.objects.link(ob)
    mesh.materials.append(pale);mesh.materials.append(cut)
    for p,z in zip(mesh.polygons,zones):p.material_index=z
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[vv for vv in bm.verts if not vv.link_faces],context='VERTS')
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
