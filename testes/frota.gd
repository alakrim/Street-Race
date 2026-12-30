extends SceneTree
# Cada carro numa reta plana, no automático: arrancada, retomada e frenagem.
# Os tempos publicados são o alvo; a tolerância é larga porque a pista do jogo
# é curta e as relações de marcha de alguns carros são estimadas.
const Chassi = preload("res://mundo/chassi.gd")
const Sim = preload("res://mecanica/simulador.gd")
# [0 a 100 km/h publicado, tolerância], ou 0 quando não há fonte.
const ALVO := {"fusca":[0,0],"uno":[19.7,0.20],"gol":[11.8,0.20],"gol_turbo":[0,0],"palio":[0,0],"golf":[7.8,0.25],"hilux":[12.1,0.20],"chevette":[0,0],"spazio":[15.9,0.20],"kadett":[0,0]}
var carros := {}
var t := 0
var erros := 0

func _initialize():
	var chao := StaticBody3D.new()
	var forma := CollisionShape3D.new()
	forma.shape = BoxShape3D.new()
	forma.shape.size = Vector3(400,2,6000)
	chao.add_child(forma)
	chao.position = Vector3(0,-1,-2500)
	chao.add_to_group("Road")
	root.add_child(chao)
	var x := 0.0
	for id in ALVO:
		var c = Chassi.new()
		c.comandos = {"gas":0.0,"freio":0.0,"emb":0.0,"volante":0.0,"mao":false}
		c.montar(Sim.new(id))
		c.position = Vector3(x,0.05,0)
		x += 12
		root.add_child(c)
		carros[id] = {"c":c,"60":0.0,"100":0.0,"v":0.0,"freio":0.0,"z":0.0,"parou":0.0}

func _physics_process(dt: float):
	t += 1
	if t<60: return false
	var fim := true
	for id in carros:
		var d: Dictionary = carros[id]
		var c = d.c
		var agora := (t-60)*dt
		if d.z==0.0:
			c.comandos.gas = 1.0
			if d["60"]==0 and c.speed*3.6>=60: d["60"] = agora
			if d["100"]==0 and c.speed*3.6>=100: d["100"] = agora
			d.v = maxf(d.v,c.speed*3.6)
			if agora>45: d.z = c.position.z
			fim = false
		elif d.parou==0.0:
			# Freia forte a partir de 80 km/h.
			c.comandos.gas = 0.0
			if d.freio==0.0 and c.speed*3.6>80:
				c.comandos.freio = 0.25
			else:
				if d.freio==0.0: d.freio = c.position.z
				c.comandos.freio = 0.75
			if c.speed<0.5: d.parou = d.freio-c.position.z
			fim = false
	if fim or t>120*90:
		for id in carros:
			var d: Dictionary = carros[id]
			var certo: bool = d.parou>18 and d.parou<48 and absf(d.c.rotation.y)<0.35 and d.c.basis.y.y>0.98 and d.c.motor.ligado and not d.c.motor.s.falhas.has("disco")
			var alvo: Array = ALVO[id]
			if alvo[0]>0:
				certo = certo and d["100"]>0 and absf(d["100"]/alvo[0]-1)<alvo[1]
			print("%s  %-10s 0-60 %5.1f s   0-100 %5.1f s (publicado %s)   maior %5.1f km/h   80-0 %4.1f m   disco %d °C   rumo %.2f"%["OK " if certo else "ERRO",id,d["60"],d["100"],alvo[0] if alvo[0]>0 else "-",d.v,d.parou,d.c.motor.s.temp_disco,d.c.rotation.y])
			if not certo:
				erros += 1
				push_error(id)
		quit(erros)
	return false
