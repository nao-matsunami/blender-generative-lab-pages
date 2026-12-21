"""Parallax Screen: nested offset aperture sleeves on a shared open foot, mm."""
import math, os, runpy, json
from pathlib import Path
import bpy, bmesh

ROOT=Path(__file__).resolve().parents[1]
LIB=runpy.run_path(str(ROOT/'designs/lanterns/2026-10-31/generate.py'),run_name='shade_mesh_library')
SLUG='parallax-screen'; REV=int(os.environ.get('PARALLAX_REVISION','0'))
H=155.; TAU=2*math.pi; WALL=5.; BASE=18.

def sleeve(name, radius, top, count, aperture_width, lo, hi, phase):
    n=180; m=42; verts=[];faces=[]
    for side in (0,1):
        for j in range(m+1):
            z=BASE-6+(top-BASE+6)*j/m
            for i in range(n):
                a=TAU*i/n; r=radius-WALL*side-(10 if radius>70 else 4)*j/m+4.2*math.sin(3*a+.009*z)*math.sin(math.pi*j/m)
                verts.append((r*math.cos(a),r*math.sin(a),z))
    def v(s,j,i):return s*(m+1)*n+j*n+i%n
    for j in range(m):
        for i in range(n):
            q=(i+1)%n
            faces.extend(((v(0,j,i),v(0,j,q),v(0,j+1,q),v(0,j+1,i)),(v(1,j+1,i),v(1,j+1,q),v(1,j,q),v(1,j,i))))
    for i in range(n):
        q=(i+1)%n
        faces.extend(((v(0,0,q),v(0,0,i),v(1,0,i),v(1,0,q)),(v(0,m,i),v(0,m,q),v(1,m,q),v(1,m,i))))
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob)
    for k in range(count):
        angle=TAU*(k+phase)/count;ca,sa=math.cos(angle),math.sin(angle)
        # Slanted parallelogram screens: analytic cut boundaries, not a grid mask.
        tilt=(9 if REV else 4) * (1 if k%2 else -1)
        section=[(-aperture_width/2+tilt,lo),(aperture_width/2+tilt,lo),
                 (aperture_width/2-tilt,hi),(-aperture_width/2-tilt,hi)]
        cv=[]
        for r in (radius-15,radius+15):
            for t,z in section:cv.append((ca*r-sa*t,sa*r+ca*t,z))
        cm=bpy.data.meshes.new('aperture');cm.from_pydata(cv,[],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)]);cm.update()
        cutter=bpy.data.objects.new('aperture',cm);bpy.context.collection.objects.link(cutter)
        mod=ob.modifiers.new('opening','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cutter
        bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter,do_unlink=True)
    return ob

def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
    mat=LIB['material']('chalk_aluminium',(.78,.79,.76) if REV else (.52,.56,.55),roughness=.62)
    outer=sleeve('outer_5_screen',82.,H,5,45 if REV else 21,27,134,.08)
    inner=sleeve('inner_7_screen',61.,132.,7,25 if REV else 14,32,113,.28)
    bpy.ops.mesh.primitive_cylinder_add(vertices=180,radius=84,depth=BASE,location=(0,0,BASE/2))
    base=bpy.context.object;base.name='continuous_open_foot'
    bpy.ops.mesh.primitive_cylinder_add(vertices=180,radius=50,depth=BASE+4,location=(0,0,BASE/2))
    hole=bpy.context.object
    mod=base.modifiers.new('open_underfoot','BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=hole
    bpy.context.view_layer.objects.active=base;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(hole,do_unlink=True)
    for ob in (outer,inner):
        mod=base.modifiers.new('join_screen','BOOLEAN');mod.operation='UNION';mod.solver='EXACT';mod.object=ob
        bpy.context.view_layer.objects.active=base;bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(ob,do_unlink=True)
    base.name=SLUG;base.data.materials.append(mat)
    bm=bmesh.new();bm.from_mesh(base.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001)
    # Exact Boolean may leave sub-0.01 mm² overlapping slivers at an inner cut.
    slivers={f for e in bm.edges if len(e.link_faces)>2 for f in e.link_faces if f.calc_area()<.01}
    if slivers:
        bmesh.ops.delete(bm,geom=list(slivers),context='FACES')
        boundary=[e for e in bm.edges if e.is_boundary]
        if boundary:bmesh.ops.holes_fill(bm,edges=boundary)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0001)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    audit={'vertices':len(bm.verts),'faces':len(bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'signed_volume_mm3':bm.calc_volume(signed=True),'bounds_mm':[round(max(v.co[i] for v in bm.verts)-min(v.co[i] for v in bm.verts),2) for i in range(3)]}
    bm.to_mesh(base.data);bm.free();base.data.update()
    out=ROOT/'designs/lanterns/2026-12-21';out.mkdir(parents=True,exist_ok=True)
    (out/('audit-final.json' if REV else 'audit-initial.json')).write_text(json.dumps(audit,indent=2))
    scene=LIB['setup_scene'](SLUG,H,(220,-300,130) if REV else (290,-290,205),270)
    scene.cycles.samples=16;scene.render.resolution_x=1080;scene.render.resolution_y=960
    scene.render.film_transparent=False;scene.view_settings.exposure=2.6 if REV else 1.0
    bpy.ops.object.light_add(type='AREA',location=(-170,-150,230));bpy.context.object.data.energy=100000;bpy.context.object.data.size=170
    LIB['add_led']((0,0,60))
    scene.render.filepath=str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')));bpy.ops.render.render(write_still=True)
    if REV:
        bpy.ops.object.select_all(action='DESELECT');base.select_set(True);bpy.context.view_layer.objects.active=base
        bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')),export_selected_objects=True,apply_modifiers=True)
        bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
        scene.render.film_transparent=True;scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'));bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(out/(SLUG+'.blend')))
if __name__=='__main__':main()
