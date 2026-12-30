extends Node3D
const Lote = preload("res://mundo/lote.gd")
const Materiais = preload("res://mundo/materiais.gd")
const Mapas = preload("res://mundo/mapas.gd")
var mapa: Dictionary
var id := ""
var largura := 7.3
var pontos := PackedVector3Array()
var tangentes := PackedVector3Array()
var pocas: Array = []
var lombadas: Array = []
var n := 0
var cursor := Vector3.ZERO
var rumo := 0.0

func trecho(metros: int, graus: float):
	var delta := deg_to_rad(graus)/metros
	for i in metros:
		pontos.append(cursor)
		tangentes.append(Vector3.FORWARD.rotated(Vector3.UP,-rumo))
		cursor += Vector3.FORWARD.rotated(Vector3.UP,-rumo-delta*0.5)
		rumo += delta

func _init(qual := Mapas.PADRAO):
	definir(qual)

# Monta o traçado do mapa escolhido. Só vale antes de construir a cena.
func definir(qual):
	id = Mapas.valido(qual)
	mapa = Mapas.dados(id)
	largura = mapa.largura
	lombadas = mapa.lombadas
	pocas = mapa.pocas
	pontos = PackedVector3Array()
	tangentes = PackedVector3Array()
	cursor = Vector3.ZERO
	rumo = 0.0
	for metade in 2:
		for t in mapa.trechos:
			trecho(t[0],t[1])
	n = pontos.size()
	for i in n:
		var h := 0.0
		for m in mapa.morros:
			h += m[0]*(smoothstep(m[1],m[2],i)-smoothstep(m[3],m[4],i))
		for pos in lombadas:
			h += 0.115*maxf(0,1-pow((i-pos)/1.8,2))
		pontos[i].y = h

func direita(i: int) -> Vector3:
	return tangentes[posmod(i,n)].cross(Vector3.UP)

func ponto(i: int,x := 0.0,h := 0.0) -> Vector3:
	return pontos[posmod(i,n)]+direita(i)*x+Vector3.UP*h

func base(i: int) -> Basis:
	return Basis(direita(i),Vector3.UP,-tangentes[posmod(i,n)])

func proximo(p: Vector3,i: int) -> int:
	var dist := INF
	var melhor := i
	for k in range(i-6,i+7):
		var d := p.distance_squared_to(pontos[posmod(k,n)])
		if d < dist:
			dist = d
			melhor = k
	return posmod(melhor,n)

func faixa(l,i,x1,x2,h,cor):
	l.quad(ponto(i+1,x1,h),ponto(i+1,x2,h),ponto(i,x2,h),ponto(i,x1,h),cor,Rect2(x1/6.0,-(i+1)/6.0,(x2-x1)/6.0,1.0/6))

# Asfalto visível: a trilha dos pneus gasta, óleo no meio da faixa e remendos.
# Só um trecho por vez, para o motor descartar o que ficou para trás.
func asfalto(de: int,ate: int):
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ruido := FastNoiseLite.new()
	ruido.seed = 11
	ruido.frequency = 0.045
	var colunas := 14
	var pedra: bool = mapa.piso=="pedra"
	var zona: Array = mapa.terra
	for i in range(de,ate+1):
		var terra := 0.0
		if not zona.is_empty():
			terra = smoothstep(zona[0]-4,zona[0]+4,i)*(1.0-smoothstep(zona[1]-4,zona[1]+4,i))
		for j in colunas+1:
			var x := -largura+j*largura*2/colunas
			var faixa_x := absf(absf(x)-3.4)
			var tom := 0.44+0.05*exp(-pow((faixa_x-0.8)/0.35,2))-0.07*exp(-pow(faixa_x/0.4,2))
			tom += ruido.get_noise_2d(x*2.2,i)*0.10
			tom -= 0.10*smoothstep(largura-1.2,largura,absf(x))
			var cor := Color(tom*1.02,tom,tom*0.98).lerp(Color("a48c70"),terra*0.75)
			if pedra:
				# Calçamento claro, com a trilha dos pneus polida.
				cor = Color(tom*1.52,tom*1.40,tom*1.27).clamp()
			st.set_color(cor)
			st.set_normal(Vector3.UP)
			st.set_uv(Vector2(x/6.0,-i/6.0))
			st.add_vertex(ponto(i,x))
	for i in ate-de:
		for j in colunas:
			var a := i*(colunas+1)+j
			for k in [a+colunas+1,a+colunas+2,a+1,a+colunas+1,a+1,a]:
				st.add_index(k)
	st.generate_tangents()
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	if pedra:
		var mat := Materiais.textura_de("res://mundo/farol/pedra",0.8,1.3)
		mat.uv1_scale = Vector3(2.4,2.4,1)
		m.material_override = mat
	else:
		m.material_override = Materiais.textura("asfalto",0.88,1.0)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)

func remendos():
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 77
	var lote = Lote.new()
	var ferro = Lote.new()
	for k in (34 if mapa.piso=="asfalto" else 0):
		var i := sorte.randi_range(4,n-8)
		var x := sorte.randf_range(1.1-largura,largura-3.7)
		var larga := sorte.randf_range(0.9,2.4)
		var tom := sorte.randf_range(0.37,0.42)
		var torto := 0.0
		for j in sorte.randi_range(2,5):
			var novo := sorte.randf_range(-0.14,0.14)
			lote.quad(ponto(i+j+1,x+novo,0.008),ponto(i+j+1,x+larga+novo*0.6,0.008),ponto(i+j,x+larga+torto*0.6,0.008),ponto(i+j,x+torto,0.008),
				Color(tom,tom,tom*1.01),Rect2(x/6.0,-(i+j+1)/6.0,larga/6.0,1.0/6))
			torto = novo
	for k in 18:
		# Tampas de bueiro.
		var i := sorte.randi_range(4,n-8)
		var c := ponto(i,sorte.randf_range(-5.5,5.5),0.014)
		var b := base(i)
		for j in 16:
			var u := b*Vector3.RIGHT.rotated(Vector3.UP,j*TAU/16)*0.31
			var v := b*Vector3.RIGHT.rotated(Vector3.UP,(j+1)*TAU/16)*0.31
			ferro.quad(c,c,c+u,c+v,Color("3a3836") if j%2 else Color("454240"))
	lote.fechar(self,Materiais.textura("asfalto",0.8,0.0),false)
	ferro.fechar(self,Materiais.liso(0.45),false)

func agua():
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for poca in pocas:
		var b := base(poca[0])
		var i0: int = poca[0]
		for j in 28:
			var pts := []
			for q in [j,j+1]:
				var ang: float = q*TAU/28
				var r := 1.0+0.10*sin(ang*3+i0)+0.07*sin(ang*5)
				for f in [0.8,1.0]:
					var z: float = sin(ang)*4.9*r*f
					var i := i0+floori(z)
					pts.append(ponto(i,poca[1]+cos(ang)*1.8*r*f,0.02).lerp(ponto(i+1,poca[1]+cos(ang)*1.8*r*f,0.02),z-floorf(z)))
			var centro := ponto(i0,poca[1],0.02)
			for v in [[centro,0.86],[pts[2],0.86],[pts[0],0.86],[pts[0],0.86],[pts[2],0.86],[pts[3],0.0],[pts[0],0.86],[pts[3],0.0],[pts[1],0.0]]:
				st.set_color(Color(0.09,0.09,0.09,v[1]))
				st.set_normal(Vector3.UP)
				st.add_vertex(v[0])
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.material_override = Materiais.agua()
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)

const TRECHO := 160

func construir():
	var via = Lote.new()
	var colisor = Lote.new()
	var muro
	var sombra
	var pintura
	via.solido = true
	for i in n:
		if i%TRECHO==0:
			muro = Lote.new()
			sombra = Lote.new()
			pintura = Lote.new()
		var piso := Color("656366")
		faixa(via,i,-largura,largura,0,piso)
		if i%10<4 and mapa.piso=="asfalto":
			faixa(pintura,i,-0.085,0.085,0.012,Color("efe5cd"))
		for lado in [-1,1]:
			barreira(muro,colisor,sombra,pintura,i,lado)
		if i in lombadas or i+1 in lombadas:
			for j in range(-7,7,2):
				faixa(pintura,i,j,j+1,0.025,Color("ffc320"))
		if i%TRECHO==TRECHO-1 or i==n-1:
			sombra.fechar(self,null).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			muro.fechar(self,Materiais.textura("reboco" if caiado() else "concreto",0.92,0.7),false)
			pintura.fechar(self,Materiais.liso(0.6),false)
			asfalto(i-i%TRECHO,i+1)
	# A malha de colisão é a mesma de sempre; o que se vê é o asfalto detalhado.
	via.fechar(self).visible = false
	remendos()
	agua()
	# A barreira se vê de um jeito e bate de outro. A sombra sai de uma lâmina
	# dentro do concreto, para a face visível não se sombrear com serrilhado.
	colisor.fechar(self).visible = false

# Perfil de barreira de rua: distância para fora da pista, altura e tom.
const PERFIL := [[0.0,-0.1,0.66],[0.0,0.09,0.80],[0.08,0.30,0.98],[0.17,0.98,1.06],[0.22,1.13,1.0],[0.42,1.13,0.82],[0.47,0.19,0.82]]

func barreira(muro,colisor,sombra,pintura,i: int,lado: int):
	var x: float = lado*largura
	var y: float = x+lado*3.1
	var a := ponto(i,x)
	var b := ponto(i+1,x)
	colisor.solido = true
	colisor.quad(a-Vector3.UP*0.1,b-Vector3.UP*0.1,b+Vector3.UP*1.14,a+Vector3.UP*1.14,Color.WHITE)
	# Módulos de três metros, cada um de um concreto um pouco diferente.
	var tom := 0.93+0.07*absf(sin((i/3)*7.3+lado))
	var cor := Color(0.70,0.68,0.64)*tom
	var folga := 0.035 if i%3==0 else 0.0
	if caiado():
		# Mureta caiada, com capa de pedra.
		cor = Color(0.78,0.74,0.66)*(0.96+0.04*tom)
		folga = 0.0
	for k in PERFIL.size()-1:
		var p: Array = PERFIL[k]
		var q: Array = PERFIL[k+1]
		var c := cor*float(q[2])
		c.a = 1.0
		if caiado() and k>=3:
			c = Color("a79a86")*float(q[2])
			c.a = 1.0
		muro.quad((ponto(i,x+lado*p[0],p[1])).lerp(ponto(i+1,x+lado*p[0],p[1]),folga),ponto(i+1,x+lado*p[0],p[1]),
			ponto(i+1,x+lado*q[0],q[1]),(ponto(i,x+lado*q[0],q[1])).lerp(ponto(i+1,x+lado*q[0],q[1]),folga),c,Rect2(i*0.25,p[1]*0.25,0.25,(q[1]-p[1])*0.25))
	sombra.quad(ponto(i,x+lado*0.3,-0.1),ponto(i+1,x+lado*0.3,-0.1),ponto(i+1,x+lado*0.3,0.95),ponto(i,x+lado*0.3,0.95),Color.WHITE)
	# Sarjeta junto à barreira e calçada atrás dela.
	faixa(muro,i,minf(x,x-lado*0.34),maxf(x,x-lado*0.34),0.004,Color("8a857b"))
	faixa(muro,i,minf(x+lado*0.43,y),maxf(x+lado*0.43,y),0.19,Color("9c9283") if (i/2)%3 else Color("938a7c"))
	# Linha de bordo branca, gasta.
	if mapa.piso=="asfalto":
		faixa(pintura,i,x*0.899-0.06,x*0.899+0.06,0.015,Color("cfccc2") if (i*7)%11 else Color("aaa79e"))
	# Refletivos a cada oito metros.
	if i%8==0:
		var dentro: Vector3 = -direita(i)*lado*0.012
		pintura.quad(ponto(i,x+lado*0.13,0.70)+dentro,ponto(i,x+lado*0.13,0.70).lerp(ponto(i+1,x+lado*0.13,0.70),0.3)+dentro,
			ponto(i,x+lado*0.15,0.84).lerp(ponto(i+1,x+lado*0.15,0.84),0.3)+dentro,ponto(i,x+lado*0.15,0.84)+dentro,Color("e8a21c"))

func caiado() -> bool:
	return mapa.piso=="pedra"

func piso(veiculo, i: int):
	var zona: Array = mapa.terra
	veiculo.atrito = 0.66 if not zona.is_empty() and i>zona[0] and i<zona[1] else mapa.aderencia
	for poca in pocas:
		if abs(i-poca[0])>5: continue
		var lateral := direita(i).dot(veiculo.position-pontos[i])
		var lado: float = poca[1]-lateral
		if absf(lado)<2.1:
			veiculo.atrito = 0.53
			# Arrasto assimétrico no pneu que entrou na água.
			var forca: Vector3 = -veiculo.linear_velocity*minf(125,veiculo.speed*6)
			veiculo.apply_force(forca,direita(i)*signf(lado)*0.72)
