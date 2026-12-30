extends "res://mundo/bairro.gd"

# Ladeira do Farol: bairro histórico fictício à beira-mar, em Pernambuco.
# Sobrados estreitos e coloridos, mureta caiada, coqueiros, igreja no alto,
# bandeirinhas, o farol e o mar a oeste.
const CORES = ["e4a33a","2f7fb5","d8574a","58a58b","efd36b","c9678a","f1ead9","8fb9d9","d9793a","7f9e4f","b84a62","f4e1b0"]
const BRANCO_CAL := Color("f3efe4")
const PEDRA := Color("a99b84")
const NIVEL_MAR := -5.0
var folhagem_coqueiro
var azulejos
var mar_x := 0.0

func ambiente(sol):
	super(sol)
	var env: Environment = get_child(get_child_count()-1).environment
	# Luz de fim de tarde no litoral: mais quente, com brisa azulada ao longe.
	env.sky_rotation = Vector3(0,deg_to_rad(35),0)
	env.fog_light_color = Color("bcd8e0")
	env.fog_density = 0.0014
	env.ambient_light_color = Color("b7a894")
	env.adjustment_saturation = 1.16
	env.tonemap_exposure = 1.0
	env.background_energy_multiplier = 1.1
	sol.light_color = Color("ffe4bc")
	sol.rotation_degrees = Vector3(-38,-58,0)
	sol.light_energy = 1.35

func construir(circuito,sol):
	p = circuito
	ambiente(sol)
	rng.seed = 1537
	mat = Materiais.liso()
	mar_x = 0.0
	for pt in p.pontos:
		mar_x = minf(mar_x,pt.x)
	mar_x -= 24.0
	folhagem_coqueiro = Materiais.liso(0.85)
	folhagem_coqueiro.albedo_texture = load("res://mundo/farol/coqueiro.png")
	folhagem_coqueiro.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	folhagem_coqueiro.alpha_scissor_threshold = 0.4
	folhagem_coqueiro.backlight_enabled = true
	folhagem_coqueiro.backlight = Color("47561f")
	azulejos = Materiais.liso(0.3)
	azulejos.albedo_texture = load("res://mundo/farol/azulejo.png")
	azulejos.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	var superficies := {
		"reboco": Materiais.parede(),
		"concreto": Materiais.textura("concreto",0.92,0.8),
		"telhado": Materiais.textura("telha",0.9,1.2),
		"tronco": Materiais.textura("casca",0.95,1.0),
		"folhas": folhagem_coqueiro,
		"tijolo": azulejos,
	}
	var repetir := {"reboco":0.29,"concreto":0.25,"telhado":0.36,"tronco":0.5,"tijolo":0.9}
	for bloco in range(0,p.n,50):
		l = Lote.new()
		for nome in superficies:
			var lote := Lote.new()
			lote.escala = repetir.get(nome,0.0)
			set(nome,lote)
		for lado in [-1,1]:
			casario(bloco,mini(bloco+50,p.n),lado)
		for i in range(bloco+8,mini(bloco+50,p.n),17):
			if i%2==0:
				poste(i,1 if (i/17)%2 else -1)
		for i in range(bloco+4,mini(bloco+50,p.n),9):
			if orla(i,-1):
				coqueiro(i,-1,rng.randf_range(9.4,11.5))
		l.fechar(self,mat).visibility_range_end = 178
		for nome in superficies:
			if get(nome).total>0:
				get(nome).fechar(self,superficies[nome],nome in ["reboco","concreto","telhado","tijolo","folhas"]).visibility_range_end = 178
	# Marcos que se vê de longe.
	l = Lote.new()
	for nome in superficies:
		var lote := Lote.new()
		lote.escala = repetir.get(nome,0.0)
		set(nome,lote)
	igreja(311,-1)
	farol()
	for i in [290,296,328,334,342]:
		coqueiro(i,-1,rng.randf_range(11.0,15.0))
	for i in range(12,p.n,37):
		if not orla(i,-1):
			bandeirinhas(i)
	for i in [120,520]:
		l.origem = Transform3D(p.base(i),p.ponto(i,p.largura-0.5))
		l.caixa(Vector3(0,1.55,0),Vector3(0.1,3.1,0.1),METAL)
		texto(11,0,2.9,0.08,3.6,0.89)
	# Setas nas quatro curvas fortes.
	for i in [42,330,416,p.n-86]:
		for t in range(i,i+36,9):
			var lado := -1.0
			l.origem = Transform3D(p.base(t),p.ponto(t,lado*(p.largura-0.15)))
			texto(8,0,1.55,0,3.2,0.72)
	l.fechar(self,mat)
	for nome in superficies:
		if get(nome).total>0:
			get(nome).fechar(self,superficies[nome])
	terreno()
	morro()
	fios.fechar(self,mat,false)
	var placas := StandardMaterial3D.new()
	placas.albedo_texture = load("res://mundo/farol/letreiros.png")
	placas.cull_mode = BaseMaterial3D.CULL_DISABLED
	letreiros.fechar(self,placas,false)

# O trecho de oeste, em que um lado da rua dá para o mar.
func orla(i: int,lado: int) -> bool:
	return lado<0 and (i<44 or i>p.n-62)

# Sobrados lado a lado, medidos pela linha das fachadas para não se sobrepor.
func casario(de: int,ate: int,lado: int):
	var i := de
	while i<ate:
		var largo := rng.randf_range(4.6,7.6)
		var andado := 0.0
		var k := i
		var fora: float = p.largura+3.5
		while andado<largo and k<i+14:
			andado += p.ponto(k,lado*fora).distance_to(p.ponto(k+1,lado*fora))
			k += 1
		var meio := (i+k)/2
		var igreja_ali := lado==-1 and absi(meio-311)<19
		if not orla(meio,lado) and not igreja_ali:
			sobrado(meio,lado,minf(andado,8.5),fora+rng.randf()*0.5)
		i = k

func sobrado(i: int,lado: int,w: float,recuo: float):
	var andares := 1 if rng.randf()<0.4 else 2
	var h := 3.5*andares+0.5+rng.randf_range(-0.2,0.5)
	var cor := Color(CORES[rng.randi_range(0,CORES.size()-1)])
	var origem := Transform3D(p.base(i)*Basis(Vector3.UP,-lado*PI/2),p.ponto(i,lado*recuo))
	for x in [l,reboco,concreto,telhado,tijolo]:
		x.origem = origem
		x.desvio = Vector2(i*0.137,lado*0.31)
	var meio := w/2
	var azulejado := rng.randf()<0.14
	reboco.parede = h
	# A base desce bem para não abrir vão nas ladeiras.
	reboco.caixa(Vector3(0,h/2-1.75,-3.0),Vector3(w-0.04,h+3.5,6.0),cor)
	if azulejado:
		tijolo.quad(origem*Vector3(-meio+0.1,h-0.2,0.02),origem*Vector3(meio-0.1,h-0.2,0.02),origem*Vector3(meio-0.1,0.7,0.02),origem*Vector3(-meio+0.1,0.7,0.02),Color.WHITE)
	var moldura := BRANCO_CAL if cor.get_luminance()<0.75 else Color(CORES[rng.randi_range(0,3)])
	var folha_cor := Color(["2e5f8a","7a3b2a","2f6b4f","b33a30","e8e2d2","d8a02f"][rng.randi_range(0,5)])
	concreto.caixa(Vector3(0,0.28,0.06),Vector3(w,0.56,0.12),PEDRA)
	# Cunhais nas quinas e cimalha no alto.
	for x in [-meio+0.11,meio-0.11]:
		l.caixa(Vector3(x,h/2,0.05),Vector3(0.22,h,0.1),moldura)
	l.caixa(Vector3(0,h-0.12,0.11),Vector3(w,0.2,0.22),moldura)
	var vaos := 2 if w<6.0 else 3
	var porta := rng.randi_range(0,vaos-1)
	var loja := rng.randf()<0.2
	for a in andares:
		for k in vaos:
			var x := -meio+w*(k+0.5)/vaos
			var base_y := 0.55 if a==0 else 3.5*a+0.75
			var alto := 2.1
			var larga := 1.12
			if a==0 and k==porta:
				base_y = 0.2
				alto = 2.6
				larga = 1.35 if loja else 1.15
			elif a==0:
				base_y = 0.95
				alto = 1.65
			vao(Vector3(x,base_y,0),larga,alto,moldura,folha_cor,a==0 and k==porta and loja)
		if a>0 and rng.randf()<0.55:
			# Sacada corrida de ferro.
			concreto.caixa(Vector3(0,3.5*a+0.66,0.34),Vector3(w-0.55,0.11,0.62),PEDRA)
			l.caixa(Vector3(0,3.5*a+1.64,0.62),Vector3(w-0.6,0.06,0.06),METAL)
			var barras := int((w-0.6)/0.34)
			for k in barras+1:
				l.caixa(Vector3(-meio+0.3+k*(w-0.6)/barras,3.5*a+1.17,0.62),Vector3(0.03,0.93,0.03),METAL)
	if loja:
		texto(rng.randi_range(0,5),0,3.3,0.14,minf(w-0.7,4.6),0.66)
	# Telhado colonial com beiral, caindo para a rua.
	var e: Vector3 = origem*Vector3(-meio,h+0.04,0.5)
	var d: Vector3 = origem*Vector3(meio,h+0.04,0.5)
	var sobe: Vector3 = origem.basis*Vector3(0,1.55,-3.4)
	var cai: Vector3 = origem.basis*Vector3(0,-1.55,-3.4)
	var barro := Color.WHITE.darkened(rng.randf()*0.25)
	telhado.quad(e+sobe,d+sobe,d,e,barro)
	telhado.quad(d+sobe,e+sobe,e+sobe+cai,d+sobe+cai,barro)
	l.caixa(Vector3(0,h,0.46),Vector3(w,0.07,0.09),moldura)
	for x in [-meio+0.02,meio-0.02]:
		var s: Vector3 = origem*Vector3(x,h,0.0)
		var f: Vector3 = origem*Vector3(x,h,-6.0)
		var c: Vector3 = origem*Vector3(x,h+1.45,-2.9)
		reboco.quad(c,c,f,s,cor)

# Porta ou janela de folhas de madeira, com moldura e verga.
func vao(base: Vector3,w: float,h: float,moldura: Color,folha_cor: Color,aberta: bool):
	var c := base+Vector3(0,h/2,0)
	l.caixa(c+Vector3(0,0,0.04),Vector3(w+0.24,h+0.22,0.08),moldura)
	l.caixa(Vector3(c.x,base.y+h+0.2,0.11),Vector3(w+0.34,0.14,0.14),moldura)
	if aberta:
		l.caixa(c+Vector3(0,0,0.09),Vector3(w,h,0.02),Color("2a211b"))
		for y in [0.34,0.56]:
			l.caixa(Vector3(c.x,base.y+h*y,0.11),Vector3(w*0.85,0.06,0.05),MADEIRA)
		for s in [-1,1]:
			l.caixa(c+Vector3(s*(w*0.5+0.22),0,0.12),Vector3(0.38,h,0.07),folha_cor)
		return
	for s in [-1,1]:
		l.caixa(c+Vector3(s*w*0.25,0,0.095),Vector3(w*0.47,h,0.035),folha_cor)
		# Postigo de vidro na parte de cima.
		l.caixa(c+Vector3(s*w*0.25,h*0.24,0.116),Vector3(w*0.27,h*0.32,0.012),VIDRO)

func coqueiro(i: int,lado: int,afasta: float):
	var pe: Vector3 = p.ponto(i,lado*afasta,-0.4)
	tronco.origem = Transform3D(Basis.IDENTITY,pe)
	var alto := rng.randf_range(5.5,8.5)
	var rumo := rng.randf()*TAU
	var torto := Vector3(cos(rumo),0,sin(rumo))*rng.randf_range(0.5,1.7)
	var antes := Vector3.ZERO
	for k in 5:
		var t := (k+1)/5.0
		var agora := Vector3.UP*alto*t+torto*t*t
		tronco.fio(antes,agora,0.34-0.03*k,Color("c2b49c"))
		antes = agora
	var copa := pe+antes
	for k in 9:
		var a := k*TAU/9+rumo
		var d := Vector3(cos(a),0,sin(a))
		var lado_f := d.cross(Vector3.UP)*0.62
		var comp := rng.randf_range(2.5,3.3)
		var meio := copa+d*comp*0.55+Vector3.UP*(0.75 if k%2 else 0.35)
		var fim := copa+d*comp-Vector3.UP*(0.35 if k%2 else 1.0)
		var cor := Color.WHITE.darkened(rng.randf()*0.25)
		for par in [[copa,meio,0.0,0.5],[meio,fim,0.5,1.0]]:
			folhas.st.set_normal((Vector3.UP+d*0.5).normalized())
			for v in [[par[0]-lado_f,par[2],0.0],[par[1]-lado_f,par[3],0.0],[par[1]+lado_f,par[3],1.0],[par[0]-lado_f,par[2],0.0],[par[1]+lado_f,par[3],1.0],[par[0]+lado_f,par[2],1.0]]:
				folhas.st.set_color(cor)
				folhas.st.set_uv(Vector2(v[1],v[2]))
				folhas.st.add_vertex(v[0])
	folhas.total += 1

func igreja(i: int,lado: int):
	var origem := Transform3D(p.base(i)*Basis(Vector3.UP,-lado*PI/2),p.ponto(i,lado*(p.largura+8.0)))
	for x in [l,reboco,concreto,telhado]:
		x.origem = origem
	var ocre := Color("c8872f")
	reboco.parede = 9.0
	reboco.caixa(Vector3(0,2.6,-6),Vector3(9.5,12.2,10),BRANCO_CAL)
	# Adro de pedra na frente.
	concreto.caixa(Vector3(0,-1.0,1.6),Vector3(18,2.3,4.6),PEDRA)
	for x in [-7.1,7.1]:
		reboco.caixa(Vector3(x,4.5,-2.8),Vector3(4.2,16,4.2),BRANCO_CAL)
		for y in [8.6,12.4]:
			l.caixa(Vector3(x,y,-2.8),Vector3(4.5,0.28,4.5),ocre)
		l.caixa(Vector3(x,10.6,-0.66),Vector3(1.1,2.0,0.08),Color("43372c"))
		var topo: Vector3 = origem*Vector3(x,16.4,-2.8)
		var cantos := [Vector3(-2.2,12.55,-0.6),Vector3(2.2,12.55,-0.6),Vector3(2.2,12.55,-5.0),Vector3(-2.2,12.55,-5.0)]
		for k in 4:
			l.quad(topo,topo,origem*(cantos[(k+1)%4]+Vector3(x,0,0)),origem*(cantos[k]+Vector3(x,0,0)),ocre.darkened(0.12*(k%2)))
		l.caixa(Vector3(x,17.0,-2.8),Vector3(0.09,1.2,0.09),METAL)
		l.caixa(Vector3(x,17.2,-2.8),Vector3(0.6,0.09,0.09),METAL)
	for k in 9:
		# Frontão em degraus curvos.
		var t := k/9.0
		reboco.caixa(Vector3(0,8.9+t*3.4,-1.2),Vector3(9.5*(1-t*t*0.85),0.4,0.45),BRANCO_CAL)
		l.caixa(Vector3(0,9.12+t*3.4,-0.95),Vector3(9.7*(1-t*t*0.85),0.08,0.1),ocre)
	l.caixa(Vector3(0,13.2,-1.1),Vector3(0.14,1.7,0.14),METAL)
	l.caixa(Vector3(0,13.5,-1.1),Vector3(0.85,0.14,0.14),METAL)
	l.caixa(Vector3(0,8.55,-0.92),Vector3(9.8,0.35,0.3),ocre)
	vao(Vector3(0,0.15,-1.0),2.3,3.9,ocre,Color("6b3a22"),false)
	for x in [-2.9,0.0,2.9]:
		vao(Vector3(x,5.2,-1.0),1.15,2.1,ocre,Color("2e5f8a"),false)

func farol():
	var pos: Vector3 = Vector3(mar_x-30.0,NIVEL_MAR,p.pontos[0].z-120.0)
	l.origem = Transform3D(Basis.IDENTITY,pos)
	concreto.origem = l.origem
	concreto.caixa(Vector3(0,1.0,0),Vector3(14,3.0,12),Color("8d7f6a"))
	concreto.caixa(Vector3(2,2.6,-1),Vector3(8,2.0,7),Color("9a8c75"))
	for k in 6:
		cilindro(l,Vector3(0,5.0+k*3.0,0),2.3-k*0.18,3.0,Color("c8362d") if k%2 else BRANCO_CAL)
	cilindro(l,Vector3(0,22.8,0),1.7,0.35,METAL)
	cilindro(l,Vector3(0,23.7,0),0.95,1.5,Color("ffe9a3"))
	cilindro(l,Vector3(0,24.7,0),1.25,0.5,Color("a5261f"))

func bandeirinhas(i: int):
	var x: float = p.largura+2.6
	var a: Vector3 = p.ponto(i,-x,6.6)
	var b: Vector3 = p.ponto(i+2,x,6.6)
	var cores := ["e23d3d","f2c22c","2f8f5b","2d6fc4","e2662e","d456a0"]
	var antes := a
	var quantas := 34
	for k in quantas:
		var t := (k+1.0)/quantas
		var agora := a.lerp(b,t)-Vector3.UP*sin(PI*t)*0.75
		fios.fio(antes,agora,0.02,Color("3b3430"))
		var meio := antes.lerp(agora,0.5)
		var ponta := meio-Vector3.UP*0.42
		fios.quad(antes.lerp(agora,0.15),antes.lerp(agora,0.85),ponta,ponta,Color(cores[(k+i)%cores.size()]))
		antes = agora

# Chão dos dois lados da rua: quintais por dentro, encosta e areia no mar.
func terreno():
	var chao = Lote.new()
	for i in p.n:
		for lado in [-1,1]:
			var x: float = lado*(p.largura+3.1)
			var a: Vector3 = p.ponto(i,x,0.18)
			var b: Vector3 = p.ponto(i+1,x,0.18)
			if orla(i,lado):
				# Muro de arrimo de pedra e faixa de areia.
				var pa := Vector3(a.x-1.0,NIVEL_MAR+0.5,a.z)
				var pb := Vector3(b.x-1.0,NIVEL_MAR+0.5,b.z)
				chao.quad(a,b,pb,pa,Color("8f806a").darkened(0.06*((i/2)%3)))
				chao.quad(pa,pb,Vector3(mar_x,NIVEL_MAR-0.4,b.z),Vector3(mar_x,NIVEL_MAR-0.4,a.z),Color("d9c08f"))
			else:
				var fora: float = 15.0 if lado<0 else 24.0
				var c: Vector3 = p.ponto(i+1,lado*(p.largura+fora),-2.6)
				var d: Vector3 = p.ponto(i,lado*(p.largura+fora),-2.6)
				chao.quad(a,b,c,d,Color("8d8558").darkened(0.08*((i/3)%2)))
	chao.fechar(self,mat,false)
	# O mar vai até o horizonte e passa por baixo do morro.
	var mar := MeshInstance3D.new()
	var plano := PlaneMesh.new()
	plano.size = Vector2(900,900)
	mar.mesh = plano
	mar.position = Vector3(mar_x-440.0,NIVEL_MAR,-90)
	var agua := StandardMaterial3D.new()
	agua.albedo_color = Color("0d5f76")
	agua.roughness = 0.3
	agua.metallic_specular = 0.3
	agua.disable_fog = false
	mar.material_override = agua
	mar.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mar)
	var terra := MeshInstance3D.new()
	var solo := PlaneMesh.new()
	solo.size = Vector2(500,800)
	terra.mesh = solo
	terra.position = Vector3(mar_x+250.0,NIVEL_MAR+0.6,-90)
	var verde := StandardMaterial3D.new()
	verde.albedo_color = Color("6d7a45")
	verde.roughness = 1.0
	terra.material_override = verde
	terra.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(terra)

# Casinhas e copas no morro, do lado de terra.
func morro():
	var cidade = Lote.new()
	var meio := Vector3.ZERO
	for pt in p.pontos:
		meio += pt
	meio /= p.n
	for k in 420:
		var ang := rng.randf()*TAU
		var r := rng.randf_range(150,250)
		var pos := Vector3(meio.x+r*cos(ang),0,meio.z+r*sin(ang))
		if pos.x<mar_x+8:
			continue
		var h := rng.randf_range(7,15)+maxf(0,(r-180)*0.18)
		var base := NIVEL_MAR+h*0.5
		if k%3==0:
			cidade.caixa(Vector3(pos.x,base,pos.z),Vector3(9,h,9),Color("4f6b35").lerp(Color("9fb8c0"),0.35),Basis(Vector3.UP,ang))
		else:
			var cor := Color(CORES[k%CORES.size()]).lerp(Color("bcd8e0"),0.45)
			cidade.caixa(Vector3(pos.x,base,pos.z),Vector3(7,h,6),cor,Basis(Vector3.UP,-ang))
			cidade.caixa(Vector3(pos.x,base+h*0.5+0.5,pos.z),Vector3(7.6,1.1,6.6),Color("b0624a").lerp(Color("bcd8e0"),0.4),Basis(Vector3.UP,-ang))
	cidade.fechar(self,mat,false)
