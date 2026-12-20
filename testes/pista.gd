extends SceneTree

var cena
var t := 0
var max_v := 0.0

func _initialize():
	cena = load("res://pista.tscn").instantiate()
	cena.teste = true
	root.add_child(cena)
	cena.set_physics_process(false)

func _physics_process(_dt):
	t += 1
	cena.set_physics_process(false)
	var c = cena.carro
	if c==null:
		quit(2)
		return false
	if t > 120:
		cena.comandos.gas = 1.0
	if t%60 == 0:
		print(t, " ", c.position, " v=", snappedf(c.speed*3.6,0.1)," roda=",snappedf(c.get_drivetrain_spin(),0.1)," rpm=",int(c.motor.rpm), " m=",c.motor.marcha, " torque=",int(c.clutch_torque)," f=",c.motor.s.falhas)
	max_v = maxf(c.speed,max_v)
	if t==1300:
		quit(0 if max_v>13 and c.motor.s.falhas.size()>0 else 1)
	return false
