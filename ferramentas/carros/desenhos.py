# faróis, lanternas, placas e letreiros, pintados aqui e reunidos na folha de cada carro
from PIL import ImageDraw,ImageFont,ImageFilter
FNT='/usr/share/fonts/truetype/';LIB=FNT+'liberation/LiberationSans-';CAR=FNT+'crosextra/Carlito-Bold.ttf'
def campo(w,h,k=3): U,V=np.meshgrid((np.arange(w*k)+.5)/(w*k),1-(np.arange(h*k)+.5)/(h*k));return U,V
def fim(a,w,h):
    if a.shape[2]==3: a=np.concatenate([a,np.ones(a.shape[:2]+(1,))],2)
    return Image.fromarray((np.clip(a,0,1)*255).astype('uint8'),'RGBA').resize((w,h),Image.LANCZOS)
def c3(h): return hexa(h)[:3]
def passo(d,w): return np.clip(d/w+.5,0,1)
def mistura(a,b,k): return a*(1-k[...,None])+np.asarray(b)*k[...,None]
def ret(U,V,x0,x1,y0,y1,rx,ry):
    """distância normalizada até um retângulo de cantos redondos (negativa dentro)"""
    qx=np.abs(U-(x0+x1)/2)-(x1-x0)/2+rx;qy=np.abs(V-(y0+y1)/2)-(y1-y0)/2+ry
    return np.hypot(np.maximum(qx,0)/rx,np.maximum(qy,0)/ry)+np.minimum(np.maximum(qx/rx,qy/ry),0)-1
def parabola(a,U,V,cx,cy,rx,ry,asp,claro=1.0,bulbo=True):
    """refletor espelhado: anel de borda, facetas e lâmpada"""
    x,y=(U-cx)/rx,(V-cy)/ry;d=np.hypot(x,y);an=np.arctan2(y,x);k=d<1
    ceu=np.clip(.5+.5*np.sin(an),0,1);t=.20+.55*ceu*d**1.2+.10*np.clip(-np.sin(an),0,1)*d;t+=.16*np.exp(-((an-1.1)/.25)**2)*d+.10*np.exp(-((an+2.2)/.3)**2)*d
    t=np.where(d>.94,.80-.35*(d-.94)/.06,t)
    if bulbo: t=np.where(d<.24,.12+.10*ceu,t);t=np.where(d<.13,.70+.22*ceu,t)
    a[k]=(t*claro)[k][:,None]*np.array([.985,1.0,1.015]);return a
def canelas(a,U,V,k,n,f,vert=True): s=np.sin((U if vert else V)*n*2*np.pi);a*=(1+f*s*k)[...,None];return a
def beirada(a,U,V,asp,w=.045):
    b=np.minimum(np.minimum(V,1-V),np.minimum(U,1-U)*asp);a*=(.35+.65*np.clip(b/w,0,1))[...,None];return a
def farol_gol(duplo=False):
    # u de dentro para fora; o gomo de fora é o pisca
    w,h=300,116;U,V=campo(w,h);a=np.repeat((.40+.30*V)[...,None],3,2)*np.array([.97,1.0,1.02])
    if duplo:
        a*=.42;parabola(a,U,V,.24,.50,.175,.42,1);parabola(a,U,V,.575,.50,.185,.45,1)
        for cx,cy,r in((.24,.5,.19),(.575,.5,.20)): d=np.abs(np.hypot((U-cx),(V-cy)*h/w)-r);a=mistura(a,(.72,.74,.76),np.clip(1-d/.012,0,1)*.8)
    else:
        a=canelas(a,U,V,(U<.76)*1.0,26,.05);parabola(a,U,V,.47,.52,.29,.66,1,.98);parabola(a,U,V,.10,.45,.12,.30,1,.75,False)
    k=(U>.775)*1.0;a=mistura(a,(np.array([.86,.80,.70])*(.62+.38*V[...,None])),k);p=((V*13)%1);a*=(1-.22*k*(p<.25))[...,None];d=np.hypot((U-.885)/.05,(V-.5)/.17);a=mistura(a,(.93,.60,.22),np.clip(1.3-d,0,1)*k*.75)
    a=mistura(a,(.10,.10,.11),np.clip(1-np.abs(U-.775)/.008,0,1));return fim(beirada(a,U,V,w/h,.06),w,h)
def lanterna_gol():
    # u de dentro para fora, v de baixo para cima; três andares, o do meio é a ré fumê
    w,h=170,210;U,V=campo(w,h);a=np.zeros(U.shape+(3,));a[:]=(.50,.018,.022)
    a*=(.75+.5*V)[...,None]
    j=ret(U,V,.07,.93,.655,.95,.16,.12);a=mistura(a,np.array([.86,.05,.035])*(.8+.35*V[...,None]),passo(-j,.1));x=np.hypot((U-.48)/.30,(V-.80)/.14);a=mistura(a,(1.0,.24,.14),np.clip(1-x,0,1)*.7)
    j=ret(U,V,.07,.93,.385,.62,.10,.08);a=mistura(a,np.array([.20,.10,.105])*(.8+.4*V[...,None]),passo(-j,.08));l=((V*36)%1)<.32;a*=(1+.55*(l&(j<0)))[...,None]
    j=ret(U,V,.07,.93,.05,.35,.12,.10);a=mistura(a,np.array([.74,.03,.03])*(.85+.4*V[...,None]),passo(-j,.1));g=(((U*22)%1)<.5)&(j<0);a*=(1-.10*g)[...,None]
    return fim(beirada(a,U,V,w/h,.03),w,h)
def farol_uno():
    # vidro alto e canelado do Mille de primeira frente
    w,h=230,170;U,V=campo(w,h);a=np.repeat((.62+.30*V)[...,None],3,2)*np.array([.98,1,1.015]);d=np.hypot((U-.52)/.46,(V-.50)/.62);an=np.arctan2((V-.5)/.62,(U-.52)/.46);t=.50+.34*np.clip(np.sin(an+.4),-.6,1)*d;k=np.clip((1-d)/.06+.5,0,1);a=mistura(a,np.stack([t*.985,t,t*1.015],2),k)
    a=mistura(a,(.24,.25,.27),np.clip(1.15-d/.26,0,1)*.8);a=mistura(a,(.96,.97,.95),np.clip(1.2-d/.12,0,1)*.9);g=np.abs(((U*19)%1)-.5)*2;a*=(.90+.17*g)[...,None];a*=(1-.10*((np.abs(V-.33)<.008)|(np.abs(V-.68)<.008)))[...,None]
    return fim(beirada(a,U,V,w/h,.05),w,h)
def grade_uno():
    w,h=300,72;U,V=campo(w,h);q=(V*9)%1;a=np.repeat((np.where(q<.42,.015,.075+.07*q))[...,None],3,2);a*=(1-.55*(((U*7+.5)%1)<.03))[...,None];return fim(beirada(a,U,V,w/h,.05),w,h)
def pisca_ambar(w=70,h=150):
    U,V=campo(w,h);a=np.zeros(U.shape+(3,));a[:]=(.93,.36,.045);a*=(.72+.42*V)[...,None];a*=(1-.16*(((V*15)%1)<.3))[...,None];d=np.hypot((U-.5)/.32,(V-.52)/.20);a=mistura(a,(1,.66,.22),np.clip(1-d,0,1)*.75);return fim(beirada(a,U,V,w/h,.05),w,h)
def lanterna_uno():
    # de cima para baixo: pisca, ré, freio e posição
    w,h=130,240;U,V=campo(w,h);a=np.zeros(U.shape+(3,));a[:]=(.10,.012,.014)
    for y0,y1,c in((.745,.975,(.93,.36,.05)),(.535,.725,(.80,.79,.76)),(.285,.515,(.80,.035,.04)),(.03,.265,(.62,.025,.03))):
        j=ret(U,V,.05,.95,y0,y1,.07,.035);q=(V-y0)/(y1-y0);b=np.array(c)*(.72+.45*q[...,None]);d=np.hypot((U-.5)/.35,(q-.5)/.5);b=b+np.array([.16,.12 if c[1]>.3 else .05,.03])*np.clip(1-d,0,1)[...,None];a=mistura(a,b,passo(-j,.12))
    a*=(1-.12*((((V*34)%1)<.3)))[...,None];a*=(1-.06*(((U*16)%1)<.5))[...,None];return fim(beirada(a,U,V,w/h,.025),w,h)
def farol_fusca():
    w=h=170;U,V=campo(w,h);x,y=U*2-1,V*2-1;d=np.hypot(x,y);a=np.repeat((.50+.36*V)[...,None],3,2)*np.array([.97,1,1.03]);a*=(1-.20*(d>.55))[...,None]
    c=(np.abs(((x*9)%1)-.5)*2);a*=(.86+.24*c)[...,None];m=(np.abs(y+.10)<.30);a*=(1+.12*m*np.cos(x*26))[...,None]
    b=np.hypot(x/.24,(y-.02)/.24);a=mistura(a,(.13,.14,.15),np.clip(1.25-b,0,1)*.55);b=np.hypot(x/.10,(y-.02)/.10);a=mistura(a,(.92,.93,.90),np.clip(1.2-b,0,1)*.8)
    a=mistura(a,(.92,.96,1.0),np.exp(-((x+.35)/.16)**2-((y-.52)/.12)**2)*.6);a*=(1-.75*np.clip((d-.93)/.06,0,1))[...,None];return fim(a,w,h)
def lanterna_fusca():
    # brasileira: pisca âmbar em cima, freio e posição vermelhos embaixo
    w,h=100,150;U,V=campo(w,h);a=np.zeros(U.shape+(3,));a[:]=(.72,.03,.03);am=V>.60;a[am]=(.94,.40,.05);a*=(.72+.42*V)[...,None];a*=(1-.13*(((V*20)%1)<.35))[...,None];a*=(1-.08*(((U*14)%1)<.5))[...,None]
    a=mistura(a,(.12,.03,.02),np.clip(1-np.abs(V-.60)/.012,0,1)*.8);d=np.hypot((U-.5)/.20,(V-.32)/.13);b=np.where(d<1,1.0,0)*.5;a=mistura(a,(.95,.10,.07),b);return fim(a,w,h)
def placa_img(cidade,num,preta=False,w=320,h=104):
    k=3;W_,H_=w*k,h*k;fu,le,fr=((16,17,19),(188,190,192),(150,152,154)) if preta else ((190,193,195),(18,18,20),(26,26,28))
    a=Image.new('RGBA',(W_,H_),fu+(255,));d=ImageDraw.Draw(a);d.rounded_rectangle((9,9,W_-10,H_-10),26,outline=fr,width=9)
    f=ImageFont.truetype(CAR,44);t=d.textlength(cidade,font=f);d.rectangle((W_/2-t/2-16,25,W_/2+t/2+16,78),outline=fr,width=2);d.text((W_/2,51),cidade,font=f,fill=le,anchor='mm')
    f=ImageFont.truetype(CAR,212);l,n=num.split();d.text((48,186),l,font=f,fill=le,anchor='lm');d.text((W_-46,186),n,font=f,fill=le,anchor='rm');m=(48+d.textlength(l,font=f)+W_-46-d.textlength(n,font=f))/2;d.ellipse((m-14,174,m+14,202),fill=le)
    for x in(76,W_-76): d.ellipse((x-11,40,x+11,62),fill=(120,121,124))
    return a.resize((w,h),Image.LANCZOS)
def letreiro(txt,w,h,fonte='BoldItalic',cor=(214,217,220),sombra=True,esp=0,estica=True):
    """letras cromadas com um fio de sombra; o resto é transparente"""
    k=4;f=ImageFont.truetype(LIB+fonte+'.ttf' if '/' not in fonte else fonte,int(h*k*.95));t=Image.new('L',(8,8));q=ImageDraw.Draw(t).textbbox((0,0),txt,font=f);tw,th=q[2]-q[0],q[3]-q[1];m=Image.new('L',(tw+8,th+8),0);d=ImageDraw.Draw(m);x=-q[0]+4
    d.text((x,-q[1]+4),txt,font=f,fill=255,stroke_width=esp)
    m=m.resize((w*k-24,h*k-24),Image.LANCZOS) if estica else m;M=Image.new('L',(w*k,h*k),0);M.paste(m,(8,6));s=Image.new('L',M.size,0);s.paste(M,(5,7));s=s.filter(ImageFilter.GaussianBlur(3))
    g=np.linspace(1.05,.62,h*k)[:,None,None]*np.array(cor)[None,None];ma=np.array(M)/255.;sa=np.array(s)/255.*(.65 if sombra else 0);al=ma+sa*(1-ma);rgb=np.clip(np.broadcast_to(g,ma.shape+(3,)),0,255)*(ma/np.maximum(al,1e-6))[...,None]+np.array([8,8,10])*(1-ma/np.maximum(al,1e-6))[...,None]
    return Image.fromarray(np.concatenate([rgb,al[...,None]*255],2).clip(0,255).astype('uint8'),'RGBA').resize((w,h),Image.LANCZOS)
def redondo_vw(n=96,fundo=None,cor=(218,221,224)):
    k=6;S_=n*k;a=Image.new('L',(S_,S_),0);d=ImageDraw.Draw(a);e=int(S_*.075);d.ellipse((4,4,S_-5,S_-5),outline=255,width=e);c=S_/2;R=S_/2-e
    p=lambda x,y:(c+x*R,c-y*R);w=int(S_*.082)
    for pts in(((-.40,.90),(0,.10),(.40,.90)),((-.93,.40),(-.42,-.86),(0,.02),(.42,-.86),(.93,.40))): d.line([p(*z) for z in pts],fill=255,width=w,joint='curve')
    # abre um respiro entre o V e o W
    d.line([p(-.30,.115),p(.30,.115)],fill=0,width=int(S_*.03));mk=Image.new('L',a.size,0);ImageDraw.Draw(mk).ellipse((4,4,S_-5,S_-5),fill=255)
    m=np.array(a)/255.;disco=np.array(mk)/255.;g=np.linspace(1.08,.60,S_)[:,None,None]*np.array(cor);f=np.array(fundo if fundo else (10,10,12));rgb=np.broadcast_to(g,(S_,S_,3))*m[...,None]+f*(1-m[...,None]);al=np.where(fundo is not None,disco,np.maximum(m,disco*.35))
    return Image.fromarray(np.concatenate([rgb,al[...,None]*255],2).clip(0,255).astype('uint8'),'RGBA').resize((n,n),Image.LANCZOS)
def grelha(w,h,n,cor=(20,20,22),claro=(52,53,56),vert=True):
    U,V=campo(w,h);t=((U if vert else V)*n)%1;a=np.where((t<.55)[...,None],np.array(cor)/255*.35,np.array(claro)/255*(.7+.6*t[...,None]));return fim(a,w,h)
if __name__=='__main__': pass
