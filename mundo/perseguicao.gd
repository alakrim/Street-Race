extends RefCounted

# Câmera de perseguição: perto, baixa e com lente mais fechada, para o carro
# ter tamanho e peso de carro. O campo de visão é o vertical.
var distancia := 5.2
var altura := 1.95
var lente := 48.0
# Ponto olhado, à frente do carro.
var mira := 3.6
var mira_altura := 0.35
var rumo := Vector3.ZERO
var recuo := 0.0
var subida := 0.0
var anterior := Vector3.INF
var apertado := 0.0

func atualizar(camera: Camera3D,jogo,dt: float):
	var carro = jogo.carro
	var frente: Vector3 = -carro.basis.z
	var plana := Vector3(frente.x,0,frente.z).normalized()
	# Carro recolocado ou câmera recém-ligada: sem atraso nenhum.
	var salto: bool = anterior.distance_squared_to(carro.position)>16.0
	anterior = carro.position
	if salto or rumo==Vector3.ZERO:
		rumo = plana
		recuo = 0.0
		subida = frente.y
	# A câmera vira um instante depois do carro e acompanha a ladeira sem tremer.
	rumo = rumo.slerp(plana,1-exp(-7.5*dt)).normalized()
	subida = lerpf(subida,clampf(frente.y,-0.2,0.2),1-exp(-4*dt))
	recuo = lerpf(recuo,clampf(carro.speed/36.0,0,1),1-exp(-2*dt))
	var lado := rumo.cross(Vector3.UP).normalized()
	# Parado, um passo para o lado mostra o flanco do carro.
	var afastamento := clampf(0.85-carro.speed*0.085,0,0.85)
	# Carro maior, câmera mais longe e mais alta: a proporção na tela é a mesma.
	var porte: Dictionary = jogo.visual.dados
	var alto: float = altura+(porte.altura-1.415)*0.9
	var d: float = distancia+recuo*0.55+(porte.comprimento-3.883)*0.5+(porte.altura-1.415)*1.2
	var pos: Vector3 = carro.position-rumo*d+Vector3.UP*(alto-subida*d)+lado*afastamento
	camera.position = desviar(pos,jogo)
	var alvo: Vector3 = carro.position+rumo*(mira*(1-apertado*0.75))+Vector3.UP*(mira_altura+(porte.altura-1.415)*0.6+subida*mira)-lado*afastamento*0.3
	camera.fov = lerpf(camera.fov,lente+recuo*8.0,1.0 if salto else 1-exp(-3*dt))
	camera.look_at(alvo)

# Não deixa a câmera entrar nas fachadas, no chão ou dentro de um rival.
func desviar(pos: Vector3,jogo) -> Vector3:
	var pista = jogo.pista
	var i: int = pista.proximo(pos,posmod(jogo.pos-5,pista.n))
	var lateral: float = pista.direita(i).dot(pos-pista.pontos[i])
	var limite: float = pista.largura+1.6
	if absf(lateral)>limite:
		pos -= pista.direita(i)*(lateral-signf(lateral)*limite)
	pos.y = maxf(pos.y,pista.pontos[i].y+1.0)
	# Passando da barreira, sobe para o concreto não tampar o carro.
	var fora := clampf(absf(pista.direita(i).dot(pos-pista.pontos[i]))-pista.largura+0.4,0,1.7)
	pos.y += fora*0.85
	apertado = fora/1.7
	for rival in jogo.rivais:
		var p: Vector3 = rival.to_local(pos)
		# Sobe por cima do rival que vem colado atrás, sem salto.
		var dentro := clampf((1.5-absf(p.x))*2.0,0,1)*clampf((3.0-absf(p.z))*1.5,0,1)
		pos.y = maxf(pos.y,lerpf(pos.y,rival.position.y+2.25,dentro))
	return pos
