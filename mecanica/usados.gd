extends RefCounted

const Sim = preload("res://mecanica/simulador.gd")
const Oficina = preload("res://mecanica/oficina.gd")
const TESTES = ["partida","acelerar","lataria"]
const COR = {"azul":Color("6592e5"),"branca":Color.WHITE,"preta":Color("080b11")}
var oferta
var achados := {}
var pistas := {}
var ligado := false
var segundos := 60.0
var giro := 0.0
var atual := ""
var confirmar := false
var valor := 0
var desconto := 0
var vendido := false

func preparar(s: Dictionary):
	var rng := RandomNumberGenerator.new()
	rng.seed = 99337 + int(s.anuncio)
	oferta = Sim.new("gol" if s.carro=="gol_turbo" else "gol_turbo")
	oferta.s.km = rng.randi_range(83000,215000)
	oferta.s.temp = 27.0
	oferta.s.litros = rng.randi_range(6,23)
	var fumaca: String = ["aneis","junta","bicos"][rng.randi_range(0,2)]
	if rng.randf()<0.65:
		pistas.partida = "tuchos"
		oferta.s.historico.ruidos = ["tec"]
	if rng.randf()<0.68 or pistas.is_empty():
		pistas.acelerar = fumaca
		oferta.s.historico.fumaca = {"aneis":"azul","bicos":"preta","junta":"branca"}[fumaca]
	if rng.randf()<0.48:
		pistas.lataria = "barra"
		oferta.s.historico.pintura = ["para-lama"]
		oferta.s.historico.sinistros = ["esquerda"]
		oferta.s.desvio = -0.084
	for id in pistas.values():
		oferta.danificar(id)
	oferta.s.desgaste.cabo = rng.randf_range(0.55,0.9998)
	oferta.s.desgaste.disco = rng.randf_range(0.25,0.83)
	oferta.eventos.clear()
	# O atual entra como parte do pagamento. Cada avaria reduz a avaliação.
	valor = 2480 if oferta.s.carro=="gol_turbo" else 620
	for id in s.falhas:
		valor += roundi(Oficina.PECAS[id][3]*0.26)

func examinar(id: String) -> String:
	if segundos<=0 or not id in TESTES:
		return ""
	if id=="acelerar" and not ligado:
		return "Dê partida primeiro"
	confirmar = false
	atual = id
	if id=="partida":
		ligado = true
	if id=="acelerar":
		giro = 2.0
	if not pistas.has(id):
		return {"partida":"Marcha lenta regular","lataria":"Frestas e pintura uniformes","acelerar":"Escape limpo"}[id]
	var chave: String = pistas[id]
	if not achados.has(chave):
		achados[chave] = roundi(Oficina.PECAS[chave][3]*0.43)
	return {"tuchos":"Tec-tec na lenta   •   Tuchos com folga","aneis":"Fumaça azul   •   Queima de óleo","junta":"Branca densa   •   Líquido nos cilindros","bicos":"Fumaça preta   •   Mistura rica","barra":"Cor diferente   •   Indício de colisão"}[chave]

func negociar():
	if segundos<=0: return
	desconto = 0
	for v in achados.values():
		desconto += v
	desconto = mini(desconto,valor-120)
	confirmar = false

func comprar(s: Dictionary) -> bool:
	if vendido or not confirmar or s.saldo<valor-desconto:
		return false
	vendido = true
	for chave in ["saldo","mapa","recordes","vagas","nivel","novato","emb_tela","volume","som","sensor","divida"]:
		oferta.s[chave] = s[chave]
	oferta.s.saldo -= valor-desconto
	oferta.s.anuncio = s.anuncio+1
	s.merge(oferta.s.duplicate(true),true)
	return true
