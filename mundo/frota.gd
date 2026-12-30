extends RefCounted

# Carros reais. Medidas em metros: eixo é a distância do centro ao eixo e
# bitola é a posição lateral da roda. capo é a câmera de dentro dos carros sem painel próprio. As fichas valem para o ano indicado.
# Centro e eixo do volante do Gol, medidos na malha.
const VOLANTE := Vector3(-0.299,0.853,-0.624)
const COLUNA := Vector3(0,-0.159,-0.987)
# Olhos de quem dirige.
const OLHOS := Vector3(-0.31,1.13,0.30)
# As faixas do jogo. Os rivais saem da mesma faixa do carro de quem joga.
const FAIXAS := ["Para começar","Intermediários","Modernos"]
# Carros que se pode dirigir, na ordem da tela de escolha.
const GARAGEM := [["fusca","uno","gol"],["palio","golf","hilux"]]
const GRADE := [["fusca","uno","gol","chevette","spazio","kadett"],["palio","golf","hilux","gol_turbo"]]
# Cor do carro de quem joga: [tinta, quanto é metálica].
const COR := {
	"gol": ["7d1118",0.0], "gol_turbo": ["8d9397",0.7], "fusca": ["7f9aa6",0.0], "uno": ["2f5d4e",0.35],
	"palio": ["b3171c",0.0], "golf": ["23262b",0.40], "hilux": ["b4b8bb",0.65]
}

const CARROS := {
	"gol": {"nome":"VW Gol 1.6 Mi","ano":2000,"eixo":1.234,"bitola":0.690,"raio":0.289,"comprimento":3.883,"altura":1.415,"roda":"calota","sem":"emb_turbo"},
	"gol_turbo": {"arquivo":"gol","nome":"VW Gol 1.0 16V Turbo","ano":2001,"eixo":1.234,"bitola":0.690,"raio":0.289,"comprimento":3.883,"altura":1.415,"roda":"liga","sem":"emb_16"},
	"chevette": {"nome":"Chevrolet Chevette SL","ano":1976,"eixo":1.1975,"bitola":0.664,"raio":0.293,"comprimento":4.120,"altura":1.320},
	"spazio": {"nome":"Fiat 147 Spazio TR","ano":1983,"eixo":1.1125,"bitola":0.672,"raio":0.277,"comprimento":3.742,"altura":1.350},
	"uno": {"nome":"Fiat Uno Mille","ano":1991,"eixo":1.1805,"bitola":0.660,"raio":0.279,"comprimento":3.692,"altura":1.445,"capo":Vector3(0,1.17,-0.84)},
	"kadett": {"nome":"Chevrolet Kadett SL/E","ano":1989,"eixo":1.260,"bitola":0.698,"raio":0.290,"comprimento":3.998,"altura":1.390},
	"fusca": {"nome":"VW Fusca 1300","ano":1969,"eixo":1.200,"bitola":0.645,"raio":0.312,"comprimento":4.026,"altura":1.500,"capo":Vector3(0,1.20,-0.72)},
	"palio": {"nome":"Fiat Palio Fire","ano":2008,"eixo":1.1865,"bitola":0.700,"raio":0.277,"comprimento":3.827,"altura":1.433,"capo":Vector3(0,1.17,-0.88)},
	"golf": {"nome":"VW Golf GTI","ano":2004,"eixo":1.2555,"bitola":0.7565,"raio":0.316,"comprimento":4.149,"altura":1.439,"capo":Vector3(0,1.17,-0.84)},
	"hilux": {"nome":"Toyota Hilux SRV 3.0","ano":2012,"eixo":1.5425,"bitola":0.770,"raio":0.384,"comprimento":5.260,"altura":1.860,"capo":Vector3(0,1.50,-1.18)},
}
const ARQUIVOS := {
	"gol": preload("res://mundo/carros/gol.glb"),
	"chevette": preload("res://mundo/carros/chevette.glb"),
	"spazio": preload("res://mundo/carros/spazio.glb"),
	"uno": preload("res://mundo/carros/uno.glb"),
	"kadett": preload("res://mundo/carros/kadett.glb"),
	"fusca": preload("res://mundo/carros/fusca.glb"),
	"palio": preload("res://mundo/carros/palio.glb"),
	"golf": preload("res://mundo/carros/golf.glb"),
	"hilux": preload("res://mundo/carros/hilux.glb"),
}

# Cores de época, com o quanto cada tinta é metálica.
const CORES := {
	"gol": [["7d1118",0.0],["d9dad6",0.0],["2b3f5c",0.4]],
	"gol_turbo": [["8d9397",0.7],["15171a",0.3]],
	"chevette": [["c9b98a",0.0],["b5541f",0.0],["6d7f3a",0.0]],
	"spazio": [["24356b",0.35],["9c1b1f",0.0],["c9ccce",0.6]],
	"uno": [["cbccc7",0.0],["8f1d22",0.0],["2f5d4e",0.35]],
	"kadett": [["2f4a63",0.5],["7d1420",0.35],["b9bdc0",0.65]],
	"fusca": [["7f9aa6",0.0],["d8cfb4",0.0],["b5402a",0.0]],
	"palio": [["b3171c",0.0],["b4b8bb",0.65],["dcddda",0.0]],
	"golf": [["23262b",0.40],["a9adb1",0.70],["1f4a3c",0.45]],
	"hilux": [["b4b8bb",0.65],["1f2226",0.35],["dddeda",0.0]],
}

# Sorteia rivais diferentes entre si, da faixa do jogador e sem repetir o carro dele.
static func rivais(quantos: int, semente := -1, meu := "gol", faixa := 0) -> Array:
	var sorte := RandomNumberGenerator.new()
	if semente>=0:
		sorte.seed = semente
	else:
		sorte.randomize()
	var ids: Array = GRADE[faixa].duplicate()
	ids.erase(meu)
	var grade := []
	for i in quantos:
		var id: String = ids.pop_at(sorte.randi_range(0,ids.size()-1))
		var tinta: Array = CORES[id][sorte.randi_range(0,CORES[id].size()-1)]
		grade.append({"id":id,"cor":Color(tinta[0]),"metalica":tinta[1]})
	return grade
