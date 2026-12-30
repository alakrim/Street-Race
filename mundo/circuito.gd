extends Node3D
const Lote = preload("res://mundo/lote.gd")
const Materiais = preload("res://mundo/materiais.gd")
const LARGURA := 7.3
var pontos := PackedVector3Array()
var tangentes := PackedVector3Array()
var pocas := [[134,3.8],[317,-3.3],[694,3.75]]
var lombadas := [182, 601]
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

func _init():
	for metade in 2:
		trecho(34,0)
		trecho(36,32)
		trecho(18,0)
		trecho(36,-32)
		trecho(91,0)
		trecho(52,90)
		trecho(92,0)
		trecho(40,90)
	n = pontos.size()
	for i in n:
		var h := 10.5*(smoothstep(27,156,i)-smoothstep(322,450,i))
		h -= 4.0*(smoothstep(490,570,i)-smoothstep(645,752,i))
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
func asfalto():
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ruido := FastNoiseLite.new()
	ruido.seed = 11
	ruido.frequency = 0.045
	var colunas := 14
	for i in n+1:
		var terra := smoothstep(486,494,i)*(1.0-smoothstep(551,559,i))
		for j in colunas+1:
			var x := -LARGURA+j*LARGURA*2/colunas
			var faixa_x := absf(absf(x)-3.4)
			var tom := 0.44+0.05*exp(-pow((faixa_x-0.8)/0.35,2))-0.07*exp(-pow(faixa_x/0.4,2))
			tom += ruido.get_noise_2d(x*2.2,i)*0.10
			tom -= 0.10*smoothstep(6.1,7.3,absf(x))
			var cor := Color(tom*1.02,tom,tom*0.98).lerp(Color("a48c70"),terra*0.75)
			st.set_color(cor)
			st.set_normal(Vector3.UP)
			st.set_uv(Vector2(x/6.0,-i/6.0))
			st.add_vertex(ponto(i,x))
	for i in n:
		for j in colunas:
			var a := i*(colunas+1)+j
			for k in [a+colunas+1,a+colunas+2,a+1,a+colunas+1,a+1,a]:
				st.add_index(k)
	st.generate_tangents()
	var m := MeshInstance3D.new()
	m.mesh = st.commit()
	m.material_override = Materiais.textura("asfalto",0.88,1.0)
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)

func remendos():
	var sorte := RandomNumberGenerator.new()
	sorte.seed = 77
	var lote = Lote.new()
	var ferro = Lote.new()
	for k in 46:
		var i := sorte.randi_range(4,n-8)
		var x := sorte.randf_range(-6.2,3.6)
		var larga := sorte.randf_range(0.9,2.4)
		var tom := sorte.randf_range(0.27,0.35)
		for j in sorte.randi_range(1,4):
			faixa(lote,i+j,x,x+larga,0.008,Color(tom,tom,tom*1.02))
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

func construir():
	var via = Lote.new()
	var muro = Lote.new()
	var pintura = Lote.new()
	via.solido = true
	for i in n:
		var piso := Color("656366") if i<490 or i>555 else Color("968372")
		faixa(via,i,-LARGURA,LARGURA,0,piso)
		if i%10<4:
			faixa(pintura,i,-0.085,0.085,0.012,Color("efe5cd"))
		for lado in [-1,1]:
			var x: float = lado*LARGURA
			var y: float = x+lado*3.1
			var a := ponto(i,x)
			var b := ponto(i+1,x)
			var recuo: Vector3 = -direita(i)*lado*0.016
			var recuo_b: Vector3 = -direita(i+1)*lado*0.016
			var altura := Vector3.UP*0.19
			muro.solido = true
			muro.quad(a-Vector3.UP*0.1,b-Vector3.UP*0.1,b+altura*6,a+altura*6,Color("b9b2a5"),Rect2(i*0.25,0.3,0.25,-0.3))
			muro.solido = false
			# A barreira de concreto acompanha a curva em toda a extensão.
			faixa(muro,i,minf(x,y),maxf(x,y),0.19,Color("aa9e8a"))
			faixa(muro,i,minf(x,x+lado*0.43),maxf(x,x+lado*0.43),1.14,Color("d8cbb5"))
			faixa(pintura,i,x*0.899-0.07,x*0.899+0.07,0.015,Color("f7c046"))
			if i%8<4:
				pintura.quad(a+recuo+altura*5,b+recuo_b+altura*5,b+recuo_b+altura*6,a+recuo+altura*6,Color("ffb516"))
		if i in lombadas or i+1 in lombadas:
			for j in range(-7,7,2):
				faixa(pintura,i,j,j+1,0.025,Color("ffc320"))
		if i==0:
			for k in 2:
				for j in range(-14,14):
					var a := ponto(0,j*0.5,0.021)+tangentes[0]*k*0.5
					pintura.quad(a+tangentes[0]*0.5,a+tangentes[0]*0.5+Vector3.RIGHT*0.5,a+Vector3.RIGHT*0.5,a,Color.WHITE if (k+j)%2==0 else Color("262423"))
	# A malha de colisão é a mesma de sempre; o que se vê é o asfalto detalhado.
	via.fechar(self).visible = false
	asfalto()
	remendos()
	agua()
	muro.fechar(self,Materiais.textura("concreto",0.92,0.9))
	pintura.fechar(self,Materiais.liso(0.6),false)

func piso(veiculo, i: int):
	veiculo.atrito = 0.66 if i>490 and i<555 else 1.0
	for poca in pocas:
		if abs(i-poca[0])>5: continue
		var lateral := direita(i).dot(veiculo.position-pontos[i])
		var lado: float = poca[1]-lateral
		if absf(lado)<2.1:
			veiculo.atrito = 0.53
			# Arrasto assimétrico no pneu que entrou na água.
			var forca: Vector3 = -veiculo.linear_velocity*minf(125,veiculo.speed*6)
			veiculo.apply_force(forca,direita(i)*signf(lado)*0.72)
