# Chevette: por ora só o que a versão anterior já tinha (farol claro e a máscara preta das grades de ar pintadas na lataria)
k=kz('tex:farol');PAP[k]='farol_novo';folha.poe('farol',farol_fusca());q=P[k];cx,cz_=.5705,.646;r_=.083
PLANOS['farol_novo']=lambda p,n:('farol',np.stack([(np.abs(p[...,0]+.0115)-cx)/r_*.5+.5,(p[...,2]-cz_)/r_*.5+.5],2))
folha.poe('mascara',Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'imagens','chevette_mascara.png')));UVPROPRIO['pintura']='mascara'
