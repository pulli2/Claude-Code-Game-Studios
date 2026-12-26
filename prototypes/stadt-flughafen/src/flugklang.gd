class_name FlugKlang
extends Node
## Alle Geräusche des Flughafens werden beim Start berechnet: Triebwerk, Propeller, Gong, Piepton, Motor, Wasser.

const RATE := 22050

static var _cache := {}


static func get_sound(n: String) -> AudioStreamWAV:
	if not _cache.has(n):
		_cache[n] = _make(n)
	return _cache[n]


static func _make(n: String) -> AudioStreamWAV:
	var sec: float = {"duese": 2.0, "propeller": 1.0, "motor": 1.0, "wasser": 2.0, "gong": 2.4, "piep": 0.22, "drucker": 0.9, "spuelung": 2.6, "bruecke": 1.0, "klack": 0.12, "warnung": 0.8, "aufprall": 1.2, "reifen": 0.5}[n]
	var count := int(sec * RATE)
	var loop := n in ["duese", "propeller", "motor", "wasser", "bruecke", "warnung"]
	var raw := PackedByteArray()
	raw.resize(count * 2)
	var r := RandomNumberGenerator.new()
	r.seed = hash(n)
	var low := 0.0
	var low2 := 0.0
	for i in count:
		var t := float(i) / RATE
		var w := r.randf_range(-1.0, 1.0)
		low += (w - low) * 0.06
		low2 += (w - low2) * 0.35
		var s := 0.0
		match n:
			"duese":
				s = low * 1.5 + low2 * 0.22 + 0.05 * sin(TAU * 2350.0 * t) + 0.04 * sin(TAU * 1175.0 * t) + 0.10 * sin(TAU * 86.0 * t)
			"propeller":
				var p := fposmod(t * 40.0, 1.0)
				s = (exp(-p * 7.0) - 0.15) * 0.7 * sin(TAU * 80.0 * t) + low * 0.9 + 0.14 * sin(TAU * 160.0 * t) + 0.04 * sin(TAU * 900.0 * t)
			"motor":
				var p := fposmod(t * 30.0, 1.0)
				s = (1.0 - p) * 0.35 * sin(TAU * 60.0 * t) + 0.2 * sin(TAU * 90.0 * t) + low * 0.7
			"wasser":
				s = low2 * 0.5 + low * 0.5
			"bruecke":
				s = 0.12 * sin(TAU * 100.0 * t) + 0.06 * sin(TAU * 300.0 * t) + low * 0.4
			"warnung":
				s = 0.35 * sin(TAU * 780.0 * t) * float(fposmod(t, 0.4) < 0.2)
			"gong":
				for k in 3:
					var a := t - k * 0.45
					if a > 0.0:
						s += 0.32 * exp(-a * 2.6) * (sin(TAU * [659.3, 523.3, 392.0][k] * a) + 0.3 * sin(TAU * 2.0 * [659.3, 523.3, 392.0][k] * a))
			"piep":
				s = 0.35 * sin(TAU * 1320.0 * t) * minf(1.0, (sec - t) * 30.0)
			"drucker":
				s = low2 * 0.5 * float(fposmod(t * 14.0, 1.0) < 0.6) + 0.1 * sin(TAU * 420.0 * t)
			"spuelung":
				s = (low2 * 0.5 + low * 0.9) * minf(1.0, t * 6.0) * exp(-t * 1.1)
			"klack":
				s = w * exp(-t * 90.0) * 0.6 + 0.3 * sin(TAU * 240.0 * t) * exp(-t * 60.0)
			"aufprall":
				s = (low * 3.0 + low2 * 0.6) * exp(-t * 3.2)
			"reifen":
				s = low2 * 0.8 * exp(-t * 7.0) + 0.16 * sin(TAU * 1500.0 * t + 4.0 * sin(TAU * 60.0 * t)) * exp(-t * 9.0)
		if loop: # Anfang und Ende ineinander blenden
			s *= 1.0
		raw.encode_s16(i * 2, int(clampf(s, -1.0, 1.0) * 30000.0))
	if loop:
		var fade := int(0.08 * RATE)
		for i in fade:
			var k := float(i) / fade
			var j := count - fade + i
			raw.encode_s16(j * 2, int(lerpf(raw.decode_s16(j * 2), raw.decode_s16(i * 2) if i > 0 else raw.decode_s16(0), k * k)))
	var out := AudioStreamWAV.new()
	out.format = AudioStreamWAV.FORMAT_16_BITS
	out.mix_rate = RATE
	out.data = raw
	if loop:
		out.loop_mode = AudioStreamWAV.LOOP_FORWARD
		out.loop_begin = int(0.08 * RATE)
		out.loop_end = count
	return out


## Einmaliges Geräusch an einer Stelle.
static func play(at: Node3D, n: String, db := 0.0, reach := 30.0) -> void:
	var p := AudioStreamPlayer3D.new()
	p.stream = get_sound(n)
	p.volume_db = db
	p.max_distance = reach
	p.unit_size = 4.0
	at.add_child(p)
	p.finished.connect(p.queue_free)
	p.play()


static func loop_at(at: Node3D, n: String, reach: float, size: float) -> AudioStreamPlayer3D:
	var p := AudioStreamPlayer3D.new()
	p.stream = get_sound(n)
	p.max_distance = reach
	p.unit_size = size
	p.volume_db = -80.0
	at.add_child(p)
	return p
