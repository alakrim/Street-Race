extends SceneTree
# Escolha de mapa, recorde por mapa e leitura de garagens antigas.
const Sim = preload("res://mecanica/simulador.gd")
const Garagem = preload("res://mecanica/garagem.gd")
const Mapas = preload("res://mundo/mapas.gd")
var erros := 0

class Jogo extends "res://pista.gd":
	var reinicios := 0
	func reiniciar():
		reinicios += 1

func exigir(ok: bool, nome: String):
	if not ok:
		erros += 1
		push_error(nome)
	else:
		print("OK  ",nome)

func gravar(arq: String,dados: Dictionary):
	var f := FileAccess.open(arq,FileAccess.WRITE)
	f.store_string(JSON.stringify(dados))
	f.close()

func _initialize():
	var arq := "user://teste_mapas.json"
	var antiga: Dictionary = Sim.new().s.duplicate(true)
	antiga.erase("mapa")
	antiga.erase("recordes")
	antiga.melhor = 95.5
	gravar(arq,antiga)
	var s = Sim.new().s
	exigir(Garagem.carregar(s,arq) and s.mapa=="vila_nova" and s.recordes.get("vila_nova")==95.5 and not s.has("melhor"),"Recorde antigo vira o da Vila Nova")
	antiga.melhor = 0.0
	gravar(arq,antiga)
	s = Sim.new().s
	exigir(Garagem.carregar(s,arq) and s.recordes.is_empty(),"Sem recorde antigo, nada é inventado")
	s.mapa = "farol"
	s.recordes = {"farol":88.25}
	exigir(Garagem.salvar(s,arq),"Grava o mapa escolhido")
	var lida = Sim.new().s
	exigir(Garagem.carregar(lida,arq) and lida.mapa=="farol" and lida.recordes.farol==88.25,"Mapa e recorde lidos de volta")
	s.mapa = "marte"
	gravar(arq,s)
	lida = Sim.new().s
	exigir(Garagem.carregar(lida,arq) and lida.mapa=="vila_nova","Mapa desconhecido cai na Vila Nova")
	DirAccess.remove_absolute(arq)
	call_deferred("cenas")

func cenas():
	for id in Mapas.MAPAS:
		var j := Jogo.new()
		j.teste = true
		j.sim.s.mapa = id
		root.add_child(j)
		for i in 30: await physics_frame
		var p = j.pista
		exigir(p.id==id and p.n>500 and p.ponto(p.n-1).distance_to(p.ponto(0))<1.3,"%s: volta fechada de %d m"%[id,p.n])
		var apoiado: bool = absf(j.carro.position.y-p.pontos[0].y)<0.3
		for r in j.rivais:
			apoiado = apoiado and absf(r.position.y-p.pontos[r.pos].y)<0.3
		exigir(apoiado,"%s: carros apoiados na largada"%id)
		j.hud.abrir("pausa")
		for i in 3: await process_frame
		j.hud.acao("mapas")
		for i in 3: await process_frame
		var tem := true
		for outro in Mapas.MAPAS:
			tem = tem and j.hud.areas.has("mapa_"+outro)
		exigir(tem,"%s: a tela oferece os mapas"%id)
		var novo: String = "farol" if id=="vila_nova" else "vila_nova"
		j.hud.acao("mapa_"+novo)
		exigir(j.sim.s.mapa==novo and j.reinicios==1,"%s: escolher %s recarrega a cena"%[id,novo])
		paused = false
		j.queue_free()
		for i in 4: await process_frame
	quit(erros)
