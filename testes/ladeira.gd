extends SceneTree
var j
var t := 0
var inicial: Vector3
var erro := 0
func _initialize():
	j = load("res://pista.tscn").instantiate()
	j.teste = true
	root.add_child(j)

func _physics_process(_dt):
	t += 1
	j.set_physics_process(false)
	var c = j.carro
	if t==20:
		c.reposicionar(j.pista,88)
		j.comandos.mao = true
	if t==180:
		inicial = c.position
	if t==540:
		var recuo: float = c.position.distance_to(inicial)
		print("Recuo com freio de mão em 3 s = %.3f m" % recuo)
		if recuo>0.25: erro += 1
		j.comandos.gas = 0.78
	if t==590:
		j.comandos.mao = false
	if t==1000:
		print("Saída em ladeira = %.1f km/h" % (c.speed*3.6))
		if c.speed<4 or not j.sim.ligado or c.local_velocity.z>0: erro += 1
		quit(erro)
	return false
