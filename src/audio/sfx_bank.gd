class_name SfxBank
extends Node
## Klänge aus Code (wie im Original per WebAudio synthetisiert): Schüsse je Waffe,
## gegnerische Schüsse, Treffer, Kopftreffer, Aufheben, Explosion, Leer-Klicken, Schmerz, Alarm, Schritte.
## Liegen echte Aufnahmen in res://assets/audio/sfx/<id>/ (ogg/wav), ersetzen sie den
## synthetischen Klang; bei mehreren Dateien wird zufällig gewechselt. Eine Schleife in
## res://assets/audio/ambience/ läuft als Straßenatmosphäre.

const SFX_ROOT := "res://assets/audio/sfx"
const AMBIENCE_ROOT := "res://assets/audio/ambience"
## Lautstärke der Atmosphäre (dB).
@export var ambience_db: float = -14.0

const RATE := 22050
var _streams: Dictionary = {}
var _variants: Dictionary = {}
var _ambience: AudioStreamPlayer
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rng.seed = 99
	_streams[&"pistol"] = _shot(0.32, 900.0, 140.0, 0.9)
	_streams[&"mg"] = _shot(0.22, 1300.0, 110.0, 0.8)
	_streams[&"shotgun"] = _shot(0.6, 600.0, 80.0, 1.0)
	_streams[&"rocket"] = _shot(0.7, 300.0, 60.0, 0.9, true)
	_streams[&"enemy_shot"] = _shot(0.25, 1100.0, 120.0, 0.6)
	_streams[&"enemy_heavy"] = _shot(0.22, 800.0, 90.0, 0.65)
	_streams[&"explosion"] = _shot(1.4, 250.0, 45.0, 1.0)
	_streams[&"hit"] = _tone(0.06, 1800.0, 0.4)
	_streams[&"head"] = _tone(0.1, 2600.0, 0.5)
	_streams[&"kill"] = _tone(0.16, 1200.0, 0.45)
	_streams[&"pickup"] = _chirp(0.18, 700.0, 1400.0, 0.4)
	_streams[&"empty"] = _tone(0.04, 3200.0, 0.3)
	_streams[&"hurt"] = _shot(0.18, 400.0, 150.0, 0.5)
	_streams[&"alert"] = _chirp(0.25, 500.0, 300.0, 0.35)
	_streams[&"reload"] = _clicks()
	_streams[&"step"] = _shot(0.07, 500.0, 90.0, 0.18)
	for id in _streams.keys():
		var rec := recordings(SFX_ROOT.path_join(String(id)))
		if not rec.is_empty():
			_variants[id] = rec
	# Nur als Aufnahme (kein Ersatzklang): Schmerzlaute und Todesschreie der Gegner
	for id in [&"enemy_pain", &"enemy_death"]:
		var rec := recordings(SFX_ROOT.path_join(String(id)))
		if not rec.is_empty():
			_streams[id] = rec[0]
			_variants[id] = rec
	_start_ambience()


## Lädt alle Klangdateien eines Ordners (leer, wenn der Ordner fehlt).
static func recordings(dir_path: String) -> Array[AudioStream]:
	var out: Array[AudioStream] = []
	var dir := DirAccess.open(dir_path)
	if dir == null:
		return out
	var names := PackedStringArray()
	for f in dir.get_files():
		var ext := f.get_extension().to_lower()
		if ext == "import":
			f = f.get_basename()
			ext = f.get_extension().to_lower()
		if ext in ["ogg", "wav", "mp3"] and not f in names:
			names.append(f)
	names.sort()
	for f in names:
		var path := dir_path.path_join(f)
		var s: AudioStream = null
		if ResourceLoader.exists(path):
			s = load(path) as AudioStream
		elif f.get_extension().to_lower() == "wav":
			s = AudioStreamWAV.load_from_file(path)
		elif f.get_extension().to_lower() == "ogg":
			s = AudioStreamOggVorbis.load_from_file(path)
		if s:
			out.append(s)
	return out


func _stream(id: StringName) -> AudioStream:
	if _variants.has(id):
		var v: Array = _variants[id]
		return v[_rng.randi() % v.size()]
	return _streams.get(id)


func _start_ambience() -> void:
	var rec := recordings(AMBIENCE_ROOT)
	if rec.is_empty():
		return
	var s := rec[0]
	if s is AudioStreamOggVorbis:
		(s as AudioStreamOggVorbis).loop = true
	elif s is AudioStreamWAV:
		(s as AudioStreamWAV).loop_mode = AudioStreamWAV.LOOP_FORWARD
	_ambience = AudioStreamPlayer.new()
	_ambience.name = "Atmosphaere"
	_ambience.stream = s
	_ambience.volume_db = ambience_db
	add_child(_ambience)
	_ambience.play()


## Spielt [param id] ohne Raumklang (Spielerwaffen, Oberfläche).
func play(id: StringName, volume_db: float = 0.0) -> void:
	if not _streams.has(id):
		return
	var p := AudioStreamPlayer.new()
	p.stream = _stream(id)
	p.volume_db = volume_db
	p.pitch_scale = _rng.randf_range(0.94, 1.06)
	add_child(p)
	p.play()
	p.finished.connect(p.queue_free)


## Spielt [param id] an einer Weltposition (Richtung und Entfernung hörbar).
func play_at(id: StringName, pos: Vector3, volume_db: float = 0.0) -> void:
	if not _streams.has(id) or not is_inside_tree():
		return
	var p := AudioStreamPlayer3D.new()
	p.stream = _stream(id)
	p.volume_db = volume_db
	p.unit_size = 8.0
	p.max_distance = 90.0
	p.pitch_scale = _rng.randf_range(0.92, 1.08)
	add_child(p)
	p.global_position = pos
	p.play()
	p.finished.connect(p.queue_free)


func _wav(samples: PackedFloat32Array) -> AudioStreamWAV:
	var bytes := PackedByteArray()
	bytes.resize(samples.size() * 2)
	for i in samples.size():
		bytes.encode_s16(i * 2, int(clampf(samples[i], -1.0, 1.0) * 32000.0))
	var s := AudioStreamWAV.new()
	s.format = AudioStreamWAV.FORMAT_16_BITS
	s.mix_rate = RATE
	s.stereo = false
	s.data = bytes
	return s


## Schuss: Knall (gefiltertes Rauschen) + tiefer Wumms.
func _shot(length: float, cutoff: float, thump_hz: float, gain: float, whoosh: bool = false) -> AudioStreamWAV:
	var n := int(length * RATE)
	var out := PackedFloat32Array()
	out.resize(n)
	var lp := 0.0
	var a := 1.0 - exp(-TAU * cutoff / RATE)
	for i in n:
		var t := float(i) / RATE
		var env := exp(-t * (9.0 if not whoosh else 3.0))
		lp += a * (_rng.randf_range(-1.0, 1.0) - lp)
		var crack := lp * env * 1.6
		var thump := sin(TAU * thump_hz * t * (1.0 - t * 0.8)) * exp(-t * 14.0)
		out[i] = (crack + thump * 0.8) * gain
	return _wav(out)


func _tone(length: float, hz: float, gain: float) -> AudioStreamWAV:
	var n := int(length * RATE)
	var out := PackedFloat32Array()
	out.resize(n)
	for i in n:
		var t := float(i) / RATE
		out[i] = sin(TAU * hz * t) * exp(-t * 30.0) * gain
	return _wav(out)


func _chirp(length: float, f0: float, f1: float, gain: float) -> AudioStreamWAV:
	var n := int(length * RATE)
	var out := PackedFloat32Array()
	out.resize(n)
	var ph := 0.0
	for i in n:
		var t := float(i) / RATE
		ph += TAU * lerpf(f0, f1, t / length) / RATE
		out[i] = sin(ph) * sin(PI * t / length) * gain
	return _wav(out)


func _clicks() -> AudioStreamWAV:
	var n := int(0.5 * RATE)
	var out := PackedFloat32Array()
	out.resize(n)
	for c in [0.0, 0.32]:
		var s0 := int(c * RATE)
		for i in int(0.03 * RATE):
			var t := float(i) / RATE
			out[s0 + i] = _rng.randf_range(-1, 1) * exp(-t * 120.0) * 0.6
	return _wav(out)
