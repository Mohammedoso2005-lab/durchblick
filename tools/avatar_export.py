# Rocketbox-FBX -> GLB (ohne Texturen). Aufruf: python avatar_export.py in.fbx out.glb
import bpy,sys
src,dst=sys.argv[-2:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src)
KEEP={'Basis','AK_25_JawOpen','AU_45_Blink','AA_VI_10_aa','AA_VI_14_U','AU_12_LipCornerPuller','AU_04_BrowLowerer'}
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
for o in list(bpy.data.objects):
    if o.type=='EMPTY': bpy.data.objects.remove(o)
arm.animation_data_clear()
for o in bpy.data.objects:
    if o.type!='MESH': continue
    if o.data.shape_keys:
        for k in list(o.data.shape_keys.key_blocks):
            if k.name not in KEEP: o.shape_key_remove(k)
            else: k.value=0
    print(o.name,len(o.data.vertices),len(o.data.polygons),[m.name for m in o.data.materials],o.data.shape_keys and [k.name for k in o.data.shape_keys.key_blocks])
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
bpy.ops.export_scene.gltf(filepath=dst,export_format='GLB',export_materials='EXPORT',export_image_format='NONE',export_animations=False,export_morph=True,export_morph_normal=False,export_skins=True,export_all_influences=False,export_yup=True,export_apply=False)
