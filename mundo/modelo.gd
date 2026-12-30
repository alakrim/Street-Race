extends Node3D

# Carroceria real do carro. As rodas acompanham a física, mas ficam na bitola
# e no entre-eixos do modelo verdadeiro.
const Frota = preload("res://mundo/frota.gd")
static var comuns := {}
var dados: Dictionary
var rodas := []
var fisicas := []
var chassi: Node3D
var volante: Node3D
var freio := StandardMaterial3D.new()

static func material(nome: String) -> StandardMaterial3D:
	if comuns.has(nome):
		return comuns[nome]
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.roughness = 0.72
	match nome:
		"cromo":
			m.vertex_color_use_as_albedo = false
			m.albedo_color = Color("c9cccf")
			m.metallic = 0.94
			m.roughness = 0.17
		"reflexo":
			m.vertex_color_use_as_albedo = false
			m.albedo_color = Color("dfe6ea")
			m.metallic = 1.0
			m.roughness = 0.03
		"metal":
			m.metallic = 0.75
			m.roughness = 0.33
		"pneu":
			m.roughness = 0.9
		"vidro":
			m.vertex_color_use_as_albedo = false
			m.albedo_color = Color(0.03,0.045,0.045,0.66)
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			m.roughness = 0.03
			m.metallic_specular = 0.9
		"vidro_farol":
			m.vertex_color_use_as_albedo = false
			m.albedo_color = Color(0.86,0.9,0.93,0.24)
			m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			m.roughness = 0.03
			m.metallic_specular = 0.9
		"farol":
			# Vidro canelado dos faróis antigos.
			m.vertex_color_use_as_albedo = false
			m.albedo_color = Color("9fa7ac")
			m.metallic = 0.35
			m.roughness = 0.07
			m.normal_enabled = true
			m.normal_scale = 0.4
			m.normal_texture = preload("res://mundo/carros/canelado.png")
			m.uv1_triplanar = true
			m.uv1_scale = Vector3.ONE*9
		"farol_novo":
			m.vertex_color_use_as_albedo = false
			m.albedo_texture = preload("res://mundo/carros/farois.png")
			m.metallic = 0.35
			m.roughness = 0.12
			m.metallic_specular = 0.8
		"lente","pisca","emb_16","emb_turbo":
			m.roughness = 0.12
			m.metallic_specular = 0.8
		"fosco":
			m.roughness = 1.0
	comuns[nome] = m
	return m

static func placa(id: String) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_texture = preload("res://mundo/carros/placas.png")
	m.uv1_scale = Vector3(1,1.0/Frota.CARROS.size(),1)
	m.uv1_offset = Vector3(0,float(Frota.CARROS.keys().find(id))/Frota.CARROS.size(),0)
	m.roughness = 0.45
	return m

static func pintura(cor: Color, metalica := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = cor
	m.metallic = metalica
	m.roughness = 0.36
	m.clearcoat_enabled = true
	m.clearcoat = 1.0
	m.clearcoat_roughness = 0.04
	return m

func montar(carro: Node3D, id := "gol", cor := Color("a8141c"), metalica := 0.0):
	chassi = carro
	dados = Frota.CARROS[id]
	var tinta := pintura(cor,metalica)
	if dados.has("mascara"):
		tinta.albedo_texture = load(dados.mascara)
	freio.vertex_color_use_as_albedo = true
	freio.albedo_color = Color(0.62,0.5,0.5)
	freio.roughness = 0.1
	freio.metallic_specular = 0.8
	freio.emission_enabled = true
	freio.emission = Color("ff1a12")
	freio.emission_energy_multiplier = 0.05
	var cena: Node3D = Frota.ARQUIVOS[dados.get("arquivo",id)].instantiate()
	var prefixo: String = dados.get("roda","roda")
	var pecas := []
	for no in cena.find_children("*","MeshInstance3D",true,false):
		var partes: PackedStringArray = str(no.name).split("-")
		var papel := partes[1].split("_0")[0] if partes.size()>1 else "cor"
		if papel == dados.get("sem","-"):
			continue
		var mat: Material = null
		if papel == "pintura":
			mat = tinta
		elif papel == "freio":
			mat = freio
		elif papel == "placa":
			mat = placa(id)
		elif not papel.begins_with("tex"):
			mat = material(papel)
		if partes[0] == "corpo":
			no.owner = null
			no.reparent(self,false) if no.is_inside_tree() else _adotar(no,self)
			no.material_override = mat
			no.transform = Transform3D.IDENTITY
			if papel == "volante":
				volante = no
			# Só o que desenha a silhueta projeta sombra.
			if not papel in ["pintura","cor"]:
				no.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		elif partes[0] == prefixo:
			pecas.append([no.mesh,mat,papel])
	cena.free()
	for k in 4:
		var r := Node3D.new()
		var lado := -1.0 if k%2==0 else 1.0
		for peca in pecas:
			var m := MeshInstance3D.new()
			m.mesh = peca[0]
			m.material_override = peca[1]
			if not peca[2] in ["pneu","tex_roda"]:
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if lado<0:
				m.rotation.y = PI
			r.add_child(m)
		r.position = Vector3(lado*dados.bitola,dados.raio,dados.eixo*(-1.0 if k<2 else 1.0))
		add_child(r)
		rodas.append(r)
	if carro != null and "wheel_array" in carro:
		for r in carro.wheel_array:
			fisicas.append(r)


func _adotar(no: Node, pai: Node):
	no.get_parent().remove_child(no)
	pai.add_child(no)

func _process(_dt):
	if fisicas.size()<4:
		return
	var inverso := chassi.global_transform.affine_inverse()
	for r in fisicas:
		var t: Transform3D = inverso*r.wheel_node.global_transform
		var k := (0 if r.position.z<0 else 2)+(0 if r.position.x<0 else 1)
		var alvo: Node3D = rodas[k]
		alvo.basis = t.basis
		alvo.position.y = t.origin.y+dados.raio-0.292

	if volante != null:
		var giro := Basis(Frota.COLUNA.normalized(),-chassi.true_steering_amount*2.6)
		volante.transform = Transform3D(giro,Frota.VOLANTE-giro*Frota.VOLANTE)

func frear(ativo: bool):
	freio.emission_energy_multiplier = 1.9 if ativo else 0.05
