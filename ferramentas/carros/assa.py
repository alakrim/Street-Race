# desenha a lente a partir do miolo do próprio farol: monta as peças internas, ilumina e fotografa de frente para a lente
# assa.py NOME  ->  assado/NOME_<lampada>.png e .json (centro, eixos e tamanho do quadro)
import bpy,sys,os,json,math,numpy as np
from mathutils import Vector
from PIL import Image
A=os.path.dirname(os.path.abspath(__file__));NOME=sys.argv[-1];d=np.load(f'bruto_{NOME}.npz');P,N,m,o,r=d['P'],d['N'],d['m'],d['o'],d['r'];K=P.mean(1);os.makedirs('assado',exist_ok=True)
CR=((.86,.87,.88),1,.10);tem=lambda a,*k:np.any([np.char.find(a,x)>=0 for x in k],0)
if NOME=='palio':
    L=[('farol',(m=='vidro.001'),(.50,.86,.10),[(tem(o,'8_Material.002','25_Material.002'),CR),(m=='Material.001',((.9,.9,.88),0,.3)),(m=='Material.010',((.95,.42,.05),0,.2))],300)]
if NOME=='hilux':
    f=K[:,1]>1.9
    L=[('farol',(m=='vpc_v1_006_03')&f&(K[:,2]>.80),(.45,.88,.12),[((m=='vpc_v1_006_18')&f,CR),((m=='vpc_v1_006_19')&f,((.80,.82,.84),1,.14)),((m=='vpc_v1_006_10')&f,((.55,.56,.57),1,.2)),((m=='vpc_v1_006_12')&f,((.95,.40,.04),0,.2)),((m=='vpc_v1_006_08')&f,((.10,.10,.105),0,.35)),((m=='vpc_v1_006_07')&f,((.05,.05,.05),0,.5))],340),
       ('neblina',(m=='vpc_v1_006_03')&f&(K[:,2]<.80),(.10,.98,.06),[((m=='vpc_v1_006_18')&f,CR),((m=='vpc_v1_006_19')&f,CR),((m=='vpc_v1_006_08')&f,((.6,.6,.6),1,.2))],110),
       ('lanterna',(m=='vpc_v1_006_09'),(.30,-.94,.05),[((m=='vpc_v1_006_09'),((.62,.012,.018),0,.12)),((m=='vpc_v1_006_10')&~f,((.9,.9,.9),1,.2)),((m=='vpc_v1_006_12')&~f,((.95,.40,.04),0,.2))],170)]
if NOME=='golf':
    L=[('farol',(m=='GlassHeadlight')&(o=='Headlight_glass.011_GlassHeadlight_0'),(.42,.90,.06),[((m==a)&(K[:,1]>1.4)&tem(o,'Headlight_inner'),b) for a,b in(('Chrome',CR),('Mirror',CR),('ChromeAmber',((.92,.78,.66),1,.15)),('Glass',((.80,.82,.84),1,.05)))],320),
       ('lanterna',tem(o,'TailLightInner')&(m=='GlassTaillight'),(.45,-.89,.05),[(m==a,b) for a,b in(('TaillightInside',((.55,.01,.015),0,.2)),('TaillightRedDeep',((.30,.01,.01),0,.2)),('TaillightAmber',((.75,.30,.02),0,.2)),('RedStripes',((.7,.02,.02),0,.3)))],190)]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;nt=w.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');cr=nt.nodes.new('ShaderNodeValToRGB');mp=nt.nodes.new('ShaderNodeMath');mp.operation='MULTIPLY_ADD';mp.inputs[1].default_value=.5;mp.inputs[2].default_value=.5
nt.links.new(tc.outputs['Generated'],sp.inputs[0]);nt.links.new(sp.outputs[2],mp.inputs[0]);nt.links.new(mp.outputs[0],cr.inputs[0]);e=cr.color_ramp;e.elements[0].position=0;e.elements[0].color=(.12,.12,.12,1);e.elements[1].position=1;e.elements[1].color=(.7,.8,.9,1)
for p_,k_ in((.47,(.22,.22,.22,1)),(.50,(.05,.05,.055,1)),(.53,(.95,.95,.95,1)),(.62,(1.5,1.5,1.5,1)),(.75,(.8,.86,.95,1))): x=e.elements.new(p_);x.color=k_
nt.links.new(cr.outputs[0],nt.nodes['Background'].inputs[0])
sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.max_bounces=6;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.view_settings.view_transform='Standard';sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.clip_start=.01
for nome,lente,dr,pecas,px in L:
    obs=[];q=P[lente&(K[:,0]>0)].reshape(-1,3);f=Vector(dr).normalized();up=Vector((0,0,1));u=(up-f*up.dot(f)).normalized();rg=u.cross(f).normalized();F,U,R=map(np.array,(f,u,rg))
    a=q@R;b=q@U;c0=(q.max(0)+q.min(0))/2;ca,cb=(a.max()+a.min())/2,(b.max()+b.min())/2;W_,H_=np.ptp(a)*1.01,np.ptp(b)*1.01;C=R*ca+U*cb+F*(c0@F)
    for k,(co,me_,ru) in pecas:
        k=k&(K[:,0]>0)&(np.abs((K-C)@R)<W_)&(np.abs((K-C)@U)<H_);T=P[k];Nk=N[k]
        if not k.any(): print('vazio',nome);continue
        ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)>1e-9;T,Nk=T[ar],Nk[ar];Nk=Nk/(np.linalg.norm(Nk,axis=2,keepdims=True)+1e-9)
        me=bpy.data.meshes.new('x');me.from_pydata(T.reshape(-1,3).tolist(),[],np.arange(len(T)*3).reshape(-1,3).tolist());me.shade_smooth();me.normals_split_custom_set(Nk.reshape(-1,3).tolist());ob=bpy.data.objects.new('x',me);sc.collection.objects.link(ob);mt=bpy.data.materials.new('x');mt.use_nodes=True;s=mt.node_tree.nodes['Principled BSDF'];s.inputs['Base Color'].default_value=(*co,1);s.inputs['Metallic'].default_value=me_;s.inputs['Roughness'].default_value=ru;me.materials.append(mt);obs.append(ob)
    cam.location=Vector(C+F*1.5);cam.rotation_euler=(-f).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=max(W_,H_);k=2;sc.render.resolution_x=px*k;sc.render.resolution_y=max(2,int(round(px*k*H_/W_)));sc.render.filepath=f'{A}/assado/{NOME}_{nome}.png';bpy.ops.render.render(write_still=True)
    json.dump({'c':C.tolist(),'r':R.tolist(),'u':U.tolist(),'w':W_,'h':H_,'px':[px,int(round(px*H_/W_))]},open(f'assado/{NOME}_{nome}.json','w'));print(nome,W_.round(3),H_.round(3),flush=True)
    for ob in obs: bpy.data.objects.remove(ob)
