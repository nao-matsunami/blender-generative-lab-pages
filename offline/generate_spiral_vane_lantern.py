"""Spiral Vane Lantern: four rising free-ended vanes on one continuous foot (mm)."""
import math, os, runpy, json
from pathlib import Path
import bpy, bmesh

ROOT=Path(__file__).resolve().parents[1]
LIB=runpy.run_path(str(ROOT/'designs/lanterns/2026-10-31/generate.py'),run_name='shade_mesh_library')
SLUG='spiral-vane-lantern'; REV=int(os.environ.get('VANE_REVISION','0'))
H=146.; N=720; M=120; WALL=5.; TAU=2*math.pi
VANES=4; BASE=19.; TURN=.72 if REV else .52

def radius(a,z):
    u=z/H
    return 75+15*math.sin(math.pi*u*.85)-12*u+2*math.cos(4*a-.8*u)*math.sin(math.pi*u)

def make_mesh(mat,edge_mat):
    verts=[]; faces=[]; zones=[]
    def point(a,z,side):
        r=radius(a,z)-WALL*side
        verts.append((r*math.cos(a),r*math.sin(a),z));return len(verts)-1
    def add(f,zone):faces.append(f);zones.append(zone)
    # Level base: continuous ring, with top cap omitted beneath the four vane roots.
    rings={}
    for side in (0,1):
        for level,z in enumerate((0.,BASE)):
            rings[side,level]=[point(TAU*i/N,z,side) for i in range(N)]
    for i in range(N):
        k=(i+1)%N
        add((rings[0,0][i],rings[0,0][k],rings[0,1][k],rings[0,1][i]),0)
        add((rings[1,1][i],rings[1,1][k],rings[1,0][k],rings[1,0][i]),0)
        add((rings[0,0][k],rings[0,0][i],rings[1,0][i],rings[1,0][k]),1)
        # Roots use exactly 70 angular segments of the 720-segment base.
        root=((i+35)%180)<70
        if not root:add((rings[0,1][i],rings[0,1][k],rings[1,1][k],rings[1,1][i]),1)
    K=70
    for vane in range(VANES):
        rows={}
        for side in (0,1):
            for j in range(M+1):
                u=j/M;z=BASE+(H-BASE)*u
                width=(35*TAU/N)*(1-(.34 if REV else .16)*u)
                center=TAU*vane/VANES+TURN*u+.06*math.sin(math.pi*u)
                rows[side,j]=[point(center+width*(2*t/K-1),z,side) for t in range(K+1)]
        for j in range(M):
            for t in range(K):
                add((rows[0,j][t],rows[0,j][t+1],rows[0,j+1][t+1],rows[0,j+1][t]),0)
                add((rows[1,j+1][t],rows[1,j+1][t+1],rows[1,j][t+1],rows[1,j][t]),0)
            add((rows[0,j+1][0],rows[0,j][0],rows[1,j][0],rows[1,j+1][0]),1)
            add((rows[0,j][K],rows[0,j+1][K],rows[1,j+1][K],rows[1,j][K]),1)
        for t in range(K):
            add((rows[0,M][t],rows[0,M][t+1],rows[1,M][t+1],rows[1,M][t]),1)
    mesh=bpy.data.meshes.new(SLUG+'_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(SLUG,mesh);bpy.context.collection.objects.link(ob)
    mesh.materials.append(mat);mesh.materials.append(edge_mat)
    for p,z in zip(mesh.polygons,zones):p.material_index=z;p.use_smooth=False
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    audit={'vertices':len(bm.verts),'faces':len(bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'signed_volume_mm3':bm.calc_volume(signed=True),'bounds_mm':[round(max(q.co[i] for q in bm.verts)-min(q.co[i] for q in bm.verts),2) for i in range(3)]}
    bm.to_mesh(mesh);bm.free();mesh.update()
    return ob,audit

def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
    mat=LIB['material']('warm_ceramic',(.79,.71,.58) if REV else (.56,.54,.49),roughness=.76)
    edge=LIB['material']('ceramic_edge',(.38,.34,.28),roughness=.83)
    shade,audit=make_mesh(mat,edge)
    out=ROOT/'designs/lanterns/2026-12-18';out.mkdir(parents=True,exist_ok=True)
    (out/('audit-final.json' if REV else 'audit-initial.json')).write_text(json.dumps(audit,indent=2))
    scene=LIB['setup_scene'](SLUG,H,(255,-150,165) if REV else (300,-310,195),260)
    scene.cycles.samples=16;scene.render.resolution_x=1080;scene.render.resolution_y=960
    scene.render.film_transparent=False;scene.view_settings.exposure=2.2 if REV else 1.1
    bpy.ops.object.light_add(type='AREA',location=(170,-190,210))
    bpy.context.object.data.energy=105000;bpy.context.object.data.size=190
    LIB['add_led']((0,0,55))
    scene.render.filepath=str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')))
    bpy.ops.render.render(write_still=True)
    if REV:
        bpy.ops.object.select_all(action='DESELECT');shade.select_set(True);bpy.context.view_layer.objects.active=shade
        bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')),export_selected_objects=True,apply_modifiers=True)
        bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
        scene.render.film_transparent=True;scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'))
        bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(out/(SLUG+'.blend')))
if __name__=='__main__':main()
