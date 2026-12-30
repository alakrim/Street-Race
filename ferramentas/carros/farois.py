import os
RAIZ=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));FONTES=os.environ.get('GIRO_FONTES','fontes')
import numpy as np
from PIL import Image
# u: de dentro (0) para fora (1) do carro; v: de baixo para cima
W,H=768,320;rs=np.random.default_rng(1);U,V=np.meshgrid(np.linspace(0,1,W),np.linspace(1,0,H))
def cuba(a,cx,cy,rx,ry,claro=1.0):
    d=np.hypot((U-cx)/rx,(V-cy)/ry);an=np.arctan2((V-cy)/ry,(U-cx)/rx);k=d<1
    t=.30+.52*np.clip(np.sin(an+.5)*.5+.5,0,1)*d+.05*np.abs(np.sin(an*4))*(d>.35);t=np.where(d>.93,.88,t);t=np.where(d<.20,.10,t);t=np.where((d<.12),.62,t);a[k]=(t*claro)[k][:,None]*np.array([1,1,1.01])
def canelas(a,x0,x1,n,f=.10):
    k=(U>x0)&(U<x1);a[k]*=(1+f*np.sin((U-x0)/(x1-x0)*n*2*np.pi))[k][:,None]
S=[]
g=np.repeat((.34+.20*V)[...,None],3,2);cuba(g,.30,.47,.21,.44);cuba(g,.64,.52,.22,.45)
k=U>.87;g[k]=(np.array([.80,.62,.40])*(.75+.25*V[k][:,None]));canelas(g,.87,1,9,.16);g[np.abs(U-.87)<.006]=.16;S.append(g)
u=np.repeat((.50+.22*V)[...,None],3,2);cuba(u,.52,.50,.36,.62,.95);canelas(u,0,1,30,.10);S.append(u)
c=np.repeat((.46+.24*V)[...,None],3,2);cuba(c,.60,.50,.30,.55,.95);cuba(c,.20,.50,.17,.42,.85);canelas(c,0,1,34,.09);S.append(c)
a=np.concatenate(S);b=np.minimum(np.minimum(V,1-V)*H,np.minimum(U,1-U)*W);b=np.concatenate([b]*3);a*=np.clip(.45+b/14*.55,0,1)[...,None]
Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).resize((512,640),Image.LANCZOS).save(RAIZ+'/mundo/carros/farois.png')
