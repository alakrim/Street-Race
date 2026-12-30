extends SceneTree
# Vagas da garagem: cada carro guarda o próprio desgaste, e a tela troca de carro.
const Sim = preload("res://mecanica/simulador.gd")
const Garagem = preload("res://mecanica/garagem.gd")
const Oficina = preload("res://mecanica/oficina.gd")
const Frota = preload("res://mundo/frota.gd")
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
	var arq := "user://teste_garagem.json"
	# Gravação da versão com um carro só.
	var antiga: Dictionary = Sim.new().s.duplicate(true)
	for chave in ["carro","vagas"]: antiga.erase(chave)
	antiga.turbo = true
	antiga.km = 321.5
	gravar(arq,antiga)
	var s: Dictionary = Sim.new().s
	exigir(Garagem.carregar(s,arq) and s.carro=="gol_turbo" and s.vagas.is_empty() and s.km==321.5 and not s.has("turbo"),"Garagem antiga com o Gol Turbo")
	# Troca de carro: o dinheiro é um só, o desgaste é de cada um.
	s.desgaste.barra = 0.6
	s.falhas.radiador = 3.0
	s.saldo = 777
	exigir(Garagem.trocar(s,"hilux") and s.carro=="hilux" and s.saldo==777 and s.falhas.is_empty() and s.km==0.0 and s.desgaste.barra==0.0,"A Hilux começa inteira e usa o mesmo saldo")
	exigir(Garagem.na_vaga(s,"gol")=="gol_turbo" and Garagem.na_vaga(s,"hilux")=="hilux" and not Garagem.trocar(s,"hilux"),"O Gol Turbo ficou na vaga do Gol")
	s.falhas.pneus = 1.0
	exigir(Garagem.salvar(s,arq),"Grava com carros nas vagas")
	var lida: Dictionary = Sim.new().s
	exigir(Garagem.carregar(lida,arq) and lida.carro=="hilux" and lida.vagas.gol.falhas.has("radiador") and lida.falhas.has("pneus"),"Lê de volta o carro e as vagas")
	exigir(Garagem.trocar(lida,"gol") and lida.carro=="gol_turbo" and lida.falhas.has("radiador") and lida.km==321.5 and lida.vagas.hilux.falhas.has("pneus") and not lida.vagas.has("gol"),"O Gol Turbo volta como foi deixado")
	# Vaga estragada no arquivo: some só ela.
	s.vagas.gol.erase("falhas")
	gravar(arq,s)
	lida = Sim.new().s
	exigir(Garagem.carregar(lida,arq) and lida.carro=="hilux" and lida.vagas.is_empty(),"Vaga inválida é descartada sem perder o resto")
	s.carro = "opala"
	gravar(arq,s)
	exigir(not Garagem.carregar(Sim.new().s,arq),"Carro desconhecido não entra")
	DirAccess.remove_absolute(arq)
	# Motor atrás: a batida de frente atinge o tanque, a de trás o radiador de óleo.
	var fusca = Sim.new("fusca")
	fusca.impacto("frente",9)
	fusca.impacto("traseira",9)
	exigir(fusca.s.desgaste.tanque>0 and fusca.s.desgaste.radiador>0 and Oficina.peca("radiador","fusca")[0]=="Radiador de óleo" and Oficina.peca("radiador","gol")[0]=="Radiador","Peças do Fusca no lugar certo")
	for faixa in Frota.GRADE.size():
		for meu in Frota.GRADE[faixa]:
			var grade: Array = Frota.rivais(2,-1,meu,faixa)
			var certo: bool = grade.size()==2 and grade[0].id!=grade[1].id
			for r in grade: certo = certo and r.id!=meu and r.id in Frota.GRADE[faixa]
			if not certo: exigir(false,"Rivais de "+meu)
	call_deferred("tela")

func tela():
	var j := Jogo.new()
	j.teste = true
	root.add_child(j)
	for i in 10: await process_frame
	for faixa in Frota.GARAGEM:
		for id in faixa:
			j.hud.abrir("carros")
			for i in 3: await process_frame
			var antes: int = j.reinicios
			var troca: bool = id!=Garagem.vaga(j.sim.s.carro)
			var xy: Vector2 = j.hud.areas["carro_"+id].get_center()
			j.hud.toque(3,xy,1)
			j.hud.toque(3,xy,-1)
			exigir(j.sim.s.carro==id and j.hud.tela=="pista" and j.reinicios==antes+int(troca),"Escolher na tela: "+id)
	paused = false
	quit(erros)
