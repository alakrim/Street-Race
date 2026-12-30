extends Vehicle

var motor
var comandos
var batida_em := 0.0
var atrito := 1.0
# Passos de física em que a lataria ainda está raspando numa parede.
var raspando := 0
var ponto_raspado := Vector3.ZERO

func montar(sim):
	motor = sim
	automatic_transmission = false
	front_torque_split = {"dianteira":1.0,"traseira":0.0,"4x4":0.42}[motor.ficha.tracao]
	front_weight_distribution = motor.ficha.peso_frente
	front_tire_width = motor.ficha.pneu_mm
	rear_tire_width = front_tire_width
	front_tire_radius = motor.ficha.raio_m
	rear_tire_radius = front_tire_radius
	front_spring_length = 0.18
	rear_spring_length = 0.18
	center_of_gravity_height_offset = motor.ficha.cg
	coefficient_of_drag = motor.ficha.ar[0]
	frontal_area = motor.ficha.ar[1]
	# Freio repartido pela carga que o eixo da frente recebe numa freada forte.
	# Com mais freio atrás do que isso, o carro roda.
	front_brake_bias = clampf(motor.ficha.peso_frente+motor.ficha.casco[1]*0.54/(2*motor.ficha.eixo),0.6,0.86)
	front_damping_ratio = 0.58
	rear_damping_ratio = 0.58
	front_toe = 0
	rear_toe = 0
	gear_ratios.assign(motor.ficha.marchas.slice(1))
	final_drive = motor.ficha.diferencial
	reverse_ratio = motor.ficha.re
	vehicle_mass = motor.ficha.massa_kg
	max_steering_angle = deg_to_rad(motor.ficha.direcao.esterco)
	max_torque = motor.curva(3200)*(1+motor.ficha.pressao_bar*0.77)
	max_contacts_reported = 6
	contact_monitor = true
	can_sleep = false
	linear_damp_mode = RigidBody3D.DAMP_MODE_REPLACE
	linear_damp = 0.0
	continuous_cd = true
	collision_layer = 2
	collision_mask = 3
	var casco := CollisionShape3D.new()
	casco.shape = BoxShape3D.new()
	var medidas: Array = motor.ficha.casco
	casco.shape.size = Vector3(medidas[0],medidas[1],medidas[2])
	casco.position.y = maxf(0.19,motor.ficha.vao_livre+0.055)+medidas[1]/2
	add_child(casco)
	var x: float = motor.ficha.bitola
	var z: float = motor.ficha.eixo
	front_left_wheel = roda(-x,-z)
	front_right_wheel = roda(x,-z)
	rear_left_wheel = roda(-x,z)
	rear_right_wheel = roda(x,z)

func roda(x: float,z: float) -> Wheel:
	var r := Wheel.new()
	r.position = Vector3(x,motor.ficha.raio_m+0.09,z)
	r.wheel_node = Node3D.new()
	r.add_child(r.wheel_node)
	add_child(r)
	return r

func _ready():
	super()
	for w in wheel_array:
		w.previous_global_position = w.global_position
		w.braking_grip_multiplier = 0.13

func _integrate_forces(state: PhysicsDirectBodyState3D):
	super(state)
	raspando = maxi(0,raspando-1)
	if speed>5.0:
		for i in state.get_contact_count():
			if absf(state.get_contact_local_normal(i).y)<0.5:
				raspando = 8
				ponto_raspado = state.get_contact_collider_position(i)
				break
	if delta_time < batida_em:
		return
	var maior := 0.0
	var ponto := Vector3.ZERO
	for i in state.get_contact_count():
		var forca := state.get_contact_impulse(i).length()/mass
		if forca > maior:
			maior = forca
			ponto = state.transform.affine_inverse()*state.get_contact_local_position(i)
	if maior > 2.0:
		var zona := "lateral"
		if ponto.z < -0.5:
			zona = "frente" if absf(ponto.x)<motor.ficha.casco[0]*0.373 else ("direita" if ponto.x>0 else "esquerda")
		elif ponto.z > motor.ficha.casco[2]/2-0.465:
			zona = "traseira"
		motor.impacto(zona,maior*1.65)
		batida_em = delta_time+0.6

func _physics_process(dt: float):
	if not is_ready:
		return
	# O ABS depende do carro e do nível; vale a partir do próximo passo.
	front_abs_pulse_time = 0.03 if motor.tem_abs() else 0.0
	rear_abs_pulse_time = front_abs_pulse_time
	throttle_input = comandos.gas
	handbrake_input = float(comandos.mao)
	brake_input = comandos.freio*motor.freio_util
	clutch_input = comandos.emb
	steering_input = -motor.direcao
	super(dt)

func process_motor(dt: float):
	clutch_torque = motor.passo(dt,get_drivetrain_spin(),-local_velocity.z,throttle_input,clutch_input,comandos.freio,comandos.volante,motor.auxilio()<2,motor.auxilio()==0)
	motor_rpm = motor.rpm
	current_gear = motor.marcha
	for w in wheel_array:
		w.current_cof = coefficient_of_friction.Road*0.57*atrito*(0.62 if motor.s.falhas.has("pneus") else 1.0)

func process_clutch(_dt: float):
	clutch_amount = motor.pedal

func process_transmission():
	pass

func process_steering(_dt: float):
	var ganho := (0.03 if motor.travou else 1.0)/(1+speed*speed*0.0038)
	true_steering_amount = steering_input*ganho
	for w in wheel_array:
		w.steer(true_steering_amount,max_steering_angle)

func reposicionar(circuito,i: int,lado := 0.0):
	transform = Transform3D(circuito.base(i),circuito.ponto(i,lado,0.12))
	previous_global_position = global_position
	local_velocity = Vector3.ZERO
	linear_velocity = Vector3.ZERO
	angular_velocity = Vector3.ZERO
	speed = 0
	motor.marcha = 1 if motor.auxilio()<2 else 0
	motor.direcao = 0
	for r in wheel_array:
		r.spin = 0
		r.force_vector = Vector2.ZERO
		r.previous_global_position = r.global_position

func process_braking(dt: float):
	super(dt)
	# Reserva de pressão além do limite de aderência no fim do curso.
	brake_force *= 1.0+0.61*smoothstep(0.78,1.0,brake_amount)
