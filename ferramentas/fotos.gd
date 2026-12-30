extends SceneTree
# Atualiza docs/largada.png, farol.png, cabine.png, frota.png e carros.png.
# Precisa de tela: godot --script ferramentas/fotos.gd
const Modelo = preload("res://mundo/modelo.gd")
const Frota = preload("res://mundo/frota.gd")

func _initialize():
	await process_frame
	var j = load("res://pista.gd").new()
	j.teste = true
	root.size = Vector2i(1600,720)
	root.add_child(j)
	for i in 40:
		await physics_frame
	salvar("largada")
	j.hud.visible = false
	j.vista = 2
	j.carro.reposicionar(j.pista,150,-1.5)
	j.rivais[0].reposicionar(j.pista,161,1.9)
	j.rivais[1].reposicionar(j.pista,172,-2.2)
	for i in 30:
		await physics_frame
	salvar("cabine")
	j.set_process(false)
	j.carro.visible = false
	for r in j.rivais:
		r.visible = false
	# Os seis carros da garagem, do mais antigo ao mais novo.
	var fila := ["fusca","uno","gol","golf","palio","hilux"]
	for k in fila.size():
		var id: String = fila[k]
		var m = Modelo.new()
		j.add_child(m)
		m.montar(null,id,Color(Frota.COR[id][0]),Frota.COR[id][1])
		m.global_transform = Transform3D(j.pista.base(270)*Basis(Vector3.UP,PI-0.62),j.pista.ponto(270,-5.3+k*2.12,0.0)+j.pista.base(270).z*absf(k-2.5)*0.35)
	j.camera.fov = 30
	j.camera.position = j.pista.ponto(270,0,2.5)+j.pista.base(270).z*13.5
	j.camera.look_at(j.pista.ponto(270,-0.25,0.75))
	for i in 4:
		await process_frame
	salvar("frota")
	j.queue_free()
	await process_frame
	j = load("res://pista.gd").new()
	j.teste = true
	j.sim.s.mapa = "farol"
	j.sim.s.carro = "hilux"
	j.sim.configurar()
	root.add_child(j)
	for i in 40:
		await physics_frame
	j.pos = 60
	j.carro.reposicionar(j.pista,60,-1.0)
	for k in 2:
		j.rivais[k].reposicionar(j.pista,68+k*8,2.2-k*4)
	for i in 40:
		await physics_frame
	salvar("farol")
	j.hud.abrir("carros")
	for i in 4:
		await process_frame
	salvar("carros")
	quit()

func salvar(nome: String):
	root.get_texture().get_image().save_png("res://docs/%s.png" % nome)
