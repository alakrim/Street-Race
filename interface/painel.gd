extends Control
const FONTE = preload("res://interface/Giro.ttf")
const OF = preload("res://mecanica/oficina.gd")
const Mapas = preload("res://mundo/mapas.gd")
const Frota = preload("res://mundo/frota.gd")
const Garagem = preload("res://mecanica/garagem.gd")
const LIMA = Color("dcff42")
const TINTA = Color("11161e")
const VIDRO = Color("0d141ed9")
const LINHA = Color("ffffff46")
const BRANCO = Color("f6f7fa")
const CINZA = Color("b4c0ce")
const VERMELHO = Color("ff5948")
const AZUL = Color("51d6ff")
const ENGATES = [1,3,5,2,4,-1]
# Grade do H em pixels. A alavanca usa unidades da grade:
# x de -1 a 1 (colunas) e y de -1 (em cima) a 1 (embaixo).
const SX := 60.0
const SY := 56.0
const FAIXA := 0.14
const ENGATE := 0.72
const SOLTA := 0.52
const DESCRICOES := [
	"Você acelera, freia e esterça. O jogo troca as marchas e cuida da embreagem. Freios com ABS.",
	"Arraste a alavanca pelo H para trocar de marcha. A embreagem é automática e o motor não morre. Freios com ABS.",
	"Segure um botão de volume para pisar na embreagem e solte para acoplar. O motor pode morrer e a marcha pode arranhar.",
]
# Desenhos dos menus: só ficam na memória de vídeo enquanto um menu os usa.
var artes := {}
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
var seta := 0.0
var volume_preso := {}
var alavanca := Vector2.ZERO
var pega := Vector2.ZERO
var origem := Vector2.ZERO
var arrastando := false
var travada := false
var segura_gas := 0.0
var selecao := 0
var extra := ""
var aviso := ""
var restante := 0.0
var w := 1280.0
var h := 720.0
var mapa := PackedVector2Array()
# O mesmo traçado com um ponto a cada seis metros, que é o que se desenha.
var traco := PackedVector2Array()
const PASSO := 6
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
	for i in range(0,mapa.size(),PASSO):
		traco.append(mapa[i])
	traco.append(mapa[0])
	calibrar()
	aplicar_volume()
	alavanca = posicao(m.marcha)

func calibrar():
	var g := Input.get_gravity()
	if g.length()<1:
		g = Input.get_accelerometer()
	sensor = g.length()>1
	zero = atan2(g.x,-g.y)
	angulo = zero

func inclinacao() -> bool:
	return sensor and m.s.sensor

# Os botões de volume viram embreagem só no manual completo, durante a corrida.
func usa_volume() -> bool:
	return tela=="pista" and m.auxilio()==2 and not m.s.emb_tela

func aplicar_volume():
	AudioServer.set_bus_volume_db(0,linear_to_db(maxf(0.0001,m.s.volume)))

func ajustar_volume(passo: float):
	m.s.volume = clampf(snappedf(m.s.volume+passo,0.1),0,1)
	aplicar_volume()
	mensagem("Volume  %d%%"%roundi(m.s.volume*100),1.2)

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
	# As setas entram em rampa: um toque rápido não joga o volante no batente.
	var pedido: float = clampf(p.dir-p.esq+float(Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT))-float(Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT)),-1,1)
	var subindo := absf(pedido)>absf(seta) and pedido*seta>=0
	seta = move_toward(seta,pedido,dt*(3.2 if subindo else 9.0))
	var v := seta
	if pedido==0 and absf(seta)<0.001 and inclinacao():
		# Curva suave no centro para corrigir sem mexer demais.
		var x := clampf(rad_to_deg(angle_difference(zero,angulo))/m.ficha.direcao.graus,-1,1)
		v = x*(0.55+0.45*absf(x))
	c.volante = clampf(v,-1,1)
	c.gas = maxf(p.gas,float(Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP)))
	c.freio = maxf(p.freio,float(Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN)))
	var botao := Input.is_key_pressed(KEY_C) or (usa_volume() and volume_preso.values().has(true))
	c.emb = maxf(p.emb,m.embreagem_botao(botao,dt,jogo.carro.get_drivetrain_spin()))
	# Com assistência, acelerar engatado solta o freio de mão.
	if c.mao and m.auxilio()<2 and m.ligado and m.marcha!=0 and c.gas>0.35:
		segura_gas += dt
		if segura_gas>0.35:
			c.mao = false
	else:
		segura_gas = 0.0

func mensagem(txt: String, segundos := 2.3):
	aviso = txt
	restante = segundos

func dica_nivel() -> String:
	match m.auxilio():
		0: return "Acelere e freie. O câmbio e a embreagem são automáticos."
		1: return "Arraste a alavanca pelo H. A embreagem é automática."
	if m.s.emb_tela:
		return "Deslize para cima para pisar. Solte aos poucos na faixa azul."
	return "Segure o volume para pisar na embreagem. Solte para acoplar."

func dica_arranhou() -> String:
	if usa_volume():
		return "Arranhou! Segure o volume antes de trocar"
	return "Arranhou! Pise até o fim na embreagem"

func dica_saida() -> String:
	if m.auxilio()<2:
		return "Acelere para sair   •   O freio de mão solta sozinho"
	return "Solte o freio de mão para sair"

func abrir(destino: String):
	dedos.clear()
	areas.clear()
	arrastando = false
	travada = false
	for id in p:
		p[id] = 0.0
	tela = destino
	if tela=="pista":
		artes.clear()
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

func trocar(marcha: int) -> bool:
	return m.engatar(marcha,jogo.carro.get_drivetrain_spin(),maxf(p.emb,c.emb),m.auxilio()<2)

func definir_nivel(n: int) -> bool:
	if n<2 and m.s.falhas.has("cabo"):
		mensagem("Cabo rompido   •   Acerte o giro para engatar")
		return false
	m.s.nivel = n
	if n<2 and m.marcha==0:
		m.marcha = 1
	elif n==2 and jogo.carro.speed<1:
		m.marcha = 0
	alavanca = posicao(m.marcha)
	jogo.salvar()
	return true

# Posição da marcha na grade do H.
func posicao(marcha: int) -> Vector2:
	var k := ENGATES.find(marcha)
	if k<0:
		return Vector2.ZERO
	return Vector2(k%3-1,-1 if k<3 else 1)

func marcha_em(pos: Vector2) -> int:
	return ENGATES[clampi(roundi(pos.x)+1,0,2)+(3 if pos.y>0 else 0)]

# A alavanca só anda pelos trilhos do H: na vertical dentro de uma coluna
# e na horizontal pela faixa do neutro. Trocar de coluna exige passar pelo meio.
func guiar(alvo: Vector2):
	var antes := alavanca
	var k := alavanca
	if travada and absf(alvo.y)<SOLTA:
		travada = false
	for i in 3:
		if absf(k.y)>FAIXA:
			var limite := 0.5 if travada else 1.0
			k.y = clampf(alvo.y,-limite,limite)
			if absf(k.y)>FAIXA:
				break
		k.x = clampf(alvo.x,-1,1)
		var coluna := roundf(k.x)
		if absf(k.x-coluna)<0.18 and absf(alvo.y)>FAIXA:
			k.x = coluna
			k.y = signf(alvo.y)*(FAIXA+0.001)
		else:
			k.y = clampf(alvo.y,-FAIXA,FAIXA)
			break
	alavanca = k
	if absf(antes.y)>FAIXA and absf(k.y)<=FAIXA:
		jogo.som.vibrar(12)
	if m.marcha!=0 and absf(k.y)<SOLTA:
		trocar(0)
	elif absf(k.y)>=ENGATE and m.marcha!=marcha_em(k):
		if trocar(marcha_em(k)):
			jogo.som.vibrar(34)
		else:
			# Sem embreagem ou rápido demais: a alavanca volta e fica presa até recuar.
			travada = true
			alavanca.y = signf(k.y)*0.5

# Marcha sugerida pela rotação nos níveis com câmbio na mão, ou -2.
func sugestao() -> int:
	if m.auxilio()==0 or not m.ligado:
		return -2
	if m.marcha==0 and jogo.carro.speed<1:
		return 1
	if m.marcha>0 and m.marcha<m.ficha.marchas.size()-1 and m.rpm>m.ficha.corte*0.86:
		return m.marcha+1
	if m.marcha>1 and m.rpm<m.ficha.troca_giro[1]*0.87 and jogo.carro.speed>3:
		return m.marcha-1
	return -2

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
		"mapas": abrir("mapas")
		"carros": abrir("carros")
		"camera": jogo.vista = (jogo.vista+1)%3
		"mao": c.mao = not c.mao
		"re":
			if not trocar(1 if m.marcha<0 else -1):
				mensagem("Pare o carro para trocar o sentido")
		"partida":
			if m.ligado:
				mensagem("Motor ligado")
			elif not m.partida():
				mensagem("Sem partida   •   Chame a oficina")
		"nivel0","nivel1","nivel2":
			definir_nivel(int(id.right(1)))
		"escolha0","escolha1","escolha2":
			var n := int(id.right(1))
			if definir_nivel(n):
				# Na primeira vez, depois do jeito de dirigir vem o carro.
				var estreia: bool = m.s.novato
				m.s.novato = false
				jogo.salvar()
				abrir("carros" if estreia else "pista")
				mensagem(dica_nivel(),4.0)
		"embreagem":
			if m.auxilio()<2:
				mensagem("A embreagem só vai para as suas mãos no Manual completo")
			else:
				m.s.emb_tela = not m.s.emb_tela
				jogo.salvar()
		"vol-": ajustar_volume(-0.1)
		"vol+": ajustar_volume(0.1)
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
		"ouvir": jogo.som.efeito(OF.peca(m.s.falhas.keys()[selecao],m.s.carro)[4])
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
			if id.begins_with("mapa_"):
				var qual := id.substr(5)
				if qual==jogo.pista.id:
					abrir("pista")
				else:
					m.s.mapa = qual
					jogo.reiniciar()
					abrir("pista")
			elif id.begins_with("carro_"):
				if Garagem.trocar(m.s,id.substr(6)):
					jogo.reiniciar()
				abrir("pista")
			elif id.begins_with("reparo"):
				var chave: String = m.s.falhas.keys()[selecao]
				if OF.reparar(m.s,chave,int(id.right(1))):
					for i in 4: areas.erase("reparo"+str(i))
					selecao = 0
					jogo.salvar()
					mensagem("Serviço concluído   •   "+OF.peca(chave,m.s.carro)[0])
				else:
					mensagem("Saldo insuficiente")
	queue_redraw()

func _input(e):
	if e is InputEventKey and e.keycode in [KEY_VOLUMEUP,KEY_VOLUMEDOWN]:
		if not e.echo:
			volume_preso[e.keycode] = e.pressed
			if e.pressed and not usa_volume():
				ajustar_volume(0.1 if e.keycode==KEY_VOLUMEUP else -0.1)
	elif e is InputEventKey and e.pressed and not e.echo:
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
				KEY_M: definir_nivel((m.s.nivel+1)%3)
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
			var r: Rect2 = areas[id]
			if id=="cambio":
				r = r.grow(28)
			if r.has_point(xy):
				if p.has(id) or id=="cambio":
					dedos[dedo] = id
					if id=="cambio":
						# Pega a alavanca de onde estiver: o arrasto é relativo.
						origem = xy
						alavanca = posicao(m.marcha)
						pega = alavanca
						arrastando = true
						travada = false
				else:
					acao(id)
				break
	if not dedos.has(dedo):
		return
	var id: String = dedos[dedo]
	var r: Rect2 = areas.get(id,Rect2())
	if id=="cambio":
		if fase>=0:
			guiar(pega+Vector2((xy.x-origem.x)/SX,(xy.y-origem.y)/SY))
		else:
			arrastando = false
			travada = false
	elif id=="emb" and c.mao and fase==0 and xy.x>r.end.x+22:
		c.mao = false
	elif id in ["esq","dir"]:
		p[id] = 0.0 if fase<0 else 1.0
	elif id=="emb":
		p[id] = 0.0 if fase<0 else clampf((r.end.y-22-xy.y)/(r.size.y-44),0,1)
	else:
		# Gás e freio: qualquer toque já pisa um pouco e o topo do pedal é curso cheio.
		p[id] = 0.0 if fase<0 else clampf((r.end.y-22-xy.y)/((r.size.y-44)*0.85),0.12,1)
	if fase<0:
		dedos.erase(dedo)

func _process(dt):
	restante -= dt
	if not arrastando:
		alavanca = posicao(m.marcha)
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

func botao(id: String,t: String,r: Rect2,ativo := false,tam := 21,apagado := false):
	areas[id] = r
	caixa(r,LIMA if ativo else VIDRO,13,Color.TRANSPARENT if ativo else LINHA)
	txt(t,r.get_center().x,r.get_center().y-1,tam,TINTA if ativo else (CINZA if apagado else BRANCO),true)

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

func pedal(id: String,r: Rect2,nome: String,cor: Color):
	areas[id] = r
	caixa(r,Color("111820c5"),27,Color("ffffff89"))
	var valor: float = m.pedal if id=="emb" else c[id]
	var cx := r.get_center().x
	var baixo := r.end.y-22
	var cima := r.position.y+22
	var altura := lerpf(baixo,cima,valor)
	draw_line(Vector2(cx,cima),Vector2(cx,baixo),LINHA,5,true)
	if id=="emb":
		var marca := lerpf(baixo,cima,m.ponto)
		draw_line(Vector2(r.position.x+11,marca),Vector2(r.end.x-11,marca),AZUL,3)
	var passo := (baixo-cima)/9.0
	for i in 9:
		draw_line(Vector2(r.position.x+9,cima+7+i*passo),Vector2(r.position.x+16,cima+7+i*passo),LINHA,2)
	draw_line(Vector2(cx,altura),Vector2(cx,baixo),cor,6,true)
	caixa(Rect2(r.position.x+8,altura-16,r.size.x-16,32),cor,14,Color.TRANSPARENT)
	for i in [-4,0,4]:
		draw_line(Vector2(cx-12,altura+i),Vector2(cx+12,altura+i),TINTA,2)
	txt(nome,cx+1,r.end.y+18,17,Color.BLACK,true)
	txt(nome,cx,r.end.y+16,17,BRANCO,true)

func cambio(centro: Vector2):
	var r := Rect2(centro-Vector2(100,88),Vector2(200,176))
	areas.cambio = r
	caixa(r,VIDRO,24)
	draw_line(centro-Vector2(SX,0),centro+Vector2(SX,0),CINZA,6,true)
	for j in [-1,0,1]:
		var existe: bool = ENGATES[j+1]<m.ficha.marchas.size()
		draw_line(centro+Vector2(j*SX,-SY if existe else 0.0),centro+Vector2(j*SX,SY),CINZA,6,true)
	var dica := sugestao()
	var pisca := 0.5+0.5*sin(Time.get_ticks_msec()*0.012)
	for k in 6:
		var marcha: int = ENGATES[k]
		if marcha>=m.ficha.marchas.size(): continue
		var a := centro+Vector2((k%3-1)*SX,(-1 if k<3 else 1)*SY)
		var ativa: bool = m.marcha==marcha
		draw_circle(a,22,LIMA if ativa else TINTA)
		draw_circle(a,22,LINHA,false,1.4,true)
		if dica==marcha and not ativa:
			draw_circle(a,27,Color(AZUL,0.35+0.65*pisca),false,4,true)
		txt("R" if marcha<0 else str(marcha),a.x,a.y-1,26,TINTA if ativa else BRANCO,true)
	if m.marcha==0:
		txt("N",centro.x,centro.y,17,CINZA,true)
	# Manopla: anel que mostra onde a alavanca está, inclusive no meio do curso.
	var b := centro+alavanca*Vector2(SX,SY)
	draw_circle(b,27,Color(TINTA,0.35))
	draw_circle(b,27,LIMA if m.marcha!=0 and not arrastando else BRANCO,false,5,true)

func instrumentos(x: float,y: float):
	caixa(Rect2(x-150,y-56,300,112),VIDRO,23)
	var rpm: float = m.rpm
	var trocar_ja: bool = sugestao()>m.marcha and m.marcha>0
	var aceso := trocar_ja and Time.get_ticks_msec()%240<140
	for k in 32:
		var a := Vector2(x-130+8.4*k,y-24)
		var cor := LIMA if k<26 else VERMELHO
		if aceso: cor = BRANCO
		draw_line(a,a+Vector2(4,-14),cor if k*m.ficha.corte/26.0<rpm or aceso else Color(cor,0.22),5.2,true)
	caixa(Rect2(x-130,y-6,44,50),LIMA,8,Color.TRANSPARENT)
	txt("R" if m.marcha<0 else ("N" if m.marcha==0 else str(m.marcha)),x-108,y+18,37,TINTA,true)
	txt(str(roundi(jogo.carro.speed*3.6)),x+16,y+16,64,BRANCO,true)
	txt("km/h",x+76,y+30,18,CINZA)
	var luzes := []
	if m.s.oleo<0.7 or m.s.falhas.has("carter"): luzes.append("ÓLEO")
	if m.s.temp>105 or m.s.agua<0.86: luzes.append(("ÓLEO  %d °C" if m.ficha.motor_atras else "ÁGUA  %d °C")%m.s.temp if m.s.temp>105 else ("MOTOR" if m.ficha.motor_atras else "ÁGUA"))
	if m.s.temp_freio>260 or m.travou: luzes.append("FREIO")
	if m.s.carga<0.16 or not m.ligado: luzes.append("BATERIA")
	if m.s.temp_disco>175: luzes.append("EMBREAGEM")
	if m.s.falhas.has("valvulas") or m.s.falhas.has("junta"): luzes.append("MOTOR")
	if m.s.litros<5: luzes.append("%d L"%roundi(m.s.litros))
	if not luzes.is_empty():
		var texto := "   •   ".join(luzes)
		var largura := maxf(300,FONTE.get_string_size(texto,HORIZONTAL_ALIGNMENT_LEFT,-1,17).x+40)
		caixa(Rect2(x-largura/2,y-94,largura,33),Color("8b201add"),9)
		txt(texto,x,y-78,17,BRANCO,true)

func _draw():
	if not jogo: return
	w = size.x
	h = size.y
	areas.clear()
	if tela=="pista":
		pista_hud()
	else:
		menu()
	if restante>0:
		var largura := FONTE.get_string_size(aviso,HORIZONTAL_ALIGNMENT_LEFT,-1,23).x+46
		var y = 123 if tela=="pista" else h-33
		caixa(Rect2((w-largura)/2,y-22,largura,44),TINTA,12)
		txt(aviso,w/2,y,23,LIMA,true)

# Só aparece o que o nível usa. Com inclinação, o polegar esquerdo freia
# e o direito acelera e troca; com setas, os pedais ficam à direita.
func pista_hud():
	caixa(Rect2(24,22,188,148),VIDRO,18)
	draw_polyline(traco,Color("525b68"),8,true)
	draw_polyline(traco,CINZA,3,true)
	if jogo.pos>1:
		var feito := traco.slice(0,jogo.pos/PASSO+1)
		feito.append(mapa[jogo.pos])
		draw_polyline(feito,LIMA,4,true)
	for i in jogo.pista.lombadas:
		draw_circle(mapa[i],3.5,Color("ff993a"))
	for rival in jogo.rivais:
		draw_circle(mapa[rival.pos],5,VERMELHO)
	draw_circle(mapa[jogo.pos],10,TINTA)
	draw_circle(mapa[jogo.pos],7,LIMA)
	caixa(Rect2(220,22,172,99),VIDRO,14)
	txt(jogo.pista.mapa.curto,239,45,24,LIMA)
	txt("TREINO" if jogo.treino else "V%d/2"%jogo.volta,358,45,17,BRANCO,true)
	txt("LADEIRA" if jogo.treino else jogo.relogio(),238,84,38)
	caixa(Rect2(220,128,105,42),VIDRO,12)
	txt("TREINO" if jogo.treino else "%dº  /  %d" % [jogo.lugar,jogo.rivais.size()+1],272,148,24,BRANCO,true)
	icone("camera",w-131,53)
	icone("pausa",w-56,53)
	var nivel: int = m.auxilio()
	var incl := inclinacao()
	var emb_tela: bool = nivel==2 and m.s.emb_tela
	var parado: bool = jogo.carro.speed<2
	var alto := 262.0
	var topo := h-34-alto
	var gas: Rect2
	var freio: Rect2
	var centro_cambio: Vector2
	var mao: Rect2
	if incl:
		freio = Rect2(36,topo,112,alto)
		gas = Rect2(w-148,topo,112,alto)
		centro_cambio = Vector2(w-272,h-150)
		mao = Rect2(36,topo-70,180,56)
		if emb_tela:
			pedal("emb",Rect2(164,topo,92,alto),"EMBREAGEM",AZUL)
	else:
		var x := 27.0
		if emb_tela:
			pedal("emb",Rect2(27,topo,92,alto),"EMBREAGEM",AZUL)
			x = 137.0
		for i in 2:
			var id := "esq" if i==0 else "dir"
			var a := Vector2(x+56+113*i,h-110)
			areas[id] = Rect2(a.x-55,a.y-58,110,116)
			draw_circle(a,52,LIMA if p[id]>0 else Color("101721a8"))
			draw_circle(a,52,Color("ffffff9a"),false,2,true)
			var dx := 10.0 if i==0 else -10.0
			draw_polyline([a+Vector2(dx,-21),a-Vector2(dx,0),a+Vector2(dx,21)],TINTA if p[id]>0 else BRANCO,9,true)
		gas = Rect2(w-132,topo,100,alto)
		freio = Rect2(w-246,topo,100,alto)
		centro_cambio = Vector2(w-368,h-150)
		mao = Rect2(x,h-240,180,56)
	pedal("freio",freio,"FREIO",VERMELHO)
	pedal("gas",gas,"ACELERADOR",LIMA)
	if nivel>0:
		cambio(centro_cambio)
	elif parado or m.marcha<0:
		botao("re","RÉ",Rect2(gas.position.x,gas.position.y-70,gas.size.x,56),m.marcha<0,22)
	if parado or c.mao:
		botao("mao","FREIO DE MÃO",mao,c.mao)
	if not m.ligado:
		var brilho := 0.5+0.5*sin(Time.get_ticks_msec()*0.008)
		var r := Rect2(w/2-120,h-238,240,64)
		caixa(r.grow(3+5*brilho),Color(LIMA,0.3),17,Color.TRANSPARENT)
		botao("partida","PARTIDA",r,true,26)
	instrumentos(w*0.5,h-84)
	# Posição do volante, útil para sentir a inclinação.
	var base := Vector2(w*0.5,h-14)
	draw_line(base-Vector2(85,0),base+Vector2(85,0),VIDRO,6,true)
	draw_circle(base+Vector2(m.direcao*84,0),6,LIMA)
	if m.ficha.pressao_bar>0:
		caixa(Rect2(24,181,188,42),VIDRO,10)
		txt("TURBO   %.2f bar"%m.pressao,118,201,22,AZUL,true)
	if m.s.temp>98 or m.aquecedor:
		botao("ar","AR QUENTE",Rect2(w-184,104,155,52),m.aquecedor)

func menu():
	draw_rect(Rect2(0,0,w,h),Color("080e17cd"))
	var x := w/2
	var y := h/2
	var s: Dictionary = m.s
	if tela=="usados":
		mercado(x-531,y-292)
		return
	if tela=="nivel":
		escolha(x,y)
		return
	if tela=="mapas":
		mapas(x,y)
		return
	if tela=="carros":
		carros(x,y)
		return
	if tela=="pausa":
		caixa(Rect2(x-371,y-318,742,636),TINTA,28)
		txt(jogo.pista.mapa.curto+"    /    "+m.ficha.modelo.to_upper(),x-328,y-280,24,LIMA)
		botao("mapas","TROCAR MAPA",Rect2(x+118,y-297,210,46),false,21)
		txt("Pausa",x-328,y-226,56)
		botao("carros","TROCAR CARRO",Rect2(x+118,y-243,210,46),false,21)
		txt("MELHOR   "+recorde(jogo.pista.id),x-120,y-216,22,CINZA)
		for i in 3:
			botao("nivel%d"%i,m.NIVEIS[i],Rect2(x-328+i*223,y-176,211,62),s.nivel==i,23)
		botao("som","Som ligado" if s.som else "Som desligado",Rect2(x-328,y-104,319,62),s.som,24)
		var emb := "Embreagem automática"
		if m.auxilio()==2:
			emb = "Embreagem na tela" if s.emb_tela else "Embreagem no volume"
		botao("embreagem",emb,Rect2(x+9,y-104,319,62),false,24,m.auxilio()<2)
		botao("sensor","Inclinação" if inclinacao() else "Direção por setas",Rect2(x-328,y-32,319,62),inclinacao(),24)
		botao("calibrar","Centralizar volante",Rect2(x+9,y-32,319,62),false,24)
		botao("reposicionar","Recolocar na pista",Rect2(x-328,y+40,319,62),false,24)
		botao("ar","Ar quente",Rect2(x+9,y+40,319,62),m.aquecedor,24)
		if not jogo.iniciou or jogo.treino:
			botao("ladeira","Treinar na ladeira",Rect2(x-328,y+112,319,56),false,23)
			botao("voltar","Voltar à largada",Rect2(x+9,y+112,319,56),false,23)
		else:
			txt(dica_nivel(),x,y+140,19,CINZA,true,corpo)
		botao("oficina","OFICINA",Rect2(x-328,y+184,238,66),false,26)
		botao("continuar","CONTINUAR",Rect2(x-72,y+184,400,66),true,26)
		txt("VOLUME   %d%%"%roundi(s.volume*100),x-328,y+284,20,CINZA)
		botao("vol-","−",Rect2(x-180,y+264,56,40),false,26)
		botao("vol+","+",Rect2(x-114,y+264,56,40),false,26)
		txt("Os botões do aparelho também ajustam.",x-36,y+284,17,CINZA,false,corpo)
		return
	oficina(x-531,y-292)

# Primeira vez no jogo: escolha do jeito de dirigir.
func escolha(x: float,y: float):
	caixa(Rect2(x-531,y-292,1062,584),TINTA,26)
	txt("GIRO DE RUA",x-490,y-252,23,LIMA)
	txt("Como você quer dirigir?",x-490,y-198,50)
	for i in 3:
		var r := Rect2(x-490+i*335,y-138,310,330)
		areas["escolha%d"%i] = r
		caixa(r,Color("19232e"),18,LIMA if i==0 else LINHA)
		if i==0:
			txt("PARA COMEÇAR",r.position.x+24,r.position.y+30,16,LIMA)
		txt(m.NIVEIS[i].to_upper(),r.position.x+24,r.position.y+68,32,BRANCO)
		draw_multiline_string(corpo,Vector2(r.position.x+24,r.position.y+120),DESCRICOES[i],HORIZONTAL_ALIGNMENT_LEFT,262,20,-1,CINZA)
	txt("Dá para mudar a qualquer momento na pausa.",x,y+238,20,CINZA,true,corpo)

func recorde(id: String) -> String:
	return jogo.tempo_formatado(m.s.recordes[id]) if m.s.recordes.has(id) else "--:--.--"

# Escolha do mapa: trocar recarrega a cena, só com os arquivos do escolhido.
func mapas(x: float,y: float):
	caixa(Rect2(x-531,y-292,1062,584),TINTA,26)
	txt("GIRO DE RUA",x-490,y-252,23,LIMA)
	txt("Onde você quer correr?",x-490,y-198,50)
	var ids: Array = Mapas.MAPAS.keys()
	for i in ids.size():
		var dados: Dictionary = Mapas.MAPAS[ids[i]]
		var r := Rect2(x-490+i*500,y-138,480,330)
		var atual: bool = ids[i]==jogo.pista.id
		areas["mapa_"+ids[i]] = r
		caixa(r,Color("19232e"),18,LIMA if atual else LINHA)
		txt(dados.regiao.to_upper()+("   •   ATUAL" if atual else ""),r.position.x+24,r.position.y+34,17,LIMA)
		txt(dados.nome.to_upper(),r.position.x+24,r.position.y+82,36)
		draw_multiline_string(corpo,Vector2(r.position.x+24,r.position.y+138),dados.resumo,HORIZONTAL_ALIGNMENT_LEFT,430,20,-1,CINZA)
		txt("MELHOR   "+recorde(ids[i]),r.position.x+24,r.position.y+294,24,AZUL)
	botao("continuar","VOLTAR",Rect2(x-490,y+214,240,56),false,24)
	if jogo.iniciou and jogo.resultado=="":
		txt("Trocar de mapa abandona a corrida em andamento.",x+60,y+242,19,CINZA,false,corpo)

# Escolha do carro, por faixa. Os retratos estão todos na mesma escala.
func carros(x: float,y: float):
	caixa(Rect2(x-531,y-318,1062,636),TINTA,26)
	txt("GIRO DE RUA",x-490,y-284,21,LIMA)
	txt("Com qual carro?",x-490,y-240,44)
	for f in Frota.GARAGEM.size():
		var topo := y-204+f*232
		txt(Frota.FAIXAS[f].to_upper(),x-490,topo+10,18,LIMA)
		for i in Frota.GARAGEM[f].size():
			var id: String = Frota.GARAGEM[f][i]
			var na: String = Garagem.na_vaga(m.s,id)
			var ficha: Dictionary = fichas_do(na)
			var r := Rect2(x-490+i*331,topo+26,318,192)
			var atual: bool = na==m.s.carro
			areas["carro_"+id] = r
			caixa(r,Color("19232e"),16,LIMA if atual else LINHA)
			draw_texture_rect(arte("carros/"+na),Rect2(r.position.x+9,r.position.y+4,300,112.5),false)
			txt(ficha.modelo,r.position.x+16,r.position.y+128,23)
			if atual: txt("ATUAL",r.end.x-14-FONTE.get_string_size("ATUAL",HORIZONTAL_ALIGNMENT_LEFT,-1,16).x,r.position.y+22,16,LIMA)
			txt("%d     %d cv     %d kg     tração %s"%[Frota.CARROS[na].ano,ficha.cv,ficha.massa_kg,ficha.tracao],r.position.x+16,r.position.y+152,16,AZUL)
			txt(ficha.resumo,r.position.x+16,r.position.y+175,14,CINZA,false,corpo)
	txt("MODERNOS",x-490,y+279,18,CINZA)
	txt("Em breve",x-385,y+279,18,CINZA,false,corpo)
	botao("continuar","VOLTAR",Rect2(x+262,y+254,228,52),false,24)
	if jogo.iniciou and jogo.resultado=="":
		txt("Trocar abandona a corrida em andamento.",x-270,y+279,17,CINZA,false,corpo)

var fichas := {}
func fichas_do(id: String) -> Dictionary:
	if not fichas.has(id): fichas[id] = m.ler_ficha(id)
	return fichas[id]

func arte(nome: String) -> Texture2D:
	if not artes.has(nome):
		artes[nome] = load("res://interface/%s.png"%nome)
	return artes[nome]

func oficina(x: float,y: float):
	var s: Dictionary = m.s
	caixa(Rect2(x-36,y-29,1134,638),TINTA,26)
	txt("OFICINA   /   "+jogo.pista.mapa.curto,x,y+10,23,LIMA)
	txt(jogo.resultado if jogo.resultado!="" else "Diagnóstico",x,y+64,46)
	# Os classificados só trocam um Gol pelo outro.
	if Garagem.vaga(s.carro)=="gol":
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
	var parte: Array = [] if falhas.is_empty() else OF.peca(falhas[selecao],s.carro)
	diagrama(Vector2(x+138,y+310),parte)
	var inicio := x+307
	if parte.is_empty():
		txt("Nenhuma avaria detectada",inicio,y+217,39)
		txt("O carro está pronto para voltar à pista.",inicio,y+269,23,CINZA,false,corpo)
		if extra=="":
			txt("Confira o combustível antes de sair.",inicio,y+304,23,CINZA,false,corpo)
		else:
			txt("Mecânico  “Já aproveita e troca também!”",inicio,y+328,21,AZUL,false,corpo)
			txt(OF.peca(extra,s.carro)[0]+"   •   R$ %d"%OF.preco(extra,2),inicio,y+366,26)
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
	botao("abastecer","+10 L   •   R$ 60",Rect2(x,y+504,232,68),false,22)
	botao("continuar","RETOMAR" if jogo.resultado=="" else "VER PISTA",Rect2(x+247,y+504,196,68),false,22)
	botao("carros","CARROS",Rect2(x+458,y+504,150,68),false,22)
	botao("mapas","MAPAS",Rect2(x+623,y+504,150,68),false,22)
	botao("voltar","NOVA CORRIDA",Rect2(x+788,y+504,272,68),true,26)

func diagrama(a: Vector2,parte: Array):
	caixa(Rect2(a.x-138,a.y-145,265,312),Color("19232e"),18)
	draw_texture_rect(arte("carros/%s_topo"%Garagem.vaga(m.s.carro)),Rect2(a.x-64,a.y-133,128,256),false,Color(1,1,1,0.92))
	txt(m.ficha.modelo,a.x,a.y+136,20,CINZA,true)
	if not parte.is_empty():
		var pt := a+Vector2((parte[5]-0.5)*108,(parte[6]-0.5)*226-5)
		draw_circle(pt,24,Color(VERMELHO,0.28))
		draw_circle(pt,14,VERMELHO)
		txt("!",pt.x,pt.y,22,BRANCO,true)

func mercado(x: float,y: float):
	var u = usados
	var s: Dictionary = u.oferta.s
	caixa(Rect2(x-36,y-29,1134,638),TINTA,26)
	txt("CLASSIFICADOS   /   "+jogo.pista.mapa.curto,x,y+11,23,LIMA)
	txt(u.oferta.ficha.modelo,x,y+65,52)
	txt("%d km    •    Manual    •    2 portas"%s.km,x,y+118,20,CINZA,false,corpo)
	txt("TEMPO DE INSPEÇÃO",x+725,y+52,21,CINZA)
	txt("%02d s"%ceili(u.segundos),x+935,y+46,46,LIMA if u.segundos>10 else VERMELHO)
	txt("“Motor recém-feito. Nunca bateu!”",x+725,y+116,22,BRANCO)
	caixa(Rect2(x,y+155,620,242),Color("202b39"),16)
	# Retrato lateral, para-lama repintado e pluma do escapamento.
	var a := Vector2(x+50,y+352)
	var retrato := arte("gol_turbo_lado" if s.carro=="gol_turbo" else "gol_lado")
	var k_foto := 500.0/1024
	var canto := a+Vector2(0,-362*k_foto)
	draw_line(a+Vector2(-20,0),a+Vector2(530,0),LINHA,2)
	draw_texture_rect(retrato,Rect2(canto,Vector2(1024,384)*k_foto),false)
	if u.atual=="lataria" and not s.historico.pintura.is_empty():
		var remendo := arte("gol_turbo_paralama" if s.carro=="gol_turbo" else "gol_paralama")
		draw_texture_rect(remendo,Rect2(canto+Vector2(222,130)*k_foto,remendo.get_size()*k_foto),false)
		draw_line(canto+Vector2(316,160)*k_foto,canto+Vector2(321,300)*k_foto,TINTA,3)
	if u.giro>0 and s.historico.fumaca!="limpa":
		for k in 13:
			var t := fposmod((2-u.giro)*1.6+k/13.0,1.0)
			var centro := a+Vector2(462+t*78,-26-sin(t*PI*0.5)*70)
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
