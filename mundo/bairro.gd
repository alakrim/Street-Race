extends Node3D
const Lote = preload("res://mundo/lote.gd")
const Materiais = preload("res://mundo/materiais.gd")
const FACHADAS = ["c98f6c","d8c9ab","c96f50","b0715a","e3d5b2","86afa9","dba765","b9b9a6","c98c78","d8ad94","e4e0d6","a9bccb"]
const VIDRO = Color("374450")
const CONCRETO = Color("aba598")
const METAL = Color("45413b")
const CREME = Color("e4dbc6")
const MADEIRA = Color("705446")
var rng := RandomNumberGenerator.new()
var l
var letreiros = Lote.new()
var fios = Lote.new()
var p
var pontos_poste := [Vector3.ZERO,Vector3.ZERO]
var mat: StandardMaterial3D
# Um lote por superfície em cada trecho.
var reboco
var concreto
var portas
var janelas
var telhado
var tijolo
var tronco
var folhas

func ambiente(sol):
	var mundo := WorldEnvironment.new()
	var env := Environment.new()
	var ceu := Sky.new()
	var ar := PanoramaSkyMaterial.new()
	ar.panorama = preload("res://mundo/ceu.hdr")
	ceu.sky_material = ar
	env.sky = ceu
	env.background_mode = Environment.BG_SKY
	# O sol da panorâmica fica na mesma direção da luz direta.
	env.sky_rotation = Vector3(0,deg_to_rad(-80),0)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 1.0
	env.ambient_light_sky_contribution = 0.55
	env.ambient_light_color = Color("a9a49c")
	env.background_energy_multiplier = 1.25
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.tonemap_agx_contrast = 1.38
	env.tonemap_exposure = 1.12
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.05
	env.fog_enabled = true
	env.fog_light_color = Color("b9c6d2")
	env.fog_density = 0.0019
	env.fog_sky_affect = 0.0
	mundo.environment = env
	add_child(mundo)
	sol.light_color = Color("fff0dc")
	sol.rotation_degrees = Vector3(-43,64,0)
	sol.light_energy = 1.35
	sol.directional_shadow_max_distance = 73
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sol.shadow_bias = 0.06
	sol.shadow_normal_bias = 2.4

func texto(id: int,x: float,y: float,z: float,w: float,h: float):
	var t: Transform3D = l.origem
	var a := t*Vector3(x-w/2,y+h/2,z)
	var b := t*Vector3(x+w/2,y+h/2,z)
	var d := t*Vector3(x-w/2,y-h/2,z)
	letreiros.quad(a,b,d+b-a,d,Color.WHITE,Rect2(0,id/12.0+0.001,1,1.0/12-0.002))

func predio(i: int,lado: int):
	var andares := rng.randi_range(1,4)
	var h := 3.35*andares+0.6
	var cor := Color(FACHADAS[rng.randi_range(0,FACHADAS.size()-1)])
	# Cada casa recua um pouco diferente da calçada.
	var origem := Transform3D(p.base(i)*Basis(Vector3.UP,-lado*PI/2),p.ponto(i,lado*(11.4+rng.randf()*0.8)))
	var inacabado := andares>1 and rng.randf()<0.16
	for x in [l,concreto,portas]:
		x.sem_fundo = false
	for x in [l,reboco,concreto,portas,janelas,telhado,tijolo]:
		x.origem = origem
		x.desvio = Vector2(i*0.137,lado*0.31)
	reboco.parede = h
	if inacabado:
		# Último andar ainda no tijolo, à espera do reboco.
		reboco.parede = h-3.35
		reboco.caixa(Vector3(0,(h-3.35)/2-1,-3.6),Vector3(9.92,h-3.35+2,7.2),cor)
		tijolo.caixa(Vector3(0,h-1.68,-3.6),Vector3(9.92,3.35,7.2),Color.WHITE)
		for x in [-4.8,-1.6,1.6,4.8]:
			concreto.caixa(Vector3(x,h-1.68,0.0),Vector3(0.24,3.35,0.1),CONCRETO)
	else:
		reboco.caixa(Vector3(0,h/2-1,-3.6),Vector3(9.92,h+2,7.2),cor)
	if andares<=2 and not inacabado and rng.randf()<0.6:
		var e: Vector3 = origem*Vector3(-5.2,h+0.05,0.55)
		var d: Vector3 = origem*Vector3(5.2,h+0.05,0.55)
		var sobe: Vector3 = origem.basis*Vector3(0,1.75,-4.15)
		telhado.quad(e+sobe,d+sobe,d,e,Color.WHITE)
		var fundo: Vector3 = origem.basis*Vector3(0,-1.75,-4.15)
		telhado.quad(d+sobe,e+sobe,e+sobe+fundo,d+sobe+fundo,Color.WHITE)
		for x in [-4.95,4.95]:
			var s: Vector3 = origem*Vector3(x,h-0.1,0.0)
			var f: Vector3 = origem*Vector3(x,h-0.1,-7.2)
			var c: Vector3 = origem*Vector3(x,h+1.7,-3.6)
			reboco.quad(c,c,f,s,cor)
		l.caixa(Vector3(0,h,0.6),Vector3(10.4,0.14,0.13),CREME)
	else:
		concreto.caixa(Vector3(0,h,-3.6),Vector3(10.24,0.28,7.6),CONCRETO)
		concreto.caixa(Vector3(0,h+0.42,-0.05),Vector3(9.96,0.62,0.16),cor.lightened(0.1))
	for x in [l,concreto,portas]:
		x.sem_fundo = true
	reboco.caixa(Vector3(0,0.37,0.05),Vector3(9.96,1.7,0.18),cor.darkened(0.4))
	for a in range(1,andares):
		var y := 3.35*a
		concreto.caixa(Vector3(0,y+0.49,0.11),Vector3(10.09,0.18,0.31),CONCRETO)
		var sacada := rng.randf()<0.22
		if sacada:
			concreto.caixa(Vector3(0,y+1.02,0.48),Vector3(3.1,0.12,0.85),CREME)
			l.caixa(Vector3(0,y+1.98,0.88),Vector3(3.1,0.06,0.06),METAL)
			for k in 11:
				l.caixa(Vector3(-1.5+k*0.3,y+1.52,0.88),Vector3(0.035,0.9,0.035),METAL)
		for j in [-3.18,0,3.18]:
			l.caixa(Vector3(j,y+2,0.03),Vector3(2.0,1.78,0.14),cor.lightened(0.35))
			var o := Vector3(j,y+2,0.108)
			var id := rng.randi_range(0,3)
			janelas.quad(origem*(o+Vector3(-0.9,0.79,0)),origem*(o+Vector3(0.9,0.79,0)),origem*(o+Vector3(0.9,-0.79,0)),origem*(o+Vector3(-0.9,-0.79,0)),Color.WHITE.darkened(rng.randf()*0.22),Rect2(id*0.25+0.001,0,0.248,1))
			concreto.caixa(Vector3(j,y+1.14,0.17),Vector3(2.12,0.10,0.28),CREME)
			if rng.randf()<0.3:
				l.caixa(Vector3(j-0.46,y+0.78,0.42),Vector3(0.84,0.54,0.40),Color("dcdad2"))
				l.caixa(Vector3(j-0.56,y+0.78,0.625),Vector3(0.46,0.46,0.02),Color("4b4d4f"))
	var loja := rng.randf()<0.49 or i == 16
	for j in [-2.32,2.32]:
		l.caixa(Vector3(j,1.47,0.12),Vector3(4.23,2.96,0.2),METAL)
		var porta := Color(["9aa0a0","5d7f8c","7d8b6a","a35a45","c9c5b8"][rng.randi_range(0,4)])
		if rng.randf()<0.2:
			# Porta levantada: balcão, prateleiras e mercadoria na penumbra.
			l.caixa(Vector3(j,1.45,0.23),Vector3(3.9,2.7,0.04),Color("241f1c"))
			portas.caixa(Vector3(j,2.62,0.27),Vector3(3.92,0.36,0.05),porta)
			for y in [1.45,2.0]:
				l.caixa(Vector3(j,y,0.27),Vector3(3.4,0.05,0.05),MADEIRA)
				for k in 8:
					l.caixa(Vector3(j-1.55+k*0.43,y+0.17,0.265),Vector3(0.26,0.29,0.02),Color(FACHADAS[rng.randi_range(0,FACHADAS.size()-1)]).darkened(0.35))
			l.caixa(Vector3(j,0.6,0.35),Vector3(2.6,0.95,0.16),MADEIRA.darkened(0.2))
		else:
			portas.caixa(Vector3(j,1.44,0.235),Vector3(3.92,2.72,0.05),porta)
		l.caixa(Vector3(j,0.14,0.28),Vector3(3.94,0.12,0.06),METAL)
	if loja:
		l.caixa(Vector3(0,3.29,0.42),Vector3(9.1,1.36,0.6),METAL)
		texto(rng.randi_range(0,5),0,3.29,0.731,8.94,1.25)
		l.caixa(Vector3(0,2.73,0.92),Vector3(9.27,0.09,1.12),CREME)
	elif rng.randf()<0.5:
		# Toldo de lona listrado.
		var lona := Color(["b03a2e","2f6b4f","2c5a86","c98a2b"][rng.randi_range(0,3)])
		for k in 14:
			var x := -4.55+k*0.65
			l.quad(origem*Vector3(x,3.15,0.25),origem*Vector3(x+0.65,3.15,0.25),origem*Vector3(x+0.65,2.62,1.5),origem*Vector3(x,2.62,1.5),lona if k%2==0 else CREME)
			l.quad(origem*Vector3(x,2.62,1.5),origem*Vector3(x+0.65,2.62,1.5),origem*Vector3(x+0.65,2.40,1.5),origem*Vector3(x,2.40,1.5),lona if k%2==0 else CREME)
	if andares>2 and rng.randf()<0.5:
		l.fio(Vector3(-3.2,h,-2.6),Vector3(-3.2,h+2.1,-2.6),0.04,METAL)
		for k in 3:
			l.fio(Vector3(-3.6,h+1.5+k*0.25,-2.6),Vector3(-2.8,h+1.5+k*0.25,-2.6),0.025,METAL)
	if rng.randf()<0.36 and andares>2:
		cilindro(l,Vector3(1,h+0.75,-1.9),0.82,1.15,Color("2f6ea5"))
		cilindro(l,Vector3(1,h+1.42,-1.9),0.88,0.18,Color("27588a"))
	for x in [l,concreto,portas]:
		x.sem_fundo = false

func cilindro(lote,c: Vector3,r: float,h: float,cor: Color):
	var t: Transform3D = lote.origem
	for k in 14:
		var u := Vector3.RIGHT.rotated(Vector3.UP,k*TAU/14)*r
		var v := Vector3.RIGHT.rotated(Vector3.UP,(k+1)*TAU/14)*r
		var alto := Vector3.UP*h*0.5
		lote.quad(t*(c+v+alto),t*(c+u+alto),t*(c+u-alto),t*(c+v-alto),cor)
		lote.quad(t*(c+alto*1.25),t*(c+alto*1.25),t*(c+u+alto),t*(c+v+alto),cor.lightened(0.08))

func poste(i: int,lado: int):
	l.origem = Transform3D(p.base(i),p.ponto(i,lado*8.46))
	concreto.origem = l.origem
	concreto.caixa(Vector3(0,4.76,0),Vector3(0.228,10.3,0.232),CONCRETO)
	if i%60==6:
		# Transformador da rede.
		cilindro(l,Vector3(0.34,8.35,0),0.29,0.95,Color("8b8f8d"))
	for y in [7.6,9.5]:
		l.caixa(Vector3(0,y,0),Vector3(2.19,0.14,0.16),MADEIRA)
		for x in [-0.95,0.95]:
			l.caixa(Vector3(x,y+0.12,0),Vector3(0.118,0.24,0.12),METAL)
	l.fio(Vector3(0,6.1,0),Vector3(-lado*2.39,7.13,0),0.097,METAL)
	l.caixa(Vector3(-lado*2.56,7.12,0),Vector3(0.81,0.158,0.36),VIDRO)
	var id := 0 if lado<0 else 1
	var anterior: Vector3 = pontos_poste[id]
	var atual: Vector3 = l.origem.origin
	pontos_poste[id] = atual
	if anterior == Vector3.ZERO:
		return
	for k in 4:
		var offset := Vector3((k%2-0.5)*1.76,[9.63,9.63,7.75,7.75][k],0)
		var a := anterior+offset
		for j in range(1,6):
			var b := anterior.lerp(atual,j/5.0)+offset-Vector3.UP*sin(PI*j/5.0)*(0.57+0.09*k)
			fios.fio(a,b,0.035,Color("28252a"))
			a = b

func arvore(i: int,lado: int):
	var origem := Transform3D(p.base(i),p.ponto(i,lado*9.5))
	tronco.origem = origem
	var h := rng.randf_range(3.4,4.6)
	tronco.fio(Vector3(0,-0.2,0),Vector3(0.1,h*0.75,0),0.34,Color("b5a797"))
	var copa := Vector3(0,h+1.5,0)
	var raio := Vector3(rng.randf_range(2.3,2.9),rng.randf_range(1.7,2.3),rng.randf_range(2.4,3.1))
	for k in 5:
		var d := Vector3(cos(k*TAU/5),0.55,sin(k*TAU/5))
		tronco.fio(Vector3(0.1,h*0.68,0),copa+d*raio*0.55-Vector3.UP*0.5,0.13,Color("a39584"))
	var tom := Color("cfd8b4").lerp(Color("a9bd5e"),rng.randf())
	# Tufos em volta da copa, com a normal apontando para fora dela.
	for k in 46:
		var y := 1.0-2.0*(k+0.5)/46
		var anel := sqrt(1.0-y*y)
		var ang := k*2.39996
		var d := Vector3(cos(ang)*anel,y,sin(ang)*anel)
		var c := copa+d*raio*rng.randf_range(0.62,0.95)
		var b := Basis.from_euler(Vector3(rng.randf_range(-0.9,0.9),rng.randf()*TAU,rng.randf()*TAU))
		var t := rng.randf_range(0.95,1.45)
		var cor := tom.darkened(0.42*(0.5-0.5*y))
		var n := (origem.basis*(d+Vector3.UP*0.35)).normalized()
		for v in [[-1,1],[1,1],[1,-1],[-1,1],[1,-1],[-1,-1]]:
			folhas.st.set_normal(n)
			folhas.st.set_color(cor)
			folhas.st.set_uv(Vector2(v[0],-v[1])*0.5+Vector2(0.5,0.5))
			folhas.st.add_vertex(origem*(c+b*Vector3(v[0],v[1],0)*t))
	folhas.total += 1

func viaduto(i: int):
	l.origem = Transform3D(p.base(i)*Basis(Vector3.UP,0.28),p.ponto(i))
	concreto.origem = l.origem
	for x in [-9.6,9.6]:
		concreto.caixa(Vector3(x,3,0),Vector3(1.55,7.9,5.25),CONCRETO)
		concreto.caixa(Vector3(x,6.27,0),Vector3(3.12,1.1,8.6),CONCRETO)
	for j in range(-4,5,2):
		concreto.caixa(Vector3(0,7,j),Vector3(89.0,1.31,0.89),Color("948e86"))
	concreto.caixa(Vector3(0,7.94,0),Vector3(90,0.87,11),CONCRETO)
	for j in [-5.3,5.3]:
		concreto.caixa(Vector3(0,8.67,j),Vector3(90,0.78,0.41),Color("c2baaa"))
		l.caixa(Vector3(0,9.64,j),Vector3(90,0.08,0.092),METAL)
		for k in range(-41,42,3):
			l.caixa(Vector3(k,9.35,j),Vector3(0.084,0.67,0.09),METAL)
	l.caixa(Vector3(1,7.14,5.58),Vector3(7.5,2.49,0.26),METAL)
	texto(6,1,7.721,5.72,7.31,1.1)
	texto(7,1,6.56,5.72,7.31,1.1)

# Superfícies miúdas se juntam em trechos de 100 m: metade das chamadas de
# desenho por quase nenhum triângulo a mais. O resto fica em trechos de 50 m.
const MIUDAS := ["portas","janelas","telhado","tijolo","tronco"]

func abrir_lotes(bloco: int,superficies: Dictionary,repetir: Dictionary):
	l = Lote.new()
	for nome in superficies:
		if nome in MIUDAS and bloco%100!=0:
			continue
		var lote := Lote.new()
		lote.escala = repetir.get(nome,0.0)
		set(nome,lote)

func fechar_lotes(bloco: int,superficies: Dictionary,sombreiam: Array):
	l.fechar(self,mat).visibility_range_end = 178
	for nome in superficies:
		if nome in MIUDAS and bloco%100==0 and bloco+50<p.n:
			continue
		if get(nome).total>0:
			get(nome).fechar(self,superficies[nome],nome in sombreiam).visibility_range_end = 205 if nome in MIUDAS else 178

func construir(circuito,sol):
	ambiente(sol)
	p = circuito
	rng.seed = 1924
	mat = Materiais.liso()
	var superficies := {
		"reboco": Materiais.parede(),
		"concreto": Materiais.textura("concreto",0.92,0.8),
		"portas": Materiais.textura("porta",0.6,1.0),
		"janelas": Materiais.figura("janelas",0.16),
		"telhado": Materiais.textura("telha",0.9,1.2),
		"tijolo": Materiais.textura("tijolo",0.95,1.0),
		"tronco": Materiais.textura("casca",0.95,1.0),
		"folhas": Materiais.folhagem(),
	}
	var repetir := {"reboco":0.29,"concreto":0.25,"portas":0.42,"telhado":0.36,"tijolo":0.42,"tronco":0.5}
	for bloco in range(0,p.n,50):
		abrir_lotes(bloco,superficies,repetir)
		for i in range(bloco+6,mini(bloco+50,p.n),10):
			for lado in [-1,1]:
				if i%30==6:
					poste(i,lado)
				if rng.randf()<0.24 or (i==16 and lado==1):
					arvore(i,lado)
				if abs(i-36)>6 and abs(i-466)>6:
					predio(i,lado)
		fechar_lotes(bloco,superficies,["reboco","concreto","telhado","tijolo","folhas"])
	l = Lote.new()
	concreto = Lote.new()
	concreto.escala = 0.25
	viaduto(36)
	viaduto(466)
	concreto.fechar(self,superficies.concreto)
	for i in [159,578]:
		l.origem = Transform3D(p.base(i),p.ponto(i,6.83))
		l.caixa(Vector3(0,1.55,0),Vector3(0.10,3.1,0.10),METAL)
		texto(11,0,2.9,0.08,3.6,0.89)
	for i in [215,359,614,758]:
		for t in range(i,i+40,8):
			l.origem = Transform3D(p.base(t),p.ponto(t,-7.12))
			texto(8,0,1.59,0,3.63,0.82)
	l.fechar(self,mat)
	var cidade = Lote.new()
	cidade.escala = 1.0/26
	for k in 360:
		var ang := k*TAU/360
		var r := rng.randf_range(210,308)
		var pos := Vector3(110+r*cos(ang),-9,-101+r*sin(ang))
		# Larguras e alturas variadas, esmaecidas pela névoa do horizonte.
		var altura := rng.randf_range(30,80)+(22.0 if k%11==0 else 0.0)
		cidade.caixa(pos,Vector3(rng.randf_range(9,19),altura,rng.randf_range(9,19)),Color(FACHADAS[k%FACHADAS.size()]).lerp(Color("9fb0c4"),0.62),Basis(Vector3.UP,-ang+rng.randf_range(-0.3,0.3)))
	cidade.fechar(self,Materiais.figura("predios",0.85),false)
	fios.fechar(self,mat,false)
	var placas := StandardMaterial3D.new()
	placas.albedo_texture = load("res://mundo/lojas.png")
	placas.cull_mode = BaseMaterial3D.CULL_DISABLED
	letreiros.fechar(self,placas,false)
