extends RefCounted

# Fumaça em placas voltadas para a câmera: poucas, macias, com uma única
# textura de 64 × 64 gerada na hora. A luz de cima já vem desenhada nela.
# Cada tipo: quantidade, vida (s), direção, abertura, velocidade mínima e
# máxima, subida e deriva, freio do ar, tamanho inicial e final, opacidade.
const TIPOS := {
	"vapor": [22,1.7,Vector3(0,1,-0.15),16.0,0.9,1.8,Vector3(0.3,0.75,0),0.9,0.22,1.35,0.62],
	"escape": [18,1.1,Vector3(0,0.12,1),9.0,1.4,2.3,Vector3(0.15,0.55,0),1.6,0.14,0.8,0.55],
	"pneu": [22,1.6,Vector3(0,1,0.3),70.0,0.5,1.5,Vector3(0.25,0.3,0.1),1.1,0.45,1.9,0.46]
}
static var textura: ImageTexture
static var materiais := {}

static func nuvem() -> ImageTexture:
	if textura: return textura
	var ruido := FastNoiseLite.new()
	ruido.seed = 5
	ruido.frequency = 0.075
	ruido.fractal_octaves = 3
	var img := Image.create(64,64,true,Image.FORMAT_RGBA8)
	for y in 64:
		for x in 64:
			var p := Vector2(x-31.5,y-31.5)/31.5
			var n := ruido.get_noise_2d(x,y)
			var a := clampf((1.0-p.length()*1.12+n*0.55)*1.35,0,1)
			a *= a*(3-2*a)*clampf((1.0-p.length())*5,0,1)
			# Mais claro em cima, sombreado embaixo.
			var luz := clampf(0.86-p.y*0.17+ruido.get_noise_2d(x*1.7+40,y*1.7)*0.22,0,1)
			img.set_pixel(x,y,Color(luz,luz,luz,a))
	img.generate_mipmaps()
	textura = ImageTexture.create_from_image(img)
	return textura

static func material() -> StandardMaterial3D:
	if materiais.has(0): return materiais[0]
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.vertex_color_use_as_albedo = true
	m.vertex_color_is_srgb = true
	m.albedo_texture = nuvem()
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.billboard_keep_scale = true
	# Junto da lente a placa some, para não cobrir a tela.
	m.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA
	m.distance_fade_min_distance = 0.8
	m.distance_fade_max_distance = 2.8
	materiais[0] = m
	return m

static func criar(tipo: String) -> CPUParticles3D:
	var t: Array = TIPOS[tipo]
	var f := CPUParticles3D.new()
	f.emitting = false
	f.amount = t[0]
	f.lifetime = t[1]
	f.lifetime_randomness = 0.35
	f.direction = t[2]
	f.spread = t[3]
	f.initial_velocity_min = t[4]
	f.initial_velocity_max = t[5]
	f.gravity = t[6]
	f.damping_min = t[7]*0.6
	f.damping_max = t[7]
	f.angle_min = -35
	f.angle_max = 35
	f.angular_velocity_min = -25
	f.angular_velocity_max = 25
	f.scale_amount_min = 0.75
	f.scale_amount_max = 1.15
	var cresce := Curve.new()
	cresce.max_value = t[9]
	cresce.add_point(Vector2(0,t[8]))
	cresce.add_point(Vector2(0.4,lerpf(t[8],t[9],0.65)))
	cresce.add_point(Vector2(1,t[9]))
	f.scale_amount_curve = cresce
	f.color_ramp = Gradient.new()
	f.color_ramp.offsets = PackedFloat32Array([0,0.12,0.5,1])
	f.color_ramp.colors = PackedColorArray([Color(1,1,1,0),Color(1,1,1,t[10]),Color(1,1,1,t[10]*0.55),Color(1,1,1,0)])
	f.mesh = QuadMesh.new()
	f.mesh.material = material()
	f.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	f.draw_order = CPUParticles3D.DRAW_ORDER_VIEW_DEPTH
	return f

# Quanto os pneus de um eixo estão arrastando: patinada, travada ou derrapagem.
static func arrasto(carro,rodas: Array) -> bool:
	if carro.speed<1.0 and absf(carro.motor.rpm)<1800: return false
	for r in rodas:
		var sobra: float = absf(r.spin*r.tire_radius+r.local_velocity.z)
		if sobra>3.0 and absf(r.slip_vector.y)>0.35: return true
		if carro.speed>6.0 and absf(r.slip_vector.x)>0.2: return true
	return false
