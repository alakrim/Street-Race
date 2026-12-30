import os
RAIZ=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));FONTES=os.environ.get('GIRO_FONTES','fontes')
import bpy,numpy as np
from PIL import Image
import json,struct,io
p=[f for f in __import__('glob').glob(FONTES+'/glb/23221398*')][0];b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);bb=b[28+n:]
m=[m for m in j['materials'] if 'Lataria' in m['name']][0];im=j['images'][j['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']];bv=j['bufferViews'][im['bufferView']];o=bv.get('byteOffset',0)
a=np.asarray(Image.open(io.BytesIO(bb[o:o+bv['byteLength']])).convert('RGB')).astype(float)/255;s=a.max(2)-a.min(2);w=np.clip((s-.15)/.3,0,1);g=w+(1-w)*a.mean(2)*.45
Image.fromarray((g*255).astype('uint8')).convert('RGB').resize((512,512),Image.LANCZOS).save(RAIZ+'/mundo/carros/chevette_mascara.png')
# céu: mata a saturação do chão e das árvores para o cromo refletir neutro
S=FONTES+'/wide_street_01.hdr'
im=bpy.data.images.load(S);w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);a=np.minimum(a.reshape(h,w,4),24.0)
y=np.linspace(-90,90,h);k=np.clip((6-y)/8,0,1)[:,None,None]*.72;l=(a[...,:3]*[.3,.59,.11]).sum(2,keepdims=True);a[...,:3]=a[...,:3]*(1-k)+l*k*1.15
# prédios e árvores da panorâmica viram silhueta distante no tom do ar; só o céu fica como na foto
rgb=a[...,:3];l=(rgb*[.3,.59,.11]).sum(2);ceu_=(rgb[...,2]>rgb[...,0]*1.25)&(rgb[...,2]>.22)|(l>1.6)
m=(~ceu_).astype(float)
for _ in range(9): m=np.maximum.reduce([m,np.roll(m,1,0),np.roll(m,-1,0),np.roll(m,1,1),np.roll(m,-1,1)])
for _ in range(3): m=(m+np.roll(m,1,0)+np.roll(m,-1,0)+np.roll(m,1,1)+np.roll(m,-1,1))/5
alt=np.clip((y+7)/6,0,1)[:,None];linha=np.array([np.median(rgb[i][ceu_[i]],0) if ceu_[i].sum()>50 else [np.nan]*3 for i in range(h)])
for c in range(3):
    v_=linha[:,c];g_=~np.isnan(v_);linha[:,c]=np.interp(np.arange(h),np.where(g_)[0],v_[g_])
t_=np.clip(1-y/38,0,1)[:,None];alvo=linha*(1-.55*t_)+np.array([.50,.58,.68])*.55*t_
f=(m*alt*np.where(y[:,None]>-7,1.0,0))[...,None];a[...,:3]=rgb*(1-f)+alvo[:,None]*f
im.pixels.foreach_set(a.astype(np.float32).ravel());im.filepath_raw=RAIZ+'/mundo/ceu.hdr';im.file_format='HDR';im.save()
