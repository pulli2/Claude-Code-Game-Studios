class_name MeshBatcher
extends RefCounted
## Sammelt Quader und Vierecke je Material und baut daraus wenige große [ArrayMesh]es
## (wie die "Batches" im HTML-Original). UVs laufen in Weltmetern / [param uv_scale],
## damit kachelbare Texturen auf jeder Größe gleich aussehen.

var _tools: Dictionary = {}       # Material -> SurfaceTool
var _materials: Array[Material] = []


func _st(mat: Material) -> SurfaceTool:
	if not _tools.has(mat):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		_tools[mat] = st
		_materials.append(mat)
	return _tools[mat]


## Viereck a-b-c-d (gegen den Uhrzeigersinn von vorn gesehen) mit Normale [param n].
func quad(mat: Material, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3, uva: Vector2, uvb: Vector2, uvc: Vector2, uvd: Vector2, color: Color = Color.WHITE) -> void:
	var st := _st(mat)
	var tangent := Plane((b - a).normalized(), 1.0)
	# Godot: Vorderseite = im Uhrzeigersinn, daher a-c-b / a-d-c
	for p in [[a, uva], [c, uvc], [b, uvb], [a, uva], [d, uvd], [c, uvc]]:
		st.set_normal(n)
		st.set_tangent(tangent)
		st.set_color(color)
		st.set_uv(p[1])
		st.add_vertex(p[0])


## Achsenparalleler Quader. [param faces]: Bitmaske 1=+X 2=−X 4=+Y 8=−Y 16=+Z 32=−Z.
## [param uv_scale]: Meter je Texturwiederholung (x waagerecht, y senkrecht).
## [param u_origin]: verschiebt u (z. B. Fassadenraster am Hausanfang ausrichten).
func box(mat: Material, lo: Vector3, hi: Vector3, uv_scale: Vector2 = Vector2(2, 2), faces: int = 63, color: Color = Color.WHITE, u_origin: float = 0.0) -> void:
	var x0 := lo.x; var y0 := lo.y; var z0 := lo.z
	var x1 := hi.x; var y1 := hi.y; var z1 := hi.z
	var su := uv_scale.x; var sv := uv_scale.y
	if faces & 1:   # +X
		quad(mat, Vector3(x1, y0, z1), Vector3(x1, y0, z0), Vector3(x1, y1, z0), Vector3(x1, y1, z1), Vector3.RIGHT,
			Vector2((z1 - u_origin) / su * -1.0, -y0 / sv), Vector2((z0 - u_origin) / su * -1.0, -y0 / sv), Vector2((z0 - u_origin) / su * -1.0, -y1 / sv), Vector2((z1 - u_origin) / su * -1.0, -y1 / sv), color)
	if faces & 2:   # −X
		quad(mat, Vector3(x0, y0, z0), Vector3(x0, y0, z1), Vector3(x0, y1, z1), Vector3(x0, y1, z0), Vector3.LEFT,
			Vector2((z0 - u_origin) / su, -y0 / sv), Vector2((z1 - u_origin) / su, -y0 / sv), Vector2((z1 - u_origin) / su, -y1 / sv), Vector2((z0 - u_origin) / su, -y1 / sv), color)
	if faces & 4:   # +Y
		quad(mat, Vector3(x0, y1, z1), Vector3(x1, y1, z1), Vector3(x1, y1, z0), Vector3(x0, y1, z0), Vector3.UP,
			Vector2(x0 / su, z1 / sv), Vector2(x1 / su, z1 / sv), Vector2(x1 / su, z0 / sv), Vector2(x0 / su, z0 / sv), color)
	if faces & 8:   # −Y
		quad(mat, Vector3(x0, y0, z0), Vector3(x1, y0, z0), Vector3(x1, y0, z1), Vector3(x0, y0, z1), Vector3.DOWN,
			Vector2(x0 / su, z0 / sv), Vector2(x1 / su, z0 / sv), Vector2(x1 / su, z1 / sv), Vector2(x0 / su, z1 / sv), color)
	if faces & 16:  # +Z
		quad(mat, Vector3(x0, y0, z1), Vector3(x1, y0, z1), Vector3(x1, y1, z1), Vector3(x0, y1, z1), Vector3.BACK,
			Vector2((x0 - u_origin) / su, -y0 / sv), Vector2((x1 - u_origin) / su, -y0 / sv), Vector2((x1 - u_origin) / su, -y1 / sv), Vector2((x0 - u_origin) / su, -y1 / sv), color)
	if faces & 32:  # −Z
		quad(mat, Vector3(x1, y0, z0), Vector3(x0, y0, z0), Vector3(x0, y1, z0), Vector3(x1, y1, z0), Vector3.FORWARD,
			Vector2(-(x1 - u_origin) / su, -y0 / sv), Vector2(-(x0 - u_origin) / su, -y0 / sv), Vector2(-(x0 - u_origin) / su, -y1 / sv), Vector2(-(x1 - u_origin) / su, -y1 / sv), color)


## Erzeugt je Material eine [MeshInstance3D] unter [param parent].
func commit(parent: Node3D, cast_shadows: bool = true) -> void:
	for mat in _materials:
		var st: SurfaceTool = _tools[mat]
		st.index()
		var mesh := st.commit()
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(mi)
	_tools.clear()
	_materials.clear()
