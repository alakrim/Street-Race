extends Node3D
const Circuito = preload("res://mundo/circuito.gd")
const Sim = preload("res://mecanica/simulador.gd")
const Chassi = preload("res://mundo/chassi.gd")
var pista := Circuito.new()
var sim := Sim.new()
var carro := Chassi.new()
var comandos := {"gas":0.0,"freio":0.0,"emb":0.0,"volante":0.0,"mao":false}
var camera := Camera3D.new()
var pos := 0

func _ready():
	add_child(pista)
	pista.construir()
	carro.comandos = comandos
	carro.montar(sim)
	carro.position = pista.ponto(0,0,0.05)
	add_child(carro)
	var visual = preload("res://mundo/atlas.gd").new()
	carro.add_child(visual)
	visual.montar(carro)
	add_child(camera)
	var sol := DirectionalLight3D.new()
	sol.rotation_degrees = Vector3(-47,-35,0)
	sol.shadow_enabled = true
	add_child(sol)
	var bairro = preload("res://mundo/bairro.gd").new()
	add_child(bairro)
	bairro.construir(pista,sol)
	camera.fov = 61
	camera.far = 370

func _physics_process(_dt):
	comandos.gas = float(Input.is_key_pressed(KEY_W))
	comandos.freio = float(Input.is_key_pressed(KEY_S))
	comandos.emb = float(Input.is_key_pressed(KEY_C))
	comandos.volante = float(Input.is_key_pressed(KEY_D))-float(Input.is_key_pressed(KEY_A))
	comandos.mao = Input.is_key_pressed(KEY_SPACE)
	pos = pista.proximo(carro.position,pos)

func _process(_dt):
	camera.position = carro.position+carro.basis.z*5.72+Vector3.UP*2.36+carro.basis.x*1.46
	camera.look_at(carro.position-carro.basis.z*1.48+Vector3.UP*1.24-carro.basis.x*0.36)
