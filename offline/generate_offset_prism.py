"""Seven-sided offset prism lantern with alternating polygonal apertures; millimetres."""
import math, os, runpy, json
from pathlib import Path
import bpy,bmesh
ROOT=Path(__file__).resolve().parents[1]
LIB=runpy.run_path(str(ROOT/'designs/lanterns/2026-10-31/generate.py'),run_name='shade_mesh_library')
SLUG='offset-prism'; REV=int(os.environ.get('PRISM_REVISION','0'))
H=154.; SIDES=7; WALL=4.2; R=76.; TAU=2*math.pi

def contour(a,z):
    u=z/H
    # Faceted section: polygonal radial interpolation plus a progressively offset centre.
    sector=(a%(TAU/SIDES))/(TAU/SIDES)
    local=(sector-.5)*TAU/SIDES
    radius=(R-15*u+4*math.sin(math.pi*u))*math.cos(math.pi/SIDES)/math.cos(local)
    return radius

def prism_cut(name,k):
    a=TAU*(k+.5)/SIDES
    n=(math.cos(a),math.sin(a)); t=(-n[1],n[0])
    zc=76+(8 if k%2 else -8)
    # Flat sided six-point window; sloped shoulders and staggered apex.
    hw=27 if REV else 17
    hh=52 if REV else 37
    outline=[(-hw*.5,zc-hh), (hw*.55,zc-hh+4), (hw,zc-hh*.35), (hw*.75,zc+hh*.68), (-hw*.35,zc+hh), (-hw,zc+hh*.28)]
    N=len(outline); verts=[]
    for depth in (35.,105.):
        verts += [(depth*n[0]+x*t[0],depth*n[1]+x*t[1],z) for x,z in outline]
    faces=[tuple(reversed(range(N))),tuple(range(N,2*N))]
    faces += [(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
    mesh=bpy.data.meshes.new(name+'_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
    return ob

def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
    mat=LIB['material']('warm_limestone',(.73,.72,.66) if REV else (.37,.35,.32),roughness=.84)
    verts=[];faces=[]; N=SIDES*32; M=72
    for side in (0,1):
      for j in range(M+1):
        z=H*j/M;u=z/H
        for i in range(N):
          a=TAU*i/N;r=contour(a,z)-WALL*side
          cx=18*u;cy=-10*u
          verts.append((cx+r*math.cos(a),cy+r*math.sin(a),z))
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
    for k in range(SIDES):
      cut=prism_cut('polygon_window_'+str(k),k)
      mod=ob.modifiers.new('window_'+str(k),'BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
      bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
      bpy.data.objects.remove(cut,do_unlink=True)
    bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    audit={'vertices':len(bm.verts),'faces':len(bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'signed_volume_mm3':bm.calc_volume(signed=True),'bounds_mm':[round(max(v.co[i] for v in bm.verts)-min(v.co[i] for v in bm.verts),2) for i in range(3)]}
    bm.to_mesh(mesh);bm.free();mesh.update()
    out=ROOT/'designs/lanterns/2026-12-06';out.mkdir(parents=True,exist_ok=True)
    (out/'audit.json').write_text(json.dumps(audit,indent=2))
    scene=LIB['setup_scene'](SLUG,H,(310,-225,205) if REV else (285,-285,240),260)
    scene.cycles.samples=16;scene.render.resolution_x=1080;scene.render.resolution_y=960;scene.render.film_transparent=False
    scene.view_settings.exposure=2.0 if REV else 1.1
    bpy.ops.object.light_add(type='AREA',location=(180,-160,220));bpy.context.object.data.energy=100000;bpy.context.object.data.size=185
    LIB['add_led']((0,0,67))
    scene.render.filepath=str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')));bpy.ops.render.render(write_still=True)
    if REV:
      bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
      bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')),export_selected_objects=True,apply_modifiers=True)
      bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
      scene.render.film_transparent=True;scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'));bpy.ops.render.render(write_still=True)
      bpy.ops.wm.save_as_mainfile(filepath=str(out/(SLUG+'.blend')))
if __name__=='__main__':main()
