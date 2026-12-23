import bpy, time, sys
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.device='CPU'
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene; s.render.engine='CYCLES'
import math
bpy.ops.mesh.primitive_plane_add(size=10); 
bpy.ops.mesh.primitive_monkey_add(location=(0,0,1)); bpy.ops.object.modifier_add(type='SUBSURF')
bpy.ops.object.light_add(type='AREA',location=(2,-2,4)); bpy.context.object.data.energy=300
bpy.ops.object.camera_add(location=(0,-6,2),rotation=(math.radians(80),0,0)); s.camera=bpy.context.object
s.render.resolution_x=640; s.render.resolution_y=320; s.cycles.samples=64; s.cycles.use_denoising=True
s.render.filepath='/home/claude/set/speed.png'
t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',time.time()-t)
print([p for p in dir(s.view_layers[0]) if 'light' in p.lower()])
print('hair' , hasattr(bpy.data,'hair_curves'), hasattr(bpy.data,'particles'))
