extends Node3D

# Carroceria real do carro. As rodas acompanham a física, mas ficam na bitola
# e no entre-eixos do modelo verdadeiro. Cada carro usa uma superfície opaca,
# uma de vidro, uma malha simples só para a sombra e uma roda repetida.
const Frota = preload("res://mundo/frota.gd")
const PINTURA = preload("res://mundo/carro.gdshader")
const VIDRO = preload("res://mundo/carro_vidro.gdshader")
var dados: Dictionary
var rodas := []
var fisicas := []
var chassi: Node3D
var volante: Node3D
var opaco := ShaderMaterial.new()
var vidro := ShaderMaterial.new()

func montar(carro: Node3D, id := "gol", cor := Color("a8141c"), metalica := 0.0):
	chassi = carro
	dados = Frota.CARROS[id]
	var folha: Texture2D = load("res://mundo/carros/%s_folha.png"%id)
	opaco.shader = PINTURA
	opaco.set_shader_parameter("folha",folha)
	opaco.set_shader_parameter("tinta",cor)
	opaco.set_shader_parameter("metalica",metalica)
	vidro.shader = VIDRO
	vidro.set_shader_parameter("folha",folha)
	var cena: Node3D = Frota.ARQUIVOS[dados.get("arquivo",id)].instantiate()
	var roda: Mesh = null
	for no in cena.find_children("*","MeshInstance3D",true,false):
		var nome := str(no.name)
		if nome == dados.get("sem","-"):
			continue
		if nome == dados.get("roda","roda"):
			roda = no.mesh
		elif not nome in ["roda","liga","calota"]:
			_peca(self,no.mesh,vidro if nome=="vidro" else opaco,nome)
	cena.free()
	for k in 4:
		var r := Node3D.new()
		var lado := -1.0 if k%2==0 else 1.0
		var m := _peca(r,roda,opaco,"roda")
		if lado<0:
			m.rotation.y = PI
		r.position = Vector3(lado*dados.bitola,dados.raio,dados.eixo*(-1.0 if k<2 else 1.0))
		add_child(r)
		rodas.append(r)
	frear(false)
	if carro != null and "wheel_array" in carro:
		for r in carro.wheel_array:
			fisicas.append(r)

func _peca(pai: Node3D, malha: Mesh, material: Material, nome: String) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = malha
	m.material_override = material
	# A sombra vem de uma malha própria, bem mais leve que a carroceria.
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY if nome=="sombra" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if nome == "volante":
		volante = m
	pai.add_child(m)
	return m

func _process(_dt):
	if fisicas.size()<4:
		return
	var inverso := chassi.global_transform.affine_inverse()
	for r in fisicas:
		var t: Transform3D = inverso*r.wheel_node.global_transform
		var k := (0 if r.position.z<0 else 2)+(0 if r.position.x<0 else 1)
		var alvo: Node3D = rodas[k]
		alvo.basis = t.basis
		alvo.position.y = t.origin.y+dados.raio-chassi.motor.ficha.raio_m

	if volante != null:
		var giro := Basis(Frota.COLUNA.normalized(),-chassi.true_steering_amount*2.6)
		volante.transform = Transform3D(giro,Frota.VOLANTE-giro*Frota.VOLANTE)

func frear(ativo: bool):
	opaco.set_shader_parameter("freio",2.4 if ativo else 0.05)
