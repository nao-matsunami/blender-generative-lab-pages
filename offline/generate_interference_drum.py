"""Two removable concentric screens for an interference light study, in mm."""
import math, os, runpy
from pathlib import Path
import bpy, bmesh

ROOT=Path(__file__).resolve().parents[1]
LIB=runpy.run_path(str(ROOT/'designs/lanterns/2026-10-31/generate.py'),run_name='shade_mesh_library')
SLUG='interference-drum'
REV=int(os.environ.get('DRUM_REVISION','0'))
H=138.0
N=360 if REV else 240
M=280 if REV else 180
TAU=2*math.pi
def wrap(a): return (a+math.pi)%TAU-math.pi
def radius(layer,a,z):
    u=z/H
    base=(74 if layer==0 else 58)
    swell=(7 if layer==0 else 5)*math.sin(math.pi*u)**2
    return base+swell+(2 if layer==0 else 1)*math.cos(3*a+1.1*u)
def solid(layer,a,z):
    if z<22 or z>H-18:return True
    u=z/H
    if layer==0:
        # Broad rising gates expose the inner screen.
        for k in range(5):
            axis=TAU*k/5+.11
            if abs(wrap(a-axis))<(.25+.06*math.sin(math.pi*u)):return False
        return True
    # The inner screen uses narrow counter-sloping light channels.
    for k in range(7):
        axis=TAU*k/7-.10
        if abs(wrap(a-axis))<(.085 if REV else .07):return False
    return True
def make_screen(layer,face,edge):
    t=4.2
    verts=[];faces=[];zones=[]
    for side in (0,1):
        for j in range(M+1):
            z=H*j/M
            for i in range(N):
                a=TAU*i/N+(.20 if layer==0 else -.35)*z/H
                r=radius(layer,a,z)-t*side
                verts.append((r*math.cos(a),r*math.sin(a),z))
    def v(s,j,i):return s*(M+1)*N+j*N+i%N
    mask=[[solid(layer,TAU*(i+.5)/N,H*(j+.5)/M) for i in range(N)]for j in range(M)]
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
    mesh=bpy.data.meshes.new(f'{SLUG}_{layer}_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(('outer' if layer==0 else 'inner')+'_screen',mesh)
    bpy.context.collection.objects.link(ob)
    mesh.materials.append(face);mesh.materials.append(edge)
    for p,z in zip(mesh.polygons,zones):p.material_index=z;p.use_smooth=False
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(mesh);bm.free();mesh.update()
    return ob
def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
    if bpy.context.scene.world is None:bpy.context.scene.world=bpy.data.worlds.new('World')
    face=LIB['material']('matte_chalk',(.70,.72,.68) if REV else (.48,.50,.49),roughness=.84)
    inner=LIB['material']('warm_stone',(.63,.57,.47),roughness=.86)
    cut=LIB['material']('cut_edges',(.34,.35,.33),roughness=.88)
    screens=[make_screen(0,face,cut),make_screen(1,inner,cut)]
    scene=LIB['setup_scene'](SLUG,H,(325,-285,170) if REV else (290,-280,260),260)
    scene.cycles.samples=16;scene.render.resolution_x=1080;scene.render.resolution_y=960
    scene.render.film_transparent=False;scene.view_settings.exposure=2.1 if REV else 1.5
    bpy.ops.object.light_add(type='AREA',location=(180,-160,220))
    bpy.context.object.data.energy=105000;bpy.context.object.data.size=175
    LIB['add_led']((0,0,50))
    scene.render.filepath=str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')))
    bpy.ops.render.render(write_still=True)
    if REV:
        bpy.ops.object.select_all(action='DESELECT')
        for screen in screens:screen.select_set(True)
        bpy.context.view_layer.objects.active=screens[0]
        bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')),export_selected_objects=True,apply_modifiers=True)
        mods=[]
        for screen in screens:
            mod=screen.modifiers.new('Web decimation','DECIMATE');mod.ratio=.45;mods.append((screen,mod))
        bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
        for screen,mod in mods:screen.modifiers.remove(mod)
        scene.render.film_transparent=True;scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'))
        bpy.ops.render.render(write_still=True)
        target=ROOT/'designs/lanterns/2026-12-01'/(SLUG+'.blend');target.parent.mkdir(parents=True,exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(target))
if __name__=='__main__':main()
