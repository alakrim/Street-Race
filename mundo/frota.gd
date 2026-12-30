extends RefCounted

# Carros reais. Medidas em metros: eixo é a distância do centro ao eixo e
# bitola é a posição lateral da roda. As fichas valem para o ano indicado.
# Centro e eixo do volante do Gol, medidos na malha.
const VOLANTE := Vector3(-0.299,0.853,-0.624)
const COLUNA := Vector3(0,-0.159,-0.987)
# Olhos de quem dirige.
const OLHOS := Vector3(-0.31,1.13,0.30)

const CARROS := {
	"gol": {"nome":"VW Gol 1.6 Mi","ano":2000,"eixo":1.234,"bitola":0.712,"raio":0.292,"roda":"calota","sem":"emb_turbo"},
	"gol_turbo": {"arquivo":"gol","nome":"VW Gol 1.0 16V Turbo","ano":2001,"eixo":1.234,"bitola":0.712,"raio":0.292,"roda":"liga","sem":"emb_16"},
	"chevette": {"nome":"Chevrolet Chevette SL","ano":1976,"mascara":"res://mundo/carros/chevette_mascara.png","eixo":1.1975,"bitola":0.664,"raio":0.293},
	"spazio": {"nome":"Fiat 147 Spazio TR","ano":1983,"eixo":1.1125,"bitola":0.672,"raio":0.277},
	"uno": {"nome":"Fiat Uno Mille","ano":1996,"eixo":1.1805,"bitola":0.660,"raio":0.279},
	"kadett": {"nome":"Chevrolet Kadett SL/E","ano":1989,"eixo":1.260,"bitola":0.698,"raio":0.290},
	"fusca": {"nome":"VW Fusca 1300","ano":1969,"eixo":1.200,"bitola":0.645,"raio":0.312},
}
const ARQUIVOS := {
	"gol": preload("res://mundo/carros/gol.glb"),
	"chevette": preload("res://mundo/carros/chevette.glb"),
	"spazio": preload("res://mundo/carros/spazio.glb"),
	"uno": preload("res://mundo/carros/uno.glb"),
	"kadett": preload("res://mundo/carros/kadett.glb"),
	"fusca": preload("res://mundo/carros/fusca.glb"),
}

# Cores de época, com o quanto cada tinta é metálica.
const CORES := {
	"chevette": [["c9b98a",0.0],["b5541f",0.0],["6d7f3a",0.0]],
	"spazio": [["24356b",0.35],["9c1b1f",0.0],["c9ccce",0.6]],
	"uno": [["d3d6d5",0.0],["8f1d22",0.0],["2f5d4e",0.35]],
	"kadett": [["2f4a63",0.5],["7d1420",0.35],["b9bdc0",0.65]],
	"fusca": [["7f9aa6",0.0],["d8cfb4",0.0],["b5402a",0.0]],
}

# Sorteia rivais diferentes entre si. O Gol fica reservado ao jogador.
static func rivais(quantos: int, semente := -1) -> Array:
	var sorte := RandomNumberGenerator.new()
	if semente>=0:
		sorte.seed = semente
	else:
		sorte.randomize()
	var ids := CORES.keys()
	var grade := []
	for i in quantos:
		var id: String = ids.pop_at(sorte.randi_range(0,ids.size()-1))
		var tinta: Array = CORES[id][sorte.randi_range(0,CORES[id].size()-1)]
		grade.append({"id":id,"cor":Color(tinta[0]),"metalica":tinta[1]})
	return grade
