extends Node3D
const Lote = preload("res://mundo/lote.gd")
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
			muro.quad(a-Vector3.UP*0.1,b-Vector3.UP*0.1,b+altura*6,a+altura*6,Color("b8ad9b"))
			muro.solido = false
			# A barreira de concreto acompanha a curva em toda a extensão.
			faixa(muro,i,minf(x,y),maxf(x,y),0.19,Color("aa9e8a"))
			faixa(muro,i,minf(x,x+lado*0.43),maxf(x,x+lado*0.43),1.14,Color("d8cbb5"))
			faixa(pintura,i,x*0.899-0.07,x*0.899+0.07,0.015,Color("f7c046"))
			if i%8<4:
				muro.quad(a+recuo+altura*5,b+recuo_b+altura*5,b+recuo_b+altura*6,a+recuo+altura*6,Color("ffb516"))
		if i in lombadas or i+1 in lombadas:
			for j in range(-7,7,2):
				faixa(pintura,i,j,j+1,0.025,Color("ffc320"))
		if i==0:
			for k in 2:
				for j in range(-14,14):
					var a := ponto(0,j*0.5,0.021)+tangentes[0]*k*0.5
					pintura.quad(a+tangentes[0]*0.5,a+tangentes[0]*0.5+Vector3.RIGHT*0.5,a+Vector3.RIGHT*0.5,a,Color.WHITE if (k+j)%2==0 else Color("262423"))
	for poca in pocas:
		for j in range(-5,5):
			var raio := sqrt(1.0-pow((j+0.5)/5.0,2))*1.84
			faixa(pintura,poca[0]+j,poca[1]-raio,poca[1]+raio,0.02,Color("79818a") if j%3 else Color("939fad"))
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.albedo_texture = load("res://mundo/asfalto.png")
	mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	via.fechar(self,mat,false)
	muro.fechar(self)
	pintura.fechar(self,null,false)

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
