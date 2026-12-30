extends SceneTree
# Bate o carro na barreira a várias velocidades e ângulos e mostra o estrago.
# godot --headless --fixed-fps 120 --script ferramentas/durabilidade.gd

const METRO := 190

func _initialize():
	await process_frame
	var j = load("res://pista.gd").new()
	j.teste = true
	root.add_child(j)
	for r in j.rivais:
		r.queue_free()
	j.rivais.clear()
	j.set_physics_process(false)
	for i in 30:
		await physics_frame
	var inteiros := 0
	var total := 0
	var desgaste_total := 0.0
	print("km/h  ângulo   peças (desgaste; 1,00 = quebrada)")
	for kmh in [12,18,25,32,40,55,70]:
		for angulo in [10,20,30,45,90]:
			var sim = j.sim
			for id in sim.s.desgaste:
				sim.s.desgaste[id] = 0.0
			sim.s.falhas.clear()
			sim.s.historico.sinistros.clear()
			sim.s.agua = 1.0
			sim.s.temp = 78.0
			sim.ligado = true
			sim.rpm = 950
			# Positivo aponta para a barreira da direita.
			var x := 5.0 if angulo<45 else 3.0
			j.carro.reposicionar(j.pista,METRO,x)
			sim.marcha = 0
			j.comandos.mao = false
			var base: Basis = j.pista.base(METRO)*Basis(Vector3.UP,-deg_to_rad(angulo))
			j.carro.transform.basis = base
			j.carro.batida_em = 0.0
			for i in 3:
				await physics_frame
			j.carro.linear_velocity = -base.z*(kmh/3.6)
			for i in 260:
				await physics_frame
			var pecas := []
			var pior := 0.0
			for id in sim.s.desgaste:
				var d: float = sim.s.desgaste[id]
				if d>0.01 and id!="pneus" or d>0.05:
					pecas.append("%s %.2f"%[id,d])
				if id!="pneus":
					pior = maxf(pior,d)
				desgaste_total += minf(d,1.0)
			total += 1
			if sim.s.falhas.is_empty():
				inteiros += 1
			print("%4d  %5d°   %s%s"%[kmh,angulo,", ".join(pecas),"   QUEBROU "+str(sim.s.falhas.keys()) if not sim.s.falhas.is_empty() else ""])
	print("Sem nenhuma peça quebrada: %d de %d   •   desgaste somado: %.2f"%[inteiros,total,desgaste_total])
	# Mesma conta sem a física: menor batida que quebra cada peça de uma vez.
	var Sim = load("res://mecanica/simulador.gd")
	for par in [["direita","barra"],["frente","radiador"],["fundo","carter"],["traseira","tanque"],["lateral","pneus"],["direita","radiador"]]:
		var v := 0.0
		while v<60:
			var s = Sim.new()
			s.impacto(par[0],v)
			if s.s.falhas.has(par[1]):
				break
			v += 0.05
		print("impacto %-9s quebra %-9s a partir de %.2f"%[par[0],par[1],v])
	quit()
