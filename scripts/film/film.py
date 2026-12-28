# blender -b --factory-startup -P film.py -- <plan> <première image> <dernière image> <pas> <échantillons> [largeur]
import bpy, math, random, sys, os
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; plan,F0,F1,PAS,ECH=a[0],int(a[1]),int(a[2]),int(a[3]),int(a[4]); W=int(a[5]) if len(a)>5 else 1920
D=os.path.dirname(os.path.abspath(__file__)); FPS=60; IM=os.environ.get('IM','im')
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def ease(t): t=max(0,min(1,t)); return t*t*t*(t*(t*6-15)+10)
def out(t,p=4): t=max(0,min(1,t)); return 1-(1-t)**p
def noeud(m,t): return next(x for x in m.node_tree.nodes if x.type==t)
VIOLET=[(.42,.10,.78),(.75,.22,.80),(.16,.16,.80)]; VIN=[(.70,.05,.16),(.95,.36,.12),(.50,.04,.26)]; VERGER=[(.42,.72,.24),(.86,.84,.34),(.14,.52,.36)]
def verre(c,dens=1.15,ior=1.42):
    m=bpy.data.materials.new('v'); m.use_nodes=True; n=m.node_tree; b=noeud(m,'BSDF_PRINCIPLED'); o=noeud(m,'OUTPUT_MATERIAL')
    b.inputs['Base Color'].default_value=(1,1,1,1); b.inputs['Roughness'].default_value=.015; b.inputs['IOR'].default_value=ior; b.inputs['Transmission Weight'].default_value=1
    v=n.nodes.new('ShaderNodeVolumeAbsorption'); v.inputs['Color'].default_value=(*c,1); v.inputs['Density'].default_value=dens; n.links.new(v.outputs[0],o.inputs['Volume']); return m
def lum(loc,taille,e,c,cible=(0,0,0),trans=False):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=taille; l.color=c; o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(Vector(cible)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); o.visible_camera=False; o.visible_transmission=trans; return o
def monde(c):
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; next(x for x in w.node_tree.nodes if x.type=='BACKGROUND').inputs[0].default_value=(*c,1)
def bille(r,loc,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=r,location=loc); o=bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def camera(loc,cible,focale,fstop=None,dist=None):
    c=bpy.data.cameras.new('c'); c.lens=focale; o=bpy.data.objects.new('c',c); o.location=loc; sc.collection.objects.link(o); sc.camera=o
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=dist
    vise(o,cible); return o
def vise(o,cible,roulis=0):
    o.rotation_euler=(Vector(cible)-o.location).to_track_quat('-Z','Y').to_euler(); o.rotation_euler.rotate_axis('Z',roulis)
def texte(mot,taille,loc,mat,graisse=400,align='CENTER'):
    c=bpy.data.curves.new(mot,'FONT'); c.body=mot; c.font=bpy.data.fonts.load(f'{D}/serif.ttf',check_existing=True); c.size=taille; c.align_x=align; c.align_y='CENTER'; c.space_character=.985; c.resolution_u=24
    o=bpy.data.objects.new(mot,c); o.location=loc; o.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(o); c.materials.append(mat); return o
def emission(coul,force):
    m=bpy.data.materials.new('e'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); o=n.nodes.new('ShaderNodeOutputMaterial'); e=n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*coul,1); e.inputs[1].default_value=force; n.links.new(e.outputs[0],o.inputs[0]); return m,e
anime=[]   # fonctions(t en secondes du film)

def grappe(couleurs,n=52,graine=7):
    random.seed(graine); M=[verre(c) for c in couleurs]; pts=[]
    for i in range(n):
        t=(i+.5)/n; z=2.6-5.6*t; R=1.75*(1-t)**.62*min(1,.55+t*4); an=i*2.39996
        pts.append([Vector((math.cos(an)*R*random.uniform(.55,1),math.sin(an)*R*random.uniform(.55,1),z)),random.uniform(.36,.47)])
    for _ in range(260):
        for i in range(len(pts)):
            for j in range(i):
                d=pts[i][0]-pts[j][0]; l=d.length or 1e-3; m=(pts[i][1]+pts[j][1])*.985
                if l<m: d*=(m-l)/l*.5; pts[i][0]+=d; pts[j][0]-=d
        for p in pts:
            v=p[0]; v.z=max(-3.1,min(1.9,v.z*.999)); t=(1.9-v.z)/5.0; Rm=max(.05,1.45*(1-t)**.75*min(1,.55+t*4)); h=math.hypot(v.x,v.y)
            if h>Rm: k=1+(Rm/h-1)*.35; v.x*=k; v.y*=k
    pere=bpy.data.objects.new('grappe',None); sc.collection.objects.link(pere); grains=[]
    for p,r in pts:
        o=bille(r,(0,0,0),random.choice(M)); o.scale.z=random.uniform(1,1.1); o.parent=pere; grains.append((o,p.copy()))
    c=bpy.data.curves.new('tige','CURVE'); c.dimensions='3D'; c.bevel_depth=.075; c.bevel_resolution=6; s=c.splines.new('BEZIER'); s.bezier_points.add(2); top=max(p.z for p,_ in pts)
    for bp,co in zip(s.bezier_points,[(0,0,top-.7),(.05,0,top+.75),(.75,.1,top+1.5)]): bp.co=co; bp.handle_left_type=bp.handle_right_type='AUTO'
    tige=bpy.data.objects.new('tige',c); sc.collection.objects.link(tige); tige.parent=pere; c.materials.append(M[2])
    return pere,grains,tige
def mur(c,y=9):
    bpy.ops.mesh.primitive_plane_add(size=80,location=(0,y,0),rotation=(math.pi/2,0,0)); f=bpy.context.object; m=bpy.data.materials.new('mur'); m.use_nodes=True; b=noeud(m,'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.9; f.data.materials.append(m)

if plan in('mots','mots_en'):
    monde((.0015,.001,.003)); mots=['Discord ?','Vencord ?','Phoenix ?','Non…'] if plan=='mots' else ['Discord?','Vencord?','Phoenix?','No…']
    PASS=[(2.0,3.6),(4.5,6.1),(7.0,8.6)]; coul=[(.45,.14,.85),(.92,.30,.12),(.45,.75,.30)]; Y=2.4
    cam=camera((0,-11,0),(0,0,0),50); d=11
    vals=[]; objs=[]
    for i,mot in enumerate(mots):
        m,e=emission((1,.985,.97),1.0); n=m.node_tree; o=noeud(m,'OUTPUT_MATERIAL')
        g=n.nodes.new('ShaderNodeNewGeometry'); x=n.nodes.new('ShaderNodeSeparateXYZ'); n.links.new(g.outputs['Position'],x.inputs[0])
        lo=n.nodes.new('ShaderNodeMath'); lo.operation='GREATER_THAN'; n.links.new(x.outputs[0],lo.inputs[0]); hi=n.nodes.new('ShaderNodeMath'); hi.operation='LESS_THAN'; n.links.new(x.outputs[0],hi.inputs[0])
        mu=n.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; n.links.new(lo.outputs[0],mu.inputs[0]); n.links.new(hi.outputs[0],mu.inputs[1])
        tr=n.nodes.new('ShaderNodeBsdfTransparent'); mx=n.nodes.new('ShaderNodeMixShader'); n.links.new(mu.outputs[0],mx.inputs[0]); n.links.new(tr.outputs[0],mx.inputs[1]); n.links.new(e.outputs[0],mx.inputs[2]); n.links.new(mx.outputs[0],o.inputs[0])
        ob=texte(mot,2.75 if i<3 else 3.1,(0,Y+.01*i,.05),m); objs.append(ob); vals.append((lo.inputs[1],hi.inputs[1],e.inputs[1]))
    billes=[bille(1.62,(-30,0,0),verre(c,.42)) for c in coul]
    lum((-4,-5,6),2.2,420,(1,.97,.92)); lum((5,2,-4),2.5,300,(.6,.6,1)); lum((0,1.5,7),3,220,(1,.8,.9))
    def f(t):
        seam=[]
        for (a0,a1),b in zip(PASS,billes):
            k=(t-a0)/(a1-a0); u=ease(k)*.55+max(0,min(1,k))*.45; X=-9.2+18.4*u
            b.location=(X if 0<k<1 else -30,0,.22*math.sin(k*3)); b.rotation_euler=(0,X/1.62,0); seam.append(-99 if k<=0 else 99 if k>=1 else X*(d+Y)/d)
        for i,(lo,hi,e) in enumerate(vals):   # le mot i est à gauche de la bille i-1 et à droite de la bille i
            hi.default_value=99 if i==0 else seam[i-1]; lo.default_value=-99 if i==3 else seam[i]
            objs[i].hide_render=not ((i==0 or t>PASS[i-1][0]) and (i==3 or t<PASS[i][1]))
            e.default_value=ease((t-.4)/.9) if i==0 else (1-ease((t-9.35)/.35)) if i==3 else 1
        cam.location=(0,-11+.045*t,0)
    anime.append(f)

if plan in('grappe','fin'):
    bg=(.007,.004,.018); monde(bg); pere,grains,tige=grappe(VIOLET); pere.scale=(.61,)*3; pere.rotation_euler=(math.radians(6),math.radians(11),.4)
    mur([x*5+.02 for x in bg]); b=(.55,.12,1); r=(.25,.35,1)
    L=[lum((-2.5,-5,5),1.6,520,(.95,.9,1),(1.9,0,0)),lum((6.5,2.5,2),2.5,900,r,(1.9,0,0)),lum((1.2,5,-1),4,700,b,(1.9,0,0)),lum((3,-3,-5),2,160,r,(1.9,0,0)),lum((4.4,4.5,1.4),2.2,900,b,(4.6,9,.5)),lum((-7,5,-4),2,260,r,(-8,9,-4))]; base=[l.data.energy for l in L]
    cam=camera((-.2,-9.6,.1),(-.2,0,.1),52,1.8,8.6); random.seed(3)
    dep=[(Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized()*random.uniform(12,24),random.uniform(0,.55)) for _ in grains]
    if plan=='grappe':
        m,e=emission((1,.985,.97),1); mot=texte('Dionysos',1.72,(-1.55,1.2,.12),m)
        def f(t):
            for (o,p),(d,ret) in zip(grains,dep):
                k=out((t-10.35-ret*.7)/(1.6-ret*.7),5); an=(1-k)*3; q=d*(1-k); o.location=p+Vector((q.x*math.cos(an)-q.y*math.sin(an),q.x*math.sin(an)+q.y*math.cos(an),q.z))
            tige.scale=(1,1,1) if t>11.7 else (0,0,0); u=t-12
            pere.location=(1.95,0,.22) ; pere.rotation_euler=(math.radians(6),math.radians(11),.4+.10*u if u>0 else .4+.9*u*u*.3)
            eclat=.10+.9*ease((t-11.6)/.4)+(2.2*math.exp(-u*3.2) if u>0 else 0)
            for l,bv in zip(L,base): l.data.energy=bv*eclat
            e.inputs[1].default_value=ease((u-.10)/.5)*2.6; mot.hide_render=u<0
            cam.location=(-.2,-10.6+1.0*out((t-10.4)/5.6,2),.1); cam.data.dof.focus_distance=-cam.location.y-1
            if 0<u<.5: cam.location.x+=.05*math.sin(u*70)*math.exp(-u*9); cam.location.z+=.04*math.cos(u*61)*math.exp(-u*9)
            mot.location.x=-1.55-.03*u
    else:
        def f(t):
            u=t-27; tige.scale=(1,1,1); pere.location=(1.95,0,.22); pere.rotation_euler=(math.radians(6),math.radians(11),.8+.07*u)
            for o,p in grains: o.location=p
            for l,bv in zip(L,base): l.data.energy=bv*(.95*ease(u/.8+.15))
            cam.location=(-.2,-9.7,.1)
    anime.append(f)

sorte,_,lg=plan.partition('_')
if sorte in('appli','plugins','suppr','stream','themes'):
    monde((.004,.003,.008)); H=4.5; Wd=8.0; lg=lg or 'fr'
    def ecran(imgs,fondu=False):
        m=bpy.data.materials.new('ecran'); m.use_nodes=True; n=m.node_tree; n.nodes.clear(); o=n.nodes.new('ShaderNodeOutputMaterial'); em=n.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value=1
        uv=n.nodes.new('ShaderNodeTexCoord'); sp=n.nodes.new('ShaderNodeSeparateXYZ'); n.links.new(uv.outputs['UV'],sp.inputs[0]); prev=None; seuils=[]
        for i in imgs:
            t=n.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{D}/cap/{lg}-{i}.png'); t.interpolation='Cubic'; n.links.new(uv.outputs['UV'],t.inputs[0])
            if prev is None: prev=t.outputs[0]; continue
            mx=n.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; n.links.new(prev,mx.inputs[6]); n.links.new(t.outputs[0],mx.inputs[7])
            if fondu: prev=mx.outputs[2]; seuils.append(mx.inputs[0]); continue
            # balayage en biais, avec un liseré de lumière
            ad=n.nodes.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.25; n.links.new(sp.outputs[1],ad.inputs[0]); n.links.new(sp.outputs[0],ad.inputs[2])
            st=n.nodes.new('ShaderNodeMath'); st.operation='LESS_THAN'; n.links.new(ad.outputs[0],st.inputs[0]); n.links.new(st.outputs[0],mx.inputs[0])
            co=n.nodes.new('ShaderNodeMath'); co.operation='COMPARE'; co.inputs[2].default_value=.0035; n.links.new(ad.outputs[0],co.inputs[0]); m2=n.nodes.new('ShaderNodeMix'); m2.data_type='RGBA'; n.links.new(co.outputs[0],m2.inputs[0]); n.links.new(mx.outputs[2],m2.inputs[6]); m2.inputs[7].default_value=(3,2.6,3,1)
            prev=m2.outputs[2]; seuils.append((st.inputs[1],co.inputs[1]))
        n.links.new(prev,em.inputs[0]); n.links.new(em.outputs[0],o.inputs[0]); return m,seuils
    def dalle(imgs,fondu=False):
        m,s=ecran(imgs,fondu); p=bpy.data.objects.new('dalle',None); sc.collection.objects.link(p)
        bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-.012,0),rotation=(math.pi/2,0,0)); e=bpy.context.object; e.scale=(Wd,H,1); e.data.materials.append(m); e.parent=p
        bpy.ops.mesh.primitive_cube_add(size=1,location=(0,.09,0)); c=bpy.context.object; c.scale=(Wd+.10,.18,H+.10); bpy.ops.object.transform_apply(scale=True); b=c.modifiers.new('b','BEVEL'); b.width=.045; b.segments=5; c.data.materials.append(verre((.6,.45,.95),.5)); bpy.ops.object.shade_smooth(); c.parent=p
        return p,s
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-2.42)); sol=bpy.context.object; m=bpy.data.materials.new('sol'); m.use_nodes=True; b=noeud(m,'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(.004,.003,.007,1); b.inputs['Roughness'].default_value=.16; sol.data.materials.append(m)
    random.seed(11)
    for c,x,y,r in [(VIOLET[0],-4.9,-1.5,.42),(VIN[1],-5.7,-.6,.55),(VERGER[0],4.9,-1.7,.48),(VIOLET[1],5.8,-.7,.60),(VIN[0],3.9,-2.3,.30),(VERGER[2],-3.9,-2.5,.28)]:
        if sorte=='appli': bille(r,(x,y,-2.42+r),verre(c))
    lum((-6,-5,7),3,300,(1,.95,1)); lum((7,3,4),3,420,(.5,.4,1)); lum((-7,4,3),3,380,(1,.35,.5)); lum((0,6,6),5,300,(.6,.4,1))
    # les plans autres que « appli » comptent leurs images depuis zéro
    P={'appli':['nuit-bienvenue','vin-bienvenue','verger-bienvenue'],'son':['vin-bienvenue'],'dos':['verger-bienvenue'],'plugins':['plugins'],'suppr':['avant','supprime'],'stream':['stream'],'themes':['nuit-reglages','verger-reglages']}[sorte]
    p,s=dalle(P,sorte=='suppr'); cam=camera((0,-9,0),(0,0,0),50 if sorte=='appli' else 60,2.8 if sorte=='appli' else 2.4,9)
    def glisse(t,duree,c0,c1,v0,v1,roulis=0):
        u=t/duree; k=.35*u+.65*ease(u); cam.location=Vector(c0).lerp(Vector(c1),k); v=Vector(v0).lerp(Vector(v1),k); vise(cam,v,math.radians(roulis)); cam.data.dof.focus_distance=(v-cam.location).length
    def f(t):
        if sorte=='appli':
            u=(t-16)/6
            for (x,y),t0 in zip(s,(18,20)): v=-.05+1.4*ease((t-t0)/.55); x.default_value=v; y.default_value=v if 0<t-t0<.55 else -9
            an=math.radians(-38+58*ease(u*.9+.05)); R=15.9-1.3*u; cam.location=(R*math.sin(an),-R*math.cos(an),-.75+1.0*u); vise(cam,(0,0,-.50)); cam.data.dof.focus_distance=R-.4
        elif sorte=='son': glisse(t,3,(-.5,-5.2,-.2),(.5,-5.2,.15),(1.0,0,.38),(1.3,0,.38),-2)
        elif sorte=='dos': glisse(t,2.5,(2.6,-5.0,.9),(1.5,-5.4,.5),(1.35,0,.55),(1.15,0,.45),2)
        elif sorte=='plugins': glisse(t,3.5,(-2.4,-5.7,.1),(-.8,-6.0,-.9),(-1.30,0,-.35),(-1.10,0,-1.15),-1.5)
        elif sorte=='suppr': glisse(t,3.5,(-.6,-7.0,-.7),(-1.5,-5.9,-1.1),(-1.55,0,-.95),(-1.42,0,-1.3),1.2); s[0].default_value=ease((t-1.5)/.22)
        elif sorte=='stream': glisse(t,4,(-1.7,-8.2,.1),(.3,-7.0,.6),(-.75,0,.1),(-.42,0,.36),-1.2)
        elif sorte=='themes':
            glisse(t,3,(.9,-5.0,-1.0),(-.6,-5.3,-1.0),(-1.15,0,-1.45),(-1.15,0,-1.45),2)
            for x,y in s: v=-.05+1.4*ease((t-1.5)/.55); x.default_value=v; y.default_value=v if 0<t-1.5<.55 else -9
    anime.append(f)

if plan=='touche':
    monde((.006,.003,.012))
    bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-.75)); sol=bpy.context.object; m=bpy.data.materials.new('sol'); m.use_nodes=True; b=noeud(m,'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(.030,.018,.065,1); b.inputs['Roughness'].default_value=.22; sol.data.materials.append(m)
    def cap(mot,x,larg,c):
        p=bpy.data.objects.new('cap',None); sc.collection.objects.link(p); p.location=(x,0,0)
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=(larg,1.5,1.0); bpy.ops.object.transform_apply(scale=True)
        for v in o.data.vertices:
            if v.co.z>0: v.co.x-=math.copysign(.16,v.co.x); v.co.y-=math.copysign(.16,v.co.y)
        b=o.modifiers.new('b','BEVEL'); b.width=.17; b.segments=10; o.data.materials.append(verre(c,.42,1.33)); bpy.ops.object.shade_smooth(); o.parent=p
        me,e=emission((1,.985,.97),1.6); t=texte(mot,.62,(0,0,.515),me); t.rotation_euler=(0,0,0); t.parent=p; return p
    K=[cap('Super',.55,2.5,VIOLET[0]),cap('F9',2.65,1.5,VIOLET[1])]
    # le micro, en lumière
    mm,me=emission((.75,1,.86),3); mic=bpy.data.objects.new('mic',None); sc.collection.objects.link(mic); mic.location=(1.45,1.9,1.05)
    def met(o): o.data.materials.append(mm); o.parent=mic; bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=(.46,.46,.95); bpy.ops.object.transform_apply(scale=True); b=o.modifiers.new('b','BEVEL'); b.width=.229; b.segments=12; met(o); o.location=(0,0,.22)
    c=bpy.data.curves.new('arc','CURVE'); c.dimensions='3D'; c.bevel_depth=.045; c.bevel_resolution=6; sp=c.splines.new('POLY'); sp.points.add(24)
    for i,q in enumerate(sp.points): a_=math.pi+math.pi*i/24; q.co=(.42*math.cos(a_),0,.12+.42*math.sin(a_),1)
    o=bpy.data.objects.new('arc',c); sc.collection.objects.link(o); c.materials.append(mm); o.parent=mic
    for l,h in((.045,.26),):
        bpy.ops.mesh.primitive_cylinder_add(radius=l,depth=h,location=(0,0,-.42)); met(bpy.context.object)
    bpy.ops.mesh.primitive_cylinder_add(radius=.045,depth=.5,location=(0,0,-.55),rotation=(0,math.pi/2,0)); met(bpy.context.object)
    bpy.ops.mesh.primitive_cylinder_add(radius=.055,depth=1.7,location=(0,-.3,.1),rotation=(0,math.radians(42),0)); barre=bpy.context.object; barre.data.materials.append(mm); barre.parent=mic
    lum((-3,-4,7),2,650,(1,.95,1),(1.5,0,0)); lum((6,3,3),2.5,700,(.45,.4,1),(1.5,0,0)); lum((1.5,4.5,2.2),3,1000,(.62,.35,1),(1.5,0,-.2)).visible_glossy=False;  lum((-2,5,3),3,300,(1,.3,.75),(1.5,0,0)).visible_glossy=False; lueur=lum((1.45,1.0,3.2),1.4,0,(1,.15,.12),(1.45,0,0))
    cam=camera((1,-7,3),(1,0,0),50,2.6,7)
    def f(t):
        u=t/3.5; app=ease((t-1.35)/.13)*(1-ease((t-1.72)/.35)); 
        for k in K: k.location.z=-.20*app
        r=ease((t-1.5)/.12); me.inputs[0].default_value=(.75+.25*r,1-.86*r,.86-.74*r,1); me.inputs[1].default_value=1+1.2*math.exp(-max(0,t-1.5)*5)*(t>1.5); lueur.data.energy=260*r
        barre.scale=(1,1,max(.001,out((t-1.5)/.28,4))); barre.hide_render=t<1.5; mic.location.z=1.05+.05*math.sin(t*1.7); mic.rotation_euler.z=.12*math.sin(t*.9)
        cam.location=(-1.2+1.5*u,-8.7+.5*u,5.6-.4*u); v=Vector((.05,.5,.66)); vise(cam,v); cam.data.dof.focus_distance=(Vector((1.5,0,.3))-cam.location).length
    anime.append(f)

if sorte in('schema','verrou'):
    monde((.006,.003,.012)); lg=lg or 'fr'
    def sol(z,c=(.030,.018,.065)):
        bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,z)); o=bpy.context.object; m=bpy.data.materials.new('sol'); m.use_nodes=True; b=noeud(m,'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.20; o.data.materials.append(m)
    def groupe(x,y,z,e=1):
        p=bpy.data.objects.new('g',None); sc.collection.objects.link(p); p.location=(x,y,z); p.scale=(e,)*3; return p
    def boite(p,m,dim,loc,bev,rot=0):
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=dim; bpy.ops.object.transform_apply(scale=True); b=o.modifiers.new('b','BEVEL'); b.width=min(bev,min(dim)*.499); b.segments=10; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent=p; o.location=loc; o.rotation_euler=(0,rot,0); return o
    def disque(p,m,ray,ep,loc):
        bpy.ops.mesh.primitive_cylinder_add(radius=ray,depth=ep,vertices=64,rotation=(math.pi/2,0,0)); o=bpy.context.object; b=o.modifiers.new('b','BEVEL'); b.width=min(ep*.45,ray*.3); b.segments=6; bpy.ops.object.shade_smooth(); o.data.materials.append(m); o.parent=p; o.location=loc; return o
    def arc(p,m,ray,ep,a0,a1,loc,jambes=0):
        c=bpy.data.curves.new('arc','CURVE'); c.dimensions='3D'; c.bevel_depth=ep; c.bevel_resolution=8; c.use_fill_caps=True; sp=c.splines.new('POLY'); P=[(ray*math.cos(a0+(a1-a0)*i/40),0,ray*math.sin(a0+(a1-a0)*i/40)) for i in range(41)]
        if jambes: P=[(P[0][0],0,P[0][2]-jambes)]+P+[(P[-1][0],0,P[-1][2]-jambes)]
        sp.points.add(len(P)-1)
        for q,v in zip(sp.points,P): q.co=(*v,1)
        o=bpy.data.objects.new('arc',c); sc.collection.objects.link(o); c.materials.append(m); o.parent=p; o.location=loc; return o
    noir,_=emission((.012,.006,.03),1)
    VERT=(.62,1,.80); ROUGE=(1,.13,.11); BLANC=(1,.985,.97)

if sorte=='schema':
    sol(-2.45); L={'fr':('Tes messages','Tes clics','Tes amis'),'en':('Your messages','Your clicks','Your friends')}[lg]
    mv,ev_=emission(VERT,1); mr,er=emission(BLANC,1); ma,ea=emission(VERT,1); mt,_=emission(BLANC,.92); mc,ec=emission(ROUGE,1.3)
    X0,X1=-2.95,2.95; Z1,Z2=-.10,-1.42
    voix=groupe(X0,0,Z1+.06,.92)   # bulle
    boite(voix,mv,(1.05,.20,.60),(0,0,.06),.2); boite(voix,mv,(.26,.18,.26),(-.26,0,-.24),.03,math.radians(45))
    for dx in(-.26,0,.26): disque(voix,noir,.062,.06,(dx,-.10,.08))
    souris=groupe(X0-.16,0,Z2+.48,.92)   # pointeur de souris
    pts=[(0,0),(0,-.86),(.20,-.66),(.33,-.97),(.47,-.91),(.34,-.61),(.61,-.61)]
    me=bpy.data.meshes.new('souris'); me.from_pydata([(x,-.09,z) for x,z in pts]+[(x,.09,z) for x,z in pts],[],[tuple(range(7)),tuple(range(13,6,-1))]+[(k,k+7,(k+1)%7+7,(k+1)%7) for k in range(7)]); ob=bpy.data.objects.new('souris',me); sc.collection.objects.link(ob); me.materials.append(mr); ob.parent=souris; b=ob.modifiers.new('b','BEVEL'); b.width=.028; b.segments=4
    amis=groupe(X1,0,Z1+.10,1.0)   # deux personnes
    for dx in(-.33,.33):
        disque(amis,ma,.165,.18,(dx,0,.20)); pts=[(dx+.295*math.cos(math.pi*k/24),-.40+.36*math.sin(math.pi*k/24)) for k in range(25)]; n_=len(pts)
        me=bpy.data.meshes.new('buste'); me.from_pydata([(x,-.09,z) for x,z in pts]+[(x,.09,z) for x,z in pts],[],[tuple(range(n_-1,-1,-1)),tuple(range(n_,2*n_))]+[(k,(k+1)%n_,(k+1)%n_+n_,k+n_) for k in range(n_)]); ob=bpy.data.objects.new('buste',me); sc.collection.objects.link(ob); me.materials.append(ma); ob.parent=amis; b=ob.modifiers.new('b','BEVEL'); b.width=.03; b.segments=4
    for t_,x,z in((L[0],X0,Z1-.62),(L[1],X0,Z2-.62),(L[2],X1,Z1-.62)): texte(t_,.30,(x,-.05,z),mt)
    XM=.25; paroi=groupe(XM,0,Z2+.06); boite(paroi,verre((.55,.40,.95),.6),(.13,1.0,1.02),(0,0,0),.05)
    croix=groupe(XM+.62,0,Z2+.06); K=[boite(croix,mc,(.085,.10,.60),(0,0,0),.04,math.radians(a_)) for a_ in(45,-45)]
    def rang(m,x0,x1,z,n): return [(boite(None,m,(.085,.085,1),(x0+(x1-x0)*k/(n-1),0,z),.042),k/(n-1),k) for k in range(n)]
    B1=[boite(None,mv,(.17,.12,.17),(0,0,Z1+.02),.05) for _ in range(9)]; B2=[boite(None,mr,(.17,.12,.17),(0,0,Z2+.06),.05) for _ in range(6)]
    A1,E1,A2,E2=X0+.95,X1-.92,X0+.95,XM-.20
    lum((-3,-5,7),2.4,520,(1,.95,1)); lum((6,3,4),3,620,(.45,.4,1)); a_=lum((0,5,2.4),5,900,(.55,.32,1),(0,0,-1)); a_.visible_glossy=False; al=lum((XM,-.6,Z2+1.5),.8,0,ROUGE,(XM,0,Z2-.5))
    cam=camera((0,-11.5,.5),(0,0,.3),50,5.6,11.5)
    onde=lambda k,t: .5+.5*math.sin(k*.95-t*11)*math.cos(k*.37+t*3.1)
    def f(t):
        # Des paquets qui voyagent : les messages arrivent, les clics s'écrasent sur la vitre.
        def file(B,a,e,dep,vit):
            n=len(B)
            for k,o in enumerate(B):
                d_=(t-dep)*vit-k/n; q=d_%1 if d_>=0 else -1; vis=0 if q<0 else ease(q/.10)*(1-ease((q-.93)/.07)); o.location.x=a+(e-a)*max(0,q); o.scale=(max(.001,vis),)*3; o.hide_render=vis<.02
        file(B1,A1,E1,.30,.62); file(B2,A2,E2,.85,.95)
        c_=ease((t-1.5)/.16); er.inputs[0].default_value=(1,.985-.855*c_,.97-.86*c_,1); eclat=math.exp(-max(0,t-1.5)*5)*(t>1.5); er.inputs[1].default_value=1+.5*eclat; al.data.energy=60*c_+240*eclat
        for o in K: o.scale=(1,1,max(.001,out((t-1.5)/.25,4))); o.hide_render=t<1.5
        paroi.location.x=XM+.05*eclat*math.sin((t-1.5)*60); g=ease((t-1.75)/.3); amis.scale=(1+.045*g*max(0,math.sin((t%.5)/.5*math.pi*2)),)*3; ea.inputs[1].default_value=.35+.65*g
        u=t/4; cam.location=(-.5+1.0*u,-11.7+.6*u,.75); vise(cam,(0,0,.02)); cam.data.dof.focus_distance=11.4
    anime.append(f)

if sorte=='verrou':
    sol(-1.45); mb,eb=emission(BLANC,1); mf,ef=emission(VERT,1); X=1.55
    p=groupe(X,0,-.55,.86); boite(p,verre(VIOLET[0],.5,1.36),(1.75,.85,1.45),(0,0,0),.24); anse=arc(p,mb,.52,.115,0,math.pi,(0,0,.92),.75)
    disque(p,mb,.17,.08,(0,-.47,.10)); boite(p,mb,(.13,.08,.42),(0,-.47,-.14),.03)
    fl=groupe(X-2.35,0,2.6,1.0); boite(fl,mf,(.20,.20,.85),(0,0,.22),.06); boite(fl,mf,(.20,.20,.62),(-.17,0,-.20),.06,math.radians(-45)); boite(fl,mf,(.20,.20,.62),(.17,0,-.20),.06,math.radians(45))
    fl.location.x=X; lum((-3,-5,7),2.4,560,(1,.95,1),(X,0,0)); lum((6,3,3),2.6,700,(.45,.4,1),(X,0,0)); a_=lum((X,5,2.4),4,1000,(.55,.32,1),(X,0,-.6)); a_.visible_glossy=False; al=lum((X,-.8,2.2),1,0,ROUGE,(X,0,.4))
    cam=camera((0,-9.6,1),(0,0,0),50,4,9.6)
    def f(t):
        fer=ease((t-.82)/.18); anse.location.z=.92-.34*fer; q=t-1.0
        chute=min(1,t/1.0)**2; z=3.9-2.45*chute if q<0 else 1.45+.40*math.sin(min(q/.5,1)*math.pi/2); fl.location.z=z; fl.rotation_euler=(0,.5*out(q/.6,3) if q>0 else 0,0)
        c_=ease(q/.12); ef.inputs[0].default_value=tuple(a+(b-a)*c_ for a,b in zip(VERT,ROUGE))+(1,); ef.inputs[1].default_value=(1+1.2*math.exp(-max(0,q)*5)*(q>0))*(1-ease((q-.55)/.5)); k=1-ease((q-.55)/.5); fl.scale=(max(.001,k),)*3; fl.hide_render=k<.02
        al.data.energy=320*c_*math.exp(-max(0,q)*2); eb.inputs[1].default_value=1+.8*math.exp(-max(0,q)*6)*(q>0)
        u=t/2.5; p.location.z=-.55-.03*math.exp(-max(0,q)*9)*(q>0); cam.location=(-1.1+1.0*u,-9.9+.5*u,1.15); vise(cam,(.05,0,.72)); cam.data.dof.focus_distance=9.4
    anime.append(f)

sc.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices()
for d_ in pr.devices: d_.use=d_.type=='OPTIX'
cy=sc.cycles; cy.device='GPU'; cy.samples=ECH; cy.use_denoising=True; cy.denoiser='OPTIX'; cy.transmission_bounces=14; cy.max_bounces=16; cy.transparent_max_bounces=12; cy.caustics_refractive=False; cy.caustics_reflective=False; cy.use_adaptive_sampling=True; cy.seed=1
sc.render.use_persistent_data=True; sc.render.resolution_x=W; sc.render.resolution_y=W*9//16; sc.view_settings.view_transform='AgX' if plan in('grappe','fin') else 'Standard'
if plan in('grappe','fin'): sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.compression=15; os.makedirs(f'{D}/{IM}/{plan}',exist_ok=True)
for i in range(F0,F1+1,PAS):
    for g in anime: g(i/FPS)
    sc.render.filepath=f'{D}/{IM}/{plan}/{i:05d}.png'
    if IM=='im' and os.path.exists(sc.render.filepath): continue
    bpy.ops.render.render(write_still=True)
