# Renders the table, the Christmas props, the counters and the button plates, looking straight down
import bpy, math, random, sys, os
from mathutils import Vector, Euler
HERE='/home/claude/quiz/render/';what=sys.argv[1];spp=int(sys.argv[2]) if len(sys.argv)>2 else 48
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=spp;S.cycles.use_denoising=True;S.cycles.max_bounces=8
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast' if what!='x' else 'None'
random.seed(4)
def inp(n,k,v):
    if k in n.inputs:n.inputs[k].default_value=v
def mat(name,col,rough=.5,metal=0,trans=0,coat=0,ior=1.5,sss=0,emit=None,es=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
    inp(b,'Base Color',(*col,1));inp(b,'Roughness',rough);inp(b,'Metallic',metal);inp(b,'Transmission Weight',trans);inp(b,'Coat Weight',coat);inp(b,'Coat Roughness',.05);inp(b,'IOR',ior);inp(b,'Subsurface Weight',sss)
    if emit:inp(b,'Emission Color',(*emit,1));inp(b,'Emission Strength',es)
    return m,b
def bump(m,b,scale,dist,strength=.4,stretch=None):
    t=m.node_tree;no=t.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=scale;no.inputs['Detail'].default_value=6
    bu=t.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=dist;bu.inputs['Strength'].default_value=strength
    if stretch:
        tc=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch
        t.links.new(tc.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],no.inputs['Vector'])
    t.links.new(no.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal'])
def add(o,m):
    o.data.materials.clear();o.data.materials.append(m)
    if o.type=='MESH':
        for p in o.data.polygons:p.use_smooth=True
    return o
def sph(loc,r,m,sc=(1,1,1),seg=64):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=seg,ring_count=seg//2);o=bpy.context.object;o.scale=sc;return add(o,m)
def cyl(loc,r,d,m,rot=(0,0,0),bev=0,v=96):
    bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d,location=loc,rotation=rot,vertices=v);o=bpy.context.object
    if bev:
        k=o.modifiers.new('b','BEVEL');k.width=bev;k.segments=5;k.limit_method='ANGLE'
    add(o,m);return o
def cube(loc,size,m,rot=(0,0,0),bev=.05,seg=6):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot);o=bpy.context.object;o.scale=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    k=o.modifiers.new('b','BEVEL');k.width=bev;k.segments=seg;return add(o,m)
def area(loc,size,power,col,target=(0,0,0)):
    d=bpy.data.lights.new('a','AREA');d.size=size;d.energy=power;d.color=col;o=bpy.data.objects.new('a',d);o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(o)
def cam(w,h,px):
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=max(w,h);o=bpy.data.objects.new('c',c);o.location=(0,0,20);S.collection.objects.link(o);S.camera=o
    S.render.resolution_x=px;S.render.resolution_y=round(px*h/w);S.render.resolution_percentage=100
def world(col,st):
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;b=next(x for x in w.node_tree.nodes if x.type=='BACKGROUND');b.inputs[0].default_value=(*col,1);b.inputs[1].default_value=st
def shot(name,alpha):
    S.render.film_transparent=alpha;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA' if alpha else 'RGB'
    S.render.filepath=HERE+name+'.png';bpy.ops.render.render(write_still=True)
world((1,.72,.48),.18)
def lights():
    area((-7,8,9),3,1500,(1,.74,.46));area((8,-3,8),5,330,(.75,.82,1))
def catcher():
    bpy.ops.mesh.primitive_plane_add(size=60);o=bpy.context.object;o.is_shadow_catcher=True
gold,_=mat('gold',(.86,.55,.19),.22,1);red,_=mat('red',(.42,.008,.012),.13,.55,coat=1)

if what=='table':
    cam(10,16,1000);lights()
    bpy.ops.mesh.primitive_plane_add(size=1);o=bpy.context.object;o.scale=(10,16,1);bpy.ops.object.transform_apply(scale=True)
    m,b=mat('wood',(1,1,1),.38,coat=.25);inp(b,'Coat Roughness',.28);t=m.node_tree
    a=t.nodes.new('ShaderNodeTexImage');a.image=bpy.data.images.load(HERE+'wood.png');t.links.new(a.outputs[0],b.inputs['Base Color'])
    h=t.nodes.new('ShaderNodeTexImage');h.image=bpy.data.images.load(HERE+'woodh.png');h.image.colorspace_settings.name='Non-Color'
    bu=t.nodes.new('ShaderNodeBump');bu.inputs['Distance'].default_value=.05;bu.inputs['Strength'].default_value=.55
    t.links.new(h.outputs[0],bu.inputs['Height']);t.links.new(bu.outputs[0],b.inputs['Normal']);o.data.materials.append(m)
    shot('table',False)

if what=='top':
    cam(10,3.4,1200);lights();catcher()
    gm=[mat('n%d'%i,c,.42,coat=.15)[0] for i,c in enumerate([(.018,.075,.026),(.03,.115,.035),(.012,.05,.022),(.05,.14,.05)])]
    bark,bb=mat('bark',(.10,.045,.02),.85);bump(bark,bb,40,.02)
    verts={i:([],[]) for i in range(4)}
    def needle(p,d,L,w,k):
        d=d.normalized();u=d.cross(Vector((0,0,1)));u=u.normalized() if u.length>.01 else Vector((1,0,0));v=d.cross(u)
        V,F=verts[k];n=len(V);tip=p+d*L+Vector((0,0,-.05*L));mid=p+d*L*.55+Vector((0,0,.03))
        for q,s in((p,.6),(mid,1)):
            for a in range(4):
                an=a*math.pi/2;V.append(q+(u*math.cos(an)+v*math.sin(an)*.6)*w*s)
        V.append(tip)
        for a in range(4):
            c=(a+1)%4;F.append((n+a,n+c,n+4+c,n+4+a));F.append((n+4+a,n+4+c,n+8))
    def twig(p0,ang,L,depth=0):
        N=int(L*30);p=Vector(p0);pts=[p.copy()]
        for i in range(N):
            ang+=random.gauss(0,.02);st=Vector((math.cos(ang),math.sin(ang),0))*(L/N);p=p+st;p.z=max(.08,p0[2]+.12*math.sin(i*.09));pts.append(p.copy())
            tp=1-.45*i/N
            for j in range(9):
                s=random.choice((-1,1));f=random.uniform(.45,1.15)
                d=Vector((math.cos(ang+s*f),math.sin(ang+s*f),random.uniform(-.25,.75)))
                needle(p,d,random.uniform(.34,.52)*tp,.0135,random.randrange(4))
            if depth==0 and i%17==9 and i<N*.85:twig((p.x,p.y,p.z),ang+random.choice((-1,1))*random.uniform(.6,.9),L*random.uniform(.24,.38),1)
        cu=bpy.data.curves.new('t','CURVE');cu.dimensions='3D';cu.bevel_depth=.035 if depth==0 else .02;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
        for q,w in zip(sp.points,pts):q.co=(*w,1)
        cu.materials.append(bark);S.collection.objects.link(bpy.data.objects.new('t',cu))
    twig((-5.6,1.45,.2),-.10,4.6);twig((5.6,1.5,.2),math.pi+.12,4.7);twig((-1.8,2.0,.15),-.03,3.9);twig((-5.4,.75,.1),.02,1.7);twig((5.5,.8,.1),math.pi-.05,1.6)
    for k,(V,F) in verts.items():
        me=bpy.data.meshes.new('n');me.from_pydata([tuple(v) for v in V],[],F);me.materials.append(gm[k]);S.collection.objects.link(bpy.data.objects.new('n',me))
    for x,y,r,m in((-4.15,.62,.5,red),(4.3,.72,.46,gold),(-3.2,1.15,.33,gold),(3.45,1.2,.36,red)):
        sph((x,y,r),r,m);cyl((x+r*.62,y+r*.62,r*1.25),r*.2,r*.22,gold,(math.radians(-50),math.radians(35),0),.01)
    berry,_=mat('berry',(.5,.01,.015),.2,coat=.8,sss=.1)
    for x,y in((-1.0,1.25),(-.72,1.36),(-.9,1.02),(1.35,1.3),(1.6,1.16),(1.55,1.42)):sph((x,y,.42),.13,berry)
    glow,_=mat('glow',(1,.8,.5),.3,emit=(1,.62,.25),es=26);wire,_=mat('wire',(.32,.16,.05),.3,1)
    W=[]
    for i in range(121):
        x=-5.4+i*.09;W.append((x,.95+.28*math.sin(x*1.9)+.12*math.sin(x*4.3),.3+.12*math.sin(x*3)))
    cu=bpy.data.curves.new('w','CURVE');cu.dimensions='3D';cu.bevel_depth=.012;sp=cu.splines.new('POLY');sp.points.add(len(W)-1)
    for q,w in zip(sp.points,W):q.co=(*w,1)
    cu.materials.append(wire);S.collection.objects.link(bpy.data.objects.new('w',cu))
    for i in range(7,120,13):
        x,y,z=W[i];sph((x,y,z+.03),.062,glow,(1,1.5,1),24)
        d=bpy.data.lights.new('p','POINT');d.energy=7;d.color=(1,.58,.22);d.shadow_soft_size=.06;o=bpy.data.objects.new('p',d);o.location=(x,y,z+.2);S.collection.objects.link(o)
    shot('top',True)

if what=='bottom':
    cam(10,3,1200);lights();catcher()
    ivory,_=mat('ivory',(.86,.78,.62),.22,coat=.6,sss=.12);pip,_=mat('pip',(.012,.01,.01),.25)
    F={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(1,1),(-1,1),(1,-1)],5:[(-1,-1),(1,1),(-1,1),(1,-1),(0,0)],6:[(-1,-1),(-1,0),(-1,1),(1,-1),(1,0),(1,1)]}
    def die(x,y,rot,top):
        o=cube((x,y,.42),(.84,.84,.84),ivory,(0,0,rot),.13,8)
        for a,b in F[top]:
            q=Vector((a*.23,b*.23,0));q.rotate(Euler((0,0,rot)));sph((x+q.x,y+q.y,.842),.078,pip,(1,1,.12),32)
    die(3.55,-.15,.42,5);die(2.35,-.62,-.3,2)
    def pawn(x,y,rot,c):
        m,b=mat('p%f'%x,c,.33,coat=.5);bump(m,b,9,.01,.25,(1,1,8))
        P=[(0,0),(.36,0),(.38,.04),(.37,.1),(.31,.15),(.22,.22),(.155,.4),(.13,.62),(.2,.68),(.2,.72),(.13,.76)]
        P+=[(.225*math.sin(t),.95-.225*math.cos(t)) for t in [.62+i*(math.pi-.62)/14 for i in range(15)]]
        V=[];Fc=[];N=64
        for r,z in P:
            for k in range(N):V.append((r*math.cos(k*2*math.pi/N),r*math.sin(k*2*math.pi/N),z))
        for i in range(len(P)-1):
            for k in range(N):l=(k+1)%N;Fc.append((i*N+k,i*N+l,(i+1)*N+l,(i+1)*N+k))
        me=bpy.data.meshes.new('p');me.from_pydata(V,[],Fc);o=bpy.data.objects.new('p',me);S.collection.objects.link(o);me.materials.append(m)
        for p in me.polygons:p.use_smooth=True
        o.scale=(1.15,)*3;o.rotation_euler=(math.radians(97),0,rot);o.location=(x,y,.42)
    pawn(.45,-.15,.95,(.015,.10,.045))
    shot('bottom',True)

if what=='beads':
    cam(2.3,2.3,144);area((-3,3,6),2.5,420,(1,.86,.7));area((3,-2,5),3,90,(.8,.88,1))
    cyl((0,0,.1),1.0,.24,gold,bev=.07)
    m,b=mat('e',(1,1,1),.12,coat=1,sss=0);sph((0,0,.13),.82,m,(1,1,.34),96)
    for n,c in zip('GEHASL',[(.012,.09,.42),(.55,.02,.17),(.83,.47,.012),(.12,.045,.014),(.01,.19,.055),(.65,.13,.008)]):
        inp(b,'Base Color',(*c,1));shot('bead'+n,True)

if what=='plates':
    cam(6,1.2,720);area((-3,4,5),2.5,520,(1,.84,.64),(0,0,0));area((4,-2,4),4,120,(.8,.88,1))
    br,b=mat('brass',(.80,.50,.17),.3,1);bump(br,b,7,.004,.5,(.35,60,1));o=cube((0,0,0),(5.86,1.06,.3),br,bev=.13,seg=10);shot('brass',True)
    bpy.data.objects.remove(o);dk,b=mat('dark',(.045,.018,.009),.35,coat=.7);bump(dk,b,6,.008,.5,(.4,14,1));cube((0,0,0),(5.86,1.06,.3),dk,bev=.13,seg=10);shot('dark',True)
