import bpy,sys,math,mathutils
a=sys.argv[sys.argv.index('--')+1:]
out=a[0]; items=[(a[i],a[i+1]) for i in range(1,len(a),2)]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='BLENDER_WORKBENCH'
sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='OBJECT'; sh.show_cavity=True; sh.show_shadows=False
sh.show_object_outline=True
sc.render.resolution_x=1100; sc.render.resolution_y=800
sc.world=bpy.data.worlds.new('w'); sc.world.color=(1,1,1)
sc.render.film_transparent=False
for path,col in items:
    bpy.ops.wm.stl_import(filepath=path)
    o=bpy.context.selected_objects[0]
    c=[int(col[i:i+2],16)/255 for i in (0,2,4)]
    o.color=(c[0],c[1],c[2],1)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam
views={'outside':((60,170,70),(0,28,15),35),'outside_close':((-25,95,30),(-20,29,14),60),
       'inside':((-20,-110,95),(0,25,15),38),'inside_close':((-35,-40,45),(-20,24,14),50)}
for n,(loc,tgt,lens) in views.items():
    cam.location=loc; d=mathutils.Vector(tgt)-mathutils.Vector(loc)
    cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens
    sc.render.filepath=f'{out}_{n}.png'; bpy.ops.render.render(write_still=True)
