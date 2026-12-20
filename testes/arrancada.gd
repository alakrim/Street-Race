extends SceneTree
# Manual completo com a embreagem no botão de volume, depois troca no manual fácil.
var j
var t := 0
var erro := 0
var tecla := InputEventKey.new()
const SOLTOU := 90

func _initialize():
	j = load("res://pista.tscn").instantiate()
	j.teste = true
	j.sim.s.nivel = 2
	root.add_child(j)
	tecla.keycode = KEY_VOLUMEDOWN

func apertar(sim: bool):
	tecla.pressed = sim
	j.hud._input(tecla)

func exigir(ok: bool, nome: String):
	if ok:
		print("OK  ",nome)
	else:
		erro += 1
		push_error(nome)

func _physics_process(_dt):
	t += 1
	var c = j.carro
	var m = j.sim
	if t==30:
		apertar(true)
	if t==60:
		exigir(m.marcha==0 and j.comandos.emb>0.99,"Começa em ponto morto com a embreagem pisada")
		exigir(j.hud.trocar(1),"Engata a 1ª com o botão")
	if t==SOLTOU:
		apertar(false)
	if t==SOLTOU+120*4:
		print("Sem acelerar, 4 s depois de soltar: %.1f km/h, %d rpm, embreagem %.2f"%[c.speed*3.6,m.rpm,j.comandos.emb])
		exigir(m.ligado and c.speed>1 and j.comandos.emb<0.05,"Soltar o botão arranca sem apagar o motor")
		j.hud.p.gas = 0.6
	if t==SOLTOU+120*6:
		print("Com 60%% de acelerador por 2 s: %.1f km/h, %d rpm"%[c.speed*3.6,m.rpm])
		exigir(m.ligado and c.speed>4,"Acelera em 1ª")
		m.s.nivel = 1
		m.eventos.clear()
		exigir(j.hud.trocar(0) and j.hud.trocar(2),"Manual fácil troca para a 2ª sem embreagem")
	if t==SOLTOU+120*8:
		print("Em 2ª: %.1f km/h, %d rpm, eventos %s"%[c.speed*3.6,m.rpm,m.eventos])
		exigir(m.ligado and m.marcha==2 and not m.eventos.has("arranhou") and c.speed>6,"2ª acoplada sem arranhar")
		quit(erro)
	return false
