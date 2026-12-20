extends SceneTree

var j
var erros := 0

func _initialize():
	j = load("res://pista.tscn").instantiate()
	j.teste = true
	root.add_child(j)
	call_deferred("verificar")

func exigir(ok: bool, nome: String):
	if not ok:
		erros += 1
		push_error(nome)
	else:
		print("OK  ",nome)

func tocar(id: String):
	var xy: Vector2 = j.hud.areas[id].get_center()
	j.hud.toque(3,xy,1)
	j.hud.toque(3,xy,-1)

func foto(nome):
	if "--foto" in OS.get_cmdline_user_args():
		root.get_texture().get_image().save_png("user://"+nome+".png")

func verificar():
	for i in 12:
		await process_frame
	var hud = j.hud
	foto("largada")
	tocar("assist")
	var xy: Vector2 = hud.areas.emb.position+Vector2(39,9)
	hud.toque(0,xy,1)
	hud.toque(1,hud.areas.gas.get_center(),1)
	hud.medir(0.01)
	exigir(j.comandos.gas==0.5 and j.comandos.emb==1.0,"Dois pedais simultâneos")
	hud.toque(1,xy,-1)
	hud.toque(2,hud.areas.cambio.get_center(),1)
	var alvo: Vector2 = hud.areas.cambio.get_center()-Vector2(56,48)
	hud.toque(2,alvo,0)
	hud.toque(2,alvo,-1)
	exigir(j.sim.marcha==1 and not j.sim.s.ajuda,"Arrasto em H até primeira")
	hud.toque(0,xy,-1)
	tocar("mao")
	exigir(j.comandos.mao,"Freio de mão")
	tocar("pausa")
	for i in 3: await process_frame
	foto("pausa")
	j.sim.impacto("frente",9)
	j.sim.impacto("esquerda",8)
	var falas := [0]
	if j.som.fala3d:
		j.som.fala3d.finished.connect(func(): falas[0]+=1)
	tocar("oficina")
	for i in 3: await process_frame
	foto("oficina")
	tocar("ouvir")
	if DisplayServer.get_name()!="headless":
		exigir(j.som.ruido.playing and (j.som.fala3d.playing or falas[0]>0) and j.som.fala3d.stream.resource_path.contains("voz"),"Replay e fala espacial")
	tocar("proximo")
	tocar("reparo2")
	exigir(j.sim.s.saldo==2970 and j.sim.s.desvio==0 and j.sim.s.falhas.size()==1,"Reparo da peça escolhida")
	var arq := "user://teste_oficina.json"
	var novo = j.Sim.new()
	exigir(j.Garagem.salvar(j.sim.s,arq) and j.Garagem.carregar(novo.s,arq) and novo.s.saldo==2970 and novo.s.falhas.has("radiador"),"Garagem gravada e lida")
	DirAccess.remove_absolute(arq)
	tocar("usados")
	for i in 3: await process_frame
	tocar("ligar")
	tocar("acelerar")
	for i in 2: await process_frame
	foto("usados")
	tocar("lataria")
	tocar("negociar")
	exigir(hud.usados.desconto>0,"Desconto por inspeção")
	tocar("oficina")
	for i in 3: await process_frame
	tocar("reparo2")
	for i in 2: await process_frame
	var saldo: int = j.sim.s.saldo
	tocar("recusar")
	exigir(hud.extra=="" and j.sim.s.saldo==saldo and j.sim.s.orcamento==j.sim.s.anuncio,"Recusa da peça sem defeito")
	tocar("continuar")
	exigir(not paused and hud.dedos.is_empty(),"Retorno sem toque preso")
	for i in 2: await process_frame
	tocar("pausa")
	for i in 2: await process_frame
	tocar("ladeira")
	exigir(j.treino and j.comandos.mao and j.pos==88,"Treino na rampa")
	if j.som.ruido:
		j.som.ruido.stop()
		j.som.fala3d.stop()
		for f in j.som.fontes: f.stop()
		for i in 3: await process_frame
	j.queue_free()
	for i in 4: await process_frame
	quit(erros)
