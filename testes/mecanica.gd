extends SceneTree
const Sim = preload("res://mecanica/simulador.gd")
const Oficina = preload("res://mecanica/oficina.gd")
var erros := 0

func verifica(ok: bool, texto: String):
	if not ok:
		erros += 1
		push_error(texto)
	else:
		print("OK  ",texto)

func _init():
	var m = Sim.new()
	for i in 120:
		m.passo(1.0/120,0,0,0,0,0,0,false)
	verifica(not m.ligado and m.partida(),"Estol e partida")
	for i in 3:
		m.engatar(2,0,0)
	verifica(m.s.falhas.has("sincrono") and m.marcha == 1,"Arranhado e desgaste")
	m.rpm = 3000
	verifica(m.engatar(2,3000/(m.RPM*m.relacao(2)),0),"Engate por rotação")
	m.engatar(1,75,1)
	m.passo(0.01,75,22,0,1,0,0,false)
	verifica(not m.s.falhas.has("valvulas"),"Redução ainda desacoplada")
	m.passo(0.01,75,22,0,0,0,0,false)
	verifica(m.s.falhas.has("valvulas"),"Redução destrutiva ao acoplar")
	m = Sim.new()
	m.impacto("esquerda",8)
	for i in 120:
		m.passo(1.0/120,0,0,0,1,0,0,false)
	verifica(m.direcao < -0.1,"Barra torta puxa a direção")
	var salvo: Dictionary = JSON.parse_string(JSON.stringify(m.s))
	var antes: float = salvo.saldo
	verifica(Oficina.reparar(salvo,"barra",1) and salvo.desvio == 0 and salvo.saldo == antes-Oficina.preco("barra",1) and not Oficina.reparar(salvo,"barra",1),"Persistência e cobrança única")
	m = Sim.new()
	for i in 1200:
		m.passo(1.0/120,0,0,1,0.54,0,0,false)
	verifica(m.s.temp_disco>65 and m.ponto<0.52,"Ponto varia com a temperatura")
	m = Sim.new()
	m.impacto("frente",9)
	m.marcha = 3
	for i in 120*75:
		m.passo(1.0/120,96,28,1,0,0,0,false)
	verifica(m.s.falhas.has("junta") and m.s.falhas.has("bloco") and not m.ligado,"Radiador → junta → travamento")
	m = Sim.new()
	m.s.nivel = 2
	m.passo(0.01,0,27,0,1,1,0,false)
	verifica(m.travou,"Rodas travadas antes de aquecer")
	for i in 120*20:
		m.passo(1.0/120,0,27,0,1,1,0,false)
	verifica(m.freio_util<0.7,"Perda de eficiência")
	m.impacto("fundo",14)
	m.s.saldo = 0
	verifica(m.s.falhas.has("carter") and not Oficina.reparar(m.s,"carter",2),"Raspada e saldo insuficiente")
	m = Sim.new()
	m.s.desgaste.cabo = 0.99999
	m.ultimo_pedal = 0
	m.passo(0.01,17,5,0.3,1,0,0,false)
	verifica(m.s.falhas.has("cabo") and m.pedal==0 and not m.engatar(2,70,1,true),"Cabo rompido anula pedal e assistência")
	m.rpm = 3100
	verifica(m.engatar(2,3100/(m.RPM*m.relacao(2)),0),"Sincronização de emergência")
	m = Sim.new()
	m.impacto("fundo",14)
	m.s.saldo = 0
	var falta := Oficina.socorro(m.s)
	Oficina.adiantar(m.s)
	verifica(falta>0 and Oficina.reparar(m.s,"carter",0) and Oficina.premiar(m.s,570)==570-falta and m.s.divida==0,"Adiantamento de emergência e quitação")
	m = Sim.new()
	verifica(m.tem_abs(),"ABS nos níveis assistidos")
	m.s.nivel = 2
	verifica(not m.tem_abs(),"Gol 1.6 sem ABS no manual completo")
	m = Sim.new()
	m.s.nivel = 2
	m.marcha = 1
	m.tecla = 1.0
	var e := 1.0
	for i in 120*3:
		e = m.embreagem_botao(false,1.0/120,0)
		m.passo(1.0/120,0,0,0,e,0,0,false,false)
	verifica(m.ligado and e>0.2 and e<m.ponto+0.22,"Botão solto segura o ponto sem apagar o motor")
	m = Sim.new()
	m.s.nivel = 2
	m.marcha = 2
	m.rpm = 2500
	m.tecla = 1.0
	var casado: float = 2500/(m.RPM*m.relacao(2))
	for i in 36:
		e = m.embreagem_botao(false,1.0/120,casado)
	verifica(e==0,"Giros casados soltam a embreagem em 0,3 s")
	m = Sim.new()
	m.marcha = 3
	verifica(not m.engatar(1,100,0,true) and m.marcha==3 and m.eventos.has("recusada") and not m.s.falhas.has("sincrono"),"Assistência recusa redução que estoura o motor")
	m = Sim.new()
	m.impacto("direita",4.7)
	m.impacto("direita",4.7)
	verifica(not m.s.falhas.has("barra"),"Dois encostões não quebram a direção")
	m = Sim.new()
	m.impacto("direita",6.3)
	var inteira: bool = not m.s.falhas.has("barra")
	m.impacto("direita",9)
	verifica(inteira and m.s.falhas.has("barra"),"Batida forte ainda quebra a direção")
	var arq := "user://teste_antiga.json"
	var antiga: Dictionary = Sim.new().s.duplicate(true)
	antiga.erase("nivel")
	antiga.erase("novato")
	antiga.erase("emb_tela")
	antiga.erase("volume")
	antiga.ajuda = false
	var f := FileAccess.open(arq,FileAccess.WRITE)
	f.store_string(JSON.stringify(antiga))
	f.close()
	var nova = Sim.new()
	verifica(preload("res://mecanica/garagem.gd").carregar(nova.s,arq) and nova.s.nivel==2 and not nova.s.novato and not nova.s.has("ajuda"),"Garagem antiga vira manual completo")
	DirAccess.remove_absolute(arq)
	quit(erros)
