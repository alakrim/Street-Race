extends Node3D

# Marcas de pneu e faíscas do jogador. As marcas reaproveitam 320 pedaços num
# único MultiMesh; as faíscas são uma nuvem pequena no ponto que raspa.
const Fumaca = preload("res://mundo/fumaca.gd")
const PEDACOS := 320
var marcas := MultiMesh.new()
var faiscas := CPUParticles3D.new()
var proximo := 0
var antes := {}

func _ready():
	var plano := PlaneMesh.new()
	plano.size = Vector2(0.17,1.0)
	var tinta := StandardMaterial3D.new()
	tinta.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	tinta.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	tinta.albedo_color = Color(0.03,0.028,0.026,0.5)
	plano.material = tinta
	marcas.transform_format = MultiMesh.TRANSFORM_3D
	marcas.mesh = plano
	marcas.instance_count = PEDACOS
	marcas.visible_instance_count = 0
	var m := MultiMeshInstance3D.new()
	m.multimesh = marcas
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# A caixa de visibilidade cobre a volta toda.
	m.custom_aabb = AABB(Vector3(-500,-50,-700),Vector3(1100,150,1100))
	add_child(m)
	var risco := BoxMesh.new()
	risco.size = Vector3(0.018,0.018,0.16)
	var brasa := StandardMaterial3D.new()
	brasa.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	brasa.albedo_color = Color("ffc45a")
	risco.material = brasa
	faiscas.mesh = risco
	faiscas.emitting = false
	faiscas.amount = 28
	faiscas.lifetime = 0.35
	faiscas.lifetime_randomness = 0.6
	faiscas.spread = 38
	faiscas.initial_velocity_min = 2.0
	faiscas.initial_velocity_max = 6.5
	faiscas.gravity = Vector3(0,-9.8,0)
	faiscas.particle_flag_align_y = false
	faiscas.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(faiscas)

# Devolve quanto os pneus estão cantando (0 a 1).
func atualizar(carro) -> float:
	var canto := 0.0
	for k in carro.wheel_array.size():
		var r = carro.wheel_array[k]
		if not r.is_colliding() or not Fumaca.arrasto(carro,[r]):
			antes.erase(k)
			continue
		canto = maxf(canto,clampf(carro.speed/14.0,0.35,1.0))
		var ponto: Vector3 = r.get_collision_point()+Vector3.UP*0.018
		if not antes.has(k):
			antes[k] = ponto
		var de: Vector3 = antes[k]
		var passo := ponto-de
		var comprimento := passo.length()
		if comprimento<0.25:
			continue
		if comprimento<2.0:
			var frente := passo/comprimento
			var lado := Vector3.UP.cross(frente).normalized()
			var base := Basis(lado,frente.cross(lado),frente*comprimento*1.05)
			marcas.set_instance_transform(proximo,Transform3D(base,(de+ponto)/2))
			proximo = (proximo+1)%PEDACOS
			marcas.visible_instance_count = mini(PEDACOS,marcas.visible_instance_count+1) if marcas.visible_instance_count<PEDACOS else PEDACOS
		antes[k] = ponto
	faiscas.emitting = carro.raspando>0
	if faiscas.emitting:
		faiscas.position = carro.ponto_raspado
		faiscas.direction = (carro.linear_velocity.normalized()*-1.0+Vector3.UP*0.5).normalized()
	return canto
