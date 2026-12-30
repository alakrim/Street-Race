import bpy,bmesh,sys,os,math,json,numpy as np
from mathutils import Vector,Matrix
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
def abre(src):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=src)
def no_tex(m,ent):
    b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'] if m and m.node_tree else []
    if not b: return None,(.5,.5,.5,1)
    s=b[0].inputs[ent];v=s.default_value;v=tuple(v) if hasattr(v,'__len__') else (v,)*4
    pil=[l.from_node for l in s.links];
    while pil:
        n=pil.pop()
        if n.type=='TEX_IMAGE': return n.image,v
        for i in n.inputs: pil+=[l.from_node for l in i.links]
    return None,v
CACHE={}
def pix(im):
    if im.name not in CACHE:
        w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);CACHE[im.name]=a.reshape(h,w,4)
    return CACHE[im.name]
def amostra(im,uv):
    a=pix(im);h,w=a.shape[:2];return a[(np.mod(uv[:,1],1)*h).astype(int)%h,(np.mod(uv[:,0],1)*w).astype(int)%w]
def lin(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
class Tri:
    """tudo num só lote: vértices, normais e uv por canto, cor/metal/rugosidade amostrados por face"""
    pass
def junta(T0):
    P=[];N=[];U=[];MA=[];OB=[];C=[];CC=[];ORM=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH': continue
        me=o.data;me.calc_loop_triangles();n=len(me.loop_triangles)
        if not n: continue
        lt=np.empty(n*3,int);me.loop_triangles.foreach_get('loops',lt);vt=np.empty(n*3,int);me.loop_triangles.foreach_get('vertices',vt);mi=np.empty(n,int);me.loop_triangles.foreach_get('material_index',mi)
        co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
        no=np.empty(len(me.loops)*3);me.corner_normals.foreach_get('vector',no);no=no.reshape(-1,3)
        W=np.array(T0@o.matrix_world);R=np.linalg.inv(W[:3,:3]).T
        p=(co[vt]@W[:3,:3].T+W[:3,3]).reshape(-1,3,3);q=no[lt]@R.T;q/=np.linalg.norm(q,axis=1)[:,None]+1e-12;q=q.reshape(-1,3,3)
        if np.linalg.det(W[:3,:3])<0: p=p[:,::-1];q=q[:,::-1]
        uv=np.zeros((len(me.loops),2))
        if me.uv_layers: a=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',a);uv=a.reshape(-1,2)
        u=uv[lt].reshape(-1,3,2)
        c=np.zeros((n,4));cc=np.zeros((n,3,4));orm=np.zeros((n,2));mn=np.array([m.name if m else '-' for m in me.materials] or ['-'],object)[mi]
        for k,m in enumerate(me.materials):
            s=mi==k
            if not s.any(): continue
            im,v=no_tex(m,'Base Color');uc=u[s].mean(1)
            if im:
                c[s]=amostra(im,uc);cc[s]=amostra(im,(u[s]*.96+uc[:,None]*.04).reshape(-1,2)).reshape(-1,3,4)
            else:
                g=np.array(v);g[:3]=np.where(g[:3]<=.0031308,g[:3]*12.92,1.055*np.maximum(g[:3],0)**(1/2.4)-.055);c[s]=g;cc[s]=g
            im,v=no_tex(m,'Metallic');orm[s,0]=amostra(im,uc)[:,2] if im else v[0]
            im,v=no_tex(m,'Roughness');orm[s,1]=amostra(im,uc)[:,1] if im else v[0]
        P.append(p);N.append(q);U.append(u);MA.append(mn);OB.append(np.array([o.name]*n,object));C.append(c);CC.append(cc);ORM.append(orm)
    t=Tri();t.p,t.n,t.u,t.m,t.o,t.c,t.cc,t.orm=[np.concatenate(x) for x in(P,N,U,MA,OB,C,CC,ORM)];t.k=t.p.mean(1);return t
