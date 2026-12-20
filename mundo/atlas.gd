extends Node3D
const Lote = preload("res://mundo/lote.gd")
const PRETO = Color("151920")
const BORRACHA = Color("292b30")
const PRATA = Color("bdc3c4")
var luzes: MeshInstance3D
var farol := StandardMaterial3D.new()
var lataria := Color("ea4a1f")
var l = Lote.new()

# Anéis transversais com cantos chanfrados, traseira em +Z.
func anel(y,x,tr,fr,c):
	return [
		Vector3(-x+c,y,tr),Vector3(x-c,y,tr),Vector3(x,y,tr-c),
		Vector3(x,y,-fr+c),Vector3(x-c,y,-fr),Vector3(-x+c,y,-fr),
		Vector3(-x,y,-fr+c),Vector3(-x,y,tr-c)]

func unir(a,b,cor):
	for i in 8:
		var j := (i+1)%8
		l.quad(b[i],b[j],a[j],a[i],cor)

func tampa(a,cor):
	l.quad(a[5],a[4],a[1],a[0],cor)
	l.quad(a[6],a[5],a[0],a[7],cor)
	l.quad(a[4],a[3],a[2],a[1],cor)

func aro(p: Vector3, r: float,largura: float,cor: Color,externo: Color,lote, eixo := Vector3.RIGHT):
	var z := eixo*largura*0.5
	for i in 24:
		var a := Vector3.UP.rotated(eixo,i*TAU/24)*r
		var b := Vector3.UP.rotated(eixo,(i+1)*TAU/24)*r
		lote.quad(p+a+z,p+b+z,p+b-z,p+a-z,cor)
		for j in [-1,1]:
			var q: Vector3 = p+z*j
			if j==1:
				lote.quad(q,q+b,q+a,q+a,externo)
			else:
				lote.quad(q,q+a,q+b,q+b,externo)

func montar(carro,cor := Color("ec4921")):
	lataria = cor
	var a = anel(0.17,0.784,1.87,1.88,0.18)
	for spec in [[0.24,0.833,1.98,1.95,0.16,PRETO],[0.44,0.862,1.99,1.98,0.16,lataria.darkened(0.12)],[0.48,0.866,1.98,1.97,0.16,BORRACHA],[0.56,0.864,1.963,1.96,0.16,PRETO],[0.60,0.853,1.92,1.935,0.14,lataria],[0.84,0.863,1.895,1.86,0.14,lataria],[0.91,0.836,1.873,1.8,0.14,lataria.lightened(0.08)]]:
		var b = anel(spec[0],spec[1],spec[2],spec[3],spec[4])
		unir(a,b,spec[5])
		a = b
	tampa(a,lataria)
	a = anel(0.906,0.81,1.826,1.02,0.13)
	var b = anel(0.956,0.803,1.804,0.97,0.12)
	unir(a,b,PRETO)
	a = anel(1.364,0.692,1.57,0.304,0.108)
	unir(b,a,Color("263744"))
	b = anel(1.413,0.677,1.551,0.266,0.112)
	unir(a,b,PRETO)
	a = anel(1.455,0.63,1.48,0.22,0.09)
	unir(b,a,lataria)
	tampa(a,lataria)
	# Reflexo no vidro e colunas.
	for i in 12:
		var t := i/12.0
		var t2 := (i+1)/12.0
		var baixo := Vector3(0,0.971,1.801).lerp(Vector3(0,1.35,1.584),t)
		var alto := Vector3(0,0.971,1.801).lerp(Vector3(0,1.35,1.584),t2)
		var largura := Vector3.RIGHT*lerpf(0.636,0.543,t)
		l.quad(alto-largura,alto+largura,baixo+largura,baixo-largura,Color("15212d").lerp(Color("7295a9"),t*0.84))
	for j in [-1,1]:
		var lado: float = j
		for z in [-0.86,0.24,1.59]:
			var topo: float = -0.18 if z<0 else z*0.87
			l.fio(Vector3(0.76*lado,0.919,z),Vector3(0.65*lado,1.388,topo),0.125 if z>1 else 0.091,lataria if z!=0.24 else PRETO)
		l.fio(Vector3(0.671*lado,0.91,1.805),Vector3(0.58*lado,1.415,1.529),0.106,lataria)
		l.caixa(Vector3(0.902*lado,0.966,-0.739),Vector3(0.224,0.119,0.169),PRETO)
		l.caixa(Vector3(0.915*lado,0.968,-0.651),Vector3(0.158,0.082,0.01),Color("8da5a9"))
		l.caixa(Vector3(0.864*lado,0.796,0.064),Vector3(0.025,0.04,0.179),PRETO)
		l.caixa(Vector3(0.862*lado,0.592,0.24),Vector3(0.01,0.602,0.014),PRETO)
		l.caixa(Vector3(0.654*lado,0.74,1.914),Vector3(0.30,0.27,0.091),Color("451219"))
		l.caixa(Vector3(0.654*lado,0.757,1.961),Vector3(0.272,0.059,0.008),Color("f7c596"))
		l.caixa(Vector3(0.654*lado,0.683,1.961),Vector3(0.272,0.061,0.01),Color("b20d20"))
		l.caixa(Vector3(0.654*lado,0.363,1.987),Vector3(0.166,0.035,0.019),Color("af1e1b"))
		l.caixa(Vector3(0.50*lado,0.733,-1.908),Vector3(0.433,0.162,0.07),Color("f9eed1"))
	l.caixa(Vector3(0,1.438,1.553),Vector3(1.423,0.06,0.265),lataria)
	l.caixa(Vector3(0,1.407,1.605),Vector3(1.385,0.035,0.17),PRETO)
	l.caixa(Vector3(0,0.712,1.919),Vector3(1.006,0.246,0.054),lataria.darkened(0.32))
	l.caixa(Vector3(0,0.863,1.928),Vector3(0.301,0.038,0.061),PRETO)
	l.fio(Vector3(0,0.938,1.852),Vector3(-0.385,1.041,1.782),0.021,PRETO)
	l.fio(Vector3(-0.52,1.03,1.79),Vector3(-0.105,1.046,1.79),0.023,PRETO)
	l.fio(Vector3(0,1.443,1.12),Vector3(0,1.789,1.372),0.014,PRETO)
	aro(Vector3(-0.5,0.18,1.88),0.068,0.37,PRATA,PRETO,l,Vector3.BACK)
	var verniz := StandardMaterial3D.new()
	verniz.vertex_color_use_as_albedo = true
	verniz.roughness = 0.29
	verniz.metallic = 0.24
	verniz.cull_mode = BaseMaterial3D.CULL_DISABLED
	l.fechar(self,verniz)
	var placa = Lote.new()
	placa.quad(Vector3(-0.274,0.804,1.95),Vector3(0.274,0.804,1.95),Vector3(0.274,0.638,1.95),Vector3(-0.274,0.638,1.95),Color.WHITE)
	var mat := StandardMaterial3D.new()
	mat.albedo_texture = preload("res://mundo/placa.png")
	placa.fechar(self,mat)
	var luz = Lote.new()
	for j in [-1,1]:
		luz.caixa(Vector3(j*0.654,0.827,1.962),Vector3(0.267,0.061,0.012),Color.WHITE)
	luz.caixa(Vector3(0,1.409,1.697),Vector3(0.49,0.024,0.014),Color.WHITE)
	farol.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	luzes = luz.fechar(self,farol)
	frear(false)
	for r in carro.wheel_array:
		var pneu = Lote.new()
		var lado := signf(r.position.x)
		aro(Vector3.ZERO,0.295,0.319,PRETO,Color("19191b"),pneu)
		aro(Vector3.RIGHT*0.16*lado,0.199,0.01,PRATA,Color("393a3b"),pneu)
		for i in 7:
			var dir := Vector3.UP.rotated(Vector3.RIGHT,i*TAU/7)
			pneu.fio(Vector3.RIGHT*0.168*lado,Vector3.RIGHT*0.168*lado+dir*0.18,0.034,PRATA)
		pneu.fechar(r.wheel_node)

func frear(ativo: bool):
	farol.albedo_color = Color("ff4233") if ativo else Color("ad0e18")
