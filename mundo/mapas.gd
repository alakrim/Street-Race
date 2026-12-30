extends RefCounted

# Os mapas do jogo. Cada um é uma volta fechada feita de duas metades iguais,
# cada metade virando 180°. Trechos: [metros, graus]. Os scripts de cenário e
# os arquivos de cada mapa só são carregados quando ele é o escolhido.
const PADRAO := "vila_nova"
const MAPAS := {
	"vila_nova": {
		"nome":"Vila Nova","curto":"VILA NOVA","regiao":"São Paulo",
		"resumo":"Rua de bairro com comércio, sobrados, fios e viaduto. Asfalto remendado, um trecho de terra e duas lombadas.",
		"cenario":"res://mundo/bairro.gd","largura":7.3,
		"trechos":[[34,0],[36,32],[18,0],[36,-32],[91,0],[52,90],[92,0],[40,90]],
		# [altura, início e fim da subida, início e fim da descida]
		"morros":[[10.5,27,156,322,450],[-4.0,490,570,645,752]],
		"lombadas":[182,601],"pocas":[[134,3.8],[317,-3.3],[694,3.75]],
		"terra":[490,555],"piso":"asfalto","aderencia":1.0,
		"treino":[88,112],"pedestre":[112,116,-8.4],
	},
	"farol": {
		"nome":"Ladeira do Farol","curto":"FAROL","regiao":"Pernambuco",
		"resumo":"Sítio histórico à beira-mar: casario colorido, coqueiros, igreja no alto e ladeiras fortes de paralelepípedo.",
		"cenario":"res://mundo/farol.gd","largura":6.3,
		"trechos":[[62,0],[45,90],[38,0],[32,-35],[30,0],[32,35],[56,0],[48,90],[30,0]],
		"morros":[[13.0,66,205,300,445]],
		"lombadas":[262,640],"pocas":[[20,3.2],[455,-3.0]],
		"terra":[],"piso":"pedra","aderencia":0.9,
		"treino":[112,136],"pedestre":[140,144,-7.4],
	},
}

static func valido(id) -> String:
	return id if MAPAS.has(id) else PADRAO

static func dados(id) -> Dictionary:
	return MAPAS[valido(id)]
