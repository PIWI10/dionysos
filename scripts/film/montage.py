# montage.py <fr|en> [t1 t2 …] : le film, ou quelques images d'essai
import sys,os,glob,subprocess,re
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
D=os.path.dirname(os.path.abspath(__file__)); lg=sys.argv[1]; essais=[float(x) for x in sys.argv[2:]]; W,H=1920,1080
F=lambda n,t: ImageFont.truetype(f'{D}/{n}.ttf',t)
TX={'fr':['Discord, en mieux.','Choisis une image.','Tout prend sa couleur.','En un clic.',['Partage le son du jeu.','Sans l’écho des voix.'],['Coupe ton micro','sans quitter le jeu.'],['Vencord est dedans.','181 plugins.'],['Un message supprimé ?','Toujours là.'],['Un stream non bridé.','Source, 120 images/s.'],['Tes thèmes,','à un clic.'],['Aucun code téléchargé','dans ton dos.'],'Linux, Windows, macOS. Libre et gratuit.','Client non officiel, sans lien avec Discord Inc.'],
'en':['Discord, but better.','Pick a picture.','Everything takes its colour.','In one click.',['Share the game’s sound.','Without the echo of voices.'],['Mute yourself without','leaving the game.'],['Vencord is inside.','181 plugins.'],['Deleted?','Still there.'],['Your stream, uncapped.','Source, 120 fps.'],['Your themes,','one click away.'],['No code downloaded','behind your back.'],'Linux, Windows, macOS. Free and open source.','Unofficial client, not affiliated with Discord Inc.']}[lg]
S='serif'; B=[(22,4),(26,3.5),(29.5,3.5),(33,3.5),(36.5,4),(40.5,3),(43.5,2.5)]   # début et durée des plans de fonctions
G=[ # début, fin, texte, police, taille, x, y (bas du bloc si voile), voile
(13.0,15.7,TX[0],'serif',84,100,820,0),(16.35,17.85,TX[1],S,96,96,1040,1),(18.15,19.85,TX[2],S,96,96,1040,1),(20.15,21.7,TX[3],S,96,96,1040,1),
*[(d+.15,d+l-.27,TX[4+i],S,118,96,380 if i==0 else 430 if i==3 else 500 if i==1 else 1030 if i==4 else 690,4 if i==0 else 3 if i==4 else 2) for i,(d,l) in enumerate(B)],
(47.05,99,'Dionysos',S,196,96,440,0),(47.05,99,'Glass',S,196,96,610,0),(47.7,99,TX[11],'ins500',42,102,716,0),(48.1,99,'piwi10.github.io/dionysos-glass','ins500',42,102,778,0),(48.5,99,TX[12],'ins500',24,102,1010,0)]
PL=[(0,'mots' if lg=='fr' else 'mots_en',0,582),(621/60,'grappe',621,960),(16,'appli_'+lg,960,1320),(22,'schema_'+lg,0,240),(26,'touche',0,210),(29.5,'plugins_'+lg,0,210),(33,'suppr_'+lg,0,210),(36.5,'stream_'+lg,0,240),(40.5,'themes_'+lg,0,180),(43.5,'verrou',0,150),(46,'fin',1620,1920)]
FIN=51.5
def ease(t): t=max(0,min(1,t)); return 1-(1-t)**4
cache={}
def bloc(txt,pol,ta):
    k=(str(txt),pol,ta)
    if k not in cache:
        f=F(pol,ta); L=txt if isinstance(txt,list) else [txt]; ht=int(ta*(1.0 if pol=='serif' else 1.22)); im=Image.new('L',(1800,ht*len(L)+(int(ta*.3) if pol=='serif' else 20)),0); d=ImageDraw.Draw(im)
        for i,l in enumerate(L): d.text((4,i*ht),l,font=f,fill=255)
        cache[k]=im
    return cache[k]
yy=np.linspace(0,1,H)[:,None]; xx=np.linspace(0,1,W)[None,:]; VOILE={1:np.clip((yy-.72)/.28,0,1)*.7*np.ones((1,W)),2:np.clip(1.45-xx*2.0,0,1)*.90*np.ones((H,1)),3:np.clip((yy-.50)/.24,0,1)*.93*np.ones((1,W)),4:np.zeros((H,W))}
def fond(t):
    d,plan,i0,i1=[x for x in PL if t>=x[0]-1e-6][-1]; i=i0+int(round((t-d)*60))
    if i>=i1:
        if plan!='fin': return Image.new('RGB',(W,H))
        i=i1-1
    f=f'{D}/im/{plan}/{i:05d}.png'
    if not os.path.exists(f):
        if not essais: raise SystemExit('manque '+f)
        c=[x for r in('im','q2') for x in glob.glob(f'{D}/{r}/{plan}/*.png')]; f=min(c,key=lambda x:abs(int(re.search(r'(\d+)\.png',x)[1])-i)) if c else None
        if not f: return Image.new('RGB',(W,H),(20,12,40))
    im=Image.open(f).convert('RGB'); return im if im.size==(W,H) else im.resize((W,H),Image.LANCZOS)
def image(t):
    a=np.asarray(fond(t)).astype(np.float32)
    for n in(1,2,3,4):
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
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','60','-i','-','-i',f'{D}/musique.wav','-c:v','libx264','-preset','slow','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-af','volume=-2.5dB','-c:a','aac','-b:a','256k','-shortest','-movflags','+faststart',f'{D}/dionysos-{lg}.mp4'],stdin=subprocess.PIPE)
    for i in range(int(FIN*60)):
        im=image(i/60)
        if i/60>FIN-.5: im=Image.eval(im,lambda v,k=1-(i/60-FIN+.5)/.5: int(v*max(0,k)))
        p.stdin.write(im.tobytes())
    p.stdin.close(); sys.exit(p.wait())
