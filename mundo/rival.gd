extends "res://mundo/chassi.gd"

var pista
var pos := 0
var metros := 0
var faixa := 0.0
var ritmo := 1.0
var parado := 0.0
var visual
var vapor
var chegou := false
var ultimo := -1

func iniciar(circuito,lado: float,inicio: int,carro := "gol"):
	pista = circuito
	faixa = lado
	pos = inicio
	metros = inicio
	montar(preload("res://mecanica/simulador.gd").new(carro))
	comandos = {"gas":0.0,"freio":0.0,"emb":0.0,"volante":0.0,"mao":true}
	position = pista.ponto(pos,faixa,0.05)
	basis = pista.base(pos)
	ritmo = 0.88 if lado<0 else 0.98
	motor.s.resistencia.radiador = motor.ficha.ia.confiabilidade*ritmo
	ritmo *= motor.ficha.ia.ritmo

func pilotar(dt: float, jogador: Node3D):
	var i: int = pista.proximo(position,pos)
	metros += posmod(i-pos+pista.n/2,pista.n)-int(pista.n/2)
	pos = i
	pista.piso(self,pos)
	if pos in pista.lombadas and speed>8 and ultimo!=pos:
		ultimo = pos
		motor.impacto("fundo",speed)
	if metros>=pista.n*2:
		chegou = true
	var avaria: bool = motor.s.temp>118 or not motor.ligado
	var alvo: float = faixa
	if avaria or chegou:
		alvo = signf(faixa)*5.7
	var alcance := clampi(roundi(6+speed*0.49),7,19)
	var local := to_local(pista.ponto(pos+alcance,alvo))
	var curvatura := 2.0*local.x/maxf(5,local.length_squared())
	comandos.volante = clampf(atan(2.0*motor.ficha.eixo*curvatura)*(1+speed*speed*0.0038)/max_steering_angle*1.35,-1,1)
	var curva: float = pista.tangentes[pos].angle_to(pista.tangentes[(pos+34)%pista.n])
	var meta := lerpf(24,10.5,clampf(curva*0.98,0,1))*ritmo
	for k in pista.lombadas:
		if k-pos>=-2 and k-pos<37:
			meta = minf(meta,7.8)
	var outro := to_local(jogador.position)
	if outro.z>0 and outro.z<13 and absf(outro.x)<3.5:
		meta *= 1.1
		motor.s.temp += dt*(1.0-motor.ficha.ia.confiabilidade)*comandos.gas*7.0
	if outro.z<0 and outro.z>-8 and absf(outro.x)<2.1:
		meta = minf(meta,jogador.speed*0.83)
	if avaria or chegou:
		meta = 0 if absf(local.x)<0.8 or speed<2 else 4
	var erro := meta-speed
	comandos.gas = clampf(erro*0.39,0,1)
	comandos.freio = clampf(-erro*0.22,0,0.78)
	comandos.mao = meta==0
	visual.frear(comandos.freio>0.15)
	vapor.emitting = motor.s.temp>106
	motor.s.temp += dt*comandos.gas*maxf(0,motor.ficha.ia.carga_termica-1)
	if speed<0.7 and meta>4:
		parado += dt
		if parado>2.6 and jogador.position.distance_to(position)>10:
			reposicionar(pista,pos,faixa)
			parado = 0
	else:
		parado = 0
	motor.eventos.clear()
