"""Twist Colonnade: five phase-shifted helical blades joining foot and crown (mm)."""
import math, os, runpy, json
from pathlib import Path
import bpy, bmesh

ROOT=Path(__file__).resolve().parents[1]
LIB=runpy.run_path(str(ROOT/'designs/lanterns/2026-10-31/generate.py'),run_name='shade_mesh_library')
SLUG='twist-colonnade'
H,N,M,T=164.0,500,220,4.4
REV=int(os.environ.get('COLONNADE_REVISION','0'))

def radius(a,z):
    u=z/H
    return 72-7*u+7*math.sin(math.pi*u)+4*math.cos(5*a-.5*u)*math.sin(math.pi*u)

def solid(a,z):
    if z<23 or z>143:return True
    u=z/H
    for k in range(5):
        center=2*math.pi*k/5+(.52 if REV else .25)*u+.045*math.sin(2*math.pi*u+k*.7)
        d=(a-center+math.pi)%(2*math.pi)-math.pi
        t=max(0,min(1,(z-23)/120))
        width=(.31+.20*abs(2*t-1)**1.4) if REV else .23
        if abs(d)<width:return True
    return False

def make_object(face,edge):
    # Continuous annular wall; analytic helical wedge cutters leave curved blade edges.
    n=400;m=100;verts=[];faces=[]
    for side in (0,1):
        for j in range(m+1):
            z=H*j/m
            for i in range(n):
                a=2*math.pi*i/n;r=radius(a,z)-T*side
                verts.append((r*math.cos(a),r*math.sin(a),z))
    def v(s,j,i):return s*(m+1)*n+j*n+i%n
    for j in range(m):
        for i in range(n):
            q=(i+1)%n
            faces.extend(((v(0,j,i),v(0,j,q),v(0,j+1,q),v(0,j+1,i)),(v(1,j+1,i),v(1,j+1,q),v(1,j,q),v(1,j,i))))
    for i in range(n):
        q=(i+1)%n
        faces.extend(((v(0,0,q),v(0,0,i),v(1,0,i),v(1,0,q)),(v(0,m,i),v(0,m,q),v(1,m,q),v(1,m,i))))
    mesh=bpy.data.meshes.new(SLUG+'_mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    ob=bpy.data.objects.new(SLUG,mesh);bpy.context.collection.objects.link(ob)
    mesh.materials.append(face);mesh.materials.append(edge)
    def center(k,z):
        u=z/H
        return 2*math.pi*k/5+(.52 if REV else .25)*u+.045*math.sin(2*math.pi*u+k*.7)
    def width(z):
        t=max(0,min(1,(z-23)/120))
        return (.31+.20*abs(2*t-1)**1.4) if REV else .23
    for k in range(5):
        cv=[];cf=[];nz=72;na=20
        for j in range(nz+1):
            z=23+120*j/nz
            lo=center(k,z)+width(z)
            hi=center(k+1,z)-width(z)
            for radial in (0,1):
                r=10 if radial==0 else 110
                for i in range(na+1):
                    a=lo+(hi-lo)*i/na
                    cv.append((r*math.cos(a),r*math.sin(a),z))
        def q(j,rad,i):return j*(2*(na+1))+rad*(na+1)+i
        for j in range(nz):
            for i in range(na):
                cf.append((q(j,1,i),q(j,1,i+1),q(j+1,1,i+1),q(j+1,1,i)))
                cf.append((q(j+1,0,i),q(j+1,0,i+1),q(j,0,i+1),q(j,0,i)))
            for i in (0,na):cf.append((q(j,0,i),q(j,1,i),q(j+1,1,i),q(j+1,0,i)))
        for i in range(na):
            cf.append((q(0,0,i+1),q(0,1,i+1),q(0,1,i),q(0,0,i)))
            cf.append((q(nz,0,i),q(nz,1,i),q(nz,1,i+1),q(nz,0,i+1)))
        cm=bpy.data.meshes.new('gap_mesh');cm.from_pydata(cv,[],cf);cm.update()
        cut=bpy.data.objects.new('helical_gap_'+str(k),cm);bpy.context.collection.objects.link(cut)
        bm=bmesh.new();bm.from_mesh(cm);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(cm);bm.free()
        mod=ob.modifiers.new('gap_'+str(k),'BOOLEAN');mod.operation='DIFFERENCE';mod.solver='EXACT';mod.object=cut
        bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cut,do_unlink=True)
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    audit={'vertices':len(bm.verts),'faces':len(bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'signed_volume_mm3':bm.calc_volume(signed=True),'bounds_mm':[round(max(v.co[i] for v in bm.verts)-min(v.co[i] for v in bm.verts),2) for i in range(3)]}
    out=ROOT/'designs/lanterns/2026-12-09';out.mkdir(parents=True,exist_ok=True)
    (out/'audit.json').write_text(json.dumps(audit,indent=2))
    bm.to_mesh(mesh);bm.free();mesh.update()
    return ob

def main():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete()
    if bpy.context.scene.world is None:bpy.context.scene.world=bpy.data.worlds.new('World')
    face=LIB['material']('chalk_ceramic',(.71,.77,.75) if REV else (.48,.53,.51),roughness=.72)
    edge=LIB['material']('cut_faces',(.28,.34,.32),roughness=.8)
    shade=make_object(face,edge)
    scene=LIB['setup_scene'](SLUG,H,(320,-340,225) if REV else (300,-360,200),275)
    scene.cycles.samples=20;scene.render.resolution_x=1080;scene.render.resolution_y=960
    scene.render.film_transparent=False
    scene.view_settings.exposure=2.25 if REV else 1.8
    bpy.ops.object.light_add(type='AREA',location=(170,-210,185))
    bpy.context.object.data.energy=115000;bpy.context.object.data.size=190
    LIB['add_led']((0,0,55))
    scene.render.filepath=str(ROOT/'renders'/(SLUG+('-preview.png' if REV else '-initial-preview.png')))
    bpy.ops.render.render(write_still=True)
    if REV:
        bpy.ops.object.select_all(action='DESELECT');shade.select_set(True);bpy.context.view_layer.objects.active=shade
        bpy.ops.wm.stl_export(filepath=str(ROOT/'exports/stl'/(SLUG+'.stl')),export_selected_objects=True,apply_modifiers=True)
        bpy.ops.export_scene.gltf(filepath=str(ROOT/'exports/glb'/(SLUG+'.glb')),export_format='GLB',use_selection=True,export_apply=True)
        scene.render.film_transparent=True;scene.render.filepath=str(ROOT/'renders'/(SLUG+'.png'))
        bpy.ops.render.render(write_still=True)
        target=ROOT/'designs/lanterns/2026-12-09'/(SLUG+'.blend');target.parent.mkdir(parents=True,exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(target))
if __name__=='__main__':main()
