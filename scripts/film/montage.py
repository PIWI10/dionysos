# montage.py <fr|en> [t1 t2 …] : le film, ou quelques images d'essai
import sys,os,glob,subprocess,re
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
D=os.path.dirname(os.path.abspath(__file__)); lg=sys.argv[1]; essais=[float(x) for x in sys.argv[2:]]; W,H=1920,1080
F=lambda n,t: ImageFont.truetype(f'{D}/{n}.ttf',t)
TX={'fr':['Discord, derrière le verre.','Choisis une image.','Tout prend sa couleur.','En un clic.',['Le son du jeu.','Pas ton écho.'],['Tes thèmes,','à un clic.'],'Linux, Windows, macOS. Libre et gratuit.','Client non officiel, sans lien avec Discord Inc.'],
'en':['Discord, behind glass.','Pick a picture.','Everything takes its colour.','In one click.',["The game's sound.",'Not your echo.'],['Your themes,','one click away.'],'Linux, Windows, macOS. Free and open source.','Unofficial client, not affiliated with Discord Inc.']}[lg]
G=[ # début, fin, texte, police, taille, x, y (bas du bloc si voile), voile
(13.0,15.8,TX[0],'ins500',46,104,722,0),(16.35,17.85,TX[1],'unb400',68,96,1040,1),(18.15,19.85,TX[2],'unb400',68,96,1040,1),(20.15,21.85,TX[3],'unb400',68,96,1040,1),
(22.15,24.4,TX[4],'unb400',84,96,660,2),(24.6,26.85,TX[5],'unb400',84,96,660,2),
(28.05,99,'Dionysos','unb400',132,96,452,0),(28.05,99,'Glass','unb400',132,96,592,0),(28.7,99,TX[6],'ins500',42,100,690,0),(29.1,99,'piwi10.github.io/dionysos-glass','ins500',42,100,752,0),(29.5,99,TX[7],'ins500',24,100,1010,0)]
def ease(t): t=max(0,min(1,t)); return 1-(1-t)**4
cache={}
def bloc(txt,pol,ta):
    k=(str(txt),pol,ta)
    if k not in cache:
        f=F(pol,ta); L=txt if isinstance(txt,list) else [txt]; ht=int(ta*1.22); im=Image.new('L',(1800,ht*len(L)+20),0); d=ImageDraw.Draw(im)
        for i,l in enumerate(L): d.text((4,i*ht),l,font=f,fill=255)
        cache[k]=im
    return cache[k]
yy=np.linspace(0,1,H)[:,None]; xx=np.linspace(0,1,W)[None,:]; VOILE={1:np.clip((yy-.72)/.28,0,1)*.7*np.ones((1,W)),2:np.clip(1.25-xx*2.1,0,1)*.88*np.ones((H,1))}
def fond(t):
    i=int(round(t*60)); p='mots' if lg=='fr' else 'mots_en'
    if i>=582 and i<621 or i>=1920: return Image.new('RGB',(W,H)) if i<1000 else fond(1919/60)
    plan=p if i<582 else 'grappe' if i<960 else 'appli' if i<1320 else 'plans' if i<1620 else 'fin'
    f=f'{D}/im/{plan}/{i:05d}.png'
    if not os.path.exists(f):
        if not essais: raise SystemExit('manque '+f)
        c=[x for r in('im','e4') for x in glob.glob(f'{D}/{r}/{plan.replace("_en","")}/*.png')]; f=min(c,key=lambda x:abs(int(re.search(r'(\d+)\.png',x)[1])-i)) if c else None
        if not f: return Image.new('RGB',(W,H),(20,12,40))
    im=Image.open(f).convert('RGB'); return im if im.size==(W,H) else im.resize((W,H),Image.LANCZOS)
def image(t):
    a=np.asarray(fond(t)).astype(np.float32)
    for n in(1,2):
        v=max([min(ease((t-g[0]+.15)/.4),1-max(0,min(1,(t-g[1])/.25))) for g in G if g[7]==n and g[0]-.15<t<g[1]+.25] or [0])
        if v: a*=(1-VOILE[n]*v)[:,:,None]
    if 12<=t<12.25: a=a+(255-a)*(.75*(1-(t-12)/.25)**2)
    im=Image.fromarray(a.clip(0,255).astype(np.uint8))
    for (d,f,txt,pol,ta,x,y,vo) in G:
        if not d<=t<f+.25: continue
        b=bloc(txt,pol,ta); k=ease((t-d)/.55); o=min(1,(t-d)/.3)*(1-max(0,min(1,(t-f)/.25))); dy=int((1-k)*ta*.55)
        m=b.crop((0,0,b.width,max(1,b.height-dy))); m=m.point(lambda p:int(p*o)); haut=y-(b.height-20) if vo else y-int(ta*.9); im.paste((250,247,255),(x,haut+dy),m)
    return im
if essais:
    for k,t in enumerate(essais): image(t).resize((960,540)).save(f'{D}/t{k}.png')
else:
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-i',f'{D}/musique.wav','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',f'{D}/dionysos-{lg}.mp4'],stdin=subprocess.PIPE)
    for i in range(int(32.5*60)):
        im=image(i/60)
        if i/60>32: im=Image.eval(im,lambda v,k=1-(i/60-32)/.5: int(v*max(0,k)))
        p.stdin.write(im.tobytes())
    p.stdin.close(); sys.exit(p.wait())
