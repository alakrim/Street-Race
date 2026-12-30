# ferramentas de malha: triângulos com material por face, cortes por isolinha, degraus e normais
import numpy as np
class Malha:
    def __init__(s,v,f,m,n=None):
        s.v=np.asarray(v,float);s.f=np.asarray(f,int);s.m=np.asarray(m,object);s.n=n
    def corta(s,d):
        """divide triângulos onde d(vértice) troca de sinal"""
        d=np.where(np.abs(d)<2e-4,0.0,d);v=list(map(tuple,s.v));dd=list(d);cache={};F=[];M=[]
        def meio(a,b):
            k=(min(a,b),max(a,b))
            if k not in cache:
                t=dd[a]/(dd[a]-dd[b]);p=s.v[a]+(s.v[b]-s.v[a])*t;cache[k]=len(v);v.append(tuple(p));dd.append(0.0)
            return cache[k]
        for (a,b,c),m in zip(s.f,s.m):
            t=[a,b,c];sg=[np.sign(dd[i]) for i in t]
            if max(sg)<=0 or min(sg)>=0: F.append(t);M.append(m);continue
            if 0 in sg:
                i=sg.index(0);p,q,r=t[i],t[(i+1)%3],t[(i+2)%3];x=meio(q,r);F+=[[p,q,x],[p,x,r]];M+=[m,m];continue
            i=[k for k in range(3) if sg[k]!=sg[(k+1)%3] and sg[k]!=sg[(k+2)%3]][0]
            p,q,r=t[i],t[(i+1)%3],t[(i+2)%3];x=meio(p,q);y=meio(p,r)
            F+=[[p,x,y],[x,q,r],[x,r,y]];M+=[m]*3
        s.v=np.array(v);s.f=np.array(F);s.m=np.array(M,object);return np.array(dd)
    def cen(s): return s.v[s.f].mean(1)
    def pinta(s,fun,mat,so=None):
        """corta pela sdf e pinta o lado negativo"""
        d=s.corta(fun(s.v));k=d[s.f].min(1)<0
        k&=d[s.f].max(1)<=1e-9
        if so is not None: k&=np.isin(s.m.astype(str),so)
        s.m[k]=mat;return k
    def tira(s,k): s.f=s.f[~k];s.m=s.m[~k]
def sdf_pol(p,pol,r=0.0):
    pol=np.asarray(pol,float);d=np.full(len(p),1e9);dentro=np.zeros(len(p),bool)
    for a,b in zip(pol,np.roll(pol,-1,0)):
        e=b-a;w=p-a;t=np.clip((w@e)/(e@e),0,1);d=np.minimum(d,np.linalg.norm(w-t[:,None]*e,axis=1))
        c=((a[1]<=p[:,1])!=(b[1]<=p[:,1]));x=a[0]+(p[:,1]-a[1])*(b[0]-a[0])/np.where(b[1]==a[1],1e-9,b[1]-a[1]);dentro^=c&(p[:,0]<x)
    return np.where(dentro,-d,d)-r
def encolhe(pol,r):
    """polígono anti-horário ou horário recuado de r (cantos depois arredondam com sdf-r)"""
    pol=np.asarray(pol,float);n=len(pol);area=sum(pol[i][0]*pol[(i+1)%n][1]-pol[(i+1)%n][0]*pol[i][1] for i in range(n));s=1 if area>0 else -1
    out=[]
    for i in range(n):
        a,b,c=pol[i-1],pol[i],pol[(i+1)%n];u=(b-a)/np.linalg.norm(b-a);w=(c-b)/np.linalg.norm(c-b)
        n1=np.array([-u[1],u[0]])*s;n2=np.array([-w[1],w[0]])*s;h=n1+n2;h=h/(h@n1);out.append(b+h*r)
    return np.array(out)
def arred(pol,r):
    q=encolhe(pol,r);return lambda p:sdf_pol(p,q,r)
def suave_max(a,b,r):
    u=np.maximum(r+a,0);w=np.maximum(r+b,0);h=np.hypot(u,w)
    return np.minimum(-r,np.maximum(a,b))+h
