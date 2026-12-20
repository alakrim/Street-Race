extends SceneTree
var j
var t := 0
var bloqueio := 0
var pico := 0.0

func _initialize():
	j = load("res://pista.tscn").instantiate()
	j.teste = true
	root.add_child(j)

func _physics_process(_dt):
	t += 1
	j.set_physics_process(false)
	var c = j.carro
	if t==120:
		j.comandos.gas = 1.0
	if t==650:
		j.comandos.gas = 0.0
		j.comandos.freio = 1.0
	if t>650 and c.get_drivetrain_spin()==0 and c.speed>4 and j.sim.travou:
		bloqueio += 1
		pico = maxf(pico,c.speed)
	if t==975:
		print("Bloqueio por %.2f s a partir de %.1f km/h"%[bloqueio/120.0,pico*3.6])
		quit(0 if bloqueio>20 and pico>6 and c.speed<1 and j.sim.ligado else 1)
	return false
