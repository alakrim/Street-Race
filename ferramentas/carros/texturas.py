import os
RAIZ=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));FONTES=os.environ.get('GIRO_FONTES','fontes')
import numpy as np,math,os,sys
from PIL import Image,ImageDraw,ImageFilter
D=RAIZ+'/mundo/texturas/';os.makedirs(D,exist_ok=True);rs=np.random.default_rng(3)
def le(n,s): return np.asarray(Image.open(FONTES+f'/tex/{n}.jpg').convert('RGB').resize((s,s),Image.LANCZOS)).astype(float)/255
def sv(a,n,q=90): Image.fromarray((np.clip(a,0,1)*255).round().astype('uint8')).save(D+n,**({'quality':q} if n.endswith('jpg') else {}))
def borra(a,r):
    f=np.fft.fft2(a,axes=(0,1));n=a.shape[0];k=np.fft.fftfreq(n)[:,None]**2+np.fft.fftfreq(n)[None]**2;g=np.exp(-2*(math.pi*r)**2*k);return np.real(np.fft.ifft2(f*(g[...,None] if a.ndim==3 else g),axes=(0,1)))
def tingivel(a,media,contraste,croma=.35):
    l=a.mean(2,keepdims=True);b=l+(a-a.mean((0,1),keepdims=True)-(l-l.mean()))*croma;return media+(b-b.mean())*contraste
for n,o,s,m,c in(('reboco','painted_plaster_wall',512,.84,1.5),('porta','painted_metal_shutter',512,.80,1.2),('concreto','concrete_wall_008',512,.82,1.5)):
    a=le(o+'_d',s);a=a-borra(a,s*.18)+a.mean((0,1));sv(tingivel(a,m,c),n+'_c.jpg');sv(le(o+'_n',s),n+'_n.png')
a=le('asphalt_02_d',1024);a=a-borra(a,170)+a.mean((0,1));q=tingivel(a,.66,1.0,.2);b_=borra(q,3);q=q+np.clip(.625-b_,0,1)*.9;sv(q,'asfalto_c.jpg',88);sv(le('asphalt_02_n',1024),'asfalto_n.png')
for n,o in(('telha','clay_roof_tiles_02'),('tijolo','brick_wall_006'),('casca','bark_brown_02')):
    sv(le(o+'_d',512),n+'_c.jpg');sv(le(o+'_n',512),n+'_n.png')
# escorridos de chuva no alto, respingo de barro embaixo (v=0 topo, 1 chão)
s=512;v=np.linspace(0,1,s)[:,None];r=rs.random((s,s));col=borra(rs.random((s,s)),1.5)[0];col=(col-col.min())/np.ptp(col);lar=borra(np.repeat(rs.random(s)[None],s,0),7)[0];lar=(lar-lar.min())/np.ptp(lar)
esc=np.clip(col[None]*.6+lar[None]*.9-.55,0,1)*np.exp(-v*(2.2+3*(1-lar[None])))
nv=borra(rs.random((s,s)),22);nv=(nv-nv.min())/np.ptp(nv);bar=np.clip((v-.86+.10*nv)/.14,0,1)**1.4*.55
g=np.clip(esc*1.0+bar,0,.72)+(.5-nv)*.10;t=np.array([.42,.36,.30]);sv(1-g[...,None]*(1-t)*1.15,'sujeira.png')
# folhagem: tufo de folhas pequenas com recorte
S=1024;im=Image.new('RGBA',(S,S),(52,74,34,0));d=ImageDraw.Draw(im)
for i in range(1500):
    a_=rs.random()*2*math.pi;R=math.sqrt(rs.random())*S*.43*(.80+.20*math.sin(a_*5+1)+.10*math.sin(a_*11));x,y=S/2+R*math.cos(a_),S/2+R*math.sin(a_);L=rs.uniform(26,46);W=L*rs.uniform(.34,.48);q=rs.random()*2*math.pi;k=.55+.45*i/1500+rs.uniform(-.10,.12)
    c=np.array([96,128,52])*k+np.array([rs.uniform(-8,22),0,rs.uniform(-10,8)]);p=[]
    for u in np.linspace(0,2*math.pi,14,endpoint=False):
        lx=L/2*math.cos(u);ly=W/2*math.sin(u)*(1-.35*math.cos(u));p.append((x+lx*math.cos(q)-ly*math.sin(q),y+lx*math.sin(q)+ly*math.cos(q)))
    d.polygon(p,fill=tuple(int(np.clip(z,0,255)) for z in c)+(255,));d.line([(x-L*.45*math.cos(q),y-L*.45*math.sin(q)),(x+L*.45*math.cos(q),y+L*.45*math.sin(q))],fill=tuple(int(np.clip(z*1.22,0,255)) for z in c)+(255,),width=2)
im.resize((512,512),Image.LANCZOS).save(D+'folhas.png')
# janelas de alumínio: quatro variações lado a lado
J=Image.new('RGB',(2048,512))
for i in range(4):
    w=Image.new('RGB',(512,512),(30,36,41));d=ImageDraw.Draw(w)
    for y in range(512):
        k=y/512;d.line((0,y,512,y),fill=(int(52-26*k),int(62-28*k),int(70-30*k)))
    if i in(1,3):
        cor=(168,158,138) if i==1 else (126,140,146);x0,x1=(18,250) if i==1 else (262,494)
        for x in range(x0,x1):
            z=.62+.22*math.sin(x*.16+math.sin(x*.05)*2);d.line((x,20,x,492),fill=tuple(int(c*z) for c in cor))
    if i==2:
        d.rectangle((40,300,150,492),fill=(62,50,40));d.ellipse((330,250,440,360),fill=(66,82,48));d.rectangle((362,340,408,420),fill=(104,60,40))
    m=(172,174,172) if i!=2 else (92,72,56);s_=tuple(int(c*.55) for c in m)
    for r_ in((0,0,511,17),(0,494,511,511),(0,0,17,511),(494,0,511,511),(243,0,269,511)): d.rectangle(r_,fill=m);d.rectangle(r_,outline=s_,width=3)
    d.line((256,0,256,511),fill=s_,width=3)
    if i in(0,3):
        for x in range(52,500,50): d.line((x,8,x,504),fill=(208,206,198),width=9);d.line((x+5,8,x+5,504),fill=(120,118,112),width=2)
        for y in(90,256,422): d.line((8,y,504,y),fill=(208,206,198),width=9);d.line((8,y+5,504,y+5),fill=(120,118,112),width=2)
    J.paste(w,(512*i,0))
J.resize((1024,256),Image.LANCZOS).save(D+'janelas.png')
# prédios distantes
P=Image.new('RGB',(512,512),(214,212,206));d=ImageDraw.Draw(P)
for j in range(8):
    d.rectangle((0,j*64+58,512,j*64+64),fill=(184,181,174))
    for i in range(8):
        x,y=i*64,j*64
        if i%4==1: d.rectangle((x+4,y+8,x+60,y+58),fill=(150,148,143));d.rectangle((x+10,y+12,x+54,y+40),fill=(52,58,64));d.rectangle((x+4,y+40,x+60,y+58),fill=(200,198,192))
        else:
            k=int(rs.integers(0,40));d.rectangle((x+13,y+16,x+51,y+46),fill=(46+k,54+k,62+k));d.line((x+32,y+16,x+32,y+46),fill=(170,170,168),width=2);d.rectangle((x+11,y+46,x+53,y+49),fill=(160,158,150))
            if rs.random()<.25: d.rectangle((x+15,y+50,x+29,y+58),fill=(196,196,192))
P.save(D+'predios.png')
