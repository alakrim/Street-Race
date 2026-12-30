extends RefCounted

# Um lote estático por material e trecho. A face externa usa a ordem horária do Godot.
var st := SurfaceTool.new()
var origem := Transform3D.IDENTITY
var colisao := PackedVector3Array()
var solido := false
var total := 0
# Caixas encostadas numa fachada não precisam da face de trás.
var sem_fundo := false
# Repetições de textura por metro. Zero mantém a textura esticada na face.
var escala := 0.0
var desvio := Vector2.ZERO
# Altura da parede para a sujeira de chuva (UV2). Zero desliga.
var parede := 0.0

func _init():
	st.begin(Mesh.PRIMITIVE_TRIANGLES)

func quad(a: Vector3,b: Vector3,c: Vector3,d: Vector3,cor: Color,uv := Rect2(0,0,1,1)):
	var n := (c-a).cross(b-a).normalized()
	st.set_normal(n)
	st.set_color(cor)
	if escala>0.0:
		uv = Rect2(desvio,Vector2(a.distance_to(b),a.distance_to(d))*escala)
	# Triângulo (empena): a largura nula esticaria a textura em riscos.
	var plano := escala>0.0 and a.distance_squared_to(b)<0.0001
	var eixo := (c-d).normalized()
	var inicio := uv.position
	var fim := uv.end
	for i in [0,1,2,0,2,3]:
		var p: Vector3
		match i:
			0:
				p = a
				st.set_uv(inicio)
			1:
				p = b
				st.set_uv(Vector2(fim.x,inicio.y))
			2:
				p = c
				st.set_uv(fim)
			3:
				p = d
				st.set_uv(Vector2(inicio.x,fim.y))
		if plano:
			st.set_uv(desvio+Vector2((p-d).dot(eixo),a.y-p.y)*escala)
		if parede>0.0:
			st.set_uv2(Vector2((a.distance_to(p) if i==1 or i==2 else 0.0)*0.11+desvio.x,1.0-clampf((p.y-origem.origin.y)/parede,0,1)))
		st.add_vertex(p)
		if solido:
			colisao.append(p)
	total += 1

func caixa(p: Vector3,t: Vector3,cor: Color,rot := Basis.IDENTITY):
	var v := origem * p
	var x := origem.basis * rot.x * t.x*0.5
	var y := origem.basis * rot.y * t.y*0.5
	var z := origem.basis * rot.z * t.z*0.5
	quad(v-x+y+z,v+x+y+z,v+x-y+z,v-x-y+z,cor)
	if not (sem_fundo and rot==Basis.IDENTITY):
		quad(v+x+y-z,v-x+y-z,v-x-y-z,v+x-y-z,cor)
	quad(v+x+y+z,v+x+y-z,v+x-y-z,v+x-y+z,cor)
	quad(v-x+y-z,v-x+y+z,v-x-y+z,v-x-y-z,cor)
	quad(v-x+y-z,v+x+y-z,v+x+y+z,v-x+y+z,cor)
	quad(v-x-y+z,v+x-y+z,v+x-y-z,v-x-y-z,cor)

func fio(a: Vector3,b: Vector3,r: float,c: Color):
	var eixo := (b-a).normalized()
	var ref := Vector3.UP if absf(eixo.y)<0.98 else Vector3.RIGHT
	var x := eixo.cross(ref).normalized()
	caixa((a+b)*0.5,Vector3(r,r,a.distance_to(b)),c,Basis(x,eixo.cross(x),eixo))

func fechar(pai: Node3D, mat: Material = null, sombra := true) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	if mat is StandardMaterial3D and mat.normal_enabled:
		st.generate_tangents()
	m.mesh = st.commit()
	if mat == null:
		mat = StandardMaterial3D.new()
		mat.vertex_color_use_as_albedo = true
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.material_override = mat
	if not sombra:
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	pai.add_child(m)
	if colisao.size()>0:
		var corpo := StaticBody3D.new()
		var forma := CollisionShape3D.new()
		var malha := ConcavePolygonShape3D.new()
		malha.backface_collision = true
		malha.set_faces(colisao)
		forma.shape = malha
		corpo.add_child(forma)
		pai.add_child(corpo)
	return m
