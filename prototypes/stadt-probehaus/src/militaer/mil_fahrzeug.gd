class_name MilFahrzeug
extends RigidBody3D
## Militärfahrzeug mit Ketten oder Rädern: Federung je Rad, Antrieb, Turm, Luken, Licht. Erfüllt die Schnittstelle der
## Gruppe "fahrzeuge" (siehe docs/militaer.md): Der Spieler steuert selbst oder fährt mit, dann lenkt MilFahrer.
## Bleibt ohne Spieler und ohne Auftrag eingefroren stehen und kostet dann keine Rechenzeit.

const G := 9.81

var info := {}
var titel := ""
var laenge := 7.0
var hoehe := 2.5
var plaetze: Array[Dictionary] = []
var teile := {} ## Knoten des Modells nach Name
var laufwerk: MilLaufwerk
var kette := false
var ruhe := {} ## Ruhelage der Knoten
var spieler_steuert := false
var fahrer: MilFahrer ## fährt, wenn niemand steuert; null = parkt
var ort: MilStuetzpunkt ## kennt die Runde für das Mitfahren
var spieler: Node ## sitzt gerade im Fahrzeug
var _gast := false ## Fahrer nur, solange die Spielfigur mitfährt
var _aussteigen := false

# Eingaben
var gas := 0.0
var lenken := 0.0 ## + = rechts
var bremse := 0.0
var tempo := 0.0 ## Fahrt nach vorn in m/s
var am_boden := 0
var waffe: MilWaffe
var licht_an := false

var _aufstand: Array = [] ## je tragendem Rad: [Rad, Ankerpunkt]
var _zaehlt: Array = [null, null] ## je Seite das mittlere Rad, es zählt die Fahrstrecke
var _steif := 0.0
var _daempf := 0.0
var _still := 0.0
var _lenk := 0.0
var _luken := {} ## Name -> Ziel 0..1
var _luke_ist := {}
var _lampen: Array[SpotLight3D] = []
const HUB := 0.16 ## Ausfederung nach unten


static func o(a: Array) -> Vector3:
	return Vector3(a[0], a[2], -a[1])


func laden(n: String) -> void:
	name = n
	add_to_group("fahrzeuge")
	info = JSON.parse_string(FileAccess.get_file_as_string("res://assets/militaer/%s.json" % n))
	titel = info.titel
	laenge = info.laenge
	hoehe = info.hoehe
	kette = info.art == "kette"
	var ao := "res://assets/militaer/%s_ao.jpg" % n
	if not ResourceLoader.exists(ao):
		ao = ""
	var g := (load("res://assets/militaer/%s.glb" % n) as PackedScene).instantiate() as Node3D
	var vorlagen := {}
	for m: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		if String(m.name) in ["rolle", "triebrad", "leitrad", "stuetzrolle", "glied", "rad"]:
			vorlagen[String(m.name)] = m
	laufwerk = MilLaufwerk.new()
	add_child(laufwerk)
	laufwerk.aufbauen(vorlagen, info.laufwerk, ao)
	for k: String in vorlagen:
		var m: Node = vorlagen[k]
		m.get_parent().remove_child(m)
		m.free()
	add_child(g)
	MilMaterial.anlegen(g, ao)
	for m: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		teile[String(m.name)] = m
		var t := Transform3D.IDENTITY
		var q: Node = m
		while q != self:
			t = (q as Node3D).transform * t
			q = q.get_parent()
		ruhe[String(m.name)] = t
		m.set_instance_shader_parameter("hoehe", t.origin.y)
	mass = info.masse
	center_of_mass_mode = CENTER_OF_MASS_MODE_CUSTOM
	center_of_mass = Vector3(0, float(info.get("schwerpunkt", 0.85)), 0)
	inertia = Vector3(1.0, 1.0, 1.0) * 0.0
	collision_layer = 2
	collision_mask = 1 | 2 | 4
	freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
	can_sleep = false
	for k: Array in info.kiste:
		_kiste(k)
	if info.has("turmkiste"):
		_kiste(info.turmkiste)
	_federn()
	_sitze()
	for k: String in info.get("luken", {}):
		_luken[k] = 0.0
		_luke_ist[k] = 0.0
	if info.has("muendung"):
		waffe = MilWaffe.new(self)
		add_child(waffe)
	freeze = true


func _kiste(k: Array) -> void:
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = Vector3(float(k[3]) - float(k[0]), float(k[5]) - float(k[2]), float(k[4]) - float(k[1]))
	c.shape = s
	c.position = Vector3((float(k[0]) + float(k[3])) / 2.0, (float(k[2]) + float(k[5])) / 2.0, -(float(k[1]) + float(k[4])) / 2.0)
	add_child(c)


func _federn() -> void:
	for q in laufwerk.raeder:
		if q.tragend:
			_aufstand.append(q)
	for s in 2:
		var reihe := _aufstand.filter(func(q: MilLaufwerk.Rad) -> bool: return q.seite == s)
		_zaehlt[s] = reihe[reihe.size() / 2]
	var n := _aufstand.size()
	var weich: float = info.get("federweg", 0.09) # Einfederung im Stand
	_steif = mass * G / n / weich
	_daempf = 2.0 * 0.42 * sqrt(_steif * mass / n)


func _sitze() -> void:
	for p: Dictionary in info.plaetze:
		var d := {"name": p.name, "art": p.art, "pos": o(p.pos), "dreh": float(p.get("dreh", 0.0)), "ausstieg": o(p.ausstieg), "luke": p.get("luke", ""), "lukenblick": p.has("luke")}
		if p.has("blick"):
			d.blick = Vector4(p.blick[0], p.blick[1], p.blick[2], p.blick[3])
		if p.has("knoten"):
			d.knoten = teile[p.knoten]
			d.verborgen = p.knoten == "rohr" # Augpunkt ist das Zielfernrohr, die Figur sitzt im Turm
			d.pos = (ruhe[p.knoten] as Transform3D).affine_inverse() * (d.pos as Vector3)
		plaetze.append(d)


# --- Schnittstelle für die Spielfigur ---------------------------------------------------------------
func selbst_steuern(an: bool) -> String:
	spieler_steuert = an
	if an:
		wecken()
	else:
		gas = 0.0
		lenken = 0.0
		if fahrer and not _gast:
			fahrer.neu_einfaedeln()
		elif ort:
			fahrer = MilRoute.fahrer(ort, self)
			_gast = fahrer != null
			if fahrer == null:
				spieler_steuert = true
				return "Der Fahrer kennt nur die Wege im Stützpunkt. Hier draußen fährst du selbst."
			wecken()
	return ""


func eingabe(e: Dictionary, dt: float) -> void:
	if spieler_steuert:
		gas = clampf(float(e.get("gas", gas)), -1.0, 1.0)
		lenken = clampf(float(e.get("lenken", lenken)), -1.0, 1.0)
		bremse = clampf(float(e.get("bremse", bremse)), 0.0, 1.0)
	if waffe:
		if e.has("turm"):
			waffe.richten(e.turm)
		if e.get("feuer", false):
			waffe.feuern()


func darf_aussteigen() -> String:
	if spieler and not spieler_steuert and fahrer and absf(tempo) > 0.3:
		fahrer.halten = true
		_aussteigen = true
		return "Der Fahrer hält an, dann steigst du aus"
	if absf(tempo) > 0.8:
		return "Erst anhalten, dann aussteigen"
	return ""


func hilfe() -> Array:
	var h := [["W / S", "Gas und rückwärts"], ["A / D", "Lenken" if not kette else "Lenken, im Stand drehen"], ["Leertaste", "Bremse"], ["L", "Licht"]]
	if waffe:
		h.append_array([["Maus", "Turm, als Richtschütze"], ["Linke Maustaste", "Feuer"]])
	if info.get("luken", {}).has("rampe"):
		h.append(["R", "Heckrampe"])
	return h


func werte() -> Array:
	var w := [["Tempo", "%d km/h" % roundi(absf(tempo) * 3.6)]]
	if waffe:
		w.append(["Kanone", "bereit" if waffe.bereit() else "lädt"])
	return w


func taste(k: Key) -> bool:
	match k:
		KEY_L:
			licht(not licht_an)
			return true
		KEY_R when _luken.has("rampe"):
			luke("rampe", 0.0 if _luken.rampe > 0.5 else 1.0)
			return true
	return false


func eingestiegen(s: Node, platz: int) -> void:
	spieler = s
	var l: String = plaetze[platz].luke
	if l != "":
		luke(l, 1.0)
	wecken()


func ausgestiegen(_spieler: Node, platz: int) -> void:
	var l: String = plaetze[platz].luke
	if l != "":
		luke(l, 0.0)
	spieler = null
	_aussteigen = false
	spieler_steuert = false
	gas = 0.0
	lenken = 0.0
	if _gast: # wieder abgestellt
		fahrer = null
		_gast = false
	elif fahrer:
		fahrer.halten = false
		fahrer.neu_einfaedeln()


# --- Luken, Licht -------------------------------------------------------------------------------------
func luke(n: String, auf: float) -> void:
	_luken[n] = auf


## Setzt eine Luke ohne Übergang.
func luke_sofort(n: String, auf: float) -> void:
	_luken[n] = auf
	_luke_ist[n] = auf
	_luke_stellen(n)


func _luke_stellen(n: String) -> void:
	var a: Array = info.luken[n] # Drehachse in Blender-Richtungen, Länge = Öffnungswinkel in Grad / 105
	var achse := o(a)
	var f := achse.length()
	var t: Transform3D = (teile[n] as Node3D).transform
	var v: float = _luke_ist[n]
	t.basis = Basis(achse / f, deg_to_rad(105.0 * f) * v * v * (3.0 - 2.0 * v))
	(teile[n] as Node3D).transform = t


func licht(an: bool) -> void:
	licht_an = an
	if _lampen.is_empty():
		for p: Array in info.get("lampen", []):
			var l := SpotLight3D.new()
			l.position = o(p)
			l.rotation.x = deg_to_rad(-4)
			l.spot_range = 55.0
			l.spot_angle = 34.0
			l.light_energy = 14.0
			l.light_color = Color(1.0, 0.94, 0.84)
			l.shadow_enabled = _lampen.is_empty()
			l.distance_fade_enabled = true
			l.distance_fade_begin = 120.0
			add_child(l)
			_lampen.append(l)
	for l in _lampen:
		l.visible = an
	for m: MeshInstance3D in teile.values(): # eigene Leuchtgläser je Fahrzeug
		for i in m.mesh.get_surface_count():
			var mat := m.get_surface_override_material(i)
			if mat and mat.resource_name in ["licht_weiss", "licht_rot"]:
				var e := mat.duplicate() as StandardMaterial3D
				e.resource_name = mat.resource_name
				e.emission_energy_multiplier = 0.0 if not an else (7.0 if mat.resource_name == "licht_weiss" else 3.0)
				m.set_surface_override_material(i, e)


# --- Fahrphysik -----------------------------------------------------------------------------------------
func wecken() -> void:
	_still = 0.0
	if freeze:
		freeze = false


## Stellt das Fahrzeug auf den Boden bei p, Blickrichtung yaw (0 = -z).
func stellen(p: Vector3, yaw: float) -> void:
	freeze = true
	global_transform = Transform3D(Basis(Vector3.UP, yaw), p)
	linear_velocity = Vector3.ZERO
	angular_velocity = Vector3.ZERO


func _physics_process(dt: float) -> void:
	_luken_bewegen(dt)
	if fahrer and not spieler_steuert:
		fahrer.lenken(self, dt)
		if _aussteigen and spieler and absf(tempo) < 0.3:
			spieler.call("aussteigen")
			return
	if gas != 0.0 or (lenken != 0.0 and kette):
		wecken()
	if freeze:
		tempo = 0.0
		return
	var b := global_basis
	tempo = -b.z.dot(linear_velocity)
	_lenk = move_toward(_lenk, lenken, dt * (3.5 if kette else 1.9))
	var vmax: float = info.vmax
	var vruck: float = info.vrueck
	var soll := 0.0
	if gas > 0.01:
		soll = gas * vmax
	elif gas < -0.01:
		soll = gas * vruck
	var bremst := bremse > 0.05 or (gas != 0.0 and signf(gas) != signf(tempo) and absf(tempo) > 0.7)
	if bremst:
		soll = 0.0
	# Beschleunigung: durch Haftung und Leistung begrenzt
	var kraft_max: float
	if bremst:
		kraft_max = mass * (6.5 * maxf(bremse, 0.7))
	elif gas != 0.0 and absf(soll) > absf(tempo):
		kraft_max = mass * minf(float(info.get("anzug", 2.6)), float(info.get("leistung", 17.0)) / maxf(absf(tempo), 1.0))
	elif gas != 0.0:
		kraft_max = mass * 1.6
	else:
		kraft_max = mass * (1.1 if absf(tempo) > 0.4 else 5.0) # ausrollen, dann Feststellbremse
	var dreh_soll := 0.0 # Drehung um die Hochachse, + = rechts herum
	if kette:
		var schnell := clampf(absf(tempo) / vmax, 0.0, 1.0)
		dreh_soll = _lenk * lerpf(0.85, 0.42, sqrt(schnell)) * (-1.0 if tempo < -0.6 else 1.0)
	else:
		laufwerk.lenkung = _lenk * deg_to_rad(lerpf(float(info.get("einschlag", 33.0)), 7.0, clampf(absf(tempo) / 17.0, 0.0, 1.0)))
	var welt := get_world_3d().direct_space_state
	var n := _aufstand.size()
	var mr := mass / n
	am_boden = 0
	var schwer := global_transform * center_of_mass
	for q: MilLaufwerk.Rad in _aufstand:
		var anker := global_transform * (q.ort + Vector3.UP * 0.35)
		var lang := 0.35 + q.ort.y + HUB # Radmitte über dem Boden in Ruhe: Halbmesser und Dicke der Kette
		var hit := welt.intersect_ray(PhysicsRayQueryParameters3D.create(anker, anker - b.y * lang, 1, [get_rid()]))
		if hit.is_empty():
			q.tief = move_toward(q.tief, -HUB, dt * 2.0)
			continue
		am_boden += 1
		var p: Vector3 = hit.position
		var norm: Vector3 = hit.normal
		var abst := anker.distance_to(p)
		var neu := clampf(0.35 + q.ort.y - abst, -HUB, 0.30)
		q.tief = lerpf(q.tief, neu, minf(1.0, dt * 30.0))
		var arm := p - schwer
		var v := linear_velocity + angular_velocity.cross(arm)
		var druck := (float(info.get("federweg", 0.09)) + neu) * _steif - v.dot(b.y) * _daempf
		if neu > 0.18: # Endanschlag
			druck += (neu - 0.18) * _steif * 6.0
		druck = clampf(druck, 0.0, mr * G * 6.0)
		var vor := -b.z
		if q.lenkt != 0.0:
			vor = vor.rotated(b.y, -laufwerk.lenkung * q.lenkt)
		vor = (vor - norm * vor.dot(norm)).normalized()
		var seit := vor.cross(norm)
		# Wunschbewegung am Aufstandspunkt: Fahrt plus Drehung
		var v_vor := soll if gas != 0.0 or bremst else 0.0
		var v_seit := 0.0
		if kette:
			var hebel := arm.dot(b.x)
			var laengs := arm.dot(-b.z)
			v_vor -= dreh_soll * hebel # rechts herum: rechte Kette langsamer
			v_seit = dreh_soll * laengs
		var haft := druck * float(info.get("haftung", 0.95))
		var f_vor := clampf((v_vor - v.dot(vor)) * mr * 14.0, -kraft_max / n - (mr * 5.0 if kette and dreh_soll != 0.0 else 0.0), kraft_max / n + (mr * 5.0 if kette and dreh_soll != 0.0 else 0.0))
		if kette and gas == 0.0 and dreh_soll != 0.0: # Drehen im Stand
			f_vor = clampf((v_vor - v.dot(vor)) * mr * 14.0, -mr * 5.0, mr * 5.0)
		var f_seit := (v_seit - v.dot(seit)) * mr * 16.0
		var reib := (vor * f_vor + seit * f_seit).limit_length(haft)
		apply_force(b.y * druck + reib, p - global_position)
		if q == _zaehlt[q.seite]:
			laufwerk.weg[q.seite] += v.dot(vor) * dt
	# Stillstand: einfrieren, damit nichts kriecht
	if gas == 0.0 and (dreh_soll == 0.0 or not kette) and linear_velocity.length() < 0.12 and angular_velocity.length() < 0.05 and am_boden >= n - 2:
		_still += dt
		if _still > 0.6:
			freeze = true
			linear_velocity = Vector3.ZERO
			angular_velocity = Vector3.ZERO
	else:
		_still = 0.0


func _luken_bewegen(dt: float) -> void:
	for k: String in _luken:
		if _luke_ist[k] != _luken[k]:
			_luke_ist[k] = move_toward(_luke_ist[k], _luken[k], dt * (0.45 if k == "rampe" else 1.5))
			_luke_stellen(k)


var _gezeichnet := false ## abgestellt und schon einmal so gezeichnet


func _process(_dt: float) -> void:
	if freeze and _gezeichnet:
		return
	_gezeichnet = freeze
	laufwerk.setzen()
