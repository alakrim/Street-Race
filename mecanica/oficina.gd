extends RefCounted

# Sintoma e causa ficam juntos para a oficina também servir como diário de bordo.
const PECAS = {
 "cabo": ["Cabo da embreagem", "Pedal sem resistência", "O cabo rompeu por fadiga. Só é possível engatar em movimento igualando a rotação do motor e a do câmbio.", 180, "batida", 0.37, 0.42],
 "aneis": ["Anéis de pistão", "Fumaça azul ao acelerar", "Os anéis gastos deixam passar óleo para a câmara. O nível cai e o motor pode travar.", 1380, "vapor", 0.36, 0.21],
 "bicos": ["Bicos injetores", "Fumaça preta ao acelerar", "Bicos sem vedação enriquecem a mistura. Aumenta o consumo e o motor perde força.", 480, "patina", 0.47, 0.15],
 "tuchos": ["Tuchos hidráulicos", "Tec-tec na marcha lenta", "A folga altera a abertura das válvulas. O motor rende menos e o comando pode se desgastar.", 420, "tec", 0.52, 0.19],
 "radiador": ["Radiador", "Vapor na dianteira", "A pancada abriu a colmeia. Sem líquido, o cabeçote pode empenar.", 440, "vapor", 0.50, 0.08],
 "barra": ["Barra de direção", "Carro puxando de lado", "A roda bateu na guia e mudou a convergência. Os pneus vão gastar por dentro.", 230, "batida", 0.21, 0.25],
 "disco": ["Disco de embreagem", "Giro sobe sem ganhar velocidade", "A meia embreagem gerou calor e gastou o revestimento. Pode perder a tração.", 540, "patina", 0.52, 0.38],
 "sincrono": ["Sincronizador", "Marcha arranhando", "O câmbio foi forçado com os eixos fora de rotação. O engate fica cada vez mais difícil.", 370, "raspa", 0.60, 0.49],
 "junta": ["Junta do cabeçote", "Fumaça branca densa", "A temperatura excessiva comprometeu a vedação. Líquido entra nos cilindros e a compressão cai.", 890, "vapor", 0.44, 0.19],
 "valvulas": ["Válvulas", "Motor falhando após redução", "A marcha curta forçou o motor acima do limite. As válvulas perderam vedação e potência.", 1160, "tec", 0.62, 0.16],
 "carter": ["Cárter", "Luz de óleo após raspada", "O fundo bateu na lombada e o óleo está vazando. Sem lubrificação o motor pode travar.", 310, "raspa", 0.47, 0.31],
 "bloco": ["Motor travado", "Motor não gira", "O calor ou a falta de óleo travou o conjunto. Precisa de retífica para voltar à pista.", 2840, "tec", 0.52, 0.24],
 "tanque": ["Tanque de combustível", "Cheiro de gasolina", "Impacto traseiro abriu um vazamento. Desligue e leve o carro à oficina.", 450, "batida", 0.52, 0.81],
 "bateria": ["Bateria", "Partida fraca", "Partidas seguidas esgotaram a bateria. Sem carga, o motor de partida não gira.", 295, "partida", 0.75, 0.18],
 "freios": ["Pastilhas de freio", "Pedal sem resposta", "Frenagens longas superaqueceram o material. Use freio-motor para aliviar as pastilhas.", 190, "patina", 0.82, 0.26],
 "pneus": ["Pneus dianteiros", "Perda de aderência", "A roda desalinhada ou travada gastou a banda. O carro escorrega mais nas curvas.", 580, "patina", 0.16, 0.29]
}
# Peças que mudam de lugar ou de nome conforme o carro.
const PROPRIAS = {
 "fusca": {
  "radiador": ["Radiador de óleo", "Cheiro de óleo quente na traseira", "A pancada atingiu o radiador de óleo, atrás do motor. No boxer a ar é ele que segura a temperatura.", 440, "vapor", 0.42, 0.88],
  "tanque": ["Tanque de combustível", "Cheiro de gasolina", "No Fusca o tanque fica na frente, sob o capô. A batida abriu um vazamento.", 450, "batida", 0.52, 0.16],
  "carter": ["Cárter", "Luz de óleo após raspada", "O fundo do motor bateu na lombada e o óleo está vazando. Sem lubrificação o motor pode travar.", 310, "raspa", 0.52, 0.86],
  "bloco": ["Motor travado", "Motor não gira", "O calor ou a falta de óleo travou o conjunto. Precisa de retífica para voltar à pista.", 2840, "tec", 0.52, 0.84],
  "valvulas": ["Válvulas", "Motor falhando após redução", "A marcha curta forçou o motor acima do limite. As válvulas perderam vedação e potência.", 1160, "tec", 0.66, 0.84],
  "junta": ["Junta do cabeçote", "Fumaça branca densa", "A temperatura excessiva comprometeu a vedação e a compressão caiu.", 890, "vapor", 0.36, 0.84],
  "bateria": ["Bateria", "Partida fraca", "Partidas seguidas esgotaram a bateria, que fica sob o banco de trás.", 295, "partida", 0.68, 0.62]
 },
 "hilux": {
  "tanque": ["Tanque de combustível", "Cheiro de diesel", "Impacto traseiro abriu um vazamento. Desligue e leve o carro à oficina.", 450, "batida", 0.40, 0.62]
 }
}
const OPCOES = ["Gambiarra", "Desmanche", "Original", "Reforçada"]
const CUSTO = [0.18, 0.52, 1.0, 1.48]

static func peca(id: String, carro := "gol") -> Array:
	return PROPRIAS.get(carro,{}).get(id,PECAS[id])

static func preco(id: String, tipo: int) -> int:
	return roundi(PECAS[id][3] * CUSTO[tipo])

static func reparar(s: Dictionary, id: String, tipo: int) -> bool:
	if not s.falhas.has(id) or tipo < 0 or tipo >= OPCOES.size():
		return false
	var valor := preco(id,tipo)
	if s.saldo < valor:
		return false
	s.saldo -= valor
	s.falhas.erase(id)
	# Vida incerta no desmanche. O próximo esforço usa esta margem.
	s.resistencia[id] = [0.25, randf_range(0.42,0.9), 1.0, 1.42][tipo]
	s.desgaste[id] = 0.0
	match id:
		"barra": s.desvio = 0.0
		"radiador", "junta": s.agua = 1.0
		"disco": s.temp_disco = 30.0
		"tuchos": s.historico.ruidos.clear()
		"aneis", "bicos":
			s.historico.fumaca = "limpa"
			s.oleo = 1.0
		"carter": s.oleo = 1.0
		"tanque": s.litros = 36.0
		"bateria": s.carga = 1.0
		"freios": s.temp_freio = 35.0
	if id=="junta": s.historico.fumaca = "limpa"
	if not s.falhas.has("radiador") and not s.falhas.has("junta"):
		s.temp = minf(s.temp, 90)
	return true

# Se faltar dinheiro, o jogador pode custear apenas o mínimo para correr.
static func socorro(s: Dictionary) -> int:
	var total := 60 if s.litros<1 else 0
	for id in s.falhas:
		total += preco(id,0)
	return maxi(0,total-int(s.saldo))

static func adiantar(s: Dictionary):
	var falta := socorro(s)
	s.divida += falta
	s.saldo += falta

static func premiar(s: Dictionary, valor: int) -> int:
	var parcela := mini(int(s.divida),valor/2)
	s.divida -= parcela
	s.saldo += valor-parcela
	return valor-parcela
