extends SceneTree
# Atualiza docs/largada.png, docs/cabine.png e docs/frota.png. Precisa de tela:
# godot --script ferramentas/fotos.gd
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
	var fila := [["fusca",0],["chevette",1],["spazio",0],["kadett",0],["uno",0],["gol",-1],["gol_turbo",-1]]
	for k in fila.size():
		var id: String = fila[k][0]
		var cor: Array = Frota.CORES[id][fila[k][1]] if Frota.CORES.has(id) else (["7d1118",0.0] if id=="gol" else ["8d9397",0.7])
		var m = Modelo.new()
		j.add_child(m)
		m.montar(null,id,Color(cor[0]),cor[1])
		m.global_transform = Transform3D(j.pista.base(270)*Basis(Vector3.UP,PI-0.62),j.pista.ponto(270,-5.6+k*1.92,0.0)+j.pista.base(270).z*absf(k-3)*0.35)
	j.camera.fov = 38
	j.camera.position = j.pista.ponto(270,0,2.5)+j.pista.base(270).z*13.5
	j.camera.look_at(j.pista.ponto(270,0.1,0.75))
	for i in 4:
		await process_frame
	salvar("frota")
	quit()

func salvar(nome: String):
	root.get_texture().get_image().save_png("res://docs/%s.png" % nome)
