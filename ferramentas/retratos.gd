extends SceneTree
# Gera os retratos usados na oficina e nos classificados. Precisa de tela:
# godot --script ferramentas/retratos.gd
const Modelo = preload("res://mundo/modelo.gd")
const Frota = preload("res://mundo/frota.gd")

func _initialize():
	for item in [["gol","8c0f16",0.0],["gol_turbo","8d9397",0.7]]:
		for escuro in [false,true]:
			var cor := Color(item[1])
			if escuro:
				cor = cor.darkened(0.45) if item[0]=="gol" else Color("70797f")
			var lado := await retrato(item[0],cor,item[2],Vector3(-10,0.72,0),Vector3.UP,Vector2i(1024,384),1.62)
			if escuro:
				# Só a faixa do para-lama dianteiro, até a porta.
				lado = lado.get_region(Rect2i(222,130,96,176))
				lado.save_png("res://interface/%s_paralama.png" % item[0])
			else:
				lado.save_png("res://interface/%s_lado.png" % item[0])
	# Tela de escolha: todos na mesma escala, vistos de lado, e de cima para a oficina.
	for id in Frota.COR:
		var tinta: Array = Frota.COR[id]
		var foto := await retrato(id,Color(tinta[0]),tinta[1],Vector3(-10,0.96,0),Vector3.UP,Vector2i(640,240),2.05)
		foto.save_png("res://interface/carros/%s.png"%id)
		if id!="gol_turbo":
			var topo := await retrato(id,Color(tinta[0]),tinta[1],Vector3(0,10,0),Vector3.FORWARD,Vector2i(256,512),maxf(4.4,Frota.CARROS[id].comprimento+0.3))
			topo.save_png("res://interface/carros/%s_topo.png"%id)
	quit()

func retrato(id: String,cor: Color,metalica: float,de: Vector3,cima: Vector3,tamanho: Vector2i,altura: float) -> Image:
	var vista := SubViewport.new()
	vista.size = tamanho*2
	vista.transparent_bg = true
	vista.own_world_3d = true
	vista.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(vista)
	var mundo := WorldEnvironment.new()
	var env := Environment.new()
	var ceu := Sky.new()
	var ar := PanoramaSkyMaterial.new()
	ar.panorama = load("res://mundo/ceu.hdr")
	ceu.sky_material = ar
	env.sky = ceu
	env.background_mode = Environment.BG_COLOR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.ambient_light_energy = 1.2
	mundo.environment = env
	vista.add_child(mundo)
	var sol := DirectionalLight3D.new()
	sol.light_energy = 1.1
	vista.add_child(sol)
	sol.look_at_from_position(de+Vector3(-1,9,-4),Vector3.ZERO,Vector3.RIGHT)
	var carro = Modelo.new()
	vista.add_child(carro)
	carro.montar(null,id,cor,metalica)
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = altura
	vista.add_child(camera)
	camera.look_at_from_position(de,Vector3(0,de.y if cima==Vector3.UP else 0.0,0),cima)
	camera.current = true
	for i in 4:
		await process_frame
	await RenderingServer.frame_post_draw
	var foto := vista.get_texture().get_image()
	foto.convert(Image.FORMAT_RGBA8)
	foto.resize(tamanho.x,tamanho.y,Image.INTERPOLATE_LANCZOS)
	vista.free()
	return foto
