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

# Arrasta um dedo a partir de um ponto, passando pelos deslocamentos.
func arrastar(dedo: int,inicio: Vector2,passos: Array):
	j.hud.toque(dedo,inicio,1)
	for d in passos:
		j.hud.toque(dedo,inicio+d,0)
	j.hud.toque(dedo,inicio+passos[-1],-1)

func foto(nome):
	if "--foto" in OS.get_cmdline_user_args():
		var sufixo := "_inclinacao" if "--inclinacao" in OS.get_cmdline_user_args() else ""
		root.get_texture().get_image().save_png("user://"+nome+sufixo+".png")

func verificar():
	for i in 12:
		await process_frame
	var hud = j.hud
	if "--inclinacao" in OS.get_cmdline_user_args():
		hud.sensor = true
		for i in 2: await process_frame
	foto("automatico")
	tocar("re")
	exigir(j.sim.marcha==-1,"Ré no automático")
	tocar("re")
	hud.abrir("nivel")
	for i in 2: await process_frame
	foto("escolha")
	tocar("escolha1")
	exigir(j.sim.s.nivel==1 and not j.sim.s.novato and hud.tela=="carros" and paused,"Escolha do nível na primeira vez")
	for i in 2: await process_frame
	foto("carros")
	tocar("carro_gol")
	exigir(hud.tela=="pista" and not paused and j.sim.s.carro=="gol","Escolha do carro depois do nível")
	for i in 2: await process_frame
	foto("manual_facil")
	var centro: Vector2 = hud.areas.cambio.get_center()
	arrastar(2,centro,[Vector2(0,30),Vector2(0,112)])
	exigir(j.sim.marcha==2,"Manual fácil troca sem embreagem")
	tocar("pausa")
	for i in 2: await process_frame
	tocar("nivel2")
	tocar("embreagem")
	exigir(j.sim.s.nivel==2 and j.sim.s.emb_tela and j.sim.marcha==0,"Manual completo pela pausa")
	tocar("continuar")
	for i in 2: await process_frame
	var xy: Vector2 = hud.areas.emb.position+Vector2(46,9)
	hud.toque(0,xy,1)
	var gas: Vector2 = hud.areas.gas.get_center()
	hud.toque(1,gas,1)
	hud.medir(0.01)
	exigir(absf(j.comandos.gas-0.5/0.85)<0.01 and j.comandos.emb==1.0,"Dois pedais simultâneos")
	hud.toque(1,gas,-1)
	centro = hud.areas.cambio.get_center()
	var primeira := centro+Vector2(-60,-56)
	hud.toque(2,primeira,1)
	hud.toque(2,primeira,-1)
	exigir(j.sim.marcha==0,"Toque sem arrasto não engata")
	arrastar(2,centro,[Vector2(-30,0),Vector2(-60,0),Vector2(-60,-30),Vector2(-60,-56),Vector2(0,-56)])
	exigir(j.sim.marcha==1 and hud.alavanca.x==-1,"Arrasto em H até primeira, preso no trilho")
	hud.toque(0,xy,-1)
	for i in 60: hud.medir(1.0/120)
	j.sim.eventos.clear()
	arrastar(2,centro,[Vector2(0,30),Vector2(0,112)])
	exigir(j.sim.marcha==0 and hud.alavanca.y==0.5 and j.sim.eventos.has("arranhou"),"Sem embreagem, a 2ª arranha e a alavanca volta")
	tocar("pausa")
	for i in 2: await process_frame
	tocar("embreagem")
	var tecla := InputEventKey.new()
	tecla.keycode = KEY_VOLUMEUP
	tecla.pressed = true
	var volume: float = j.sim.s.volume
	hud._input(tecla)
	tecla.pressed = false
	hud._input(tecla)
	exigir(not j.sim.s.emb_tela and is_equal_approx(j.sim.s.volume,volume+0.1),"Volume ajusta o som na pausa")
	tocar("continuar")
	for i in 2: await process_frame
	foto("manual_completo")
	tecla.keycode = KEY_VOLUMEDOWN
	tecla.pressed = true
	hud._input(tecla)
	for i in 30: hud.medir(1.0/120)
	var pisada: float = j.comandos.emb
	tecla.pressed = false
	hud._input(tecla)
	hud.medir(1.0/120)
	exigir(pisada>0.99 and j.comandos.emb>0.9 and is_equal_approx(j.sim.s.volume,volume+0.1),"Volume vira embreagem e solta aos poucos")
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
	# O arranhado anterior acionou uma fala; zera o intervalo entre falas.
	j.som.espera = 0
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
