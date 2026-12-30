extends Node3D
const Circuito = preload("res://mundo/circuito.gd")
const Sim = preload("res://mecanica/simulador.gd")
const Chassi = preload("res://mundo/chassi.gd")
const Modelo = preload("res://mundo/modelo.gd")
const Frota = preload("res://mundo/frota.gd")
const Fumaca = preload("res://mundo/fumaca.gd")
const Perseguicao = preload("res://mundo/perseguicao.gd")
var perseguicao := Perseguicao.new()
var pista := Circuito.new()
var sim := Sim.new()
var carro := Chassi.new()
var comandos := {"gas":0.0,"freio":0.0,"emb":0.0,"volante":0.0,"mao":false}
var camera := Camera3D.new()
var pos := 0

const Garagem = preload("res://mecanica/garagem.gd")
const Oficina = preload("res://mecanica/oficina.gd")
var hud := preload("res://interface/painel.gd").new()
var som := preload("res://audio/som.gd").new()
var rivais := []
var visual
var vapor
var vista := 0
var volta := 1
var lugar := 3
var metros := 0
var tempo := 0.0
var iniciou := false
var resultado := ""
var autosave := 0.0
var ultima_lombada := -1
var teste := false
var treino := false
var quente := false
var escape
var borracha := []
var rastros := preload("res://mundo/rastros.gd").new()
var ruido_em := 0.0
var tremor := 0.0

func _ready():
	if OS.has_feature("mobile"):
		# Preserva o HUD em resolução nativa e reduz só a cena 3D.
		get_viewport().scaling_3d_scale = clampf(720.0/maxf(1,DisplayServer.window_get_size().y),0.50,1.0)
		get_viewport().msaa_3d = Viewport.MSAA_DISABLED
	if not teste:
		Garagem.carregar(sim.s)
		sim.configurar()
	if sim.auxilio()==2: sim.marcha = 0
	if sim.s.falhas.has("bloco") or sim.s.litros<=0:
		sim.ligado = false
		sim.rpm = 0
	pista.definir(sim.s.mapa)
	add_child(pista)
	pista.construir()
	carro.comandos = comandos
	carro.montar(sim)
	carro.position = pista.ponto(0,0,0.05)
	add_child(carro)
	visual = Modelo.new()
	carro.add_child(visual)
	var tinta: Array = Frota.COR[sim.s.carro]
	visual.montar(carro,sim.s.carro,Color(tinta[0]),tinta[1])
	add_child(camera)
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-47,-35,0)
	sol.shadow_enabled = true
	add_child(sol)
	var bairro = load(pista.mapa.cenario).new()
	add_child(bairro)
	bairro.construir(pista,sol)
	camera.fov = 61
	camera.far = 370

	camera.doppler_tracking = Camera3D.DOPPLER_TRACKING_PHYSICS_STEP
	vapor = fumaca(carro,"vapor",onde_ferve(sim.ficha))
	escape = fumaca(carro,"escape",Vector3(-0.5,sim.ficha.vao_livre+0.16,visual.dados.comprimento/2+0.05))
	borracha = [fumaca(carro,"pneu",Vector3(0,0.2,-sim.ficha.eixo)),fumaca(carro,"pneu",Vector3(0,0.2,sim.ficha.eixo+0.07))]
	for f in borracha:
		f.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
		f.emission_box_extents = Vector3(0.95,0.05,0.25)
		f.color = Color("dcdad6")
	add_child(rastros)
	var calcada := Node3D.new()
	calcada.name = "Calcada"
	calcada.position = pista.ponto(pista.mapa.pedestre[1],pista.mapa.pedestre[2],1.9)
	add_child(calcada)
	var grade := Frota.rivais(2,7 if teste else -1,sim.s.carro,int(sim.ficha.faixa))
	for lado in [-1,1]:
		var rival := preload("res://mundo/rival.gd").new()
		var sorteado: Dictionary = grade.pop_back()
		rival.iniciar(pista,lado*2.83,7 if lado==1 else 14,sorteado.id)
		add_child(rival)
		rival.visual = Modelo.new()
		rival.add_child(rival.visual)
		rival.visual.montar(rival,sorteado.id,sorteado.cor,sorteado.metalica)
		rival.vapor = fumaca(rival,"vapor",onde_ferve(rival.motor.ficha))
		rivais.append(rival)
	add_child(som)
	som.iniciar(self)
	var camada := CanvasLayer.new()
	add_child(camada)
	camada.add_child(hud)
	hud.iniciar(self)
	if sim.s.novato and not teste:
		hud.abrir("nivel")

# O vapor sai de onde fica o motor.
func onde_ferve(ficha: Dictionary) -> Vector3:
	return Vector3(0,ficha.casco[1]*0.86,ficha.casco[2]*(0.40 if ficha.motor_atras else -0.415))

func fumaca(alvo,tipo := "vapor",onde := Vector3(0,0.93,-1.59)) -> CPUParticles3D:
	var nuvem := Fumaca.criar(tipo)
	nuvem.position = onde
	alvo.add_child(nuvem)
	return nuvem

func salvar():
	if not teste and not Garagem.salvar(sim.s):
		hud.mensagem("Erro ao salvar a garagem")

func _notification(what):
	if what in [NOTIFICATION_WM_CLOSE_REQUEST,NOTIFICATION_APPLICATION_PAUSED,NOTIFICATION_APPLICATION_FOCUS_OUT] and is_node_ready():
		salvar()
		if hud.tela=="pista":
			hud.abrir("pausa")

func recolocar():
	carro.reposicionar(pista,pos)
	comandos.mao = true
	if iniciou:
		tempo += 3
	hud.mensagem(hud.dica_saida())

func treinar():
	treino = true
	pos = pista.mapa.treino[0]
	resultado = ""
	carro.reposicionar(pista,pos)
	comandos.mao = true
	for rival in rivais:
		rival.comandos.mao = true
	if sim.auxilio()<2:
		hud.mensagem("Acelere: o freio de mão solta sozinho quando o carro tiver força",4.0)
	else:
		hud.mensagem("Segure o carro no ponto, acelere e solte o freio de mão",4.0)

func reiniciar():
	salvar()
	get_tree().reload_current_scene()

func tempo_formatado(t: float):
	return "%02d:%02d.%02d"%[int(t/60),int(t)%60,int(t*100)%100]

func relogio():
	return tempo_formatado(tempo)

func ambiente(dt):
	var i := pista.proximo(carro.position,pos)
	var passo := posmod(i-pos+pista.n/2,pista.n)-int(pista.n/2)
	metros += passo
	pos = i
	pista.piso(carro,pos)
	for k in pista.lombadas:
		if pos==k-33 and passo>0:
			hud.mensagem("Lombada adiante   •   Reduza para 25 km/h")
		if pos==k and ultima_lombada!=k:
			ultima_lombada = k
			som.vibrar(83)
			tremor = clampf(carro.speed/10,0.3,1.0)
			if carro.speed>8:
				sim.impacto("fundo",carro.speed*0.135/sim.ficha.vao_livre)
		if abs(pos-k)>6 and ultima_lombada==k:
			ultima_lombada = -1
	if pos==pista.mapa.pedestre[0] and passo>0:
		som.fala("pedestre",get_node("Calcada"))
	vapor.emitting = sim.s.temp>106 or (sim.s.falhas.has("radiador") and sim.s.agua>0.05 and sim.s.temp>80)
	if sim.s.temp>106 and not quente:
		hud.mensagem("Temperatura alta   •   Alivie o acelerador")
		som.fala("calor",carro)
	quente = sim.s.temp>106
	autosave += dt
	if autosave>8:
		salvar()
		autosave = 0

func eventos():
	for id in sim.eventos:
		if Oficina.PECAS.has(id):
			hud.mensagem(Oficina.peca(id,sim.s.carro)[1]+"   •   Confira na oficina")
			som.efeito(Oficina.PECAS[id][4])
			salvar()
		match id:
			"impacto":
				som.efeito("batida")
				if vista!=2:
					tremor = clampf(carro.speed/11,0.4,1.4)
				som.vibrar(185)
				for r in rivais:
					if carro.position.distance_to(r.position)<5:
						som.fala("impacto",r)
			"arranhou":
				som.efeito("raspa")
				hud.mensagem(hud.dica_arranhou())
				som.vibrar(92)
			"recusada":
				hud.mensagem("Marcha recusada   •   Rotação ou velocidade não permitem")
				som.vibrar(40)
			"apagou":
				hud.mensagem("Motor apagou   •   Toque em PARTIDA")
				som.vibrar(142)
			"partida": som.efeito("partida")
		som.fala(id,carro)
	sim.eventos.clear()

func _physics_process(dt):
	hud.medir(dt)
	ruido_em -= dt
	if sim.ligado and sim.s.falhas.has("tuchos") and ruido_em<=0:
		som.efeito("tec")
		ruido_em = 1.6
	var cor: String = "branca" if sim.s.falhas.has("junta") else sim.s.historico.fumaca
	escape.emitting = sim.ligado and cor!="limpa" and comandos.gas>0.4
	if escape.emitting: escape.color = preload("res://mecanica/usados.gd").COR[cor]
	borracha[0].emitting = Fumaca.arrasto(carro,[carro.front_left_wheel,carro.front_right_wheel])
	borracha[1].emitting = Fumaca.arrasto(carro,[carro.rear_left_wheel,carro.rear_right_wheel])
	som.cantar(rastros.atualizar(carro),carro.atrito)
	eventos()
	if not treino and not iniciou and ((comandos.gas>0.08 and sim.ligado and not comandos.mao and sim.marcha>0) or absf(carro.local_velocity.z)>1.0):
		iniciou = true
	if treino:
		ambiente(dt)
		if pos>=pista.mapa.treino[1] and pos<pista.mapa.treino[1]+38 and resultado=="":
			resultado = "Arrancada concluída"
			hud.mensagem("Boa saída! Volte à corrida pela pausa.",4.0)
		return
	if iniciou and resultado=="":
		tempo += dt
		ambiente(dt)
		lugar = 1
		for rival in rivais:
			rival.pilotar(dt,carro)
			if rival.metros>metros or rival.chegou:
				lugar += 1
			var dif := carro.to_local(rival.position)
			if absf(dif.x)<2.2 and dif.z>2 and dif.z<5 and absf(sim.direcao)>0.26:
				som.fala("fechada",rival)
		volta = 2 if metros>=pista.n else 1
		if metros>=pista.n*2:
			var premio: int = [0,1400,900,570][lugar]
			premio = Oficina.premiar(sim.s,premio)
			sim.s.anuncio += 1
			hud.usados = null
			if not sim.s.recordes.has(pista.id) or tempo<sim.s.recordes[pista.id]:
				sim.s.recordes[pista.id] = tempo
			resultado = "%dº lugar    /    %s    /    + R$ %d"%[lugar,relogio(),premio]
			hud.abrir("oficina")

func _process(dt):
	visual.frear(comandos.freio>0.04 or comandos.mao)
	if vista==0:
		perseguicao.atualizar(camera,self,dt)
	else:
		# Outra visão: a perseguição recomeça sem atraso quando voltar.
		perseguicao.anterior = Vector3.INF
		var z := carro.basis.z
		camera.position = carro.position+z*7.6+Vector3.UP*3.86
		var alvo := carro.position-z*3.8+Vector3.UP*0.9
		if vista==2:
			camera.position = carro.position+carro.basis*visual.dados.get("capo",Frota.OLHOS)
			alvo = camera.position-z*20-carro.basis.y*2.6
		# Campo de visão abre com a velocidade.
		var fov := 64.0 if vista==2 else 61.0+clampf(carro.speed*0.32,0,11)
		camera.fov = lerpf(camera.fov,fov,1-exp(-3*dt))
		camera.look_at(alvo)
	# Lombada e batida dão um tranco curto.
	if tremor>0:
		camera.position += Vector3(randf_range(-1,1),randf_range(-1,1),0)*tremor*0.05
		tremor = move_toward(tremor,0,dt*3)
