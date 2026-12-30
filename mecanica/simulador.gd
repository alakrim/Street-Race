extends RefCounted

const Oficina = preload("res://mecanica/oficina.gd")
const RPM := 60.0 / TAU
# Quanto as peças aguentam a mais numa batida (1,0 era a primeira versão).
const DUREZA := 1.18
# O que a ficha do carro não disser vale assim.
const COMUM := {
	"embreagem_nm":198.0, "troca_giro":[5250,1720], "turbo_giro":[1750,3550],
	"pressao_bar":0.0, "inercia":0.21, "cg":0.055, "motor_atras":false, "atrito":1.0, "ar":[0.3,2.0], "som":"linha"
}
var ficha: Dictionary
var s := {
	"versao":1,"carro":"gol","vagas":{},"anuncio":0,"divida":0,"orcamento":-1, "saldo":3200, "km":0.0, "mapa":"vila_nova", "recordes":{}, "temp":78.0,
	"temp_disco":33.0, "temp_freio":32.0, "agua":1.0, "oleo":1.0,
	"litros":36.0, "carga":1.0, "desvio":0.0, "falhas":{}, "desgaste":{},
	"resistencia":{}, "historico":{}, "nivel":0, "novato":true, "emb_tela":false,
	"volume":0.8, "som":true, "sensor":true
}
# Níveis de direção: 0 automático, 1 manual fácil, 2 manual completo.
const NIVEIS := ["Automático","Manual fácil","Manual completo"]
var eventos: Array[String] = []
var marcha := 1
var rpm := 950.0
var ligado := true
var ponto := 0.53
var pedal := 1.0
var ultimo_pedal := 1.0
var direcao := 0.0
var patina := false
var travou := false
var aquecedor := false
var freio_util := 1.0
var troca := 0.0
var corte := false
var pressao := 0.0
var tecla := 0.0

func configurar():
	ficha = COMUM.duplicate()
	ficha.merge(ler_ficha(s.carro),true)

static func ler_ficha(id: String) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string("res://mecanica/fichas/%s.json"%id))

# Com o cabo rompido não há embreagem, então nenhuma assistência funciona.
func auxilio() -> int:
	return 2 if s.falhas.has("cabo") else s.nivel

func tem_abs() -> bool:
	return ficha.abs or s.nivel<2

# Embreagem por botão (volume ou tecla). Pisa rápido e solta sozinha:
# acima do ponto solta depressa; dentro da faixa de acoplamento solta mais
# devagar quando o giro está baixo e segura se o motor ameaça morrer.
func embreagem_botao(segurando: bool, dt: float, roda: float) -> float:
	if segurando:
		tecla = minf(1.0,tecla+dt*9.0)
		return tecla
	var taxa := 4.0
	if marcha!=0 and ligado and tecla<=ponto+0.22:
		var alvo := absf(roda*relacao(marcha)*RPM)
		if absf(alvo-rpm)<250:
			taxa = 4.0
		elif rpm<800:
			taxa = 0.0
		else:
			taxa = lerpf(0.3,1.7,clampf((rpm-1050)/1300,0,1))
	tecla = maxf(0.0,tecla-dt*taxa)
	return tecla

func _init(carro := "gol"):
	s.carro = carro
	configurar()
	s.historico = ficha.historico.duplicate(true)
	for id in Oficina.PECAS:
		s.desgaste[id] = 0.0
		s.resistencia[id] = 1.0

func danificar(id: String):
	if not s.falhas.has(id):
		s.falhas[id] = snappedf(s.km,0.01)
		eventos.append(id)

func gastar(id: String, quantidade: float):
	if not s.falhas.has(id):
		s.desgaste[id] += quantidade / s.resistencia[id]
		if s.desgaste[id] >= 1:
			danificar(id)

func impacto(zona: String, velocidade: float):
	if velocidade < 3.2:
		return
	eventos.append("impacto")
	s.historico.sinistros.append(zona)
	if s.historico.sinistros.size() > 20:
		s.historico.sinistros.pop_front()
	# Encostão gasta pouco; o peso cheio vem só nas batidas de verdade.
	var forca := velocidade*lerpf(0.35,1.0,smoothstep(3.8,6.5,velocidade))
	match zona:
		"esquerda","direita":
			gastar("barra", forca/(5.5*DUREZA))
			if s.falhas.has("barra"):
				s.desvio = (1 if zona == "direita" else -1) * clampf(velocidade/(48*DUREZA),0.085,0.23)
			if velocidade > 12*DUREZA:
				gastar("tanque" if ficha.motor_atras else "radiador", forca/(15*DUREZA))
		# Com o motor atrás, o tanque fica na frente e o radiador de óleo na traseira.
		"frente": gastar("tanque" if ficha.motor_atras else "radiador", forca/((14 if ficha.motor_atras else 7)*DUREZA))
		"fundo": gastar("carter", forca/(11*DUREZA))
		"traseira": gastar("radiador" if ficha.motor_atras else "tanque", forca/((9 if ficha.motor_atras else 14)*DUREZA))
		"lateral": gastar("pneus", forca/(24*DUREZA))

func partida() -> bool:
	if ligado or s.falhas.has("bloco") or s.carga < 0.06 or s.litros <= 0:
		return false
	s.carga -= 0.06
	rpm = 1120
	ligado = true
	eventos.append("partida")
	return true

func relacao(m: int) -> float:
	return (-ficha.re if m < 0 else ficha.marchas[m]) * ficha.diferencial

func engatar(m: int, roda: float, embreagem: float, assistida := false) -> bool:
	if m < -1 or m >= ficha.marchas.size() or m == marcha:
		return false
	if s.falhas.has("cabo"):
		embreagem = 0.0
		assistida = false
	var alvo := roda * relacao(m) * RPM
	# A assistência recusa a marcha que arranharia ou estouraria o motor.
	if assistida and m != 0 and (alvo < -450 or alvo > ficha.corte+300):
		eventos.append("recusada")
		return false
	var tolerancia := 95 if s.falhas.has("sincrono") else 285
	if m != 0 and (alvo < -450 or (not assistida and embreagem < 0.85 and absf(alvo-rpm) > tolerancia)):
		eventos.append("arranhou")
		gastar("sincrono", 0.36)
		return false
	marcha = m
	troca = 0.21 if assistida else 0.0
	return true

func curva(r: float) -> float:
	var a: Array = ficha.torque_nm
	for i in range(1,a.size()):
		if r < a[i][0]:
			return lerpf(a[i-1][1],a[i][1],inverse_lerp(a[i-1][0],a[i][0],r))
	return 0.0

func termica(dt: float, gas: float, v: float, freio: float):
	var f: Dictionary = s.falhas
	s.km += absf(v)*dt/1000
	if ligado:
		s.carga = minf(1, s.carga+dt*0.009)
		var consumo := 1.56 if f.has("bicos") else 1.0
		s.litros = maxf(0,s.litros-dt*consumo*(0.00021 + gas*rpm*0.0000014 + (0.25 if f.has("tanque") else 0.0)))
		s.agua = maxf(0,s.agua-dt*((0.04/DUREZA if f.has("radiador") else 0.0)+(0.03 if f.has("junta") else 0.0)))
		s.oleo = maxf(0,s.oleo-dt*(0.042 if f.has("carter") else (0.004*gas if f.has("aneis") else 0.000001)))
		gastar("radiador",dt*0.0000008)
		if s.temp >= 115:
			gastar("junta",dt*(s.temp-114)/88)
		if s.temp > 137 or s.oleo < 0.12:
			gastar("bloco",dt*0.24)
		if f.has("bloco") or s.litros <= 0:
			ligado = false
			rpm = 0
	elif s.carga < 0.06:
		danificar("bateria")
	var calor := (0.26+gas*rpm/3300*(1+pressao*0.49)) if ligado else 0.0
	var valvula := clampf((s.temp-84)/11,0,1)
	var dissipacao: float = valvula*s.agua*(1.16+absf(v)*0.075)*s.resistencia.radiador
	if aquecedor and s.agua > 0.05:
		dissipacao += 0.54
	s.temp = maxf(25,s.temp+dt*(calor-dissipacao-0.0015*(s.temp-25)))
	s.temp_freio += dt*(freio*absf(v)*1.25-(s.temp_freio-25)*0.048)
	if s.temp_freio > 320:
		gastar("freios",dt*0.09)
	freio_util = clampf(1-(s.temp_freio-260)/300,0.22,1)*(0.65 if f.has("freios") else 1.0)
	gastar("pneus",dt*absf(v)*(0.000001 + absf(s.desvio)*0.002 + (0.001 if travou else 0.0)))

# roda em rad/s, v em m/s, torque no eixo de entrada do câmbio em N·m.
# assistida cuida da embreagem; trocas também escolhe as marchas.
func passo(dt: float, roda: float, v: float, gas: float, emb: float, freio: float, volante: float, assistida: bool, trocas := true) -> float:
	termica(dt,gas,v,freio)
	var d: Dictionary = ficha.direcao
	var pedido: float = signf(volante)*maxf(0,absf(volante)-d.folga)/(1.0-d.folga)
	direcao = lerpf(direcao,clampf(pedido+s.desvio,-1,1),1-exp(-dt/d.atraso))
	travou = not tem_abs() and freio*freio_util > 0.86 and absf(v)>3 and absf(roda)*ficha.raio_m < absf(v)*0.35
	ponto = clampf(0.53+s.desgaste.disco*0.13-(s.temp_disco-35)*0.0008,0.24,0.77)
	gastar("cabo",maxf(0,emb-ultimo_pedal)/9500.0)
	ultimo_pedal = emb
	if s.falhas.has("cabo"):
		emb = 0.0
		assistida = false
	pedal = emb
	troca = maxf(troca-dt,0)
	if assistida and marcha != 0:
		if trocas and troca == 0 and marcha > 0:
			if roda*relacao(marcha)*RPM > ficha.troca_giro[0] and marcha < ficha.marchas.size()-1 and absf(v)>9:
				engatar(marcha+1,roda,1,true)
			elif marcha > 1 and absf(roda*relacao(marcha)*RPM) < ficha.troca_giro[1]:
				engatar(marcha-1,roda,1,true)
		var aux := (1.0-clampf(absf(v)/2.6,0,1))*(1.0-clampf((rpm-950)/1100,0,1))
		pedal = maxf(pedal,maxf(aux,clampf(troca*7,0,1)))
		if freio>0.72 and (travou or absf(v)<5):
			pedal = 1.0
		# Rodada ou parada brusca: solta o motor antes que ele morra.
		pedal = maxf(pedal,clampf((820-rpm)/220,0,1))
	var fator := smoothstep(ponto+0.22,ponto-0.36,pedal) if marcha != 0 else 0.0
	var alvo := roda*relacao(marcha)*RPM
	var dif := (rpm-alvo)/RPM
	var limite: float = ficha.embreagem_nm*fator*clampf(1-(s.temp_disco-180)/260,0.17,1)
	if s.falhas.has("disco"):
		limite *= 0.32
	var torque := clampf(dif*2.7,-limite,limite)
	patina = absf(dif)>16 and absf(torque)>5
	s.temp_disco += dt*(absf(torque*dif)/(1250*pow(ficha.embreagem_nm/198.0,1.5)) - (s.temp_disco-25)*0.024)
	gastar("disco",dt*absf(torque*dif)*(0.000000004 if s.temp_disco<190 else 0.000006))
	if not ligado:
		pressao = 0.0
		rpm = 0
		return torque
	if alvo > ficha.corte+700 and fator > 0.68:
		danificar("valvulas")
		if alvo > 10000:
			gastar("bloco",dt*1.6)
	var acelerador := maxf(gas,clampf((990-rpm)/480,0,0.68))
	if troca > 0:
		# Na redução assistida, acelera para igualar o giro antes de acoplar.
		acelerador = 1.0 if assistida and marcha != 0 and alvo > rpm+150 else 0.0
	corte = rpm > ficha.corte
	var motor := 0.0 if corte else curva(rpm)*acelerador
	if ficha.pressao_bar>0:
		var limite_bar: float = ficha.pressao_bar*gas*smoothstep(ficha.turbo_giro[0],ficha.turbo_giro[1],rpm)
		pressao = lerpf(pressao,limite_bar,1-exp(-dt*(1.9 if limite_bar>pressao else 6.0)))
		motor *= 1+pressao*0.77
	if s.falhas.has("bicos"):
		motor *= 0.82
	if s.falhas.has("tuchos"):
		motor *= 0.89
	if s.falhas.has("junta"):
		motor *= 0.61
	if s.falhas.has("valvulas"):
		motor *= 0.43
	var arrasto: float = (8+rpm*0.0048)*ficha.atrito
	rpm = clampf(rpm+dt*(motor-arrasto-torque)*RPM/ficha.inercia,0,11000)
	if rpm < 420:
		ligado = false
		rpm = 0
		eventos.append("apagou")
	return torque
