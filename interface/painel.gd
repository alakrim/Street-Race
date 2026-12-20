extends Control
const FONTE = preload("res://interface/Giro.ttf")
const OF = preload("res://mecanica/oficina.gd")
const LIMA = Color("dcff42")
const TINTA = Color("11161e")
const VIDRO = Color("0d141ed9")
const LINHA = Color("ffffff46")
const BRANCO = Color("f6f7fa")
const CINZA = Color("b4c0ce")
const VERMELHO = Color("ff5948")
const AZUL = Color("51d6ff")
const ENGATES = [1,3,5,2,4,-1]
var jogo
var m
var c
var tela := "pista"
var areas := {}
var dedos := {}
var p := {"gas":0.0,"emb":0.0,"freio":0.0,"esq":0.0,"dir":0.0}
var sensor := false
var angulo := 0.0
var zero := 0.0
var selecao := 0
var extra := ""
var aviso := ""
var restante := 0.0
var w := 1280.0
var h := 720.0
var arrasto := -2
var mapa := PackedVector2Array()
var corpo := FontVariation.new()
var caixas := {}
var usados
var laudo := "Inspecione antes de fechar negócio."

func iniciar(alvo):
	jogo = alvo
	m = jogo.sim
	c = jogo.comandos
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	corpo.base_font = ThemeDB.fallback_font
	corpo.variation_embolden = 0.55
	var limites := Rect2()
	for pt in jogo.pista.pontos:
		limites = limites.expand(Vector2(-pt.z,pt.x))
	var centro := limites.get_center()
	for pt in jogo.pista.pontos:
		mapa.append((Vector2(-pt.z,pt.x)-centro)*minf(149.0/limites.size.x,109.0/limites.size.y)+Vector2(119,96))
	mapa.append(mapa[0])
	calibrar()

func calibrar():
	var g := Input.get_gravity()
	if g.length()<1:
		g = Input.get_accelerometer()
	sensor = g.length()>1
	zero = atan2(g.x,-g.y)
	angulo = zero

func medir(dt: float):
	if not sensor and Input.get_accelerometer().length()>1:
		calibrar()
	var g := Input.get_gravity()
	if g.length()<1:
		g = Input.get_accelerometer()
	if sensor:
		angulo -= Input.get_gyroscope().z*dt
		if Vector2(g.x,g.y).length()>1:
			angulo = lerp_angle(angulo,atan2(g.x,-g.y),1-exp(-4.5*dt))
	var v: float = p.dir-p.esq+float(Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT))-float(Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT))
	if v==0 and sensor and m.s.sensor:
		v = clampf(rad_to_deg(angle_difference(zero,angulo))/m.ficha.direcao.graus,-1,1)
	c.volante = clampf(v,-1,1)
	c.gas = maxf(p.gas,float(Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP)))
	c.freio = maxf(p.freio,float(Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN)))
	c.emb = maxf(p.emb,float(Input.is_key_pressed(KEY_C)))

func mensagem(txt: String, segundos := 2.3):
	aviso = txt
	restante = segundos

func abrir(destino: String):
	dedos.clear()
	areas.clear()
	arrasto = -2
	for id in p:
		p[id] = 0.0
	tela = destino
	restante = 0.0
	get_tree().paused = tela!="pista"
	if tela=="usados":
		if usados==null:
			usados = preload("res://mecanica/usados.gd").new()
			usados.preparar(m.s)
		usados.confirmar = false
		jogo.som.espera = 0
		jogo.som.fala("vendedor",jogo.carro)
	if tela=="oficina":
		selecao = 0
		extra = ""
		if m.s.orcamento!=m.s.anuncio and int(m.s.anuncio) % 2 == 0 and not m.s.falhas.is_empty():
			extra = "bateria" if not m.s.falhas.has("bateria") else "pneus"
			if m.s.falhas.has(extra): extra = ""
		jogo.salvar()
		jogo.som.fala("oficina",jogo.carro)
	queue_redraw()

func trocar(marcha: int):
	if not m.engatar(marcha,jogo.carro.get_drivetrain_spin(),maxf(p.emb,c.emb),m.s.ajuda):
		return
	if m.s.ajuda and marcha > 1:
		mensagem("Troca assistida   •   Para segurar a marcha, selecione Manual")

func acao(id: String):
	if id in ["anterior","proximo","ouvir"] or id.begins_with("reparo"):
		if selecao>=m.s.falhas.size(): return
	if id in ["aceitar","recusar"] and extra=="": return
	match id:
		"pausa": abrir("pausa" if tela=="pista" else "pista")
		"oficina": abrir("oficina")
		"usados": abrir("usados")
		"adiantar":
			OF.adiantar(m.s)
			jogo.salvar()
			mensagem("Adiantamento descontado dos próximos prêmios")
		"recusar","aceitar":
			var preco_extra := OF.preco(extra,2)
			if id=="aceitar":
				if m.s.saldo<preco_extra:
					mensagem("Saldo insuficiente")
					return
				m.s.saldo -= preco_extra
				m.s.desgaste[extra] = 0.0
				if extra=="bateria": m.s.carga = 1.0
				mensagem("Você pagou por uma peça que ainda funcionava")
			else:
				mensagem("Boa! O diagnóstico não indicava essa troca")
			m.s.orcamento = m.s.anuncio
			extra = ""
			jogo.salvar()
		"ligar","acelerar","lataria":
			laudo = usados.examinar("partida" if id=="ligar" else id)
			if id=="ligar":
				jogo.som.efeito("tec" if usados.pistas.has("partida") else "partida")
			elif id=="acelerar" and usados.ligado:
				jogo.som.efeito("acelerada")
		"negociar":
			usados.negociar()
			laudo = "Desconto de R$ %d pelos problemas encontrados"%usados.desconto if usados.desconto>0 else "Sem evidência de defeito, sem desconto."
		"comprar":
			if m.s.saldo < usados.valor-usados.desconto:
				mensagem("Saldo insuficiente para a troca")
			elif not usados.confirmar:
				usados.confirmar = true
			elif usados.comprar(m.s):
				jogo.reiniciar()
				abrir("pista")
		"continuar": abrir("pista")
		"camera": jogo.vista = (jogo.vista+1)%3
		"mao": c.mao = not c.mao
		"partida":
			if m.ligado:
				mensagem("Motor ligado")
			elif not m.partida():
				mensagem("Sem partida   •   Chame a oficina")
		"assist":
			if m.s.falhas.has("cabo"):
				mensagem("Cabo rompido   •   Acerte o giro para engatar")
				return
			m.s.ajuda = not m.s.ajuda
			if not m.s.ajuda and jogo.carro.speed<1:
				m.marcha = 0
				mensagem("Pise na embreagem e engate a 1ª")
			elif m.s.ajuda and m.marcha==0:
				m.marcha = 1
		"ladeira":
			abrir("pista")
			jogo.treinar()
		"reposicionar":
			abrir("pista")
			jogo.recolocar()
		"voltar":
			jogo.reiniciar()
			abrir("pista")
		"som": m.s.som = not m.s.som
		"sensor":
			calibrar()
			if sensor:
				m.s.sensor = not m.s.sensor
			else:
				mensagem("Sensor indisponível neste dispositivo")
		"calibrar":
			calibrar()
			mensagem("Centro ajustado" if sensor else "Use as setas na tela")
		"ar": m.aquecedor = not m.aquecedor
		"ouvir": jogo.som.efeito(OF.PECAS[m.s.falhas.keys()[selecao]][4])
		"anterior": selecao = posmod(selecao-1,m.s.falhas.size())
		"proximo": selecao = posmod(selecao+1,m.s.falhas.size())
		"abastecer":
			if m.s.saldo>=60 and m.s.litros<=26:
				m.s.saldo -= 60
				m.s.litros += 10.0
				jogo.salvar()
			else:
				mensagem("Confira o saldo e o espaço no tanque")
		_:
			if id.begins_with("reparo"):
				var chave: String = m.s.falhas.keys()[selecao]
				if OF.reparar(m.s,chave,int(id.right(1))):
					for i in 4: areas.erase("reparo"+str(i))
					selecao = 0
					jogo.salvar()
					mensagem("Serviço concluído   •   "+OF.PECAS[chave][0])
				else:
					mensagem("Saldo insuficiente")
	queue_redraw()

func _input(e):
	if e is InputEventKey and e.pressed and not e.echo:
		if e.keycode in [KEY_ESCAPE,KEY_P]:
			acao("pausa")
		elif tela=="pista":
			if e.keycode>=KEY_1 and e.keycode<=KEY_5:
				trocar(e.keycode-KEY_0)
			match e.keycode:
				KEY_N: trocar(0)
				KEY_R: trocar(-1)
				KEY_I: acao("partida")
				KEY_SPACE: acao("mao")
				KEY_M: acao("assist")
				KEY_V: acao("camera")
				KEY_O: acao("oficina")
				KEY_BACKSPACE: acao("reposicionar")
	elif e is InputEventScreenTouch:
		toque(e.index,e.position,1 if e.pressed else -1)
	elif e is InputEventScreenDrag:
		toque(e.index,e.position,0)
	elif e is InputEventMouseButton and e.button_index==MOUSE_BUTTON_LEFT:
		toque(-1,e.position,1 if e.pressed else -1)
	elif e is InputEventMouseMotion and dedos.has(-1):
		toque(-1,e.position,0)

func toque(dedo: int,xy: Vector2,fase: int):
	if fase==1:
		for id in areas:
			if areas[id].has_point(xy):
				if p.has(id) or id=="cambio":
					dedos[dedo] = id
					if id=="cambio":
						arrasto = -2
				else:
					acao(id)
				break
	if not dedos.has(dedo):
		return
	var id: String = dedos[dedo]
	var r: Rect2 = areas[id]
	if id=="cambio":
		var local := xy-r.get_center()
		if absf(local.y)<18:
			arrasto = 0
		elif r.grow(12).has_point(xy):
			var coluna := clampi(roundi(local.x/56.0)+1,0,2)
			arrasto = ENGATES[coluna+(3 if local.y>0 else 0)]
		else:
			arrasto = -2
		if fase<0:
			if arrasto>=-1:
				trocar(arrasto)
			arrasto = -2
	elif id=="emb" and c.mao and fase==0 and xy.x>r.end.x+22:
		c.mao = false
	elif id in ["esq","dir"]:
		p[id] = 0.0 if fase<0 else 1.0
	else:
		p[id] = 0.0 if fase<0 else clampf((r.end.y-22-xy.y)/(r.size.y-44),0,1)
	if fase<0:
		dedos.erase(dedo)

func _process(dt):
	restante -= dt
	if tela=="usados":
		usados.segundos = maxf(0,usados.segundos-dt)
		usados.giro = maxf(0,usados.giro-dt)
	queue_redraw()

func caixa(r: Rect2, fundo := VIDRO, raio := 14, borda := LINHA):
	var chave = [fundo,raio,borda]
	if not caixas.has(chave):
		var est := StyleBoxFlat.new()
		est.bg_color = fundo
		est.set_corner_radius_all(raio)
		est.border_color = borda
		est.set_border_width_all(1)
		caixas[chave] = est
	draw_style_box(caixas[chave],r)

func txt(t: String,x: float,y: float,tam: int,cor := BRANCO,meio := false,fonte: Font = FONTE):
	var largura := fonte.get_string_size(t,HORIZONTAL_ALIGNMENT_LEFT,-1,tam).x if meio else 0.0
	draw_string(fonte,Vector2(roundf(x-largura/2),roundf(y+tam*0.34)),t,HORIZONTAL_ALIGNMENT_LEFT,-1,tam,cor)

func botao(id: String,t: String,r: Rect2,ativo := false,tam := 21):
	areas[id] = r
	caixa(r,LIMA if ativo else VIDRO,13,Color.TRANSPARENT if ativo else LINHA)
	txt(t,r.get_center().x,r.get_center().y-1,tam,TINTA if ativo else BRANCO,true)

func icone(id,x,y):
	areas[id] = Rect2(x-30,y-30,60,60)
	draw_circle(Vector2(x,y),30,VIDRO)
	draw_circle(Vector2(x,y),30,LINHA,false,1.3,true)
	match id:
		"pausa":
			for a in [-7,3]:
				draw_rect(Rect2(x+a,y-10,5,20),BRANCO)
		"camera":
			caixa(Rect2(x-14,y-9,28,19),BRANCO,4,BRANCO)
			draw_rect(Rect2(x-7,y-12,14,6),BRANCO)
			draw_circle(Vector2(x,y),7,TINTA)
			draw_circle(Vector2(x,y),4,BRANCO)
		"oficina":
			draw_line(Vector2(x-10,y+10),Vector2(x+5,y-5),BRANCO,6,true)
			draw_arc(Vector2(x+5,y-5),8,0,PI*1.5,26,BRANCO,4,true)
			draw_circle(Vector2(x-9,y+9),4,BRANCO)

func pedal(id,x,y,nome,cor):
	var r := Rect2(x,y,78,194)
	areas[id] = r
	caixa(r,Color("111820c5"),27,Color("ffffff89"))
	var valor: float = m.pedal if id=="emb" else c[id]
	var altura := lerpf(172,22,valor)
	draw_line(Vector2(x+39,y+22),Vector2(x+39,y+172),LINHA,5,true)
	if id=="emb":
		var marca = y+lerpf(172,22,m.ponto)
		draw_line(Vector2(x+11,marca),Vector2(x+67,marca),AZUL,3)
	for i in 9:
		draw_line(Vector2(x+9,y+29+i*17),Vector2(x+16,y+29+i*17),LINHA,2)
	draw_line(Vector2(x+39,y+altura),Vector2(x+39,y+172),cor,6,true)
	caixa(Rect2(x+8,y+altura-16,62,32),cor,14,Color.TRANSPARENT)
	for i in [-4,0,4]:
		draw_line(Vector2(x+27,y+altura+i),Vector2(x+51,y+altura+i),TINTA,2)
	txt(nome,x+40,y+212,17,Color.BLACK,true)
	txt(nome,x+39,y+210,17,BRANCO,true)

func cambio(x,y):
	var r := Rect2(x-91,y-79,182,158)
	areas.cambio = r
	caixa(r,VIDRO,24)
	draw_line(Vector2(x-56,y),Vector2(x+56,y),CINZA,4,true)
	for j in [-56,0,56]:
		draw_line(Vector2(x+j,y-48),Vector2(x+j,y+48),CINZA,4,true)
	var atual: int = m.marcha if arrasto==-2 else arrasto
	for k in 6:
		var marcha: int = ENGATES[k]
		var a := Vector2(x+(k%3-1)*56,y+(-48 if k<3 else 48))
		draw_circle(a,24,LIMA if atual==marcha else TINTA)
		draw_circle(a,24,LINHA,false,1.4,true)
		txt("R" if marcha<0 else str(marcha),a.x,a.y-1,26,TINTA if atual==marcha else BRANCO,true)
	draw_circle(Vector2(x,y),15,LIMA if atual==0 else TINTA)
	txt("N",x,y,18,TINTA if atual==0 else CINZA,true)

func instrumentos(x,y):
	caixa(Rect2(x-185,y-61,370,122),VIDRO,23)
	var rpm: float = m.rpm
	for k in 40:
		var a := Vector2(x-162+8.23*k,y-28)
		var cor := LIMA if k<32 else VERMELHO
		draw_line(a,a+Vector2(4,-15),cor if k*200<rpm else Color(cor,0.22),5.6,true)
	txt(str(roundi(jogo.carro.speed*3.6)),x-76,y+10,68,BRANCO,true)
	txt("km/h",x-20,y+26,18,CINZA)
	caixa(Rect2(x-161,y-12,43,53),LIMA,8,Color.TRANSPARENT)
	txt("R" if m.marcha<0 else ("N" if m.marcha==0 else str(m.marcha)),x-140,y+12,39,TINTA,true)
	txt("%d RPM" % (roundi(rpm/10.0)*10),x+48,y+1,23)
	txt("%d °C" % m.s.temp,x+48,y+30,20,VERMELHO if m.s.temp>=105 else CINZA)
	txt("%d L" % roundi(m.s.litros),x+118,y+30,20,VERMELHO if m.s.litros<5 else CINZA)
	var luzes := []
	if m.s.oleo<0.7 or m.s.falhas.has("carter"): luzes.append("ÓLEO")
	if m.s.temp>105 or m.s.agua<0.86: luzes.append("ÁGUA")
	if m.s.temp_freio>260 or m.travou: luzes.append("FREIO")
	if m.s.carga<0.16 or not m.ligado: luzes.append("BATERIA")
	if m.s.temp_disco>175: luzes.append("EMBREAGEM")
	if m.s.falhas.has("valvulas") or m.s.falhas.has("junta"): luzes.append("MOTOR")
	if not luzes.is_empty():
		caixa(Rect2(x-185,y-99,370,33),Color("8b201add"),9)
		txt("   •   ".join(luzes),x,y-83,17,BRANCO,true)

func _draw():
	if not jogo: return
	w = size.x
	h = size.y
	areas.clear()
	if tela=="pista":
		caixa(Rect2(24,22,188,148),VIDRO,18)
		draw_polyline(mapa,Color("525b68"),8,true)
		draw_polyline(mapa,CINZA,3,true)
		if jogo.pos>1:
			draw_polyline(mapa.slice(0,jogo.pos+1),LIMA,4,true)
		for i in jogo.pista.lombadas:
			draw_circle(mapa[i],3.5,Color("ff993a"))
		for rival in jogo.rivais:
			draw_circle(mapa[rival.pos],5,VERMELHO)
		draw_circle(mapa[jogo.pos],10,TINTA)
		draw_circle(mapa[jogo.pos],7,LIMA)
		caixa(Rect2(220,22,172,99),VIDRO,14)
		txt("VILA NOVA",239,45,24,LIMA)
		txt("TREINO" if jogo.treino else "V%d/2"%jogo.volta,358,45,17,BRANCO,true)
		txt("LADEIRA" if jogo.treino else jogo.relogio(),238,84,38)
		caixa(Rect2(220,128,105,42),VIDRO,12)
		txt("TREINO" if jogo.treino else "%dº  /  %d" % [jogo.lugar,jogo.rivais.size()+1],272,148,24,BRANCO,true)
		icone("oficina",w-206,53)
		icone("camera",w-131,53)
		icone("pausa",w-56,53)
		botao("mao","FREIO DE MÃO",Rect2(25,h-297,162,57),c.mao)
		botao("partida","PARTIDA",Rect2(196,h-297,122,57),not m.ligado)
		pedal("emb",27,h-233,"EMBREAGEM",AZUL)
		for i in 2:
			var id := "esq" if i==0 else "dir"
			var a := Vector2(181+113*i,h-96)
			areas[id] = Rect2(a.x-53,a.y-55,106,110)
			draw_circle(a,50,LIMA if p[id]>0 else Color("101721a8"))
			draw_circle(a,50,Color("ffffff9a"),false,2,true)
			var dx := 10.0 if i==0 else -10.0
			draw_polyline([a+Vector2(dx,-21),a-Vector2(dx,0),a+Vector2(dx,21)],TINTA if p[id]>0 else BRANCO,9,true)
		var centro := Vector2(236,h-186)
		draw_line(centro-Vector2(85,0),centro+Vector2(85,0),VIDRO,8,true)
		draw_circle(centro+Vector2(m.direcao*84,0),7,LIMA)
		cambio(w-318,h-117)
		botao("assist","ASSISTIDO" if m.s.ajuda else "MANUAL",Rect2(w-409,h-258,182,54))
		pedal("freio",w-202,h-233,"FREIO",VERMELHO)
		pedal("gas",w-106,h-233,"ACELERADOR",LIMA)
		instrumentos(w*0.5,h-87)
		if m.s.turbo:
			caixa(Rect2(24,181,188,42),VIDRO,10)
			txt("TURBO   %.2f bar"%m.pressao,118,201,22,AZUL,true)
		if m.s.temp>98 or m.aquecedor:
			botao("ar","AR QUENTE",Rect2(w-184,104,155,52),m.aquecedor)
	else:
		menu()
	if restante>0:
		var largura := FONTE.get_string_size(aviso,HORIZONTAL_ALIGNMENT_LEFT,-1,23).x+46
		var y = 123 if tela=="pista" else h-33
		caixa(Rect2((w-largura)/2,y-22,largura,44),TINTA,12)
		txt(aviso,w/2,y,23,LIMA,true)

func menu():
	draw_rect(Rect2(0,0,w,h),Color("080e17cd"))
	var x := w/2
	var y := h/2
	var s: Dictionary = m.s
	if tela=="usados":
		mercado(x-531,y-292)
		return
	if tela=="pausa":
		caixa(Rect2(x-371,y-292,742,584),TINTA,28)
		txt("VILA NOVA    /    "+m.ficha.modelo.to_upper(),x-328,y-249,24,LIMA)
		txt("Pausa",x-328,y-191,56)
		txt("MELHOR   "+jogo.tempo_formatado(s.melhor),x+118,y-190,22,CINZA)
		botao("assist","Câmbio assistido" if s.ajuda else "Câmbio manual",Rect2(x-328,y-135,319,69),s.ajuda,25)
		botao("som","Som ligado" if s.som else "Som desligado",Rect2(x+9,y-135,319,69),s.som,25)
		botao("sensor","Inclinação" if sensor and s.sensor else "Direção por setas",Rect2(x-328,y-53,319,69),sensor and s.sensor,25)
		botao("calibrar","Centralizar volante",Rect2(x+9,y-53,319,69),false,25)
		botao("reposicionar","Recolocar na pista",Rect2(x-328,y+29,319,69),false,25)
		botao("ar","Ar quente",Rect2(x+9,y+29,319,69),m.aquecedor,25)
		if not jogo.iniciou or jogo.treino:
			botao("ladeira","Treinar na ladeira",Rect2(x-328,y+113,319,56),false,23)
			botao("voltar","Voltar à largada",Rect2(x+9,y+113,319,56),false,23)
		else:
			txt("Deslize para cima para pisar. Solte aos poucos na faixa azul.",x,y+139,19,CINZA,true,corpo)
		botao("oficina","OFICINA",Rect2(x-328,y+181,238,70),false,26)
		botao("continuar","CONTINUAR",Rect2(x-72,y+181,400,70),true,26)
		return
	x -= 531
	y -= 292
	caixa(Rect2(x-36,y-29,1134,638),TINTA,26)
	txt("OFICINA   /   VILA NOVA",x,y+10,23,LIMA)
	txt(jogo.resultado if jogo.resultado!="" else "Diagnóstico",x,y+64,46)
	botao("usados","USADOS",Rect2(x+681,y+27,155,54))
	txt("R$ %d"%s.saldo,x+887,y+51,38,LIMA)
	if s.divida>0:
		txt("A pagar  R$ %d"%s.divida,x+887,y+91,18,VERMELHO)
	var falta := OF.socorro(s)
	if falta>0:
		botao("adiantar","Adiantar R$ %d"%falta,Rect2(x+681,y+88,181,48),false,19)
	txt("%s     /     %.1f km     /     %d L" % [m.ficha.modelo,s.km,roundi(s.litros)],x,y+111,19,CINZA,false,corpo)
	draw_line(Vector2(x,y+143),Vector2(x+1060,y+143),LINHA)
	var falhas: Array = s.falhas.keys()
	var parte: Array = [] if falhas.is_empty() else OF.PECAS[falhas[selecao]]
	diagrama(Vector2(x+138,y+310),parte)
	var inicio := x+307
	if parte.is_empty():
		txt("Nenhuma avaria detectada",inicio,y+217,39)
		txt("O carro está pronto para voltar à pista.",inicio,y+269,23,CINZA,false,corpo)
		if extra=="":
			txt("Confira o combustível antes de sair.",inicio,y+304,23,CINZA,false,corpo)
		else:
			txt("Mecânico  “Já aproveita e troca também!”",inicio,y+328,21,AZUL,false,corpo)
			txt(OF.PECAS[extra][0]+"   •   R$ %d"%OF.preco(extra,2),inicio,y+366,26)
			botao("recusar","Recusar",Rect2(inicio,y+404,230,60))
			botao("aceitar","Autorizar troca",Rect2(inicio+247,y+404,253,60))
	else:
		txt("ITEM %02d / %02d"%[selecao+1,falhas.size()],inicio,y+175,19,LIMA)
		txt(parte[0],inicio,y+216,39)
		txt(parte[1],inicio,y+263,24,AZUL)
		draw_multiline_string(corpo,Vector2(inicio,y+302),parte[2],HORIZONTAL_ALIGNMENT_LEFT,737,19,3,CINZA)
		botao("ouvir","Ouvir barulho novamente",Rect2(x+671,y+172,271,57),false,22)
		botao("anterior","<",Rect2(x+951,y+172,50,57),false,26)
		botao("proximo",">",Rect2(x+1010,y+172,50,57),false,26)
		txt("TOQUE PARA REPARAR",inicio,y+373,18,CINZA)
		var total := 0
		for id in falhas: total += OF.preco(id,2)
		txt("Total com originais   R$ %d"%total,inicio+486,y+373,19,CINZA)
		for tipo in 4:
			var xx := inicio+tipo*191
			var id := "reparo"+str(tipo)
			areas[id] = Rect2(xx,y+394,180,83)
			caixa(areas[id],Color("212b36"),12)
			txt(OF.OPCOES[tipo],xx+90,y+417,22,BRANCO,true)
			var valor := OF.preco(falhas[selecao],tipo)
			txt("R$ %d"%valor,xx+90,y+451,26,LIMA if valor<=s.saldo else VERMELHO,true)
	botao("abastecer","+10 L   •   R$ 60",Rect2(x,y+504,265,68),false,24)
	botao("continuar","RETOMAR" if jogo.resultado=="" else "VER PISTA",Rect2(x+307,y+504,275,68),false,22)
	botao("voltar","NOVA CORRIDA",Rect2(x+598,y+504,462,68),true,26)

func diagrama(a: Vector2,parte: Array):
	caixa(Rect2(a.x-138,a.y-145,265,312),Color("19232e"),18)
	for j in [-1,1]:
		var x: float = a.x+j*61
		draw_line(Vector2(x,a.y-88),Vector2(x,a.y+95),CINZA,4)
		for k in [-1,1]:
			caixa(Rect2(x-12,a.y+k*72-26,24,52),TINTA,7,CINZA)
			draw_line(Vector2(x,a.y+k*72),Vector2(a.x,a.y+k*72),CINZA,4)
	caixa(Rect2(a.x-52,a.y-119,104,219),Color("31435399"),18,CINZA)
	caixa(Rect2(a.x-33,a.y-92,66,50),TINTA,7,CINZA)
	for j in 4:
		draw_circle(a+Vector2(-21+j*14,-67),5,CINZA)
	draw_line(a+Vector2(0,-42),a+Vector2(0,62),CINZA,6)
	caixa(Rect2(a.x-38,a.y+50,76,38),TINTA,8,CINZA)
	txt("ATLAS  1.6  Mi",a.x,a.y+136,20,CINZA,true)
	if not parte.is_empty():
		var pt := a+Vector2((parte[5]-0.5)*181,(parte[6]-0.5)*246)
		draw_circle(pt,24,Color(VERMELHO,0.28))
		draw_circle(pt,14,VERMELHO)
		txt("!",pt.x,pt.y,22,BRANCO,true)

func mercado(x: float,y: float):
	var u = usados
	var s: Dictionary = u.oferta.s
	caixa(Rect2(x-36,y-29,1134,638),TINTA,26)
	txt("CLASSIFICADOS   /   VILA NOVA",x,y+11,23,LIMA)
	txt(u.oferta.ficha.modelo,x,y+65,52)
	txt("%d km    •    Manual    •    2 portas"%s.km,x,y+118,20,CINZA,false,corpo)
	txt("TEMPO DE INSPEÇÃO",x+725,y+52,21,CINZA)
	txt("%02d s"%ceili(u.segundos),x+935,y+46,46,LIMA if u.segundos>10 else VERMELHO)
	txt("“Motor recém-feito. Nunca bateu!”",x+725,y+116,22,BRANCO)
	caixa(Rect2(x,y+155,620,242),Color("202b39"),16)
	var a := Vector2(x+77,y+326)
	# Silhueta lateral, alinhamento de painel e pluma do escapamento.
	var cor := Color("40bfa8") if s.turbo else Color("ee542d")
	draw_line(a+Vector2(-30,35),a+Vector2(500,35),LINHA,2)
	draw_colored_polygon([a,a+Vector2(8,-49),a+Vector2(92,-64),a+Vector2(165,-120),a+Vector2(358,-120),a+Vector2(395,-52),a+Vector2(403,0)],cor)
	draw_colored_polygon([a+Vector2(118,-66),a+Vector2(172,-111),a+Vector2(241,-111),a+Vector2(241,-66)],TINTA)
	draw_colored_polygon([a+Vector2(251,-66),a+Vector2(251,-111),a+Vector2(349,-111),a+Vector2(374,-66)],TINTA)
	if u.atual=="lataria" and not s.historico.pintura.is_empty():
		draw_colored_polygon([a,a+Vector2(8,-49),a+Vector2(92,-64),a+Vector2(119,-63),a+Vector2(127,0)],cor.darkened(0.37))
		draw_line(a+Vector2(119,-63),a+Vector2(127,0),TINTA,5)
	draw_line(a+Vector2(243,-66),a+Vector2(243,-4),Color(TINTA,0.63),2)
	draw_rect(Rect2(a+Vector2(213,-55),Vector2(20,5)),TINTA)
	draw_rect(Rect2(a+Vector2(382,-52),Vector2(12,27)),VERMELHO)
	draw_rect(Rect2(a+Vector2(9,-45),Vector2(37,13)),BRANCO)
	for pos in [79,323]:
		var centro := a+Vector2(pos,0)
		draw_circle(centro,35,TINTA)
		draw_circle(centro,21,CINZA)
		draw_circle(centro,11,TINTA)
	if u.giro>0 and s.historico.fumaca!="limpa":
		for k in 13:
			var t := fposmod((2-u.giro)*1.6+k/13.0,1.0)
			var centro := a+Vector2(412+t*94,1-sin(t*PI*0.5)*75)
			draw_circle(centro,6+21*t,Color(u.COR[s.historico.fumaca],1-t))
	txt("SALDO     R$ %d"%m.s.saldo,x+653,y+175,22,CINZA)
	txt("SEU CARRO   +   R$ %d"%(u.valor-u.desconto),x+653,y+221,36,BRANCO)
	txt("Desconto   R$ %d"%u.desconto,x+653,y+267,23,LIMA)
	if u.segundos>0:
		botao("ligar","Partida",Rect2(x+652,y+302,112,60),u.ligado,21)
		botao("acelerar","Acelerar",Rect2(x+773,y+302,134,60),false,21)
		botao("lataria","Ver lataria",Rect2(x+916,y+302,144,60),false,21)
	else:
		txt("Inspeção encerrada",x+655,y+327,24,VERMELHO)
	txt("Você entrega o carro atual e assume os defeitos deste usado." if u.confirmar else laudo,x,y+449,23,VERMELHO if u.confirmar else AZUL,false,corpo)
	botao("oficina","DESISTIR",Rect2(x,y+504,265,68),false,24)
	if u.segundos>0:
		botao("negociar","PECHINCHAR",Rect2(x+290,y+504,300,68),false,24)
	botao("comprar","CONFIRMAR TROCA" if u.confirmar else "TROCAR DE CARRO",Rect2(x+617,y+504,443,68),true,26)
