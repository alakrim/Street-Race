extends SceneTree
var j
var t := 0
var bloqueio := 0
var pico := 0.0
var bloqueio_abs := 0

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
		# O Gol 1.6 não tem ABS: o teste de bloqueio usa o manual completo.
		j.sim.s.nivel = 2
		j.comandos.emb = 1.0
		j.comandos.gas = 0.0
		j.comandos.freio = 1.0
	if t>650 and c.get_drivetrain_spin()==0 and c.speed>4 and j.sim.travou:
		bloqueio += 1
		pico = maxf(pico,c.speed)
	if t==975:
		print("Bloqueio por %.2f s a partir de %.1f km/h"%[bloqueio/120.0,pico*3.6])
		if not (bloqueio>20 and pico>6 and c.speed<1 and j.sim.ligado):
			quit(1)
		j.sim.s.nivel = 0
		c.reposicionar(j.pista,0)
		j.comandos.emb = 0.0
		j.comandos.freio = 0.0
		j.comandos.gas = 1.0
	if t==1505:
		pico = c.speed
		j.comandos.gas = 0.0
		j.comandos.freio = 1.0
	if t>1505 and c.get_drivetrain_spin()==0 and c.speed>4:
		bloqueio_abs += 1
	if t==1830:
		print("Com ABS: roda parada por %.2f s a partir de %.1f km/h, %.1f km/h no fim"%[bloqueio_abs/120.0,pico*3.6,c.speed*3.6])
		quit(0 if bloqueio_abs<12 and pico>6 and c.speed<1 and j.sim.ligado else 1)
	return false
