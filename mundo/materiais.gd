extends RefCounted

# Superfícies do bairro. A cor do vértice tinge as texturas neutras.
static func textura(nome: String,rugosidade := 0.9,relevo := 1.0) -> StandardMaterial3D:
	return textura_de("res://mundo/texturas/"+nome,rugosidade,relevo)

# Par de texturas "caminho_c.jpg" e "caminho_n.png".
static func textura_de(caminho: String,rugosidade := 0.9,relevo := 1.0) -> StandardMaterial3D:
	var m := liso(rugosidade)
	m.albedo_texture = load(caminho+"_c.jpg")
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if relevo>0.0:
		m.normal_enabled = true
		m.normal_scale = relevo
		m.normal_texture = load(caminho+"_n.png")
	return m

static func liso(rugosidade := 0.85) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.vertex_color_is_srgb = true
	m.roughness = rugosidade
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m

static func parede() -> StandardMaterial3D:
	var m := textura("reboco",0.92,0.8)
	m.detail_enabled = true
	m.detail_uv_layer = BaseMaterial3D.DETAIL_UV_2
	m.detail_blend_mode = BaseMaterial3D.BLEND_MODE_MUL
	m.detail_albedo = load("res://mundo/texturas/sujeira.png")
	return m

static func figura(nome: String,rugosidade: float) -> StandardMaterial3D:
	var m := liso(rugosidade)
	m.albedo_texture = load("res://mundo/texturas/%s.png" % nome)
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return m

static func folhagem() -> StandardMaterial3D:
	var m := figura("folhas",0.8)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	m.alpha_scissor_threshold = 0.4
	m.backlight_enabled = true
	m.backlight = Color("3d4a1c")
	return m

static func agua() -> StandardMaterial3D:
	var m := liso(0.02)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.metallic_specular = 1.0
	return m
