import numpy as np, wave
SR=48000; T=51.6; N=int(SR*T); L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(5)
def pose(s,t,g=1,pan=0):
    i=int(t*SR); s=s[:max(0,N-i)]; L[i:i+len(s)]+=s*g*np.sqrt((1-pan)/2)*1.414; R[i:i+len(s)]+=s*g*np.sqrt((1+pan)/2)*1.414
tt=lambda d: np.arange(int(d*SR))/SR
def filtre(x,fc,mode='bas'):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); h=1/np.sqrt(1+(f/fc)**6); return np.fft.irfft(X*(h if mode=='bas' else 1-h),len(x))
def verre(f,d=2.6):
    t=tt(d); s=sum(a*np.sin(2*np.pi*f*r*t+p)*np.exp(-t*k) for r,a,k,p in[(1,1,2.2,0),(2.76,.45,3.6,1),(5.4,.22,6,2),(8.93,.10,9,.5)]); return s*np.minimum(1,t/.002)*.25
def grave(f0,f1,d,k):
    t=tt(d); f=f1+(f0-f1)*np.exp(-t*k); return np.sin(2*np.pi*np.cumsum(f)/SR)
def souffle(d,f0,f1,forme):
    x=rng.standard_normal(int(d*SR)); n=24; o=np.zeros(len(x)); seg=len(x)//n
    for i in range(n): 
        a,b=max(0,i*seg-seg),min(len(x),(i+2)*seg); w=np.hanning(b-a); o[a:b]+=filtre(x[a:b],f0*(f1/f0)**(i/n))*w
    return o*forme(np.linspace(0,1,len(x)))
def nappe(notes,d,mont=1.2,chute=1.5,fc=1400):
    t=tt(d); s=np.zeros(len(t))
    for f in notes:
        for de in(-.35,0,.31): ph=2*np.pi*(f+de)*t; s+=sum(np.sin(ph*k+k)/k**1.5 for k in range(1,7))
    return filtre(s/len(notes)/3,fc)*np.minimum(1,t/mont)*np.minimum(1,(d-t)/chute)
# tension : bourdon et battement de coeur
b=nappe([36.7,55.0],9.6,2.5,.25,220); pose(b,0,.55)
for i in range(8): pose(grave(70,38,.5,22)*np.exp(-tt(.5)*9),.5+i,.5+.03*i)
# mots : une note de verre, puis le passage de la bille
for t0,n in((.55,587.3),(3.35,659.3),(5.85,698.5)): pose(verre(n),t0,.55,-.15); pose(verre(n*1.5,1.8),t0+.09,.2,.3)
for a,b_ in((2.0,3.6),(4.5,6.1),(7.0,8.6)):
    s=souffle(b_-a,500,3200,lambda u:np.sin(np.pi*u)**2); m=len(s); p=np.linspace(0,1,m); i=int(a*SR); L[i:i+m]+=s*.34*np.sqrt(1-p); R[i:i+m]+=s*.34*np.sqrt(p)
    pose(grave(110,150,b_-a,1)*np.sin(np.pi*np.linspace(0,1,int((b_-a)*SR)))**2,a,.22)
pose(verre(293.7,3),8.35,.7); pose(grave(90,30,1.3,6)*np.exp(-tt(1.3)*3),8.35,.6)
# silence de 9,6 à 10,35 ; assemblage
for k in range(52):
    u=k/51; t0=10.45+1.5*(1-(1-u)**1.6); pose(verre(rng.choice([587.3,698.5,880,1046.5,1174.7,1396.9,1760]),.9),t0,.09+.12*u,rng.uniform(-.8,.8))
pose(souffle(1.65,300,9000,lambda u:u**2.6),10.35,.55)
# impact
im=grave(120,31,3.4,9)*np.exp(-tt(3.4)*1.5); pose(np.tanh(im*2.2),12,.95); pose(filtre(rng.standard_normal(int(1.6*SR)),2600)*np.exp(-tt(1.6)*5),12,.5); pose(verre(587.3,5),12,.8); pose(verre(880,5),12.01,.45,.4); pose(verre(1174.7,5),12.02,.3,-.4)
# thème : ré majeur, 120 à la minute, deux secondes par accord
acc={'D':[73.4,146.8,220,293.7,370],'Bm':[61.7,123.5,246.9,293.7,370],'G':[49,98,196,293.7,392],'A':[55,110,220,277.2,329.6]}
suite=[(12,'D',4),(16,'D',2),(18,'Bm',2),(20,'G',2),(22,'Bm',2),(24,'A',2),(26,'G',3.5),(29.5,'D',3.5),(33,'Bm',3.5),(36.5,'G',2),(38.5,'A',2),(40.5,'D',3),(43.5,'G',2.5),(46,'A',1),(47,'D',4.5)]
for t0,a,d in suite: pose(nappe(acc[a],d+.6,.10 if t0>12 else .02,.6,2400 if t0>=16 else 1500),t0,.42,-.15); pose(nappe([f*1.003 for f in acc[a]],d+.6,.1,.6,2400),t0,.30,.4)
def grosse(): return np.tanh(grave(150,44,.42,34)*np.exp(-tt(.42)*8)*2)
def caisse(): return (filtre(rng.standard_normal(int(.28*SR)),1100,'haut')*.6+filtre(rng.standard_normal(int(.28*SR)),5000)*.4)*np.exp(-tt(.28)*17)
def char(o=.05): d=.12 if o<.1 else .3; return filtre(rng.standard_normal(int(d*SR)),7500,'haut')*np.exp(-tt(d)/o)
t=16.0; k=0
while t<46.0:
    if 43.5<=t<46: t+=.5; k+=1; continue
    if k%2==0: pose(grosse(),t,.72)
    if k%4==2: pose(caisse(),t,.34)
    pose(char(),t+.25,.13,.3); 
    if k%2: pose(char(.03),t+.125,.06,-.3)
    t+=.5 ; k+=1
bs={'D':73.4,'Bm':61.7,'G':49,'A':55}
for t0,a,d in suite[1:13]:
    for i in range(int(d/.25)):
        if i%2==0 and i%4==0: continue
        x=tt(.24); pose(filtre(np.sign(np.sin(2*np.pi*bs[a]*x))*.5+np.sin(2*np.pi*bs[a]*x),420)*np.exp(-x*5),t0+i*.25,.42)
arp={'D':[587.3,740,880,1174.7],'Bm':[587.3,740,987.8,1174.7],'G':[587.3,784,987.8,1174.7],'A':[554.4,659.3,880,1108.7]}
for t0,a,d in suite[1:]:
    for i in range(int(min(d,4)/.25)): pose(verre(arp[a][[0,2,1,3][i%4]],1.1),t0+i*.25,.15,.5 if i%2 else -.5)
for t0 in(18,20,22,26,29.5,33,34.5,36.5,40.5,42,43.5): pose(souffle(.6,900,7000,lambda u:np.sin(np.pi*u)),t0-.05,.32)
pose(souffle(1.0,400,9000,lambda u:u**2.5),15.0,.35); pose(souffle(1.0,400,9000,lambda u:u**2.5),46.0,.35); pose(grave(180,60,.25,30)*np.exp(-tt(.25)*16),27.5,.8); pose(verre(1760,.5),27.5,.5); pose(grave(200,55,.3,26)*np.exp(-tt(.3)*13),23.5,.8); pose(verre(311.1,.9),23.5,.45); pose(grave(200,55,.35,26)*np.exp(-tt(.35)*11),44.5,.9); pose(verre(1318.5,1.2),44.5,.5)
im=grave(110,36.7,3.5,9)*np.exp(-tt(3.5)*1.4); pose(np.tanh(im*2),47,.8); pose(verre(587.3,4.4),47,.6); pose(verre(1174.7,4.4),47.02,.3,.4)
for t0,a,d in suite[7:12]:
    for i in range(int(d/.5)):
        for q,f in enumerate(acc[a][2:]): x=tt(.32); pose(filtre(np.sign(np.sin(2*np.pi*f*2*x))*.4+np.sin(2*np.pi*f*2*x),2600)*np.exp(-x*11),t0+i*.5+.25,.085,(-.6,0,.6)[q])
# espace : réverbération par bruit décroissant, puis limiteur doux
def salle(x,g):
    h=g.standard_normal(int(2.4*SR))*np.exp(-tt(2.4)*2.7); h=filtre(h,5200); h/=np.sqrt((h**2).sum()); n=len(x)+len(h); return np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(h,n),n)[:len(x)]
sec=(L.copy(),R.copy()); L=L+.20*salle(filtre(L,160,'haut'),np.random.default_rng(1)); R=R+.20*salle(filtre(R,160,'haut'),np.random.default_rng(2))
porte=np.ones(N); a,b=int(9.75*SR),int(10.35*SR); porte[a:b]=np.linspace(1,.0,b-a)**2; L*=porte; R*=porte
fin=np.ones(N); a=int(49.8*SR); fin[a:]=np.linspace(1,0,N-a)**1.5; L*=fin; R*=fin
def egal(x):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); g=10**((-7.5/(1+(f/95)**4)+2.5/(1+(700/np.maximum(f,1))**2)+2*(f>2500))/20); g[f<24]=0; return np.fft.irfft(X*g,len(x))
L,R=egal(L),egal(R); v=np.ones(N); v[:int(10*SR)]=.5; v[int(16*SR):int(46*SR)]=.92; c=np.ones(480)/480; v=np.convolve(v,c,'same'); v[:480]=.5; L*=v; R*=v
m=np.stack([L,R],1); m*=1.25/np.percentile(np.abs(m),99.9); m=np.tanh(m)*.93
w=wave.open('musique.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*32767).astype('<i2').tobytes()); w.close()
