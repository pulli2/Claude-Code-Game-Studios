class_name SfxBank
extends Node
## Klänge aus Code (wie im Original per WebAudio synthetisiert): Schüsse je Waffe,
## gegnerische Schüsse, Treffer, Kopftreffer, Aufheben, Explosion, Leer-Klicken, Schmerz, Alarm.
## Platzhalter, bis echte Aufnahmen (z. B. Sonniss GDC Bundle) eingesetzt werden.

const RATE := 22050
var _streams: Dictionary = {}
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


## Spielt [param id] ohne Raumklang (Spielerwaffen, Oberfläche).
func play(id: StringName, volume_db: float = 0.0) -> void:
	if not _streams.has(id):
		return
	var p := AudioStreamPlayer.new()
	p.stream = _streams[id]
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
	p.stream = _streams[id]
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
