# Rocketbox-Animationen -> kompaktes Binärformat (lokale Quaternionen int16 + Wurzelbewegung float32)
# Aufruf: python anim_export.py out.bin f|m datei1.fbx datei2.fbx ...
import bpy,sys,json,struct,re,os
from mathutils import Matrix,Quaternion
from math import radians
i=sys.argv.index('--') if '--' in sys.argv else 0
out,files=sys.argv[i+1],sys.argv[i+2:]
C=Matrix.Rotation(radians(-90),4,'X')
STEP=2 # 30 -> 15 Bilder/s, im Spiel interpoliert
head={'fps':15,'clips':[]}; blob=bytearray()
for f in files:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=f)
    arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
    helper=bpy.data.objects.get('MotionExtractionHelper')
    sc=bpy.context.scene; a,b=map(int,arm.animation_data.action.frame_range)
    bones=[x for x in arm.pose.bones if 'Nub' not in x.name and re.search(r'Pelvis|Spine|Neck|Head$|Clavicle|Arm|arm|Hand|Finger|Thigh|Calf|Foot|Toe0',x.name)]
    if 'names' not in head: head['names']=[x.name for x in bones]
    assert head['names']==[x.name for x in bones],f
    fr=list(range(a,b+1,STEP)); off=len(blob); h0=h1=None
    for t in fr:
        sc.frame_set(t)
        M=C@arm.matrix_world@C.inverted(); p,q,_=M.decompose()
        blob+=struct.pack('<7f',*p,q.x,q.y,q.z,q.w)
        if helper:
            hp=(C@helper.matrix_world@C.inverted()).to_translation(); h0=h0 or hp.copy(); h1=hp
        for x in bones:
            L=(x.parent.matrix.inverted()@x.matrix) if x.parent else C@x.matrix
            q=L.to_quaternion().normalized()
            blob+=struct.pack('<4h',*[int(max(-1,min(1,v))*32767) for v in (q.x,q.y,q.z,q.w)])
    n=os.path.basename(f).replace('.max.fbx','')[2:]
    head['clips'].append({'n':n,'f':len(fr),'o':off,'move':list(h1-h0) if h0 else [0,0,0]})
    print(n,len(fr),[round(v,2) for v in (h1-h0)] if h0 else None,flush=True)
j=json.dumps(head,separators=(',',':')).encode(); j+=b' '*((4-len(j)%4)%4)
open(out,'wb').write(struct.pack('<I',len(j))+j+bytes(blob))
