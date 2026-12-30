extends SceneTree
const Sim = preload("res://mecanica/simulador.gd")
const Usados = preload("res://mecanica/usados.gd")
var erros := 0

func exigir(ok: bool, texto: String):
	if not ok:
		erros += 1
		push_error(texto)

func _init():
	var tipos := {}
	for i in 20:
		var j = Sim.new()
		j.s.anuncio = i
		var m = Usados.new()
		m.preparar(j.s)
		var impulso = Sim.new()
		m.confirmar = true
		exigir(m.comprar(impulso.s) and impulso.s.falhas.size()==m.pistas.size() and impulso.s.saldo==3200-m.valor,"Compra sem vistoria")
		exigir(not m.comprar(impulso.s),"Impedir compra duplicada")
		var n = Usados.new()
		n.preparar(j.s)
		n.examinar("acelerar")
		exigir(n.achados.is_empty(),"Não acelerar antes de ligar")
		for id in n.TESTES:
			n.examinar(id)
			n.examinar(id)
		for p in n.achados:
			tipos[p] = true
		n.negociar()
		var preco: int = n.valor-n.desconto
		exigir(n.pistas==m.pistas and n.desconto>0 and n.achados.size()==n.pistas.size(),"Mesma oferta e desconto por evidência")
		exigir(not n.comprar(j.s),"Confirmação exigida")
		n.confirmar = true
		exigir(n.comprar(j.s) and j.s.saldo==3200-preco and j.s.carro=="gol_turbo","Compra com vistoria")
		j.configurar()
		j.marcha = 3
		for t in 240:
			j.passo(1.0/120,85,25,1,0,0,0,false)
		exigir(j.pressao>0.4,"Enchimento de turbina")
		var expirado = Usados.new()
		expirado.preparar(j.s)
		expirado.segundos = 0
		expirado.examinar("partida")
		exigir(not expirado.ligado,"Tempo esgotado")
	print("20 ofertas, defeitos verificados ",tipos.keys()," erros ",erros)
	quit(erros)
