import numpy as np,math
from malha import *
def revolve(perf,seg,mats=None):
    p=np.array(perf,float);k=len(p);a=np.linspace(0,2*math.pi,seg,endpoint=False)
    V=np.array([(x,r*math.cos(t),r*math.sin(t)) for t in a for x,r in p]);F=[];M=[]
    for i in range(seg):
        for j in range(k-1):
            q=[i*k+j,i*k+j+1,((i+1)%seg)*k+j+1,((i+1)%seg)*k+j];F+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]];M+=[mats[j] if mats else 'aro']*2
    d=np.gradient(p,axis=0);n2=np.c_[d[:,1],-d[:,0]];n2/=np.linalg.norm(n2,axis=1)[:,None]+1e-9
    N=np.array([(nx,nr*math.cos(t),nr*math.sin(t)) for t in a for nx,nr in n2])
    V,F=np.array(V),np.array(F);A=V[F];g=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);ok=np.linalg.norm(g,axis=1)>1e-10
    F,M,g=F[ok],np.array(M,object)[ok],g[ok];FN=N[F]
    inv=(g*FN.mean(1)).sum(1)<0;F[inv]=F[inv][:,::-1];FN=N[F]
    return V,F,M,FN
def curva(P,n):
    P=np.array(P,float);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];t=np.linspace(0,d[-1],n)
    m=np.gradient(P,d,axis=0);k=np.clip(np.searchsorted(d,t)-1,0,len(P)-2);h=(d[k+1]-d[k])[:,None];u=((t-d[k])[:,None])/h
    return (2*u**3-3*u**2+1)*P[k]+(u**3-2*u**2+u)*h*m[k]+(-2*u**3+3*u**2)*P[k+1]+(u**3-u**2)*h*m[k+1]
def pneu(R,larg,aro,seg=56):
    w=larg/2;h=R-aro
    p=curva([(w*.80,aro-.004),(w*.93,aro+.012),(w,aro+h*.45),(w*.95,aro+h*.78),(w*.82,R-.0045),(w*.72,R-.001),(w*.5,R)],16)
    s=[(w*.36,R),(w*.34,R-.006),(w*.26,R-.006),(w*.24,R),(w*.06,R),(w*.04,R-.006)]
    m=list(map(tuple,p))+s;return revolve(m+[(-x,r) for x,r in m[::-1]],seg,['pneu']*(2*len(m)-1))
def face(perf,R,sdf,nr=30,nt=180,esp=.016,mat='aro',r0=.004):
    """disco frontal com vazados por sdf(u,v,r,ang)"""
    rr=np.linspace(r0,R,nr);a=np.linspace(0,2*math.pi,nt,endpoint=False)
    V=np.array([(perf(r),r*math.cos(t),r*math.sin(t)) for t in a for r in rr]);F=[]
    for i in range(nt):
        for j in range(nr-1):
            q=[i*nr+j,i*nr+j+1,((i+1)%nt)*nr+j+1,((i+1)%nt)*nr+j];F+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    m=Malha(V,F,[mat]*len(F))
    for s in sdf: m.pinta(lambda p:s(p[:,1],p[:,2]),'fora')
    m.tira(m.m=='fora')
    def nor(v):
        r=np.hypot(v[:,1],v[:,2]);e=1e-3;dx=(np.vectorize(perf)(r+e)-np.vectorize(perf)(np.maximum(r-e,0)))/(2*e)
        n=np.c_[np.ones(len(v)),-dx*v[:,1]/(r+1e-9),-dx*v[:,2]/(r+1e-9)];return n/np.linalg.norm(n,axis=1)[:,None]
    N=nor(m.v);A=m.v[m.f];g=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);inv=g[:,0]<0;m.f[inv]=m.f[inv][:,::-1]
    from collections import Counter
    ed=Counter();di={}
    for t in m.f:
        for x,y in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])): k=(min(x,y),max(x,y));ed[k]+=1;di[k]=(x,y)
    nv=len(m.v);V2=np.r_[m.v,m.v-[esp,0,0]];W=[];WN=[]
    for k,c in ed.items():
        if c==1:
            x,y=di[k]
            if np.hypot(*m.v[x][1:])<r0*1.5: continue
            w=np.cross(m.v[y]-m.v[x],[1,0,0]);w/=np.linalg.norm(w)+1e-12;W+=[[x,x+nv,y+nv],[x,y+nv,y]];WN+=[[w]*3]*2
    return V2,np.r_[m.f,np.array(W,int).reshape(-1,3)],np.r_[m.m,np.array([mat]*len(W),object)],np.r_[N[m.f],np.array(WN).reshape(-1,3,3)]
def dobra(u,v,n,des=0):
    a=np.arctan2(v,u)+des;p=2*math.pi/n;a=(a+p/2)%p-p/2;r=np.hypot(u,v);return r*np.cos(a),r*np.sin(a),r
def parafusos(n,r,x,raio=.007,mat='cromo'):
    out=[]
    for k in range(n):
        t=2*math.pi*k/n+.4;V,F,M,N=revolve([(x+.006,0.0002),(x+.006,raio*.8),(x+.004,raio),(x-.004,raio)],6,[mat]*3);out.append((V+[0,r*math.cos(t),r*math.sin(t)],F,M,N))
    return out
def liga_gol():
    P=lambda r:.030+.012*np.clip((r-.05)/.12,0,1)**1.5-.006*np.clip((.05-r)/.05,0,1)
    abre=lambda u,v:(lambda q:suave_max(suave_max(.0305+.02*np.clip((q[2]-.14)/.03,0,1)**2-np.abs(q[1]),q[2]-.163,.012),.074-q[2],.012))(dobra(u,v,6))
    fenda=lambda u,v:(lambda q:suave_max(np.abs(q[1])-(.0055+.060*np.clip(q[0]-.078,0,1)),np.maximum(q[0]-.150,.078-q[0]),.004))(dobra(u,v,6))
    def fenda2(u,v):
        q=dobra(u,v,6);return np.max([np.abs(q[1])-(.0055+.060*np.clip(q[0]-.078,0,1)),q[0]-.150,.078-q[0]],0)
    pts=[('aro',face(P,.172,[abre,fenda2],esp=.020))]
    pts.append(('lip',revolve([(.042,.172),(.047,.180),(.049,.186),(.044,.189),(.030,.186),(.022,.176),(-.02,.172),(-.09,.172)],64,['aro']*7)))
    pts.append(('tampa',revolve([(.036,.0002),(.0355,.020),(.032,.028),(.028,.031)],32,['aro']*3)))
    pts.append(('disco',revolve([(-.030,.0002),(-.030,.118),(-.040,.118)],40,['disco']*2)));pts.append(('fundo',revolve([(-.060,.0002),(-.060,.171)],32,['fosco'])))
    pts+= [('par',p) for p in parafusos(5,.048,.030,.006,'cromo')]
    pts.append(('pneu',pneu(.292,.185,.186)));return pts
def calota_gol():
    P=lambda r:.040+.010*np.sin(np.clip(r/.165,0,1)*math.pi*.9)-.004*np.clip((r-.15)/.02,0,1)
    def f(u,v):
        q=dobra(u,v,9);return suave_max(suave_max(np.abs(q[1])-(.011+.15*np.clip(q[0]-.09,0,1)),q[2]-.148,.006),.094-q[2],.006)
    pts=[('calota',face(P,.170,[f],esp=.012,mat='calota'))]
    pts.append(('lip',revolve([(.037,.170),(.036,.176),(.030,.179),(.012,.178),(.0,.168),(-.09,.165)],56,['calota','calota','fosco','fosco','fosco'])))
    pts.append(('fundo',revolve([(.004,.0002),(.004,.166)],32,['fosco'])));pts.append(('aro_t',revolve([(.0505,.0002),(.0505,.024),(.047,.027)],32,['calota']*2)))
    pts.append(('pneu',pneu(.292,.180,.176)));return pts
