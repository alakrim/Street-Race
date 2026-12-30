extends Node
const AMOSTRAS = [900,3000,6000]
const VOZES = {"impacto":0,"arranhou":2,"carter":4,"oficina":6,"calor":8,"fechada":10,"pedestre":12,"vendedor":14,"apagou":16}
var ultimo := {}
var espera := 0.0
var pulso := 0.0
var ritmo := ""
var fontes := []
var pneu: AudioStreamPlayer
var fala3d: AudioStreamPlayer3D
var origem: Node3D
var ruido: AudioStreamPlayer
var jogo

func iniciar(j):
	jogo = j
	if DisplayServer.get_name()=="headless": return
	process_mode = Node.PROCESS_MODE_ALWAYS
	ruido = AudioStreamPlayer.new()
	fala3d = AudioStreamPlayer3D.new()
	add_child(ruido)
	ruido.volume_db = -6
	ruido.max_polyphony = 3
	add_child(fala3d)
	fala3d.unit_size = 8.0
	fala3d.max_distance = 56
	fala3d.doppler_tracking = AudioStreamPlayer3D.DOPPLER_TRACKING_PHYSICS_STEP
	fala3d.volume_db = 3
	for base in AMOSTRAS:
		var fonte := AudioStreamPlayer.new()
		fonte.stream = load("res://audio/%s%d.wav"%[{"boxer":"boxer_","diesel":"diesel_"}.get(jogo.sim.ficha.som,""),base])
		fonte.stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
		fonte.stream.loop_end = int(fonte.stream.get_length()*fonte.stream.mix_rate)
		fonte.volume_db = -70
		add_child(fonte)
		fontes.append(fonte)
		fonte.play()
	pneu = AudioStreamPlayer.new()
	pneu.stream = load("res://audio/canto.wav")
	pneu.stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
	pneu.stream.loop_end = int(pneu.stream.get_length()*pneu.stream.mix_rate)
	pneu.volume_db = -80
	add_child(pneu)
	pneu.play()

# Canto dos pneus: mais baixo na pedra, na terra e na água.
func cantar(forca: float,atrito: float):
	if not pneu: return
	var alvo := forca*(1.0 if atrito>0.95 else 0.55) if jogo.sim.s.som else 0.0
	pneu.volume_db = lerpf(pneu.volume_db,linear_to_db(maxf(0.0001,alvo*0.45)),0.2)
	pneu.pitch_scale = 0.9+0.2*forca

func fala(evento: String, local: Node3D):
	if not ruido: return
	if not jogo.sim.s.som or not VOZES.has(evento) or espera>0:
		return
	var indice: int = VOZES[evento]+randi_range(0,1)
	if ultimo.get(evento)==indice:
		indice = indice ^ 1
	ultimo[evento] = indice
	origem = local
	fala3d.global_position = local.global_position
	fala3d.stream = load("res://audio/vozes/%s/%d.wav"%[jogo.pista.id,indice])
	fala3d.play()
	espera = 3.8

func efeito(nome: String):
	if not ruido: return
	if jogo.sim.s.som:
		ruido.stream = load("res://audio/%s.wav"%nome)
		ruido.play()

func vibrar(ms: int):
	if not ruido: return
	if OS.has_feature("mobile"):
		Input.vibrate_handheld(ms)

func tato(m,dt):
	pulso -= dt
	var novo := ""
	var tempo := 0.0
	var duracao := 0
	if m.travou:
		novo = "travado"
	elif m.ligado and m.rpm<680:
		novo = "estol"
		tempo = 0.18
		duracao = 116
	elif m.corte and m.ligado:
		novo = "corte"
		tempo = 0.07
		duracao = 24
	elif absf(m.pedal-m.ponto)<0.048 and m.marcha!=0:
		novo = "ponto"
		tempo = 0.11
		duracao = 102
	elif m.patina:
		novo = "patina"
		tempo = 0.085
		duracao = 18
	elif jogo.comandos.freio>0.3 and jogo.carro.speed>2:
		novo = "freia"
		tempo = 0.11
		duracao = 28
	elif jogo.carro.atrito<0.8 and jogo.carro.speed>1:
		novo = "cascalho"
		tempo = 0.15
		duracao = 35
	if novo!=ritmo:
		ritmo = novo
		pulso = 0
		if m.travou:
			vibrar(0)
	if pulso<=0 and duracao>0:
		vibrar(duracao)
		pulso = tempo

func _process(dt):
	if not ruido: return
	var m = jogo.sim
	espera -= dt
	if origem and fala3d.playing:
		fala3d.global_position = origem.global_position
	if not m.s.som:
		fala3d.stop()
		ruido.stop()
	if get_tree().paused:
		pneu.volume_db = -80
	var ativo: bool = not get_tree().paused and m.ligado and m.s.som
	for i in 3:
		var base: int = AMOSTRAS[i]
		var fonte: AudioStreamPlayer = fontes[i]
		fonte.pitch_scale = clampf(m.rpm/base,0.5,2.4)
		var peso := 1.0
		if i>0:
			peso *= smoothstep(AMOSTRAS[i-1],base,m.rpm)
		if i<2:
			peso *= 1.0-smoothstep(base,AMOSTRAS[i+1],m.rpm)
		fonte.volume_db = linear_to_db(maxf(0.0001,peso*(0.17+0.32*jogo.comandos.gas))) if ativo else -80
	if not get_tree().paused:
		tato(m,dt)

func _exit_tree():
	for fonte in fontes+([pneu] if pneu else []):
		fonte.stop()
		fonte.stream = null
