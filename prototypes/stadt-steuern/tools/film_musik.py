"""Sommerliches Stück für das Stadtvideo, eigene Komposition: schreibt eine MIDI-Datei, fluidsynth spielt sie ab.
python3 film_musik.py <ausgabe.mid> <sekunden>; dann: fluidsynth -ni -F <wav> -r 48000 -g 0.6 FluidR3_GM.sf2 <mid>"""
import random
import sys

import mido

BPM = 112
T = 480  # Ticks je Viertel
rnd = random.Random(7)
ziel = float(sys.argv[2])
TAKTE = max(24, round((ziel - 3.0) / (240.0 / BPM)))  # der Schlussakkord klingt danach aus

# D-Dur: D A Hm G, im Zwischenteil Hm G D A
A_TEIL = [("D", 50, [62, 66, 69]), ("A", 45, [61, 64, 69]), ("Hm", 47, [62, 66, 71]), ("G", 43, [59, 62, 67])]
B_TEIL = [A_TEIL[2], A_TEIL[3], A_TEIL[0], A_TEIL[1]]
# Hauptmelodie über vier Takte: (Schlag, Länge, Ton)
HAKEN = [(0, .5, 78), (.5, .5, 81), (1.5, .5, 83), (2, 1, 81), (3, .5, 78), (3.5, .5, 76),
         (4.5, .5, 76), (5, .5, 78), (5.5, 1, 76), (7, .5, 73), (7.5, .5, 76),
         (8, .5, 78), (8.5, .5, 81), (9.5, .5, 83), (10, 1, 86), (11, .5, 83), (11.5, .5, 81),
         (12.5, .5, 83), (13, .5, 81), (13.5, 1, 78), (15, .5, 76), (15.5, .5, 74)]
RUHIG = [(0, 1.5, 74), (1.5, 1, 78), (2.5, 1.5, 81), (4, 1.5, 79), (5.5, 1, 78), (6.5, 1.5, 74), (8, 1.5, 74), (9.5, 1, 78), (10.5, 1.5, 85), (12, 2, 81), (14, 2, 76)]

spuren = {}


def note(kanal, schlag, laenge, ton, kraft):
    kraft = max(1, min(127, int(kraft + rnd.uniform(-5, 5))))
    versatz = rnd.uniform(-4, 5) if kanal != 9 else 0
    a = max(0, int(schlag * T + versatz))
    spuren.setdefault(kanal, []).append((a, 1, ton, kraft))
    spuren[kanal].append((a + max(20, int(laenge * T)), 0, ton, 0))


# Aufbau in Anteilen der Taktzahl, auf vier Takte gerundet
def ab(x):
    return round(TAKTE * x / 4) * 4


INTRO, STROPHE, HOCH1, BRUECKE, HOCH2 = 0, 4, ab(.22), ab(.52), ab(.64)
for t in range(TAKTE):
    s = t * 4
    teil = "intro" if t < STROPHE else "strophe" if t < HOCH1 else "hoch" if t < BRUECKE else "bruecke" if t < HOCH2 else "hoch"
    akk = (B_TEIL if teil == "bruecke" else A_TEIL)[t % 4]
    _, bass, dreiklang = akk
    voll = teil == "hoch"
    # Gitarre: Schlagmuster ab, ab-auf, auf-ab-auf
    for schlag, k in [(0, 78), (1, 62), (1.5, 58), (2.5, 66), (3, 60), (3.5, 56)]:
        ab_ = schlag in (0, 1, 3)
        toene = [bass + 12] + dreiklang + [dreiklang[0] + 12]
        for i, n in enumerate(toene if ab_ else toene[::-1][:4]):
            note(0, s + schlag + i * .018, .42, n, k - (0 if voll else 6))
    # Zupfen: Nylongitarre in Achteln
    if teil in ("intro", "strophe", "bruecke"):
        folge = [dreiklang[0], dreiklang[2], dreiklang[1] + 12, dreiklang[2], dreiklang[0] + 12, dreiklang[2], dreiklang[1] + 12, dreiklang[2]]
        for i, n in enumerate(folge):
            note(1, s + i * .5, .6, n + (12 if teil == "bruecke" else 0), 62 if i % 2 == 0 else 50)
    # Bass
    if t >= STROPHE and teil != "bruecke":
        for schlag, l, d in ([(0, .7, 0), (.75, .4, 0), (1.5, .4, 12), (2, .7, 0), (2.75, .4, 7), (3.5, .4, 12)] if voll else [(0, 1.4, 0), (1.5, .4, 0), (2, 1.4, 0), (3.5, .4, 7)]):
            note(2, s + schlag, l, bass - 12 + d, 92 if voll else 82)
    elif teil == "bruecke":
        note(2, s, 3.8, bass - 12, 78)
    # Flächen
    if teil != "intro":
        for n in dreiklang:
            note(3, s, 3.95, n, 46 if voll else 38)
    # Schlagzeug
    if t >= STROPHE and teil != "bruecke":
        for q in range(4):
            note(9, s + q, .1, 36, 112 if voll else 92)
            note(9, s + q + .5, .1, 42 if not voll else 46, 58 if not voll else 50)
            if voll:
                note(9, s + q + .25, .1, 42, 34)
                note(9, s + q + .75, .1, 42, 40)
        for q in (1, 3):
            note(9, s + q, .1, 39, 88 if voll else 66)
        for x in (.75, 1.5, 2.5, 3.25):  # Congas
            note(9, s + x, .1, 63 if x < 2 else 64, 56)
    if t >= STROPHE or teil == "intro":
        for i in range(8):  # Shaker
            note(9, s + i * .5, .1, 70, 44 if i % 2 else 30)
    if t in (HOCH1, HOCH2, BRUECKE) or (voll and t % 8 == 0):
        note(9, s, 1, 49, 88)
    if t + 1 in (HOCH1, HOCH2):  # Auftakt: Wirbel wird lauter
        for i in range(16):
            note(9, s + i * .25, .1, 38 if t + 1 == HOCH1 else 40, 40 + i * 4)
    # Melodie
    if voll:
        for (x, l, n) in HAKEN:
            if int(x // 4) == t % 4:
                note(4, s + x % 4, l * .9, n, 92)
                note(5, s + x % 4, l * .9, n - 12, 62)
                if t >= HOCH2:
                    note(6, s + x % 4, l * .9, n, 60)
    elif teil in ("strophe", "bruecke"):
        for (x, l, n) in RUHIG:
            if int(x // 4) == t % 4:
                note(4 if teil == "strophe" else 6, s + x % 4, l, n, 66)
    if voll and t % 2 == 1:  # Bläsereinwurf
        for n in dreiklang:
            note(7, s + 2.5, .3, n + 12, 60)
            note(7, s + 3.0, .7, n + 12, 66)
ende = TAKTE * 4
for n, k in ((38, 90), (50, 80), (62, 78), (66, 76), (69, 76), (74, 80), (78, 80)):
    note(0, ende, 6, n, k)
    note(3, ende, 6, n, k * .6)
for k in (4, 5):
    note(k, ende, 4, 86 if k == 4 else 74, 84)
note(9, ende, 2, 49, 100)
note(9, ende, .2, 36, 112)

KLANG = {0: (25, 92, 40), 1: (24, 80, 88), 2: (33, 100, 64), 3: (89, 62, 64), 4: (12, 108, 74), 5: (114, 58, 50), 6: (73, 78, 58), 7: (61, 58, 90), 9: (0, 100, 64)}  # Programm, Lautstärke, Seite
m = mido.MidiFile(ticks_per_beat=T)
kopf = mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM))])
m.tracks.append(kopf)
for k, l in spuren.items():
    p, laut, seite = KLANG[k]
    tr = mido.MidiTrack([mido.Message("program_change", channel=k, program=p), mido.Message("control_change", channel=k, control=7, value=laut),
                         mido.Message("control_change", channel=k, control=10, value=seite), mido.Message("control_change", channel=k, control=91, value=20 if k in (2, 9) else 58)])
    jetzt = 0
    for a, an, ton, kraft in sorted(l, key=lambda q: (q[0], q[1])):
        tr.append(mido.Message("note_on" if an else "note_off", channel=k, note=int(ton), velocity=kraft, time=a - jetzt))
        jetzt = a
    m.tracks.append(tr)
m.save(sys.argv[1])
print("Takte", TAKTE, "Teile ab s", [round(x * 240 / BPM, 1) for x in (STROPHE, HOCH1, BRUECKE, HOCH2, TAKTE)], "Länge", round(m.length, 1))
