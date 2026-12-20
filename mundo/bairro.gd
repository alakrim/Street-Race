extends Node3D
const Lote = preload("res://mundo/lote.gd")
const FACHADAS = ["c58867","cbb799","ce6848","ab684f","dfcca7","7baaa5","d79955","aeaf99","ba7964","cd9a81"]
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
var mat := StandardMaterial3D.new()

func ambiente(sol):
	var mundo := WorldEnvironment.new()
	var env := Environment.new()
	var ceu := Sky.new()
	var ar := ProceduralSkyMaterial.new()
	ar.sky_top_color = Color("4a92ce")
	ar.sky_horizon_color = Color("f6e8d2")
	ar.sky_curve = 0.21
	ar.ground_horizon_color = ar.sky_horizon_color
	ar.ground_bottom_color = Color("726559")
	ceu.sky_material = ar
	env.sky = ceu
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("c2d6fc")
	env.ambient_light_energy = 0.41
	env.fog_enabled = true
	env.fog_light_color = Color("f3dac2")
	env.fog_density = 0.0038
	env.fog_sky_affect = 0.07
	mundo.environment = env
	add_child(mundo)
	sol.light_color = Color("ffead1")
	sol.rotation_degrees = Vector3(-43,64,0)
	sol.light_energy = 0.63
	sol.directional_shadow_max_distance = 73
	sol.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sol.shadow_bias = 0.045

func texto(id: int,x: float,y: float,z: float,w: float,h: float):
	var t: Transform3D = l.origem
	var a := t*Vector3(x-w/2,y+h/2,z)
	var b := t*Vector3(x+w/2,y+h/2,z)
	var d := t*Vector3(x-w/2,y-h/2,z)
	letreiros.quad(a,b,d+b-a,d,Color.WHITE,Rect2(0,id/12.0+0.001,1,1.0/12-0.002))

func predio(i: int,lado: int):
	var andares := rng.randi_range(1,4)
	var h := 3.35*andares+0.6
	var cor := Color(FACHADAS[rng.randi_range(0,9)])
	l.origem = Transform3D(p.base(i)*Basis(Vector3.UP,-lado*PI/2),p.ponto(i,lado*11.4))
	l.caixa(Vector3(0,h/2-1,-3.6),Vector3(9.92,h+2,7.2),cor)
	l.caixa(Vector3(0,h,-3.6),Vector3(10.24,0.28,7.6),CONCRETO)
	l.caixa(Vector3(0,0.37,0.05),Vector3(9.96,1.7,0.18),cor.darkened(0.35))
	for a in range(1,andares):
		var y := 3.35*a
		l.caixa(Vector3(0,y+0.49,0.11),Vector3(10.09,0.18,0.31),CONCRETO)
		for j in [-3.18,0,3.18]:
			l.caixa(Vector3(j,y+2,0.04),Vector3(1.94,1.72,0.16),cor.lightened(0.29))
			l.caixa(Vector3(j,y+2,0.136),Vector3(1.76,1.55,0.06),VIDRO)
			l.caixa(Vector3(j,y+2,0.18),Vector3(0.065,1.54,0.05),CREME)
			l.caixa(Vector3(j,y+1.16,0.21),Vector3(2.06,0.128,0.34),CREME)
			if rng.randf()<0.22:
				l.caixa(Vector3(j-0.46,y+1.17,0.44),Vector3(0.93,0.53,0.61),CONCRETO)
	var loja := rng.randf()<0.49 or i == 16
	for j in [-2.32,2.32]:
		l.caixa(Vector3(j,1.47,0.12),Vector3(4.23,2.96,0.2),METAL)
		var porta := Color("80847e") if rng.randf()<0.7 else Color("4c6a73")
		l.caixa(Vector3(j,1.44,0.229),Vector3(3.92,2.72,0.038),porta)
		for k in 9:
			l.caixa(Vector3(j,k*0.28+0.38,0.255),Vector3(3.91,0.036,0.035),porta.darkened(0.29))
	if loja:
		l.caixa(Vector3(0,3.29,0.42),Vector3(9.1,1.36,0.6),METAL)
		texto(rng.randi_range(0,5),0,3.29,0.731,8.94,1.25)
		l.caixa(Vector3(0,2.73,0.92),Vector3(9.27,0.09,1.12),CREME)
	if rng.randf()<0.36:
		l.caixa(Vector3(1,h+0.76,-1.7),Vector3(1.7,1.45,1.7),Color("34648c"))
		l.caixa(Vector3(1,h+1.52,-1.7),Vector3(1.89,0.14,1.89),Color("27465c"))

func poste(i: int,lado: int):
	l.origem = Transform3D(p.base(i),p.ponto(i,lado*8.46))
	l.caixa(Vector3(0,4.76,0),Vector3(0.228,10.3,0.232),CONCRETO)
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
	l.origem = Transform3D(p.base(i),p.ponto(i,lado*9.5))
	var h := rng.randf_range(3.6,6.3)
	l.caixa(Vector3(0,h/2,0),Vector3(0.39,h,0.38),MADEIRA)
	for k in 6:
		var a := Vector3(rng.randf_range(-1.6,1.6),h+rng.randf_range(-0.2,1.6),rng.randf_range(-1.86,1.86))
		l.fio(Vector3.UP*h*0.48,a,0.177,MADEIRA)
		var r := rng.randf_range(1.39,2.33)
		var cor := Color("415e31").lerp(Color("94a545"),rng.randf())
		for j in 7:
			var u := Vector3.RIGHT.rotated(Vector3.UP,j*TAU/7)*r
			var v := Vector3.RIGHT.rotated(Vector3.UP,(j+1)*TAU/7)*r
			var t: Transform3D = l.origem
			l.quad(t*(a+Vector3.UP*r),t*(a+v),t*(a+u),t*(a+u),cor)
			l.quad(t*(a+u),t*(a+v),t*(a-Vector3.UP*r),t*(a-Vector3.UP*r),cor.darkened(0.22))

func viaduto(i: int):
	l.origem = Transform3D(p.base(i)*Basis(Vector3.UP,0.28),p.ponto(i))
	for x in [-9.6,9.6]:
		l.caixa(Vector3(x,3,0),Vector3(1.55,7.9,5.25),CONCRETO)
		l.caixa(Vector3(x,6.27,0),Vector3(3.12,1.1,8.6),CONCRETO)
	for j in range(-4,5,2):
		l.caixa(Vector3(0,7,j),Vector3(89.0,1.31,0.89),Color("948e86"))
	l.caixa(Vector3(0,7.94,0),Vector3(90,0.87,11),CONCRETO)
	for j in [-5.3,5.3]:
		l.caixa(Vector3(0,8.67,j),Vector3(90,0.78,0.41),Color("c2baaa"))
		l.caixa(Vector3(0,9.64,j),Vector3(90,0.08,0.092),METAL)
		for k in range(-41,42,3):
			l.caixa(Vector3(k,9.35,j),Vector3(0.084,0.67,0.09),METAL)
	l.caixa(Vector3(1,7.14,5.58),Vector3(7.5,2.49,0.26),METAL)
	texto(6,1,7.721,5.72,7.31,1.1)
	texto(7,1,6.56,5.72,7.31,1.1)

func construir(circuito,sol):
	ambiente(sol)
	p = circuito
	rng.seed = 1924
	mat.vertex_color_use_as_albedo = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	for bloco in range(0,p.n,50):
		l = Lote.new()
		for i in range(bloco+6,mini(bloco+50,p.n),10):
			for lado in [-1,1]:
				if i%30==6:
					poste(i,lado)
				if rng.randf()<0.24 or (i==16 and lado==1):
					arvore(i,lado)
				if abs(i-36)>6 and abs(i-466)>6:
					predio(i,lado)
		l.fechar(self,mat).visibility_range_end = 178
	l = Lote.new()
	viaduto(36)
	viaduto(466)
	for i in [159,578]:
		l.origem = Transform3D(p.base(i),p.ponto(i,6.83))
		l.caixa(Vector3(0,1.55,0),Vector3(0.10,3.1,0.10),METAL)
		texto(11,0,2.9,0.08,3.6,0.89)
	for i in [215,359,614,758]:
		for t in range(i,i+40,8):
			l.origem = Transform3D(p.base(t),p.ponto(t,-7.12))
			texto(8,0,1.59,0,3.63,0.82)
	l.origem = Transform3D.IDENTITY
	for k in 360:
		var ang := k*TAU/360
		var r := rng.randf_range(210,308)
		var pos := Vector3(110+r*cos(ang),-9,-101+r*sin(ang))
		var altura := rng.randf_range(42,94)
		l.caixa(pos,Vector3(16,altura,16),Color(FACHADAS[k%10]))
	l.fechar(self,mat)
	fios.fechar(self,mat,false)
	var placas := StandardMaterial3D.new()
	placas.albedo_texture = preload("res://mundo/lojas.png")
	placas.cull_mode = BaseMaterial3D.CULL_DISABLED
	letreiros.fechar(self,placas,false)
