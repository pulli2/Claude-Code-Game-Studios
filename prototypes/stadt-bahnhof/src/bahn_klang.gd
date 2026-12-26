class_name BahnKlang
extends Node
## Alle Geräusche des Bahnhofs werden beim ersten Gebrauch berechnet.

const RATE := 22050

static var _cache := {}


static func get_sound(n: String) -> AudioStreamWAV:
	if not _cache.has(n):
		_cache[n] = _make(n)
	return _cache[n]


static func _make(n: String) -> AudioStreamWAV:
	var sec: float = {"duese": 2.0, "propeller": 1.0, "motor": 1.0, "wasser": 2.0, "gong": 2.4, "piep": 0.22, "drucker": 0.9, "spuelung": 2.6, "bruecke": 1.0, "klack": 0.12, "warnung": 0.8, "aufprall": 1.2, "reifen": 0.5,
		"trafo": 2.0, "diesel": 1.0, "rollen": 2.0, "schlag": 0.5, "auspuff": 0.42, "dampf": 2.0, "pfeife": 2.6, "horn": 1.5, "bremse": 2.0, "luft": 1.3, "tuer": 1.4, "tuerpiep": 1.0, "ansage": 1.9, "blatt": 0.09, "glocke": 1.6, "blitz": 0.5, "feuer": 2.0, "schaufel": 0.8, "muenze": 0.5, "hebel": 0.6, "rolltreppe": 1.0, "puffer": 0.9, "halle": 4.0}.get(n, 1.6)
	var count := int(sec * RATE)
	var loop := n in ["duese", "propeller", "motor", "wasser", "bruecke", "warnung", "trafo", "diesel", "rollen", "dampf", "bremse", "feuer", "rolltreppe", "halle"]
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
			"trafo": # Umrichter: Grundton wird mit der Fahrt höher gespielt
				s = 0.14 * sin(TAU * 100.0 * t) + 0.09 * sin(TAU * 200.0 * t) + 0.10 * sin(TAU * 440.0 * t) + 0.05 * sin(TAU * 663.0 * t + 0.5 * sin(TAU * 6.0 * t)) + low * 0.25
			"diesel":
				var p := fposmod(t * 24.0, 1.0)
				var q := fposmod(t * 12.0, 1.0)
				s = exp(-p * 5.0) * 0.55 * sin(TAU * 48.0 * t) + exp(-q * 8.0) * low2 * 0.4 + low * 1.1 + 0.08 * sin(TAU * 310.0 * t)
			"rollen":
				s = low * 1.6 + low2 * 0.12 + 0.03 * sin(TAU * 720.0 * t) * sin(TAU * 2.0 * t)
			"schlag": # Radsätze am Schienenstoß: zwei kurze Doppelschläge
				for k: float in [0.0, 0.13]:
					var a := t - k
					if a > 0.0:
						s += (sin(TAU * 92.0 * a) * 0.7 + w * 0.35 + 0.2 * sin(TAU * 610.0 * a)) * exp(-a * 42.0)
			"auspuff":
				s = (low2 * 0.8 + low * 2.2 + w * 0.10) * minf(1.0, t * 90.0) * exp(-t * 9.5)
			"dampf":
				s = w * 0.12 + low2 * 0.30
			"pfeife":
				var h := minf(1.0, t * 9.0) * minf(1.0, (sec - t) * 4.0)
				var v := 1.0 + 0.004 * sin(TAU * 5.5 * t) - 0.05 * exp(-t * 14.0)
				for f: float in [523.0, 659.0, 784.0]:
					s += 0.16 * sin(TAU * f * v * t) + 0.05 * sin(TAU * 2.0 * f * v * t)
				s = (s + low2 * 0.22) * h
			"horn":
				var h := minf(1.0, t * 25.0) * minf(1.0, (sec - t) * 8.0)
				for f: float in [370.0, 466.0]:
					for k in range(1, 6):
						s += 0.17 / k * sin(TAU * f * k * t)
				s *= h
			"bremse":
				s = 0.10 * sin(TAU * 2480.0 * t + 3.0 * sin(TAU * 7.0 * t)) + 0.07 * sin(TAU * 3310.0 * t + 2.0 * sin(TAU * 11.0 * t)) + low2 * 0.12
			"luft":
				s = w * 0.42 * minf(1.0, t * 60.0) * exp(-t * 3.4)
			"tuer":
				s = low2 * 0.35 * minf(1.0, t * 8.0) * minf(1.0, (sec - t) * 6.0) + 0.05 * sin(TAU * 190.0 * t) + (w * 0.5 * exp(-(t - 1.22) * 60.0) if t > 1.22 else 0.0)
			"tuerpiep":
				s = 0.22 * sin(TAU * 1850.0 * t) * float(fposmod(t, 0.2) < 0.11)
			"ansage": # vier Töne aufwärts
				for k in 4:
					var a := t - k * 0.26
					if a > 0.0:
						s += 0.26 * exp(-a * 3.2) * (sin(TAU * [392.0, 587.3, 659.3, 493.9][k] * a) + 0.25 * sin(TAU * 2.0 * [392.0, 587.3, 659.3, 493.9][k] * a))
			"blatt":
				s = (w * 0.5 + 0.3 * sin(TAU * 1100.0 * t)) * exp(-t * 95.0)
			"glocke":
				for q: Array in [[1.0, 2.4], [2.76, 3.8], [5.4, 6.0]]:
					s += 0.26 * sin(TAU * 880.0 * q[0] * t) * exp(-t * q[1])
			"blitz":
				s = 0.3 * sin(TAU * (900.0 + 5200.0 * t) * t) * exp(-t * 7.0) + w * 0.6 * exp(-t * 60.0)
			"feuer":
				s = low * 1.3 + (w * 0.5 if r.randf() < 0.002 else 0.0)
			"schaufel":
				s = low2 * 0.8 * exp(-absf(t - 0.2) * 9.0) + low * 2.0 * exp(-absf(t - 0.5) * 14.0)
			"muenze":
				s = 0.22 * (sin(TAU * 3150.0 * t) + sin(TAU * 4720.0 * t)) * (exp(-t * 14.0) + (exp(-(t - 0.18) * 20.0) if t > 0.18 else 0.0))
			"hebel":
				for k: float in [0.0, 0.36]:
					var a := t - k
					if a > 0.0:
						s += (w * 0.5 + 0.4 * sin(TAU * 330.0 * a) + 0.3 * sin(TAU * 1240.0 * a)) * exp(-a * 34.0)
			"rolltreppe":
				s = 0.07 * sin(TAU * 98.0 * t) + low * 0.6 + 0.10 * low2 * float(fposmod(t * 4.0, 1.0) < 0.3)
			"puffer":
				s = (sin(TAU * 64.0 * t) + 0.4 * sin(TAU * 420.0 * t) + w * 0.4) * exp(-t * 11.0)
			"halle": # fernes Stimmengewirr und Hall
				s = low * 0.55 * (0.7 + 0.3 * sin(TAU * 0.5 * t)) + low2 * 0.06 * (0.5 + 0.5 * sin(TAU * 1.75 * t + sin(TAU * 0.75 * t) * 3.0))
			_: # Klaviertöne "ton_60" (MIDI-Nummer)
				if n.begins_with("ton_"):
					var f := 440.0 * pow(2.0, (float(n.trim_prefix("ton_")) - 69.0) / 12.0)
					for k in range(1, 8):
						s += 0.34 / pow(k, 1.35) * sin(TAU * f * k * sqrt(1.0 + 0.0004 * k * k) * t) * exp(-t * (1.5 + 0.7 * k) * pow(f / 262.0, 0.35))
					s = s * minf(1.0, t * 400.0) + w * 0.06 * exp(-t * 120.0)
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
