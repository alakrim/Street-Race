extends SceneTree

var j
var t := 0

func _initialize():
	j = load("res://pista.tscn").instantiate()
	j.teste = true
	# "-- farol" corre no outro mapa e "-- hilux", com outro carro.
	var mapa := "vila_nova"
	for a in OS.get_cmdline_user_args():
		if FileAccess.file_exists("res://mecanica/fichas/%s.json"%a):
			j.sim = load("res://mecanica/simulador.gd").new(a)
		else:
			mapa = a
	j.sim.s.mapa = mapa
	root.add_child(j)

func _physics_process(_dt):
	t += 1
	if t<100: return false
	var c = j.carro
	var p = j.pista
	var i: int = j.pos
	var k := clampi(roundi(6+c.speed*0.52),7,19)
	var local: Vector3 = c.to_local(p.ponto(i+k,0))
	var curva: float = p.tangentes[i].angle_to(p.tangentes[(i+30)%p.n])
	var v: float = atan(4*j.sim.ficha.eixo*local.x/maxf(5,local.length_squared()))*(1+c.speed*c.speed*0.0038)/c.max_steering_angle*1.35
	var meta := lerpf(23,10.5,clampf(curva,0,1))
	for alvo in p.lombadas:
		if alvo-i in range(-2,41): meta = minf(meta,7)
	j.hud.p.dir = clampf(v,-1,1)
	j.hud.p.gas = clampf((meta-c.speed)*0.4,0,1)
	j.hud.p.freio = clampf((c.speed-meta)*0.22,0,0.78)
	if t%600==0:
		print("%d s  %d m  %.1f km/h  rivais %d e %d  falhas "%[t/120,j.metros,c.speed*3.6,j.rivais[0].metros,j.rivais[1].metros],j.sim.s.falhas)
	if j.resultado!="":
		print(j.resultado,"   ",j.sim.s.carro," contra ",j.rivais.map(func(r): return "%s %d m"%[r.motor.s.carro,r.metros]),"  avarias ",j.sim.s.falhas.keys())
		quit(0 if j.sim.s.recordes.keys()==[j.pista.id] and j.hud.tela=="oficina" and j.sim.s.saldo>3200 and j.rivais[0].metros>1200 and j.rivais[1].metros>1200 else 1)
	elif t>120*200:
		quit(1)
	return false
