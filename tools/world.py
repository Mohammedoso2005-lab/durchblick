# Baut Flur, CT-Raum, Schaltraum in Blender und exportiert GLB + Lightmaps.
# Aufruf: python world.py ausgabeordner [samples] [lightmapgroesse] [preview]
import bpy,bmesh,sys,json,math,os
from mathutils import Vector,Matrix
from math import sin,cos,pi,radians
OUT=sys.argv[1]; SAMPLES=int(sys.argv[2]) if len(sys.argv)>2 else 64; LM=int(sys.argv[3]) if len(sys.argv)>3 else 1024
PREVIEW='preview' in sys.argv
bpy.ops.wm.read_factory_settings(use_empty=True)
G=lambda p:Vector((p[0],-p[2],p[1]))      # Spiel (y oben) -> Blender (z oben)
MATS={}; ZONE='flur'; OBJS=[]; COL=[]
def mat(n,c,rough=.5,metal=0,emit=0,alpha=1):
    if n in MATS: return MATS[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    c=tuple(((x/255)/12.92 if x/255<=.04045 else ((x/255+.055)/1.055)**2.4) for x in c)
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=emit
    if alpha<1: b.inputs['Alpha'].default_value=alpha
    MATS[n]=m; return m
WALL=mat('wand',(236,237,232),.85); FLOOR=mat('boden',(176,186,188),.32); FLOORCT=mat('boden_ct',(150,170,180),.32)
CEIL=mat('decke',(240,240,238),.95); LED=mat('led',(255,250,240),.5,0,9); WOOD=mat('holz',(196,158,112),.45); BAND=mat('rammschutz',(120,160,166),.5)
METAL=mat('metall',(190,194,198),.28,1); CHROME=mat('chrom',(225,228,230),.12,1); DARKM=mat('metall_dunkel',(70,74,80),.4,.8)
WHITE=mat('geraet_weiss',(238,240,241),.28); GREY=mat('geraet_grau',(168,176,184),.35); DARK=mat('kunststoff_dunkel',(38,42,48),.4); BLACK=mat('glas_schwarz',(12,14,18),.08)
ACCENT=mat('akzent',(30,110,140),.3); FOAM=mat('polster',(52,62,74),.75); FABRIC=mat('stuhl',(46,104,122),.8); APRON=mat('bleischuerze',(36,66,120),.7)
GLASS=mat('glas',(200,225,220),.03,0,0,.14); RED=mat('rot',(196,32,34),.35); YEL=mat('gelb',(240,196,30),.5); GREEN=mat('gruen',(40,130,70),.6); LEAF=mat('blatt',(48,104,52),.6)
CLEAR=mat('klar',(225,235,238),.08,0,0,.35); PAPER=mat('papier',(245,245,242),.9); BLUEP=mat('kunststoff_blau',(60,120,180),.4); CERAM=mat('keramik',(246,247,247),.12); SKY=mat('himmel',(205,225,245),1,0,3.2)
RING=mat('gantry_ring',(120,205,235),.4,0,1.6); SEAM=mat('fuge',(120,126,132),.7); SKIRT=mat('sockel',(120,130,134),.5)
def reg(me,name,m,smooth=True,zone=None,dyn=None,col=False):
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if m and not me.materials: me.materials.append(m)
    if smooth: me.shade_smooth()
    o['zone']=zone or ZONE; o['dyn']=dyn or ''; OBJS.append(o)
    if col:
        xs=[v.co.x for v in me.vertices]; ys=[-v.co.y for v in me.vertices]; COL.append([round(q,3) for q in (min(xs),min(ys),max(xs),max(ys))])
    return o
def mesh(name,V,F,m,**k):
    me=bpy.data.meshes.new(name); me.from_pydata([G(v) for v in V],[],F); 
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); return reg(me,name,m,**k)
def box(c,s,m,bev=.004,seg=2,rot=0,name='kasten',**k):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(s[0],s[2],s[1]),verts=bm.verts)
    if bev>0:
        bev=min(bev,min(s)*.49); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,affect='EDGES',profile=.5)
    if isinstance(rot,(tuple,list)): R=Matrix.Rotation(rot[1],4,'Z')@Matrix.Rotation(rot[0],4,'X')@Matrix.Rotation(-rot[2],4,'Y')
    else: R=Matrix.Rotation(rot,4,'Z')
    bm.transform(Matrix.Translation(G(c))@R); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o=reg(me,name,m,smooth=bev>0,**k); 
    if bev>0: smooth_by_angle(me)
    return o
def smooth_by_angle(me,a=40):
    me.set_sharp_from_angle(angle=radians(a))
def ring(kind,cx,cy,a,b,n=5,N=64,z=0):
    out=[]
    for i in range(N):
        t=2*pi*i/N; ct,st=cos(t),sin(t); r=(abs(ct/a)**n+abs(st/b)**n)**(-1/n); out.append((cx+r*ct,cy+r*st,z))
    return out
def loft(rings,m,cap0=True,cap1=True,name='loft',mats=None,closed=False,angle=40,**k):
    N=len(rings[0]); V=[p for r in rings for p in r]; F=[]; mi=[]
    L=len(rings); 
    for j in range(L if closed else L-1):
        j2=(j+1)%L
        for i in range(N): F.append((j*N+i,j*N+(i+1)%N,j2*N+(i+1)%N,j2*N+i)); mi.append(mats[j] if mats else 0)
    if not closed:
        if cap0: F.append(tuple(range(N))); mi.append(0)
        if cap1: F.append(tuple((L-1)*N+i for i in range(N))); mi.append(0)
    o=mesh(name,V,F,m,**k)
    smooth_by_angle(o.data,angle); return o,mi
def rrect(cx,cz,w,d,y,r=.05,N=32):  # horizontaler Ring
    return [(p[0],y,p[1]) for p in ring('s',cx,cz,w/2,d/2,max(2.2,min(12,.5*min(w,d)/max(r,.01)*1.2)),N)]
def lathe(c,prof,m,N=28,axis='y',name='dreh',**k):
    R=[]
    for r,h in prof:
        R.append([ (c[0]+r*cos(2*pi*i/N),c[1]+h,c[2]+r*sin(2*pi*i/N)) if axis=='y' else ((c[0]+r*cos(2*pi*i/N),c[1]+r*sin(2*pi*i/N),c[2]+h) if axis=='z' else (c[0]+h,c[1]+r*cos(2*pi*i/N),c[2]+r*sin(2*pi*i/N))) for i in range(N)])
    return loft(R,m,name=name,**k)[0]
def tube(P,r,m,N=10,name='rohr',smoothpath=True,**k):
    P=[Vector(p) for p in P]
    if smoothpath and len(P)>2:
        Q=[]
        for i in range(len(P)-1):
            p0=P[max(0,i-1)];p1=P[i];p2=P[i+1];p3=P[min(len(P)-1,i+2)]
            for s in range(6):
                t=s/6; Q.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
        P=Q+[P[-1]]
    R=[]; u=None
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized()
        if u is None: u=d.orthogonal().normalized()
        u=(u-d*u.dot(d)).normalized(); w=d.cross(u); R.append([tuple(p+(u*cos(2*pi*j/N)+w*sin(2*pi*j/N))*r) for j in range(N)])
    return loft(R,m,name=name,**k)[0]
SIGNS=[]
def sign(key,c,w,h,facing='z+',glow=False,**k):  # Fläche mit eigenem Texturausschnitt; Material sign_<key>
    x,y,z=c; dx,dz={'z+':(1,0),'z-':(-1,0),'x+':(0,-1),'x-':(0,1),'up':(1,0)}[facing]
    if facing=='up': V=[(x-w/2,y,z+h/2),(x+w/2,y,z+h/2),(x+w/2,y,z-h/2),(x-w/2,y,z-h/2)]
    else: V=[(x-dx*w/2,y-h/2,z-dz*w/2),(x+dx*w/2,y-h/2,z+dz*w/2),(x+dx*w/2,y+h/2,z+dz*w/2),(x-dx*w/2,y+h/2,z-dz*w/2)]
    me=bpy.data.meshes.new('sign_'+key); me.from_pydata([G(v) for v in V],[],[(0,1,2,3)]); uv=me.uv_layers.new(name='UVMap')
    for i,q in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=q
    o=reg(me,'sign_'+key,mat('sign_'+key,(255,255,255),.5),smooth=False,dyn=k.pop('dyn','sign_'+key),**k); SIGNS.append(key); return o
H=2.8; TH=.16
def wall(axis,fix,a,b,openings=(),h=H,band=True,zones=('flur','flur')):
    """openings: (von,bis,y0,y1). zones: Zone der negativen/positiven Seite"""
    xs=sorted({a,b,*[o[0] for o in openings],*[o[1] for o in openings]})
    for s,zn in ((-1,zones[0]),(1,zones[1])):
        off=fix+s*TH/4
        for u,v in zip(xs,xs[1:]):
            ops=[o for o in openings if o[0]<=u+1e-6 and o[1]>=v-1e-6]; segs=[(0,h)]
            if ops: o=ops[0]; segs=[q for q in ((0,o[2]),(o[3],h)) if q[1]-q[0]>.01]
            for y0,y1 in segs:
                c,sz=((u+v)/2,(y0+y1)/2,off),(v-u,y1-y0,TH/2)
                if axis=='x': c,sz=(off,c[1],(u+v)/2),(TH/2,sz[1],v-u)
                box(c,sz,WALL,0,zone=zn,name='wand')
                if y0==0:
                    q=.012; f=fix+s*(TH/2+q/2)
                    for yy,hh,mm in ((.05,.1,SKIRT),)+(((.92,.2,BAND),) if band and y1>1.1 else ()):
                        c2,s2=((u+v)/2,yy,f),(v-u,hh,q)
                        if axis=='x': c2,s2=(f,yy,(u+v)/2),(q,hh,v-u)
                        box(c2,s2,mm,.003,1,zone=zn,name='band')
        if s==1:
            for u,v in zip(xs,xs[1:]):
                ops=[o for o in openings if o[0]<=u+1e-6 and o[1]>=v-1e-6]
                if ops and ops[0][2]<.1: continue
                COL.append([u,fix-TH/2,v,fix+TH/2] if axis=='z' else [fix-TH/2,u,fix+TH/2,v])
def frame(axis,fix,a,b,y0,y1,m=METAL,w=.05,d=.2,zone=None,sill=False):
    def P(u,y,su,sy):
        return ((u,y,fix),(su,sy,d)) if axis=='z' else ((fix,y,u),(d,sy,su))
    for u in (a+w/2-.01,b-w/2+.01): box(*P(u,(y0+y1)/2,w,y1-y0),m,.006,zone=zone,name='zarge')
    box(*P((a+b)/2,y1-w/2+.01,b-a,w),m,.006,zone=zone,name='zarge')
    if sill: box(*P((a+b)/2,y0+w/2-.01,b-a,w),m,.006,zone=zone,name='zarge')
def slab(x0,z0,x1,z1,m,zone,ceil):
    mesh('boden',[(x0,0,z0),(x1,0,z0),(x1,0,z1),(x0,0,z1)],[(0,3,2,1)],m,zone=zone,smooth=False)
    o=mesh('decke',[(x0,H,z0),(x1,H,z0),(x1,H,z1),(x0,H,z1)],[(0,1,2,3)],ceil,zone=zone,smooth=False)
def fixnormals():
    for o in OBJS:
        if o.name.startswith(('boden','decke')):
            up=o.name.startswith('boden'); n=o.data.polygons[0].normal.z
            if (n>0)!=up: o.data.flip_normals()
def led(cx,cz,zone,w=1.18,d=.58):
    box((cx,H-.012,cz),(w+.05,.03,d+.05),WHITE,.004,1,zone=zone,name='rahmen'); mesh('led',[(cx-w/2,H-.03,cz-d/2),(cx+w/2,H-.03,cz-d/2),(cx+w/2,H-.03,cz+d/2),(cx-w/2,H-.03,cz+d/2)],[(0,1,2,3)],LED,zone=zone,smooth=False)
# ---------------------------------------------------------------- Räume
slab(-9,-.0,9.6,3.0,FLOOR,'flur',CEIL); slab(-7.5,3.0,-3.5,5.6,FLOOR,'flur',CEIL)
slab(-1,-7,6,0,FLOORCT,'ct',CEIL); slab(-7,-6.6,-1,0,FLOORCT,'roe',CEIL); slab(-9,-6.6,-7,0,FLOOR,'rs',CEIL); slab(6,-7,9.6,0,FLOOR,'schalt',CEIL)
F='flur'
wall('z',0,-9,-7,[(-8.55,-7.6,0,2.1)],zones=('rs',F)); wall('z',0,-7,-1,[(-5.75,-4.25,0,2.12)],zones=('roe',F)); wall('x',-9,-6.6,0,(),zones=('rs','rs')); wall('z',-6.6,-9,-7,(),zones=('rs','rs')); wall('z',-6.6,-7,-1,(),zones=('roe','roe')); wall('x',-7,-6.6,0,[(-5.0,-2.4,.98,2.1),(-1.75,-.75,0,2.1)],zones=('rs','roe')); wall('z',0,-1,6,[(.45,1.95,0,2.12)],zones=('ct',F)); wall('z',0,6,9.6,[(7.4,8.4,0,2.1)],zones=('schalt',F))
wall('x',-1,-7,0,(),zones=('roe','ct')); wall('x',6,-7,0,[(-6.0,-2.9,.98,2.1),(-1.75,-.75,0,2.1)],zones=('ct','schalt')); wall('x',9.6,-7,0,(),zones=('schalt','schalt')); wall('x',9.6,0,3,(),zones=(F,F))
wall('z',-7,-1,6,(),zones=('ct','ct')); wall('z',-7,6,9.6,(),zones=('schalt','schalt'))
wall('z',3,-9,9.6,[(-7.5,-3.5,0,2.5)],zones=(F,F)); wall('z',5.6,-7.5,-3.5,(),zones=(F,F)); wall('x',-7.5,3,5.6,(),zones=(F,F)); wall('x',-3.5,3,5.6,(),zones=(F,F))
wall('x',-9,0,3,[(.55,2.45,.85,2.35)],zones=(F,F))
for x in (-7.6,-4.6,-1.6,1.4,4.4,7.4): led(x,1.5,'flur')
led(-5.5,4.3,'flur')
for x in (.6,2.5,4.5):
    for z in (-1.4,-3.3,-5.6): led(x,z,'ct')
for z in (-1.6,-4.6): led(7.8,z,'schalt')
for x in (-5.9,-2.1):
    for z in (-1.3,-3.4,-5.4): led(x,z,'roe')
for z in (-1.5,-4.6): led(-8.0,z,'rs')
# Fenster am Flurende
frame('x',-9,.55,2.45,.85,2.35,WHITE,.07,.2,sill=True); box((-9,1.6,1.5),(.06,1.45,.05),WHITE,.005); box((-8.86,.83,1.5),(.26,.03,2.0),CERAM,.008)
mesh('himmel',[(-9.35,.3,-.4),(-9.35,.3,3.4),(-9.35,3.1,3.4),(-9.35,3.1,-.4)],[(0,1,2,3)],SKY,zone='flur',smooth=False)
box((-9,1.6,1.5),(.012,1.4,1.8),GLASS,0,dyn='scheibe1')
for i in range(15): box((-8.88,.42,.72+i*.11),(.05,.5,.085),WHITE,.02,2,name='heizung')
# Bleiglasfenster
frame('x',6,-6.0,-2.9,.98,2.1,DARKM,.06,.22,zone='ct',sill=True); box((6,1.54,-4.45),(.03,1.05,3.0),GLASS,0,dyn='bleiglas')
# ---------------------------------------------------------------- Türen (beweglich, Ursprung = Drehachse/Leiste)
def door(name,axis,fix,a,b,h,hinge=None,win=False,m=WOOD,handle=True):
    global OBJS
    n0=len(OBJS); c=(a+b)/2; w=b-a
    P=(lambda u,y,q,su,sy,sq:((u,y,fix+q),(su,sy,sq))) if axis=='z' else (lambda u,y,q,su,sy,sq:((fix+q,y,u),(sq,sy,su)))
    if win:
        box(*P(c,.5,0,w,1.0-.02,.045),m,.006,dyn=name); box(*P(c,1.95,0,w,h-1.8-.0,.045),m,.006,dyn=name)
        for u in (a+w*.19,b-w*.19): box(*P(u,1.4,0,w*.38,.84,.045),m,.004,dyn=name)
        box(*P(c,1.4,0,w*.24,.82,.012),GLASS,0,dyn=name)
    else: box(*P(c,h/2+.004,0,w,h-.008,.045),m,.006,dyn=name)
    for q in (-.026,.026): box(*P(c,.17,q,w-.04,.3,.004),METAL,.001,1,dyn=name)
    if handle:
        u=b-.09 if hinge!='b' else a+.09
        for q in (-1,1):
            s=-1 if hinge!='b' else 1
            pts=[P(u,1.05,q*.02,0,0,0)[0],P(u,1.05,q*.065,0,0,0)[0],P(u+s*.03,1.05,q*.075,0,0,0)[0],P(u+s*.13,1.05,q*.072,0,0,0)[0]]
            tube(pts,.011,CHROME,dyn=name); box(*P(u,1.02,q*.026,.045,.2,.006),METAL,.002,1,dyn=name)
    piv={'a':a,'b':b}.get(hinge,c); p=G((piv,0,fix) if axis=='z' else (fix,0,piv))
    for o in OBJS[n0:]: o['pivot']=tuple(p)
frame('z',0,.45,1.95,0,2.12,METAL,.05,.2,zone='flur'); 
door('tuer_ct','z',.12,.40,2.0,2.14,None,m=mat('tuer_blau',(150,186,196),.4),handle=False)
for q in (.155,): tube([(1.86,.75,q),(1.86,.78,q+.045),(1.86,1.35,q+.045),(1.86,1.38,q)],.013,CHROME,dyn='tuer_ct')
for q in (.085,): tube([(1.72,.8,q),(1.72,.83,q-.02),(1.72,1.33,q-.02),(1.72,1.36,q)],.01,CHROME,dyn='tuer_ct')
for o in OBJS[-2:]: o['pivot']=tuple(G((1.2,0,.12)))
box((2.05,2.2,.135),(3.3,.13,.11),METAL,.01,name='laufschiene')
frame('z',0,7.4,8.4,0,2.1,METAL,.05,.2,zone='flur'); door('tuer_schalt','z',0,7.44,8.36,2.06,'a',win=True)
frame('x',-7,-5.0,-2.4,.98,2.1,DARKM,.06,.22,zone='roe',sill=True); box((-7,1.54,-3.7),(.03,1.05,2.5),GLASS,0,dyn='bleiglas2')
frame('z',0,-5.75,-4.25,0,2.12,METAL,.05,.2,zone='flur'); door('tuer_roe','z',.12,-5.80,-4.20,2.14,None,m=MATS['tuer_blau'],handle=False); n9=len(OBJS)
tube([(-4.34,.75,.155),(-4.34,.78,.2),(-4.34,1.35,.2),(-4.34,1.38,.155)],.013,CHROME,dyn='tuer_roe'); tube([(-4.48,.8,.085),(-4.48,.83,.065),(-4.48,1.33,.065),(-4.48,1.36,.085)],.01,CHROME,dyn='tuer_roe')
for o in OBJS[n9:]: o['pivot']=tuple(G((-5.0,0,.12)))
box((-5.85,2.2,.135),(3.3,.13,.11),METAL,.01,name='laufschiene',zone='flur')
frame('z',0,-8.55,-7.6,0,2.1,METAL,.05,.2,zone='flur'); door('tuer_rs','z',0,-8.51,-7.64,2.06,'a',win=True)
frame('x',-7,-1.75,-.75,0,2.1,METAL,.05,.2,zone='roe'); door('tuer_ri','x',-7,-1.71,-.79,2.06,'a')
frame('x',6,-1.75,-.75,0,2.1,METAL,.05,.2,zone='ct'); door('tuer_innen','x',6,-1.71,-.79,2.06,'a')
# feste Türen
def fixdoor(axis,fix,a,b,side,label):
    n=len(OBJS); door('fest','z' if axis=='z' else 'x',fix+side*(TH/2+.012),a,b,2.08,'a')
    for o in OBJS[n:]: o['dyn']=''; o['zone']='flur'
    frame(axis,fix+side*(TH/2),a-.05,b+.05,0,2.13,METAL,.05,.05,zone='flur')
fixdoor('z',3,3.2,4.15,-1,''); fixdoor('z',3,-1.6,-.65,-1,''); fixdoor('x',9.6,.55,1.5,-1,''); fixdoor('x',9.6,1.5,2.45,-1,'')
# ---------------------------------------------------------------- Schilder
sign('ct1',(1.2,2.42,.095),.62,.2,'z+',zone='flur'); sign('schalt',(7.9,2.3,.095),.5,.16,'z+',zone='flur'); sign('strahlen',(-.32,1.6,.095),.24,.32,'z+',zone='flur')
sign('schwanger',(-.62,1.6,.095),.24,.32,'z+',zone='flur'); sign('lager',(3.67,2.28,2.905),.4,.13,'z-',zone='flur'); sign('technik',(-1.12,2.28,2.905),.4,.13,'z-',zone='flur')
sign('notaufnahme',(9.505,2.36,1.5),1.1,.18,'x-',zone='flur'); sign('wegweiser',(-2.7,2.42,.9),1.5,.3,'x+',zone='flur'); sign('wegweiser2',(-2.76,2.42,.9),1.5,.3,'x-',zone='flur'); box((-2.73,2.42,.9),(.05,.32,1.52),WHITE,.006,zone='flur')
for q in (.35,1.45): tube([(-2.73,2.57,q),(-2.73,2.8,q)],.008,METAL,smoothpath=False)
sign('warten',(-5.5,2.1,5.505),1.1,.28,'z-',zone='flur'); sign('bild1',(-3.595,1.6,4.3),1.1,.75,'x-',zone='flur'); sign('bild2',(5.2,1.6,2.905),1.2,.8,'z-',zone='flur'); sign('aushang',(-3.0,1.55,.095),.9,.62,'z+',zone='flur')
for c,s in (((-3.572,1.6,4.3),(.03,.79,1.14)),((5.2,1.6,2.93),(1.24,.84,.03)),((-3.0,1.55,.082),(.96,.68,.02))): box(c,s,METAL,.004,zone='flur')
# Warnleuchte
sign('roe1',(-5.0,2.42,.18),.62,.2,'z+',zone='flur'); sign('rschalt',(-8.07,2.3,.095),.5,.16,'z+',zone='flur'); sign('strahlen2',(-3.86,1.6,.095),.24,.32,'z+',zone='flur'); sign('schwanger2',(-3.86,1.2,.095),.24,.32,'z+',zone='flur')
box((-5.0,2.62,.13),(.5,.16,.09),WHITE,.02,zone='flur'); sign('leuchte3',(-5.0,2.62,.18),.46,.12,'z+',zone='flur')
box((1.2,2.62,.13),(.5,.16,.09),WHITE,.02,zone='flur'); sign('leuchte',(1.2,2.62,.18),.46,.12,'z+',zone='flur')
box((7.9,2.56,.13),(.4,.14,.09),WHITE,.02,zone='flur'); sign('leuchte2',(7.9,2.56,.18),.36,.1,'z+',zone='flur')
# ---------------------------------------------------------------- Flur-Einrichtung
def rail(z,a,b,s):
    tube([(a,.92,z+s*.02),(a+.03,.92,z+s*.07),(a+.09,.92,z+s*.075),(b-.09,.92,z+s*.075),(b-.03,.92,z+s*.07),(b,.92,z+s*.02)],.021,WOOD,12,zone='flur',smoothpath=False)
    n=int((b-a)/1.1)+1
    for i in range(n+1):
        x=a+.12+(b-a-.24)*i/n; tube([(x,.88,z),(x,.87,z+s*.05),(x,.905,z+s*.075)],.008,METAL,8,zone='flur')
for a,b in ((2.9,7.1),(8.6,9.4)): rail(.09,a,b,1)
for a,b in ((-3.4,-1.75),(-.5,3.05),(4.3,9.4)): rail(2.91,a,b,-1)
def seat(x,z,rot):
    R=Matrix.Rotation(rot,3,'Y'); T=lambda p:tuple(Vector((x,0,z))+R@Vector(p)); n=24
    def shell(m,off):
        rows=[]
        prof=[(.23,.425),(.21,.445),(.12,.44),(0,.43),(-.12,.425),(-.19,.44),(-.225,.5),(-.245,.6),(-.265,.72),(-.285,.83),(-.295,.86)]
        for i,(pz,py) in enumerate(prof):
            w=.225 if i<5 else .225-.02*(i-5)/5; row=[]
            for j in range(13):
                u=-1+2*j/12; curve=.028*u*u*(1 if i<6 else .5); row.append((w*u,py+(curve if i<6 else 0),pz+(curve*1.4 if i>=5 else 0)+off))
            rows.append(row)
        V=[];F=[]
        for lay in (0,1):
            for i,r in enumerate(rows):
                for p in r: V.append(T((p[0],p[1]-(lay*.012 if i<6 else 0),p[2]-(lay*.012 if i>=6 else 0))))
        A,B=len(rows),13; q=A*B
        for i in range(A-1):
            for j in range(B-1): a=i*B+j; F+= [(a,a+1,a+B+1,a+B),(q+a,q+a+B,q+a+B+1,q+a+1)]
        for i in range(A-1): a=i*B; F+=[(a,a+B,q+a+B,q+a)]; a+=B-1; F+=[(a+B,a,q+a,q+a+B)]
        for j in range(B-1): F+=[(j+1,j,q+j,q+j+1)]; a=(A-1)*B+j; F+=[(a,a+1,q+a+1,q+a)]
        smooth_by_angle(mesh('sitz',V,F,m).data,50)
    shell(FABRIC,0)
    for sx in (-.2,.2):
        tube([T((sx,.01,.22)),T((sx,.36,.17)),T((sx,.415,.1)),T((sx,.41,-.1)),T((sx,.36,-.17)),T((sx,.01,-.25))],.011,CHROME,8)
    COL.append([x-.25,z-.27,x+.25,z+.27])
for i,x in enumerate((-6.9,-6.3,-5.7,-5.1)): seat(x,5.18,pi)
for z in (3.75,4.35): seat(-7.1,z,pi/2)
def lowtable(x,z):
    loft([rrect(x,z,.62,.62,y,.2,40) for y in (.40,.405,.43,.435)],WOOD); lathe((x,0,z),[(.02,0),(.2,.0),(.2,.012),(.03,.03),(.025,.39),(.1,.4)],METAL)
    COL.append([x-.3,z-.3,x+.3,z+.3])
    for i in range(3): box((x-.1+.08*i,.44+.006*i,z+.04*i-.05),(.21,.006,.28),(PAPER,BLUEP,GREEN)[i],.001,1,rot=.3*i)
lowtable(-5.9,4.0)
def plant(x,z,zone='flur'):
    lathe((x,0,z),[(.13,0),(.15,.02),(.19,.36),(.2,.4),(.18,.4),(.175,.36),(.01,.35)],WHITE,zone=zone); COL.append([x-.2,z-.2,x+.2,z+.2])
    import random; rd=random.Random(3)
    for i in range(34):
        a=i*2.4; l=.45+.45*rd.random(); lean=.25+.5*rd.random(); w=.045+.02*rd.random(); V=[];F=[]
        for s in range(8):
            t=s/7; r=.03+lean*l*t; y=.36+l*1.3*t-.55*lean*t*t; ww=w*sin(pi*min(1,.12+t*.88))**.7+.002
            c,sn=cos(a),sin(a); V+=[(x+r*c-ww*sn,y+.012,z+r*sn+ww*c),(x+r*c,y-.008,z+r*sn),(x+r*c+ww*sn,y+.012,z+r*sn-ww*c)]
        for s in range(7): q=s*3; F+=[(q,q+1,q+4,q+3),(q+1,q+2,q+5,q+4)]
        me=bpy.data.meshes.new('blatt'); me.from_pydata([G(v) for v in V],[],F); reg(me,'blatt',LEAF,zone=zone)
plant(-8.55,2.62); plant(-3.85,5.2)
def dispenser(x,y,z,facing):  # Wandspender Händedesinfektion, facing=(dx,dz)
    R=Matrix.Rotation(math.atan2(facing[0],facing[1]),3,'Y'); T=lambda p:tuple(Vector((x,y,z))+R@Vector(p))
    def rr(w,d,h,zo): return [T((px,h,pz+zo)) for px,_,pz in rrect(0,0,w,d,0,.02,28)]
    loft([rr(.085,.02,-.16,.012),rr(.1,.09,-.155,.045),rr(.1,.1,-.06,.05),rr(.1,.1,.1,.05),rr(.095,.09,.125,.045),rr(.06,.04,.135,.03)],WHITE)
    loft([rr(.07,.012,-.13,.101),rr(.072,.012,.03,.104)],CLEAR); tube([T((-.045,.09,.03)),T((-.05,.06,.12)),T((-.045,.0,.19)),T((0,-.015,.205)),T((.045,.0,.19)),T((.05,.06,.12)),T((.045,.09,.03))],.007,CHROME,8)
    lathe(T((0,-.185,.05)),[(.008,0),(.01,.02),(.02,.03)],DARK,12)
dispenser(-.02,1.15,.09,(0,1)); 
sign('desi',(2.35,1.4,.095),.16,.08,'z+',zone='flur')
# Feuerlöscher
lathe((-2.1,.55,.2),[(.03,0),(.07,.01),(.078,.05),(.078,.42),(.06,.48),(.025,.51),(.022,.55)],RED); tube([(-2.1,1.1,.2),(-2.02,1.13,.22),(-1.99,1.0,.25),(-2.0,.75,.27)],.009,DARK); box((-2.1,1.12,.2),(.05,.05,.1),DARK,.01); sign('loescher',(-2.1,1.45,.095),.16,.16,'z+',zone='flur')
# Patientenbett (geparkt)
def bed(x,z):
    L=2.02;W=.9
    loft([[(px,y,pz) for px,_,pz in rrect(x,z,L-.02,W-.04,0,.08,40)] for y in (.56,.565,.585)],GREY)
    loft([rrect(x,z,L-.1,W-.1,y,.09,40) for y in (.59,.6,.70,.715)],PAPER)
    n=len(OBJS)
    loft([rrect(x-.68,z,.42,.62,y,.14,36) for y in (.715,.735,.79,.81)],PAPER)
    # Decke mit Falten
    V=[];F=[];A,B=40,30
    for i in range(A):
        for j in range(B):
            u=i/(A-1);v=j/(B-1)*2-1; px=x-.35+1.3*u; e=max(0,abs(v)-.86)/.14; yy=.735+.012*sin(u*9+v*3)+.008*sin(v*14+u*5)-e**1.3*.2; V.append((px,yy,z+v*(W/2-.0)*(1-.02*e)+.004*sin(u*30)*e))
    for i in range(A-1):
        for j in range(B-1): a=i*B+j; F.append((a,a+1,a+B+1,a+B))
    mesh('decke_bett',V,F,mat('bettdecke',(170,200,210),.9))
    for s in (-1,1):
        loft([[(x+s*(L/2+.01)+q,py,pz) for pz,py,_ in ring('s',z,.72,W/2,.3,5,40)] for q in (-.018,-.012,.012,.018)],WOOD)
        for zz in (-.36,.36):
            lathe((x+s*.82,.075,z+zz-.016),[(.02,0),(.07,.002),(.075,.01),(.075,.022),(.07,.03),(.02,.032)],DARK,24,'z'); tube([(x+s*.82,.08,z+zz),(x+s*.80,.16,z+zz),(x+s*.80,.24,z+zz*.95)],.016,CHROME,8)
        tube([(x-.75,.78+.0,z+s*.44),(x-.7,.95,z+s*.44),(x+.35,.95,z+s*.44),(x+.4,.78,z+s*.44)],.011,CHROME,8,smoothpath=False); tube([(x-.72,.86,z+s*.44),(x+.38,.86,z+s*.44)],.009,CHROME,8,smoothpath=False)
        for q in (-.5,-.1,.2): tube([(x+q,.58,z+s*.44),(x+q,.95,z+s*.44)],.008,CHROME,8,smoothpath=False)
    box((x,.27,z),(1.5,.08,.5),GREY,.03); 
    for q in (-.4,.4): tube([(x+q-.25,.3,z-.2),(x+q+.2,.55,z-.2)],.02,METAL,8,smoothpath=False); tube([(x+q-.25,.3,z+.2),(x+q+.2,.55,z+.2)],.02,METAL,8,smoothpath=False)
    COL.append([x-1.05,z-.47,x+1.05,z+.47])
bed(7.0,2.38)
# Rollstuhl-Ersatz: Wäschewagen im Flur links
def cart(x,z,zone,m=METAL,red=False):
    global ZONE; o,ZONE=ZONE,zone
    if red:
        loft([rrect(x,z,.62,.48,y,.05,36) for y in (.14,.15,.92,.93)],RED); 
        for i,(y,h) in enumerate(((.82,.12),(.68,.12),(.52,.16),(.32,.2))): box((x,y,z+.245),(.54,h,.02),GREY if i else WHITE,.006); tube([(x-.12,y+.01,z+.255),(x-.1,y,z+.28),(x+.1,y,z+.28),(x+.12,y+.01,z+.255)],.006,CHROME,8)
        loft([rrect(x,z,.66,.52,y,.05,36) for y in (.93,.94,.965,.97)],WHITE); box((x-.12,1.1,z-.05),(.3,.24,.2),GREY,.03); box((x-.12,1.12,z+.052),(.22,.14,.01),BLACK,.004); box((x+.18,1.0,z),(.16,.06,.24),YEL,.01)
        for sx in (-1,1): tube([(x+sx*.33,.88,z-.2),(x+sx*.38,.9,z-.2),(x+sx*.38,.9,z+.2),(x+sx*.33,.88,z+.2)],.012,CHROME,8)
    for sx in (-.24,.24):
        for sz in (-.18,.18): lathe((x+sx,.05,z+sz-.012),[(.01,0),(.045,.002),(.05,.008),(.05,.018),(.01,.024)],DARK,18,'z'); tube([(x+sx,.05,z+sz),(x+sx,.14,z+sz)],.012,METAL,8,smoothpath=False)
    COL.append([x-.36,z-.27,x+.36,z+.27]); ZONE=o
ZONE='ct'
# ---------------------------------------------------------------- CT-Gerät: Isozentrum (2.4, 1.0, -5.0)
IX,IY,IZ=2.4,1.0,-4.95
def gantry():
    N=128; A=1.12; Bt=1.0; circ=lambda r,z:[(IX+r*cos(2*pi*i/N),IY+r*sin(2*pi*i/N),z) for i in range(N)]
    def sup(s,z,n=4.2):
        out=[]
        for p in ring('s',0,0,A*s,Bt*s,n,N): y=p[1]; out.append((IX+p[0],max(.06,IY+y*(1.0 if y>0 else .96)),z))
        return out
    def mix(t,z): c=circ(.47,z); o=sup(.965,z); return [tuple(a+(b-a)*t for a,b in zip(p,q))[:2]+(z,) for p,q in zip(c,o)]
    f=IZ+.47; b=IZ-.47; R=[];M=[]
    def add(r,m=0): R.append(r);M.append(m)
    add(circ(.392,IZ-.03),1); add(circ(.392,IZ+.03)); add(circ(.392,IZ+.20)); add(circ(.398,IZ+.27),2); add(circ(.403,IZ+.285))
    for i in range(1,9): t=i/8; add(circ(.403+.07*(1-cos(t*pi/2)),IZ+.285+(.47-.285+.045)*sin(t*pi/2)))
    for t,dz in ((.06,.046),(.2,.044),(.4,.036)): add(mix(t,f+dz))
    add(mix(.60,f+.024),3); add(mix(.612,f+.023)); add(mix(.8,f+.006)); add(sup(.945,f-.012)); add(sup(.975,f-.03)); add(sup(.993,f-.065)); add(sup(1.0,f-.12)); add(sup(1.0,f-.20),3); add(sup(1.0,f-.212))
    add(sup(1.0,b+.212),3); add(sup(1.0,b+.2)); add(sup(1.0,b+.12)); add(sup(.993,b+.065)); add(sup(.975,b+.03)); add(sup(.945,b+.012))
    for t,dz in ((.8,-.006),(.4,-.03),(.06,-.04)): add(mix(t,b+dz))
    for i in range(8,0,-1): t=i/8; add(circ(.403+.07*(1-cos(t*pi/2)),IZ-.285-(.47-.285+.04)*sin(t*pi/2)))
    add(circ(.392,IZ-.2))
    o,mi=loft(R,WHITE,closed=True,mats=M,angle=60,name='gantry'); 
    for m in (BLACK,RING,SEAM): o.data.materials.append(m)
    for p,i in zip(o.data.polygons,mi): p.material_index=i
    box((IX,.035,IZ),(1.75,.07,.8),DARK,.01)
    COL.append([IX-1.14,IZ-.5,IX+1.14,IZ+.5])
    # Anzeige über der Öffnung, leicht vorgewölbt
    zf=f+.03
    loft([[(px,py,zf+q) for px,py,_ in ring('s',IX,1.715,.33*s,.105*s,5,48)] for s,q in ((1.04,-.03),(1.04,.0),(1.0,.012),(.96,.014))],BLACK,name='anzeige_rahmen'); sign('gantry',(IX,1.715,zf+.0155),.6,.17,'z+',dyn='gantry_anzeige',zone='ct')
    for s in (-1,1): # Bedienfelder
        cx=IX+s*.70; tl=0
        loft([[(px,py,f+.044+q) for px,py,_ in ring('s',cx,1.12,.085*k,.2*k,4,40)] for k,q in ((1.05,-.02),(1.05,.006),(1.0,.016),(.95,.018))],GREY)
        for i in range(4):
            for j in range(2): 
                q=.063; loft([[(px,py,f+q+d) for px,py,_ in ring('s',cx-.032+.064*j,1.2-.06*i,.022*k,.02*k,4,20)] for k,d in ((1,-.004),(1,.002),(.85,.005))],(WHITE,ACCENT)[(i+j)%2==0 and i<2])
        lathe((cx,.975,f+.060),[(.034,0),(.034,.004),(.012,.006),(.012,.016),(.026,.018),(.028,.026),(.02,.034),(.004,.036)],RED,24,'z'); lathe((cx,.975,f+.058),[(.042,0),(.042,.004),(.034,.005)],YEL,24,'z')
    # Laseraustritt
    for a in (0,pi/2,pi): x,y=IX+.435*cos(a),IY+.435*sin(a); box((x,y,f+.043),(.05,.02,.012) if a==pi/2 else (.02,.05,.012),BLACK,.003)
    box((IX-.55,1.66,f+.012),(.26,.045,.006),ACCENT,.002,1)
gantry()
sign('laser',(IX+.62,1.62,IZ+.497),.17,.075,'z+',zone='ct')
# Tisch: feste Basis, Hubsäule, bewegliche Platte (Ursprung Platte = Isozentrum x, y=0 Oberkante, z = Kopfende)
TZ0=IZ+.66
def table():
    cz=TZ0+1.35
    loft([rrect(IX,cz,.62-.0*y,1.95,y,.1,56) for y in (0,.02)]+[rrect(IX,cz,.60,1.92,.05,.1,56),rrect(IX,cz,.5,1.7,.09,.1,56),rrect(IX,cz,.46,1.62,.12,.1,56)],GREY,name='tischfuss')
    COL.append([IX-.33,TZ0+.02,IX+.33,TZ0+2.42])
    # Faltenbalg unten (fest)
    loft([rrect(IX,cz,(.44 if i%2 else .47),1.6 if i%2 else 1.64,.12+.022*i,.08,48) for i in range(12)],FOAM,name='balg')
    n=len(OBJS)
    loft([rrect(IX,cz,(.42 if i%2 else .45),1.56 if i%2 else 1.6,-.52+.022*i,.08,48) for i in range(15)],FOAM,name='balg2',dyn='tisch_hub')
    loft([rrect(IX,cz,w,d,y,.08,48) for w,d,y in ((.46,1.66,-.22),(.50,1.9,-.19),(.50,2.2,-.11),(.44,2.22,-.095))],WHITE,name='tischtraeger',dyn='tisch_hub')
    for s in (-1,1): tube([(IX+s*.265,-.15,cz-.9),(IX+s*.275,-.15,cz-.85),(IX+s*.275,-.15,cz+.85),(IX+s*.265,-.15,cz+.9)],.012,METAL,8,dyn='tisch_hub',smoothpath=False); box((IX+s*.255,-.145,cz+.6),(.02,.06,.22),BLACK,.006,dyn='tisch_hub')
    for o in OBJS[n:]: o['pivot']=tuple(G((IX,0,cz)))
    # Platte: gebogene Schale, Oberkante y=0 in der Mitte
    n=len(OBJS); W=.215; Lz=2.3
    def prof(z,s=1,th=.022):
        up=[];lo=[]
        for j in range(17): u=-1+2*j/16; h=.055*abs(u)**2.6; up.append((IX+W*s*u,h,z)); 
        for j in range(16,-1,-1): u=-1+2*j/16; h=.055*abs(u)**2.6; lo.append((IX+(W*s+.006)*u,h-th-(1-u*u)*.045,z))
        return up+lo
    loft([prof(TZ0+.02,.9,.012),prof(TZ0+.05,.97),prof(TZ0+.12),prof(TZ0+Lz-.12),prof(TZ0+Lz-.04,.98),prof(TZ0+Lz,.93,.014)],WHITE,name='platte',dyn='tisch_platte',angle=50)
    def pad(z,th,s=.93):
        up=[];lo=[]
        for j in range(17): u=-1+2*j/16; h=.055*abs(u*s)**2.6; up.append((IX+W*s*u,h+th*(1-abs(u)**6*.8)+.001,z))
        for j in range(16,-1,-1): u=-1+2*j/16; h=.055*abs(u*s)**2.6; lo.append((IX+W*s*u,h+.001,z))
        return up+lo
    loft([pad(TZ0+.06,.004),pad(TZ0+.08,.016),pad(TZ0+.12,.02),pad(TZ0+Lz-.12,.02),pad(TZ0+Lz-.06,.006)],FOAM,name='auflage',dyn='tisch_platte',angle=50)
    # Kopfschale: ragt 28 cm über das Kopfende hinaus
    def cup(z,w,h,base,th=.008):
        a=[];b=[]
        for j in range(21): t=-1.15+2.3*j/20; a.append((IX+w*sin(t),base+h*(1-cos(t)),z)); 
        for j in range(20,-1,-1): t=-1.15+2.3*j/20; b.append((IX+(w+th)*sin(t),base-th+(h+th*.5)*(1-cos(t)),z))
        return a+b
    loft([cup(TZ0-.27,.105,.11,.012,.004),cup(TZ0-.255,.115,.125,.004),cup(TZ0-.05,.12,.13,0),cup(TZ0+.02,.115,.09,.0),cup(TZ0+.10,.10,.03,.004,.004)],WHITE,name='kopfschale',dyn='tisch_platte',angle=50)
    loft([cup(TZ0-.25,.104,.112,.016,.0095),cup(TZ0-.06,.108,.116,.012,.0095),cup(TZ0+.01,.10,.075,.012,.0095)],FOAM,name='kopfpolster',dyn='tisch_platte',angle=50)
    for o in OBJS[n:]: o['pivot']=tuple(G((IX,0,TZ0)))
    # Fusspolster/Papierauflage
    n=len(OBJS)
    V=[];F=[]
    for i in range(24):
        for j in range(9): u=-1+2*j/8; V.append((IX+W*.86*u,.0235+.055*abs(u*.86)**2.6+.0015*sin(i*1.7+j),TZ0+.2+i*.085))
    for i in range(23):
        for j in range(8): a=i*9+j; F.append((a,a+1,a+10,a+9))
    mesh('papier',V,F,PAPER,dyn='tisch_platte')
    for o in OBJS[n:]: o['pivot']=tuple(G((IX,0,TZ0)))
table()
# Injektor am Ständer
def injector(x,z):
    for i in range(5): a=i*2*pi/5; tube([(x,.09,z),(x+.14*cos(a),.085,z+.14*sin(a)),(x+.27*cos(a),.06,z+.27*sin(a))],.014,METAL,8); lathe((x+.27*cos(a),.028,z+.27*sin(a)-.012),[(.01,0),(.026,.002),(.028,.012),(.026,.022),(.01,.024)],DARK,16,'z')
    lathe((x,.08,z),[(.05,0),(.05,.05),(.02,.07),(.018,1.12),(.03,1.13),(.03,1.18)],METAL)
    loft([[(x+px,1.28+py,z+q) for px,py,_ in ring('s',0,0,.13*k,.075*k,4,36)] for k,q in ((.9,-.16),(1,-.15),(1,.06),(.94,.08))],WHITE); box((x,1.36,z-.04),(.17,.01,.13),BLACK,.003)
    for s in (-1,1):
        lathe((x+s*.06,1.285,z+.08),[(.028,0),(.028,.17),(.022,.185),(.006,.195),(.005,.215)],CLEAR,20,'z'); lathe((x+s*.06,1.285,z+.082),[(.025,0),(.025,.06+.05*(s>0)),(.004,.062+.05*(s>0))],BLUEP if s>0 else YEL,20,'z')
    tube([(x-.06,1.285,z+.29),(x-.02,1.2,z+.33),(x+.05,1.05,z+.27),(x+.04,.95,z+.12)],.0035,CLEAR,6); tube([(x+.06,1.285,z+.29),(x+.03,1.2,z+.33),(x+.05,1.05,z+.27)],.0035,CLEAR,6)
    COL.append([x-.28,z-.28,x+.28,z+.28])
injector(.55,-4.7)
# Schrankzeile an x=-1 mit Waschbecken
def cabinets(x0,z0,z1,h=.9,d=.55,n=4,zone='ct',up=True,s=1):
    global ZONE; o,ZONE=ZONE,zone; L=z1-z0; xc=x0+s*d/2
    box((xc-s*.02,.05,(z0+z1)/2),(d-.06,.1,L-.02),SKIRT,.003); box((xc-s*.01,h/2+.04,(z0+z1)/2),(d-.02,h-.12,L),WHITE,.004); box((xc,h-.0,(z0+z1)/2),(d+.03,.035,L+.02),GREY,.008,3)
    for i in range(n):
        w=L/n; zc=z0+w*(i+.5); top=i%2==0
        for y,hh in (((.74,.18),(.36,.54)) if top else ((.45,.72),)):
            box((x0+s*(d-.008),y,zc),(.02,hh,w-.012),mat('front',(214,226,228),.35),.004); tube([(x0+s*d,y+hh/2-.05,zc-.07),(x0+s*(d+.03),y+hh/2-.05,zc-.06),(x0+s*(d+.03),y+hh/2-.05,zc+.06),(x0+s*d,y+hh/2-.05,zc+.07)],.005,CHROME,8)
        if up: box((x0+s*.17,1.78,zc),(.34,.72,w-.004),WHITE,.004); box((x0+s*.345,1.78,zc),(.018,.7,w-.014),MATS['front'],.004); box((x0+s*.36,1.5,zc),(.012,.02,.12),METAL,.003)
    COL.append(sorted([x0,x0+s*d])[0:1]+[z0]+sorted([x0,x0+s*d])[1:]+[z1]); ZONE=o
cabinets(-.92,-6.4,-3.6)
def bottle(c,m,h=.18,r=.032,cap=WHITE): lathe(c,[(r*.95,0),(r,.006),(r,h*.7),(r*.5,h*.82),(r*.4,h*.86)],m,18); lathe((c[0],c[1]+h*.86,c[2]),[(r*.45,0),(r*.45,.02),(.006,.022),(.006,.05)],cap,14); tube([(c[0],c[1]+h*.86+.05,c[2]),(c[0]+.012,c[1]+h*.86+.055,c[2]),(c[0]+.04,c[1]+h*.86+.05,c[2])],.005,cap,8)
bottle((-.6,.92,-3.85),BLUEP); bottle((-.62,.92,-3.98),WHITE,.2); 
for i,m in enumerate((BLUEP,GREEN,ACCENT)): box((-.80,.965+.1*i,-4.3),(.13,.095,.24),m,.004); box((-.733,.965+.1*i,-4.3),(.004,.04,.12),PAPER,.001,1)
# Waschbecken
loft([[(px,y,pz) for px,_,pz in rrect(-.62,-5.6,w,d,0,.12,40)] for w,d,y in ((.42,.52,.92),(.43,.53,.935),(.38,.48,.935),(.35,.45,.85),(.2,.3,.79),(.05,.05,.785))],CERAM,cap0=False); tube([(-.82,.93,-5.6),(-.82,1.16,-5.6),(-.78,1.22,-5.6),(-.68,1.21,-5.6),(-.65,1.14,-5.6)],.013,CHROME,12); tube([(-.82,.95,-5.5),(-.8,.98,-5.5),(-.7,1.0,-5.5)],.007,CHROME,8)
dispenser(-.92,1.25,-5.1,(1,0)); box((-.86,1.28,-6.05),(.12,.32,.26),WHITE,.02); box((-.86,1.11,-6.05),(.06,.05,.2),PAPER,.004)
dispenser(5.92,1.15,-2.35,(-1,0)); sign('desi',(5.905,1.4,-2.35),.16,.08,'x-',zone='ct')
# Flächendesinfektionstücher auf Ablage
lathe((-.55,.92,-6.25),[(.06,0),(.065,.005),(.065,.16),(.068,.165),(.068,.19),(.02,.2)],WHITE); sign('tuecher',(-.482,1.0,-6.25),.09,.09,'x+',zone='ct')
# Bleischürzen
def aprons(z,X=0,zone=None):
    global ZONE; o_,ZONE=ZONE,zone or ZONE; n_=len(OBJS)
    tube([(-.88,1.72,z-.55),(-.80,1.74,z-.5),(-.80,1.74,z+.5),(-.88,1.72,z+.55)],.014,CHROME,10,smoothpath=False)
    for k,zc in enumerate((z-.33,z,z+.33)):
        V=[];Fc=[];A,B=22,17
        for lay in (0,1):
            for i in range(A):
                t=i/(A-1); y=1.70-1.05*t; w=.10+.045*min(1,t*4)+.01*t
                for j in range(B): u=-1+2*j/(B-1); fold=.02*sin(u*7+k*2+t*1.5)*(.3+t); V.append((-.80+(.035+fold if lay==0 else -.03+fold*.6),y-(.0 if abs(u)<.45 else 0)-.03*abs(u)**3*(1-t),zc+u*w))
        q=A*B
        for i in range(A-1):
            for j in range(B-1): a=i*B+j; Fc+=[(a,a+1,a+B+1,a+B),(q+a,q+a+B,q+a+B+1,q+a+1)]
            a=i*B; Fc+=[(a,a+B,q+a+B,q+a)]; a+=B-1; Fc+=[(a+B,a,q+a,q+a+B)]
        for j in range(B-1): Fc+=[(j+1,j,q+j,q+j+1)]; a=(A-1)*B+j; Fc+=[(a,a+1,q+a+1,q+a)]
        mesh('schuerze',V,Fc,(APRON,ACCENT,APRON)[k])
    for o in OBJS[n_:]: o.data.transform(Matrix.Translation(G((X,0,0))))
    ZONE=o_
aprons(-1.6)
cart(5.45,-6.55,'ct',red=True)
# Medizingase, Wanduhr, Abfall
box((3.9,1.55,-6.9),(1.1,.16,.05),GREY,.02)
for i,m in enumerate((WHITE,YEL,BLACK)): lathe((3.55+i*.2,1.55,-6.875),[(.035,0),(.035,.02),(.02,.03),(.018,.045)],m,20,'z')
for i in range(2): box((4.15+i*.12,1.55,-6.873),(.08,.08,.01),WHITE,.006)
for z,zn in ((-6.91,'ct'),): lathe((.35,2.2,z),[(.15,0),(.155,.01),(.155,.03),(.145,.035)],DARK,40,'z'); sign('uhr',(.35,2.2,z+.0365),.285,.285,'z+',zone='ct')
def bin_(x,z,m,zone):
    loft([rrect(x,z,w,d,y,.06,32) for w,d,y in ((.26,.26,0),(.3,.3,.02),(.33,.33,.6),(.34,.34,.61),(.34,.34,.64),(.28,.28,.67))],m,zone=zone); COL.append([x-.18,z-.18,x+.18,z+.18])
bin_(-.72,-3.3,WHITE,'ct'); bin_(-.72,-2.92,YEL,'ct'); 
# Infusionsständer
def iv(x,z):
    for i in range(5): a=i*2*pi/5+.3; tube([(x,.1,z),(x+.14*cos(a),.09,z+.14*sin(a)),(x+.25*cos(a),.055,z+.25*sin(a))],.011,CHROME,8); lathe((x+.25*cos(a),.026,z+.25*sin(a)-.01),[(.01,0),(.024,.002),(.024,.018),(.01,.02)],DARK,14,'z')
    lathe((x,.08,z),[(.03,0),(.02,.05),(.012,.06),(.012,1.95)],CHROME,14)
    for s in (-1,1): tube([(x,2.0,z),(x+s*.09,2.01,z),(x+s*.12,1.97,z),(x+s*.1,1.94,z)],.005,CHROME,8)
    COL.append([x-.2,z-.2,x+.2,z+.2])
iv(5.55,-5.75)
# Hocker
def stool(x,z,zone,**q):
    for i in range(5): a=i*2*pi/5; tube([(x,.13,z),(x+.12*cos(a),.12,z+.12*sin(a)),(x+.26*cos(a),.07,z+.26*sin(a))],.014,CHROME,8,zone=zone,**q); lathe((x+.26*cos(a),.03,z+.26*sin(a)-.012),[(.01,0),(.028,.002),(.028,.022),(.01,.024)],DARK,14,'z',zone=zone,**q)
    lathe((x,.12,z),[(.03,0),(.025,.3),(.04,.31)],CHROME,16,zone=zone,**q); lathe((x,.43,z),[(.12,0),(.18,.01),(.19,.03),(.185,.06),(.15,.075),(.02,.08)],FABRIC,32,zone=zone,**q); COL.append([x-.22,z-.22,x+.22,z+.22])
stool(4.9,-1.0,'ct')
sign('hinweis_ct',(4.2,1.6,-.095),.6,.42,'z-',zone='ct'); box((4.2,1.6,-.083),(.64,.46,.01),METAL,.003)
# ---------------------------------------------------------------- Schaltraum
ZONE='schalt'
def desk():
    x0,x1,z0,z1=6.1,6.92,-6.3,-2.5
    V=[]; loft([rrect((x0+x1)/2,(z0+z1)/2,x1-x0,z1-z0,y,.05,64) for y in (.72,.725,.752,.757)],WOOD)
    for z in (z0+.15,-4.4,z1-.15): box((x0+.42,.36,z),(.66,.72,.04),GREY,.006); 
    box((x0+.05,.45,(z0+z1)/2),(.02,.5,z1-z0-.4),GREY,.004); COL.append([x0,z0,x1,z1])
desk()
def monitor(key,x,y,z,w,h,yaw=0,stand=True):
    # Blick Richtung +x (Bediener sitzt bei grösserem x)
    n=len(OBJS); 
    loft([[(q,py,pz) for pz,py,_ in ring('s',0,y,w/2*k,h/2*k,14,48)] for k,q in ((.8,-.035),(1.0,-.02),(1.0,.0),(.985,.004))],DARK)
    me=bpy.data.meshes.new('schirm_'+key); 
    ww,hh=w*.955/2,h*.93/2; me.from_pydata([G(v) for v in ((.0055,y-hh,ww),(.0055,y-hh,-ww),(.0055,y+hh,-ww),(.0055,y+hh,ww))],[],[(0,1,2,3)]); uv=me.uv_layers.new(name='UVMap')
    for i,q in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=q
    reg(me,'schirm_'+key,mat('schirm_'+key,(255,255,255),.3),smooth=False,dyn='schirm_'+key)
    if stand: tube([(-.03,y,0),(-.09,y-.06,0),(-.1,.80,0)],.02,DARK,10); loft([rrect(-.09,0,.2,.26,yy,.05,32) for yy in (.757,.76,.772,.775)],DARK)
    R=Matrix.Translation(G((x,0,z)))@Matrix.Rotation(yaw,4,'Z')
    for o in OBJS[n:]: o.data.transform(R); 
    OBJS[n+1]['pivot']=(0,0,0)
monitor('a',6.42,1.02,-3.35,.56,.35,-.18); monitor('b',6.38,1.02,-3.96,.56,.35,0); monitor('c',6.42,1.02,-5.35,.52,.36,0)
def keyboard(x,z):
    loft([rrect(x,z,.15,.44,y,.02,32) for y in (.757,.76,.772,.775)],DARK)
    for r in range(5):
        for k in range(14): box((x-.052+.026*r,.778,z-.195+.03*k),(.021,.007,.025),GREY if (r+k)%9 else ACCENT,.002,1)
    loft([rrect(x+.0,z-.32,.105*s,.062*s,y,.03,24) for s,y in ((1,.758),(1.0,.775),(.8,.788),(.4,.793))],DARK)
keyboard(6.68,-3.6); keyboard(6.68,-5.3)
# CT-Bedienbox mit Tasten und Gegensprechanlage
loft([[(px,y+(px-6.66)*-.12,pz) for px,_,pz in rrect(6.66,-4.35,.16,.24,0,.03,32)] for y in (.757,.765,.80,.805)],WHITE)
for i,(m,dz) in enumerate(((GREEN,-.07),(YEL,-.02),(BLUEP,.03))): lathe((6.66,.803,-4.35+dz),[(.017,0),(.017,.008),(.014,.012),(.002,.013)],m,20)
lathe((6.66,.80,-4.275),[(.025,0),(.025,.004),(.011,.006),(.011,.014),(.022,.016),(.022,.026),(.004,.03)],RED,20); tube([(6.60,.80,-4.42),(6.59,.9,-4.42),(6.61,1.0,-4.42),(6.67,1.04,-4.42)],.004,DARK,8); lathe((6.67,1.04,-4.42),[(.008,0),(.01,.015),(.002,.03)],DARK,12)
# Telefon
loft([[(px,y-(px-6.7)*.18,pz) for px,_,pz in rrect(6.7,-4.75,.2,.18,0,.03,32)] for y in (.757,.765,.80,.806)],DARK); tube([(6.63,.835,-4.81),(6.66,.86,-4.81),(6.74,.85,-4.81),(6.78,.815,-4.81)],.017,DARK,10)
for r in range(4):
    for k in range(3): box((6.67+.025*r,.808-(6.67+.025*r-6.7)*.18,-4.765+.024*k),(.018,.006,.018),GREY,.002,1)
# Drehstühle
def chair(x,z,rot):
    n=len(OBJS)
    for i in range(5): a=i*2*pi/5; tube([(0,.12,0),(.14*cos(a),.11,.14*sin(a)),(.29*cos(a),.07,.29*sin(a))],.017,DARK,8); lathe((.29*cos(a),.03,.29*sin(a)-.014),[(.01,0),(.028,.002),(.03,.014),(.028,.026),(.01,.028)],DARK,14,'z')
    lathe((0,.1,0),[(.035,0),(.03,.12),(.02,.13),(.02,.33),(.06,.34)],DARKM,16)
    loft([[(px*(1),y+.02*(pz*2)**2+.015*(px*2)**2,pz) for px,_,pz in rrect(0,.0,.48*s,.47*s,0,.13,40)] for s,y in ((.8,.43),(.97,.44),(1,.465),(.97,.495),(.8,.505))],FABRIC)
    R=[]
    for i in range(11): t=i/10; y=.56+.46*t; w=.23*(.86+.18*sin(pi*(t*.8+.1))); zz=-.23-.045*sin(pi*t)*-1-.05*t; R.append([(w*cos(a)*(abs(cos(a))**-.45 if abs(cos(a))>.02 else 1)*.99,y,zz-.0+.028*sin(a)-.05*(1-(cos(a))**2)*.6) for a in [2*pi*j/32 for j in range(32)]])
    loft(R,FABRIC); tube([(0,.45,-.1),(0,.44,-.27),(0,.55,-.3),(0,.72,-.285)],.02,DARK,10)
    for s in (-1,1): tube([(s*.18,.45,0),(s*.28,.47,0),(s*.285,.66,.0)],.013,DARK,8); loft([[(px+s*.285,y,pz) for px,_,pz in rrect(0,.02,.065,.25,0,.03,24)] for y in (.66,.665,.685,.69)],DARK)
    M=Matrix.Translation(G((x,0,z)))@Matrix.Rotation(rot,4,'Z')
    for o in OBJS[n:]: o.data.transform(M)
    COL.append([x-.27,z-.27,x+.27,z+.27])
chair(7.35,-5.35,-pi/2); 
cabinets(9.52,-6.7,-3.9,n=4,zone='schalt',s=-1)
for i in range(9): box((9.35,.98+.0,-6.4+.075*i),(.24,.30-.0*(i%3),.06),(BLUEP,ACCENT,GREY,GREEN)[i%4],.004)
box((9.3,1.03,-5.1),(.36,.24,.42),WHITE,.02); box((9.13,.98,-5.1),(.02,.02,.3),DARK,.003); box((9.10,.945,-5.1),(.12,.006,.21),PAPER,.001,1)
lathe((9.3,.92,-4.4),[(.035,0),(.04,.003),(.041,.09),(.037,.09),(.036,.01),(.002,.008)],CERAM,24); tube([(9.3,.995,-4.44),(9.3,.99,-4.475),(9.3,.95,-4.475),(9.3,.94,-4.44)],.005,CERAM,8)
sign('tafel',(9.505,1.55,-2.3),1.3,.85,'x-',zone='schalt'); box((9.512,1.55,-2.3),(.02,.9,1.36),METAL,.004)
bin_(9.3,-.5,WHITE,'schalt'); dispenser(8.75,1.2,-.09,(0,-1)); plant(9.2,-3.3,'schalt')
stool(8.2,-6.3,'schalt')
# ---------------------------------------------------------------- Röntgenraum: Bucky-Tisch, Deckenstativ, Rasterwandstativ
ZONE='roe'
RX,RZ=-4.0,-3.55; RY=.76   # Tischmitte, Oberkante Tischplatte
def rtisch():
    loft([rrect(RX,RZ,w,d,y,.08,56) for w,d,y in ((1.25,.56,0),(1.25,.56,.03),(1.18,.5,.05),(1.12,.46,.10))],GREY,name='rt_fuss'); COL.append([RX-1.1,RZ-.40,RX+1.1,RZ+.40])
    loft([rrect(RX,RZ,(1.02 if i%2 else 1.06),(.40 if i%2 else .43),.10+.022*i,.07,48) for i in range(18)],FOAM,name='rt_balg')
    loft([rrect(RX,RZ,w,d,y,.07,56) for w,d,y in ((1.2,.50,.47),(1.45,.60,.49),(1.5,.62,.52),(1.5,.62,.64),(1.46,.60,.66))],WHITE,name='rt_traeger')
    box((RX+.15,.575,RZ+.318),(.62,.10,.02),GREY,.006); tube([(RX-.02,.575,RZ+.33),(RX,.575,RZ+.365),(RX+.3,.575,RZ+.365),(RX+.32,.575,RZ+.33)],.009,CHROME,8)   # Rasterlade
    for z in (-.27,.27): box((RX,.675,RZ+z),(1.9,.03,.05),METAL,.006)
    loft([rrect(RX,RZ,w,d,y,.05,56) for w,d,y in ((2.16,.76,.69),(2.2,.80,.696),(2.2,.80,RY-.012),(2.19,.79,RY-.003),(2.17,.77,RY))],mat('tischplatte',(206,212,214),.34),name='rt_platte')
    for z in (-1,1): box((RX,.715,RZ+z*.406),(2.1,.032,.014),METAL,.004); box((RX,.715,RZ+z*.414),(2.08,.010,.006),DARK,.002,1)
    for i,x in enumerate((-.55,-.47,-.39,-.31)): lathe((RX+x,.05,RZ+.29),[(.026,0),(.03,.006),(.028,.014),(.004,.016)],(ACCENT,DARK,GREY,DARK)[i],18)
rtisch()
def stativ():
    for z in (-1.35,1.05): box((RX,2.765,RZ+z),(5.2,.05,.07),METAL,.006,name='schiene')
    # Wagen (Ursprung = Säulenmitte), Schienenbrücke
    n=len(OBJS); D='roe_bruecke'
    for x in (-.17,.17): box((RX+x,2.71,RZ-.15),(.06,.06,2.75),WHITE,.008,dyn=D)
    for z in (-1.35,1.05): box((RX,2.72,RZ+z),(.46,.06,.12),GREY,.01,dyn=D)
    for o in OBJS[n:]: o['pivot']=tuple(G((RX,0,RZ)))
    n=len(OBJS); D='roe_wagen'
    box((RX,2.65,RZ),(.46,.09,.42),WHITE,.03,4,dyn=D); loft([rrect(RX,RZ,w,w,y,.03,40) for w,y in ((.235,2.10),(.24,2.11),(.24,2.61))],WHITE,dyn=D)
    for o in OBJS[n:]: o['pivot']=tuple(G((RX,0,RZ)))
    for k,w in ((1,.205),(2,.172)):   # Teleskopstufen, Ursprung unten
        n=len(OBJS); loft([rrect(RX,RZ,q,q,y,.025,40) for q,y in ((w-.004,0),(w,.006),(w,.56))],(METAL,CHROME)[k-1],dyn=f'roe_tele{k}')
        for o in OBJS[n:]: o['pivot']=tuple(G((RX,0,RZ)))
    # Haltearm und Bedienkopf (dreht nicht mit): Ursprung = Drehachse auf Fokushöhe
    n=len(OBJS); D='roe_arm'
    loft([rrect(RX,RZ,w,w,y,.03,40) for w,y in ((.15,.02),(.158,.03),(.158,.36))],GREY,dyn=D)
    loft([[(RX+px,py,RZ+q) for px,py,_ in ring('s',0,0,.075*k,.075*k,3,36)] for k,q in ((.9,-.10),(1,-.09),(1,.115),(.92,.125))],WHITE,dyn=D)
    for o in OBJS[n:]: o['pivot']=tuple(G((RX,0,RZ)))
    # Strahler: Ursprung = Brennfleck. Röhre liegt längs z, davor der Bedienkopf
    n=len(OBJS); D='roe_kopf'; zz=RZ+.30
    def zyl(r,prof,m,**k): lathe((RX,0,zz),prof,m,44,'z',dyn=D,**k)
    zyl(0,[(.03,-.165),(.066,-.163),(.075,-.15),(.078,-.13),(.078,.13),(.075,.15),(.066,.163),(.03,.165)],WHITE,name='haube')
    for q in (-.115,.115): zyl(0,[(.0785,q-.012),(.082,q-.01),(.082,q+.01),(.0785,q+.012)],GREY)
    tube([(RX+.03,.05,zz-.15),(RX+.05,.13,zz-.19),(RX+.06,.24,zz-.25),(RX+.05,.35,zz-.30)],.021,DARK,12,dyn=D); tube([(RX-.03,.05,zz-.15),(RX-.05,.12,zz-.19),(RX-.05,.24,zz-.25),(RX-.04,.35,zz-.30)],.021,DARK,12,dyn=D)
    loft([[(RX+a,y,zz+b) for a,_,b in rrect(0,0,w,d,0,.02,40)] for w,d,y in ((.12,.12,-.06),(.13,.13,-.085),(.205,.195,-.10),(.215,.205,-.108),(.215,.205,-.205),(.205,.195,-.212))],WHITE,name='blende',dyn=D)
    box((RX,-.213,zz),(.155,.004,.145),mat('blendenfenster',(214,226,228),.06),.001,1,dyn=D)
    for s in (-1,1): lathe((RX+s*.045,-.155,zz+.102),[(.017,0),(.017,.016),(.013,.021),(.002,.022)],DARK,20,'z',dyn=D)
    loft([[(RX+a,b*.93+.03,zz+.17+q-b*.12) for a,b,_ in ring('s',0,0,.15*k,.095*k,5,48)] for k,q in ((.9,0),(1,.008),(1,.035),(.95,.045))],WHITE,name='bedienkopf',dyn=D)
    for s in (-1,1): tube([(RX+s*.14,-.03,zz+.20),(RX+s*.185,-.02,zz+.225),(RX+s*.19,.03,zz+.22),(RX+s*.185,.08,zz+.205),(RX+s*.14,.09,zz+.185)],.011,DARK,10,dyn=D)
    for o in OBJS[n:]: o['pivot']=tuple(G((RX,0,zz)))
    sign('roekopf',(RX,.03,zz+.2165),.24,.14,'z+',dyn='roe_anzeige',zone='roe'); OBJS[-1].data.transform(Matrix.Translation(G((0,.03,zz+.2165)))@Matrix.Rotation(radians(-7.4),4,'X')@Matrix.Translation(-G((0,.03,zz+.2165)))); OBJS[-1]['pivot']=tuple(G((RX,0,zz)))
stativ()
def rwst(z):   # Rasterwandstativ an der Ostwand, Aufnahmefläche nach Westen
    x=-1.16; box((x+.03,1.15,z),(.05,2.1,.22),METAL,.006); box((x-.01,1.15,z-.07),(.03,2.1,.03),GREY,.004); box((x-.01,1.15,z+.07),(.03,2.1,.03),GREY,.004); loft([rrect(x-.05,z,w,d,y,.04,36) for w,d,y in ((.26,.46,0),(.26,.46,.03),(.22,.42,.045))],GREY)
    box((x-.065,1.32,z),(.10,.24,.26),GREY,.015); loft([[(q,1.32+b,z+a) for a,b,_ in ring('s',0,0,.27*k,.27*k,14,56)] for k,q in ((.97,x-.115),(1,x-.125),(1,x-.185),(.985,x-.195),(.97,x-.197))],WHITE,name='rw_lade')
    box((x-.199,1.32,z),(.004,.43,.43),mat('tischplatte',(206,212,214),.34),.001,1)
    for a,b,w,h in ((0,0,.05,.10),(-.09,.09,.055,.10),(.09,.09,.055,.10)):   # Messkammern
        for u,v,p,q in ((0,h/2,w,.002),(0,-h/2,w,.002),(w/2,0,.002,h),(-w/2,0,.002,h)): box((x-.2015,1.32+b+v,z+a+u),(.001,q,p),ACCENT,0)
    box((x-.2015,1.32,z),(.001,.43,.0015),DARK,0); box((x-.2015,1.32,z),(.001,.0015,.43),DARK,0)
    loft([[(q,1.63+b,z+a) for a,b,_ in ring('s',0,0,.13,.018,3,32)] for q in (x-.17,x-.11)],FOAM,name='kinn')
    for s in (-1,1): tube([(x-.10,1.5,z+s*.27),(x-.12,1.5,z+s*.33),(x-.20,1.46,z+s*.35),(x-.22,1.2,z+s*.35),(x-.12,1.14,z+s*.33),(x-.10,1.14,z+s*.27)],.013,CHROME,10)
    COL.append([x-.21,z-.3,x+.1,z+.3])
rwst(-3.3)
# Regal mit Lagerungshilfen an der Nordwand
def regal(x0,x1):
    z=-6.36; box(((x0+x1)/2,.04,z),(x1-x0,.08,.34),SKIRT,.003); 
    for y in (.09,.55,1.0,1.45): box(((x0+x1)/2,y,z),(x1-x0,.022,.36),WHITE,.003)
    for x in (x0,x1): box((x,.75,z),(.022,1.42,.36),WHITE,.003)
    COL.append([x0,-6.52,x1,-6.18])
    def keil(x,y,l,h,d,m): V=[(x-l/2,y,z-d/2),(x+l/2,y,z-d/2),(x+l/2,y+h,z-d/2),(x-l/2,y+.012,z-d/2)]; V+=[(a,b,c+d) for a,b,c in V]; mesh('keil',V,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],m,smooth=False)
    B=mat('schaum_blau',(92,140,176),.9)
    keil(x0+.25,1.012,.30,.14,.24,B); keil(x0+.62,1.012,.30,.17,.24,B); keil(x0+.98,1.012,.26,.13,.24,B); keil(x0+.3,.562,.42,.24,.28,B)
    for i in range(3): loft([rrect(x1-.25-.0*i,z,w,d,1.012+.055*i+yy,.05,32) for w,d,yy in ((.22,.12,0),(.27,.16,.012),(.27,.16,.04),(.22,.12,.054))],mat('sandsack',(70,78,86),.8),name='sandsack')
    loft([rrect(x1-.32,z,w,d,.562+yy,.08,36) for w,d,yy in ((.40,.24,0),(.46,.28,.03),(.46,.28,.09),(.38,.22,.13))],PAPER,name='kissen')
    for i in range(4): box((x0+.9+.035*i,.67,z),(.022,.22,.27),(DARK,GREY,DARK,GREY)[i],.004)
    box((x0+.3,1.55,z),(.36,.18,.28),BLUEP,.012); box((x0+.75,1.53,z),(.3,.14,.26),WHITE,.012); lathe((x1-.2,1.462,z),[(.06,0),(.065,.005),(.065,.16),(.068,.165),(.068,.19),(.02,.2)],WHITE)
regal(-4.9,-2.6)
aprons(-5.85,-6.0,'roe'); n=len(OBJS); stool(-4.0,-2.86,None,dyn='roe_hocker'); COL.pop()
for o in OBJS[n:]: o['pivot']=tuple(G((-4.0,0,-2.86)))
bin_(-6.72,-3.1,WHITE,'roe'); bin_(-1.32,-6.3,YEL,'roe'); dispenser(-6.92,1.2,-2.05,(1,0)); sign('desi',(-6.905,1.45,-2.05),.16,.08,'x+',zone='roe'); dispenser(-3.9,1.2,-.09,(0,-1)); iv(-1.45,-5.5)
lathe((-2.0,2.2,-6.51),[(.15,0),(.155,.01),(.155,.03),(.145,.035)],DARK,40,'z'); sign('hinweis_roe',(-1.092,1.6,-1.4),.6,.42,'x-',zone='roe'); box((-1.086,1.6,-1.4),(.01,.46,.64),METAL,.003)
ZONE='rs'
loft([rrect(-7.47,-3.75,.74,2.7,y,.05,64) for y in (.72,.725,.752,.757)],WOOD); COL.append([-7.84,-5.1,-7.1,-2.4])
for z in (-4.95,-2.55): box((-7.42,.36,z),(.6,.72,.04),GREY,.006)
box((-7.16,.45,-3.75),(.02,.5,2.3),GREY,.004)
monitor('d',-7.42,1.02,-3.35,.56,.35,pi+.18); monitor('e',-7.38,1.02,-3.96,.56,.35,pi)
def pult2(x,z):   # Generatorpult mit Handauslöser
    loft([[(px,y+(px-x)*.16,pz) for px,_,pz in rrect(x,z,.2,.34,0,.03,32)] for y in (.757,.765,.81,.815)],WHITE)
    for i,m in enumerate((GREEN,YEL,BLUEP,GREY)): lathe((x+.03,.818,z-.12+.05*i),[(.017,0),(.017,.008),(.014,.012),(.002,.013)],m,20)
    box((x-.05,.812,z+.06),(.05,.006,.12),BLACK,.002)
    lathe((x-.02,.80,z+.24),[(.012,0),(.015,.01),(.017,.05),(.015,.10),(.012,.105),(.009,.106),(.009,.125),(.002,.127)],DARK,20); tube([(x-.02,.80,z+.24),(x+.05,.79,z+.27),(x+.12,.77,z+.22),(x+.1,.77,z+.1)],.005,DARK,8)
pult2(-7.62,-4.62)
def tastatur2(x,z):
    loft([rrect(x,z,.15,.44,y,.02,32) for y in (.757,.76,.772,.775)],DARK)
    for r in range(5):
        for k in range(14): box((x-.052+.026*r,.778,z-.195+.03*k),(.021,.007,.025),GREY if (r+k)%9 else ACCENT,.002,1)
    loft([rrect(x,z+.32,.105*s,.062*s,y,.03,24) for s,y in ((1,.758),(1.0,.775),(.8,.788),(.4,.793))],DARK)
tastatur2(-7.66,-3.6); chair(-8.35,-5.3,pi/2); bin_(-8.75,-.45,WHITE,'rs'); dispenser(-8.92,1.2,-2.2,(1,0)); sign('desi',(-8.905,1.45,-2.2),.16,.08,'x+',zone='rs')
sign('tafel2',(-8.905,1.55,-3.9),1.2,.8,'x+',zone='rs'); box((-8.912,1.55,-3.9),(.02,.85,1.26),METAL,.004)
fixnormals()
print('Objekte',len(OBJS),'Kollision',len(COL))
# ---------------------------------------------------------------- Zusammenfassen
def boxuv(o,scale=1.0):
    me=o.data; uv=me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        n=p.normal; ax=max(range(3),key=lambda i:abs(n[i]))
        for li in p.loop_indices:
            v=me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=((v.x,v.y),(v.y,v.z),(v.x,v.z))[{2:0,0:1,1:2}[ax]]
def join(objs,name):
    for o in objs:
        if not o.name.startswith('sign_') and not o.name.startswith('schirm_'): boxuv(o)
    with bpy.context.temp_override(active_object=objs[0],selected_editable_objects=objs,selected_objects=objs): bpy.ops.object.join()
    objs[0].name=name; objs[0].data.name=name; return objs[0]
groups={}
for o in OBJS:
    k=o['dyn'] or 'statisch_'+o['zone']
    if o['dyn'].startswith('sign_'): k=o['dyn']+'_'+str(len([q for q in groups if q.startswith(o['dyn'])]))
    groups.setdefault(k,[]).append(o)
final={}
for k,l in groups.items():
    piv=l[0].get('pivot'); o=join(l,k); final[k]=o
    if piv and any(piv): p=Vector(piv); o.data.transform(Matrix.Translation(-p)); o.location=p
tri=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in final.values()); print('Dreiecke',tri)
json.dump({'colliders':COL,'height':H,'iso':[IX,IY,IZ],'tableZ':TZ0,'lmScale':2.0},open(OUT+'/welt.json','w'))
hub=final['tisch_hub']; pl=final['tisch_platte']; hub.location.z=.72; pl.location.z=.72
def rstell(auf):   # Strahler für Licht und Vorschau in Parkstellung heben
    for k,y in (('roe_kopf',1.75),('roe_anzeige',1.75),('roe_arm',1.75),('roe_tele2',2.05),('roe_tele1',2.12)): final[k].location.z=y if auf else 0
rstell(True)
def pt(c,e,s,rot=None,col=(1,1,1)):
    L=bpy.data.lights.new('l','AREA'); L.energy=e; L.shape='RECTANGLE'; L.size,L.size_y=s; L.color=col; o=bpy.data.objects.new('l',L); o.location=G(c); 
    if rot: o.rotation_euler=rot
    bpy.context.collection.objects.link(o)
for o in list(final.values()):
    pass
pt((-8.7,1.6,1.5),45,(1.7,1.4),(0,radians(-90),0),(.85,.93,1))
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=SAMPLES; sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=5; sc.cycles.caustics_reflective=False; sc.cycles.caustics_refractive=False; sc.cycles.sample_clamp_indirect=4
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
if PREVIEW:
    sc.render.resolution_x,sc.render.resolution_y=800,500; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=.2
    cams={'roe':((-6.5,1.75,-.9),(-3.4,1.0,-3.9),18),'roe2':((-2.6,1.5,-1.6),(-4.4,1.2,-3.6),24),'rs':((-8.7,1.7,-1.6),(-7.2,1.05,-4.2),17),'ct':((5.3,1.75,-1.0),(1.9,.95,-5.2),20),'ct2':((2.4,1.6,-1.6),(2.4,1.1,-5),22),'flur':((-7.8,1.7,1.2),(2,1.1,1.6),20),'schalt':((8.9,1.8,-1.2),(6.3,1.0,-4.6),18),'warten':((-3.9,1.7,1.0),(-6.3,.6,4.8),20)}
    for n,(p,t,f) in cams.items():
        if [a for a in sys.argv if a.startswith('nur=')] and 'nur='+n not in sys.argv: continue
        c=bpy.data.cameras.new(n); c.lens=f; o=bpy.data.objects.new(n,c); bpy.context.collection.objects.link(o); o.location=G(p); o.rotation_euler=(G(t)-G(p)).to_track_quat('-Z','Y').to_euler(); sc.camera=o; sc.render.filepath=f'{OUT}/vor_{n}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
if 'nobake' not in sys.argv:
    LMP=OUT
    sc.render.bake.use_pass_direct=True; sc.render.bake.use_pass_indirect=True; sc.render.bake.use_pass_color=False; sc.render.bake.margin=4
    for z in ('flur','ct','schalt','roe','rs'):
        if [a for a in sys.argv if a.startswith('zone=')] and 'zone='+z not in sys.argv: continue
        o=final['statisch_'+z]; me=o.data; lm=me.uv_layers.new(name='LM'); me.uv_layers.active=lm
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=radians(60),island_margin=0,area_weight=0); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,margin_method='ADD',margin=1.6/LM); bpy.ops.object.mode_set(mode='OBJECT')
        img=bpy.data.images.new('lm_'+z,LM,LM,float_buffer=True)
        for m in me.materials:
            nt=m.node_tree; nd=nt.nodes.get('BK') or nt.nodes.new('ShaderNodeTexImage'); nd.name='BK'; nd.image=img; nt.nodes.active=nd
        for m in (GLASS,): pass
        bpy.ops.object.bake(type='DIFFUSE'); 
        import numpy as np
        a=np.empty(LM*LM*4,np.float32); img.pixels.foreach_get(a); np.save(f'{OUT}/lm_{z}.npy',a.reshape(LM,LM,4)[::-1,:,:3].astype(np.float16)); print('gebacken',z,a.mean(),flush=True)
        lm=me.uv_layers['LM']; uv=np.empty(len(me.loops)*2,np.float32); lm.data.foreach_get('uv',uv); np.save(f'{OUT}/uv_{z}.npy',uv)
if 'export' in sys.argv:
    import numpy as np
    for z in ('flur','ct','schalt','roe','rs'):
        me=final['statisch_'+z].data; lm=me.uv_layers.get('LM') or me.uv_layers.new(name='LM'); lm.data.foreach_set('uv',np.load(f'{OUT}/uv_{z}.npy')); me.uv_layers.active=me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render=True
    hub.location.z=0; pl.location.z=0; rstell(False)
    for o in list(bpy.data.objects):
        if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
    bpy.ops.export_scene.gltf(filepath=OUT+'/welt.glb',export_format='GLB',export_image_format='NONE',export_animations=False,export_yup=True,export_texcoords=True,export_normals=True,export_extras=False)
