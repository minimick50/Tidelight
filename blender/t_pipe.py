import bpy, sys
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0,0,0.5)); a=bpy.context.object; a.name="body"
bpy.ops.mesh.primitive_cylinder_add(radius=0.1, depth=0.8, location=(0.6,0,0.5)); b=bpy.context.object; b.name="leg"
b.parent=a
m=bpy.data.materials.new("brass"); m.use_nodes=True
bsdf=m.node_tree.nodes["Principled BSDF"]; bsdf.inputs["Base Color"].default_value=(0.8,0.5,0.2,1)
ca=m.node_tree.nodes.new("ShaderNodeVertexColor"); m.node_tree.links.new(ca.outputs[0], bsdf.inputs["Base Color"])
for o in (a,b):
    o.data.materials.append(m)
    attr=o.data.color_attributes.new("Col","BYTE_COLOR","CORNER")
    for i,d in enumerate(attr.data): d.color=(0.5+0.5*(i%2),0.3,0.2,1)
# slotted action across two objects
act=bpy.data.actions.new("walk")
for o in (a,b):
    o.animation_data_create(); o.animation_data.action=act
    for f,v in ((1,0),(12,0.5),(24,0)):
        o.rotation_euler=(v,0,0); o.keyframe_insert("rotation_euler", frame=f)
act2=bpy.data.actions.new("idle")
print([s.identifier for s in act.slots])
bpy.ops.export_scene.gltf(filepath=sys.argv[-1], export_format='GLB', export_animation_mode='ACTIONS', export_vertex_color='ACTIVE' )
