"""Bilder für Feuerwache und Krankenhaus. Aufruf wie bilder.py: <lage.json> <ordner mit Spielbildern> <zielordner>."""
import bilder
from bilder import *  # noqa: F401,F403

TEAL, MINT = "#0f6f78", "#7fd0c8"


# ---- Feuerwache ---------------------------------------------------------------------------------------------------------------------
def mon_fw_einsatz():
    im, d = neu(1280, 720, "#160b0b")
    kopf(d, 1280, "Alarmmonitor  Wache 1", "21:40", "#8f1712", 70)
    d.rounded_rectangle([24, 92, 660, 500], 10, fill="#3a1412")
    d.text((50, 110), "BRAND 2", font=F(92), fill="#ffd9c7"), d.text((50, 222), "Küchenbrand, Rauch im Treppenhaus", font=H(34), fill=WEISS), d.text((50, 278), "Altbaustraße 22, 3. Obergeschoss", font=H(34), fill=WEISS)
    d.text((50, 346), "Personen vermutlich am Fenster", font=H(30), fill=GELB), d.text((50, 396), "Hydrant 80 m östlich, Zufahrt über Allee", font=N(28), fill="#e8c9bf"), d.text((50, 444), "Alarm 21:36   ·   Ausgerückt 21:38", font=N(28), fill="#e8c9bf")
    im.paste(karte(560, 408, (395, -400), 620, True, [(265, -309, "Wache 1", ROT), (505, -489, "Einsatz", GELB)], [(265, -309), (265, -270), (420, -270), (420, -489), (505, -489)]), (690, 92))
    for i, (n, t, s, f) in enumerate((("Tor 1", "Drehleiter", "bereit", GRUEN), ("Tor 2", "Löschfahrzeug 1", "bereit", GRUEN), ("Tor 3", "Löschfahrzeug 2", "Geräteprüfung", GELB), ("Tor 4", "Löschfahrzeug 3", "auf Fahrt", ROT), ("Tor 5", "Kommandowagen", "bereit", GRUEN))):
        x = 24 + i * 248
        d.rounded_rectangle([x, 524, x + 236, 696], 10, fill="#26201f"), d.rounded_rectangle([x, 524, x + 236, 536], 4, fill=f)
        d.text((x + 16, 550), n, font=F(36), fill=WEISS), d.text((x + 16, 602), t, font=H(25), fill="#e4d6d2"), d.text((x + 16, 648), s, font=H(25), fill=f)
    sichern(im, "mon_fw_einsatz")


def mon_fw_schulung():
    im, d = neu(1280, 827, "#f7f4ef")
    d.rectangle([0, 0, 1280, 110], fill="#9b1a14"), d.text((50, 55), "Türöffnung bei Rauch", font=F(62), fill=WEISS, anchor="lm"), d.text((1230, 55), "Folie 7", font=H(34), fill="#f3c9c2", anchor="rm")
    for i, t in enumerate(("Tür mit dem Handrücken prüfen", "Seitlich an der Wand knien", "Spalt öffnen, Rauch beobachten", "Kurzer Sprühstoß an die Decke", "Zu zweit hinein, Schlauch mitführen")):
        y = 176 + i * 116
        d.ellipse([54, y, 126, y + 72], fill="#9b1a14"), d.text((90, y + 36), str(i + 1), font=F(44), fill=WEISS, anchor="mm"), d.text((152, y + 36), t, font=H(39), fill="#2a2422", anchor="lm")
    x, y = 880, 190                                              # Schnittzeichnung: Raum, Rauchschicht, Trupp
    d.rectangle([x, y, x + 340, y + 500], outline="#4a403c", width=8)
    for k in range(60):
        yy = y + 8 + k * 4
        d.line([(x + 8, yy), (x + 332, yy)], fill=(70 + k * 2, 66 + k * 2, 64 + k * 2), width=4)
    d.polygon([(x + 250, y + 492), (x + 225, y + 400), (x + 262, y + 430), (x + 275, y + 330), (x + 300, y + 410), (x + 322, y + 380), (x + 318, y + 492)], fill="#ef7d1a"), d.polygon([(x + 262, y + 492), (x + 268, y + 430), (x + 290, y + 460), (x + 300, y + 492)], fill="#f8d04a")
    d.rectangle([x - 10, y + 250, x + 10, y + 496], fill="#b9763e")
    for px in (x + 60, x + 130):
        d.ellipse([px - 18, y + 380, px + 18, y + 416], fill="#e4c92c"), d.rounded_rectangle([px - 24, y + 418, px + 24, y + 492], 12, fill="#22324a"), d.rectangle([px - 24, y + 450, px + 24, y + 458], fill="#e4dc3a")
    d.line([(x + 150, y + 440), (x + 205, y + 425)], fill="#1a1a1a", width=9)
    for k in range(5):
        d.line([(x + 208, y + 422), (x + 262, y + 330 + k * 28)], fill="#5da8e0", width=3)
    sichern(im, "mon_fw_schulung")


def tafeln_fw():
    r = random.Random(8)
    im = koerner(Image.new("RGB", (1280, 896), "#f5f6f5"), 1.2)
    d = ImageDraw.Draw(im)
    handschrift(d, 40, 20, "Wachabteilung B  ·  KW 52", 62, "#c22a22")
    for i, (a, b) in enumerate((("Gruppenführung", "Brandt"), ("Maschine LF 1", "Ortiz"), ("Maschine Leiter", "Nakamura"), ("Angriffstrupp", "Keller, Diallo"), ("Wassertrupp", "Hansen, Rossi"), ("Schlauchtrupp", "Weber, Silva"), ("Wachraum", "Lindt"), ("Küche", "Cohen"))):
        y = 124 + i * 76
        d.line([(40, y + 66), (800, y + 66)], fill="#a9b4bf", width=2), handschrift(d, 50, y, a, 50, "#20262c"), handschrift(d, 440, y, b, 50, "#1c3f91")
    handschrift(d, 860, 130, "Heute", 56, "#c22a22")
    for i, t in enumerate(("08:00 Übergabe", "09:00 Geräte LF 2", "11:00 Sport", "14:00 Hydranten", "     Bezirk 3", "16:00 Übung Hof", "18:30 Essen", "19:00 Schulung")):
        handschrift(d, 860, 210 + i * 66, t, 46, "#197a43")
    handschrift(d, 50, 770, "Cohen kocht Chili. Feuerlöscher steht bereit.", 54, "#c22a22")
    sichern(im, "tafel_fw_dienst")
    im, d = neu(900, 1230, "#f3efe8")
    d.rectangle([0, 0, 900, 110], fill="#9b1a14"), d.text((40, 55), "Beladung Löschfahrzeug", font=F(52), fill=WEISS, anchor="lm")
    for k, (t, y) in enumerate((("Rechte Seite", 170), ("Linke Seite", 640))):
        d.text((40, y - 34), t, font=H(34), fill="#2a2422")
        d.rounded_rectangle([40, y + 20, 860, y + 260], 14, fill="#b3201c"), d.rounded_rectangle([44 if k else 640, y + 40, 260 if k else 856, y + 120], 12, fill="#2c3a44")
        for i in range(3):
            x = (290 if k else 60) + i * 188
            d.rectangle([x, y + 44, x + 172, y + (190 if i == 1 else 236)], fill="#d8dcdf"), d.text((x + 86, y + 110), f"G{i * 2 + 1 + k}", font=F(58), fill="#9b1a14", anchor="mm")
        for x in (160, 730) if k else (430 - 88, 748):
            d.ellipse([x - 52, y + 210, x + 52, y + 314], fill="#1b1b1b"), d.ellipse([x - 24, y + 238, x + 24, y + 286], fill="#b8bcc0")
        L = (("G1  Schläuche, Strahlrohre", "G3  Spreizer, Atemschutz", "G5  Kegel, Kisten, Axt") if not k else ("G2  Kisten, Verkehrssicherung", "G4  Schläuche C", "G6  Stromerzeuger, Kanister"))
        for i, l in enumerate(L):
            d.text((48, y + 326 + i * 38), l, font=N(29), fill="#2a2422")
    d.text((40, 1180), "Nach jedem Einsatz prüfen und abzeichnen.", font=H(30), fill="#9b1a14", anchor="lm")
    sichern(im, "tafel_fw_fahrzeuge")
    im = koerner(Image.new("RGB", (1536, 803), "#f5f6f5"), 1.2)
    d = ImageDraw.Draw(im)
    handschrift(d, 40, 16, "Übung: Brand im Lager am Hafen", 66, "#c22a22")
    d.rectangle([560, 220, 1080, 520], outline="#20262c", width=7), handschrift(d, 720, 330, "Halle 3", 62, "#20262c")
    for x, y, t, f in ((400, 600, "LF 1", "#c22a22"), (1180, 330, "Leiter", "#c22a22"), (760, 640, "LF 2", "#c22a22")):
        d.rounded_rectangle([x - 80, y - 40, x + 80, y + 40], 8, outline=f, width=6), handschrift(d, x - 52, y - 32, t, 48, f)
    for a in (((450, 560), (500, 470), (560, 420)), ((800, 600), (810, 540), (800, 520)), ((1100, 330), (1080, 330))):
        d.line(a, fill="#1c5fbf", width=8)
    d.line([(1290, 760), (1290, 90)], fill="#1c5fbf", width=5), handschrift(d, 1310, 420, "Kai", 50, "#1c5fbf"), handschrift(d, 1310, 480, "Saugstelle", 44, "#1c5fbf")
    for i, t in enumerate(("Wind aus West", "2 Trupps innen", "Riegel nach Ost", "Sammelplatz Tor 2")):
        handschrift(d, 50, 150 + i * 80, f"{i + 1}. {t}", 48, "#1c3f91")
    d.polygon([(840, 300), (860, 240), (880, 285), (900, 225), (925, 300)], fill="#ef7d1a")
    sichern(im, "tafel_fw_taktik")
    bilder.plakat("plakat_rauchmelder", "zeile_west", "#6e120d", ["Rauchmelder", "retten Leben."], ["Einer in jedem Schlafzimmer,", "einer im Flur.", "Einmal im Monat drücken."], "Feuerwehr Sunrock City")
    bilder.plakat("plakat_jugend", "b_spielplatz2", "#7a1a10", ["Löschen", "lernen?"], ["Jugendfeuerwehr ab 10 Jahren,", "jeden Donnerstag um 17 Uhr.", "Komm einfach vorbei."], "Feuerwehr Sunrock City")
    for i, (n, z, s) in enumerate((("strassen_turm", 1.0, .9), ("z_platz2", 1.0, 0), ("b_hof", 1.0, .9), ("strassen_steinbruecke", 1.3, 0), ("b_strasse", 1.0, 0))):
        try:
            q = foto(n, 1040, 715, zoom=z)
        except FileNotFoundError:
            q = foto("strasse", 1040, 715, zoom=z)
        q = ImageEnhance.Contrast(ImageEnhance.Color(q).enhance(s)).enhance(1.08)
        im = Image.new("RGB", (1040, 715), "#f3f0e8")
        im.paste(q.resize((900, 575)), (70, 70))
        sichern(im, f"foto_wache_{i + 5}")


# ---- Krankenhaus ----------------------------------------------------------------------------------------------------------------------
def ekg(x):
    """Ein Herzschlag, x 0..1."""
    g = lambda m, b, h: h * math.exp(-((x - m) / b) ** 2)
    return g(.18, .03, .12) - g(.295, .010, .12) + g(.32, .012, 1.0) - g(.348, .012, .26) + g(.55, .05, .24)


def mon_kl_ekg():
    w, h = 800, 480
    im, d = neu(w, h, "#050a0d")
    d.rectangle([0, 0, w, 36], fill="#12232c"), d.text((12, 18), "Bett 3   Notaufnahme", font=H(20), fill=WEISS, anchor="lm"), d.text((w - 12, 18), "21:40", font=H(20), fill=WEISS, anchor="rm")
    K = ((130, 78, "#38e06a", ekg, "Puls", "72"), (245, 60, "#4ec4f2", lambda x: .55 * math.exp(-((x - .35) / .13) ** 2) + .26 * math.exp(-((x - .62) / .10) ** 2), "SpO2", "98"), (345, 60, "#f2e14a", lambda x: 0, "CO2", "38"))
    for y0, a, f, fn, n, v in K:
        P = []
        for i in range(0, 580, 2):
            u = i / 130
            P.append((10 + i, y0 + 30 - a * (fn(u % 1) if n != "CO2" else (min(1, max(0, (u / 2 % 1 - .15) / .06)) if u / 2 % 1 < .6 else max(0, 1 - (u / 2 % 1 - .6) / .05)) * .75)))
        d.line(P, fill=f, width=3, joint="curve")
        d.text((620, y0 - 34), n, font=H(20), fill=f), d.text((778, y0 + 6), v, font=F(76), fill=f, anchor="rm")
    d.line([(0, 392), (w, 392)], fill="#1d3644", width=2), d.text((14, 402), "Blutdruck", font=H(20), fill="#f27a6a"), d.text((14, 446), "124 / 79", font=F(50), fill="#f27a6a", anchor="lm"), d.text((300, 402), "Temperatur", font=H(20), fill="#e8e8e8"), d.text((300, 446), "36,8", font=F(50), fill="#e8e8e8", anchor="lm"), d.text((560, 402), "Atmung", font=H(20), fill="#f2e14a"), d.text((560, 446), "14", font=F(50), fill="#f2e14a", anchor="lm")
    sichern(im, "mon_kl_ekg")


def knochen(d, a, b, r, f):
    d.line([a, b], fill=f, width=r)
    for p in (a, b):
        d.ellipse([p[0] - r * .8, p[1] - r * .8, p[0] + r * .8, p[1] + r * .8], fill=f)


def mon_kl_roentgen():
    im = Image.new("L", (900, 1100), 12)                         # Hand von vorn
    d = ImageDraw.Draw(im)
    F_ = [((470, 640), [(250, 560), (170, 440), (110, 350)]), ((420, 610), [(350, 380), (318, 240), (300, 130)]), ((460, 600), [(450, 350), (446, 190), (444, 70)]), ((505, 610), [(548, 370), (572, 225), (588, 115)]), ((545, 640), [(640, 430), (690, 315), (722, 225)])]
    fleisch = Image.new("L", im.size, 0)
    q = ImageDraw.Draw(fleisch)
    q.rounded_rectangle([330, 560, 630, 880], 90, fill=70), q.rectangle([370, 820, 590, 1100], fill=66)
    for _, P in F_:
        q.line([(480, 700)] + P, fill=64, width=92, joint="curve"), q.ellipse([P[-1][0] - 44, P[-1][1] - 60, P[-1][0] + 44, P[-1][1] + 40], fill=64)
    im = Image.fromarray(np.maximum(np.asarray(im), np.asarray(fleisch.filter(ImageFilter.GaussianBlur(9)))))
    b = Image.new("L", im.size, 0)
    q = ImageDraw.Draw(b)
    for i, (o, P) in enumerate(F_):
        a = (o[0] + (P[0][0] - o[0]) * .12, o[1] + 60 - 10 * abs(i - 2))
        L = [a] + P
        for k, (u, v) in enumerate(zip(L, L[1:])):
            t = (.06, .94)
            U = tuple(u[j] + (v[j] - u[j]) * t[0] for j in (0, 1)), tuple(u[j] + (v[j] - u[j]) * t[1] for j in (0, 1))
            knochen(q, *U, 34 - k * 6, 205)
            q.line(U, fill=150, width=12 - 2 * k)
    for x, y, r in ((400, 735, 34), (455, 720, 33), (510, 725, 34), (560, 745, 30), (420, 800, 33), (480, 790, 35), (535, 805, 32)):
        q.ellipse([x - r, y - r * .85, x + r, y + r * .85], fill=190)
    knochen(q, (430, 890), (418, 1100), 66, 200), knochen(q, (545, 900), (552, 1100), 46, 195)
    q.line([(610, 505), (590, 540)], fill=20, width=7)           # Bruch am kleinen Finger
    im = Image.fromarray(np.maximum(np.asarray(im), np.asarray(b.filter(ImageFilter.GaussianBlur(3)))))
    im = koerner(im.convert("RGB"), 5)
    d = ImageDraw.Draw(im)
    d.text((40, 40), "R", font=F(80), fill="#dfe8ee"), d.text((40, 1050), "Hand, 25.12.  21:12", font=H(32), fill="#aebcc6", anchor="lm"), d.ellipse([540, 460, 670, 590], outline="#e8c14a", width=4)
    sichern(im, "mon_kl_roentgen")
    im = Image.new("L", (1000, 1000), 10)                        # Brustkorb
    k = Image.new("L", im.size, 0)
    q = ImageDraw.Draw(k)
    q.ellipse([70, 40, 930, 1240], fill=96), q.ellipse([170, 170, 470, 820], fill=36), q.ellipse([530, 170, 830, 820], fill=36), q.ellipse([430, 440, 720, 830], fill=128)
    k = k.filter(ImageFilter.GaussianBlur(26))
    q = Image.new("L", im.size, 0)
    e = ImageDraw.Draw(q)
    for i in range(9):
        y = 130 + i * 78
        for s in (-1, 1):
            e.line([(500 + s * (20 + (300 + 30 * math.sin(i * .4)) * math.sin(t * math.pi / 2)), y + 150 * t * t - 40 * math.sin(t * math.pi)) for t in np.linspace(0, 1, 24)], fill=70, width=20)
    for i in range(14):
        e.rounded_rectangle([466, 40 + i * 70, 534, 98 + i * 70], 12, fill=95)
    for s in (-1, 1):
        e.line([(500 + s * 40, 175), (500 + s * 200, 120), (500 + s * 360, 160)], fill=100, width=30, joint="curve")
    a = np.clip(np.asarray(k).astype(int) + np.asarray(q.filter(ImageFilter.GaussianBlur(4))).astype(int), 0, 255).astype(np.uint8)
    im = koerner(Image.fromarray(a).convert("RGB"), 5)
    d = ImageDraw.Draw(im)
    d.text((40, 36), "R", font=F(70), fill="#dfe8ee"), d.text((40, 960), "Thorax, Aufnahme 2", font=H(30), fill="#aebcc6", anchor="lm")
    sichern(im, "mon_kl_thorax")


def mon_kl_ct():
    im, d = neu(1200, 700, "#0a0d10")
    kopf(d, 1200, "CT Schädel   Serie 4", "Schicht 38 / 96", "#0e2a33", 50)
    for n in range(8):
        t = Image.new("L", (280, 300), 0)
        q = ImageDraw.Draw(t)
        s = 1 - abs(n - 3.5) * .055
        E = lambda rx, ry, f, dx=0, dy=0: q.ellipse([140 + dx - rx * s, 150 + dy - ry * s, 140 + dx + rx * s, 150 + dy + ry * s], fill=f)
        E(112, 138, 235), E(100, 126, 105)
        r = random.Random(n)
        for k in range(46):                                      # Hirnwindungen
            a = r.uniform(0, math.tau)
            x, y = 140 + 78 * s * math.cos(a), 150 + 102 * s * math.sin(a)
            q.arc([x - 16, y - 16, x + 16, y + 16], r.uniform(0, 360), r.uniform(200, 560), fill=82, width=4)
        q.line([(140, 150 - 120 * s), (140, 150 + 120 * s)], fill=132, width=3)
        for e in (-1, 1):
            q.ellipse([140 + e * 22 - 13, 120 - n * 2, 140 + e * 22 + 13, 176], fill=38)
        t = koerner(t.filter(ImageFilter.GaussianBlur(2)).convert("RGB"), 6)
        x, y = 20 + (n % 4) * 295, 66 + (n // 4) * 314
        im.paste(t, (x, y)), d.text((x + 8, y + 6), str(24 + n * 6), font=N(18), fill=GELB)
        d.rectangle([x, y, x + 280, y + 300], outline=TEAL if n != 3 else GELB, width=2)
    sichern(im, "mon_kl_ct")


def mon_kl_uebrige():
    im, d = neu(1024, 600, "#eef3f3")
    kopf(d, 1024, "Notaufnahme  ·  Übersicht", "25.12.  21:40", TEAL)
    for x, t in ((20, "Platz"), (120, "Dringlichkeit"), (300, "Beschwerde"), (640, "Wartet"), (760, "Stand")):
        d.text((x, 76), t, font=H(20), fill="#4d6268")
    for i, (a, f, g, b, c, s) in enumerate((("1", ROT, "sofort", "Verkehrsunfall, Beinbruch", "0 min", "Schockraum"), ("2", "#ef8a1d", "sehr dringend", "Brustschmerz", "4 min", "EKG läuft"), ("3", GELB, "dringend", "Finger gebrochen", "28 min", "Röntgen fertig"), ("4", GELB, "dringend", "Platzwunde Stirn", "35 min", "wird genäht"), ("5", GRUEN, "normal", "Fieber, Kind 6 Jahre", "52 min", "wartet"), ("6", GRUEN, "normal", "Seeigelstachel im Fuß", "61 min", "wartet"), ("7", BLAU, "nicht dringend", "Rezept abholen", "80 min", "wartet"))):
        y = 108 + i * 68
        d.rounded_rectangle([12, y, 1012, y + 60], 6, fill="#ffffff"), d.text((40, y + 30), a, font=F(34), fill="#20353a", anchor="mm"), d.rounded_rectangle([112, y + 12, 284, y + 48], 6, fill=f), d.text((198, y + 30), g, font=H(20), fill=WEISS if f not in (GELB,) else "#2a2410", anchor="mm")
        d.text((300, y + 30), b, font=H(24), fill="#20353a", anchor="lm"), d.text((640, y + 30), c, font=N(24), fill="#4d6268", anchor="lm"), d.text((760, y + 30), s, font=H(24), fill=TEAL, anchor="lm")
    sichern(im, "mon_kl_akte")
    im, d = neu(1280, 720, "#0c3c42")
    d.rectangle([0, 0, 1280, 110], fill=TEAL), d.text((50, 55), "Willkommen", font=F(56), fill=WEISS, anchor="lm"), d.text((1230, 55), "21:40", font=F(56), fill=WEISS, anchor="rm")
    for i, (a, b) in enumerate((("A 114", "Aufnahme 1"), ("A 113", "Aufnahme 2"), ("N 31", "Behandlung 4"))):
        y = 150 + i * 130
        d.rounded_rectangle([50, y, 1230, y + 112], 14, fill="#f2b632" if i == 0 else "#12525a"), d.text((90, y + 56), a, font=F(76), fill=NACHT if i == 0 else WEISS, anchor="lm"), d.text((480, y + 56), b, font=H(54), fill=NACHT if i == 0 else WEISS, anchor="lm")
    d.text((50, 580), "In der Notaufnahme zählt die Dringlichkeit, nicht die Reihenfolge.", font=H(34), fill=MINT, anchor="lm"), d.text((50, 650), "Besuchszeit 10 bis 20 Uhr  ·  Café im Erdgeschoss bis 22 Uhr", font=H(34), fill=WEISS, anchor="lm")
    sichern(im, "mon_kl_warte")
    a = np.random.default_rng(2).normal(0, 1, (300, 400))        # Ultraschall
    yy, xx = np.mgrid[0:300, 0:400]
    ang, rad = np.arctan2(xx - 200, yy + 30), np.hypot(xx - 200, yy + 30)
    v = 70 + 34 * a + 26 * np.sin(rad / 9 + 2 * np.sin(ang * 6))
    v = np.where(((xx - 190) / 62.) ** 2 + ((yy - 165) / 44.) ** 2 < 1, 16 + 6 * a, v)
    v = np.where(((xx - 205) / 22.) ** 2 + ((yy - 170) / 17.) ** 2 < 1, 150 + 30 * a, v)
    v = np.where((abs(ang) < .62) & (rad > 60) & (rad < 318), v * (1.15 - rad / 640), 0)
    im = Image.fromarray(np.clip(v, 0, 255).astype(np.uint8)).resize((1000, 750), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.5)).convert("RGB")
    d = ImageDraw.Draw(im)
    d.text((24, 20), "Ultraschall  Abdomen", font=H(30), fill="#9fd4ff"), d.text((24, 700), "Tiefe 14 cm   Verst. 52", font=N(26), fill="#9fd4ff"), d.rectangle([950, 80, 974, 380], outline="#9fd4ff")
    for i in range(100):
        d.line([(952, 82 + i * 3), (972, 82 + i * 3)], fill=(int(255 - i * 2.4),) * 3, width=3)
    sichern(im, "mon_kl_ultraschall")


def tafeln_kl():
    im = koerner(Image.new("RGB", (1280, 896), "#f5f6f5"), 1.2)
    d = ImageDraw.Draw(im)
    handschrift(d, 40, 20, "Station 1", 70, "#0f6f78"), handschrift(d, 760, 30, "Dienst: Mara, Tom, Yusuf", 48, "#1c3f91")
    for j in range(8):
        d.line([(40, 130 + j * 88), (1240, 130 + j * 88)], fill="#8fa2a8", width=3)
    for x, t in ((50, "Bett"), (210, "Name"), (520, "Arzt"), (760, "Hinweis")):
        handschrift(d, x, 134, t, 48, "#c22a22")
    for j, z in enumerate((("1.1", "Frau O.", "Dr. Lin", "Entlassung morgen"), ("1.2", "Herr B.", "Dr. Lin", "nüchtern ab 22 Uhr"), ("2.1", "Frau K.", "Dr. Adu", "Allergie: Penicillin!"), ("2.2", "Herr M.", "Dr. Adu", "Gips, Bein hoch"), ("3.1", "frei", "", "neu bezogen"), ("3.2", "Frau S.", "Dr. Lin", "Besuch bis 21 Uhr ok"))):
        for x, t in zip((50, 210, 520, 760), z):
            handschrift(d, x, 222 + j * 88, t, 46, "#c22a22" if "Allergie" in t else "#1c3f91" if x > 60 else "#20262c")
    handschrift(d, 50, 780, "Danke für die Plätzchen, Zimmer 2!", 54, "#197a43")
    sichern(im, "tafel_kl_station")
    im, d = neu(840, 1200, "#e9f4f3")
    d.rectangle([0, 0, 840, 150], fill=TEAL), d.text((50, 75), "Hände desinfizieren", font=F(70), fill=WEISS, anchor="lm")
    for i, (a, b) in enumerate((("Zwei Hübe", "in die trockene Hand"), ("Handflächen", "gegeneinander reiben"), ("Handrücken", "und zwischen die Finger"), ("Daumen", "einzeln umschließen"), ("Fingerspitzen", "in der Handfläche kreisen"), ("30 Sekunden", "bis alles trocken ist"))):
        y = 190 + i * 160
        d.ellipse([50, y, 170, y + 120], fill="#ffffff", outline=TEAL, width=6), d.text((110, y + 60), str(i + 1), font=F(66), fill=TEAL, anchor="mm"), d.text((200, y + 12), a, font=F(52), fill="#143c41"), d.text((200, y + 70), b, font=N(38), fill="#365a5f")
    sichern(im, "plakat_haende")
    bilder.plakat("plakat_blut", "z_platz2", "#5c0f16", ["Eine Stunde.", "Drei Leben."], ["Blut spenden im ersten Stock,", "montags bis samstags,", "8 bis 18 Uhr."], "Klinikum Sunrock City")
    bilder.plakat("plakat_kinder", "k_garten", "#0d4a4f", ["Teddy hat", "auch Fieber?"], ["Teddyklinik für Kinder,", "jeden ersten Samstag im Monat,", "hier in der Eingangshalle."], "Klinikum Sunrock City")


def mon_kl_himmel(quelle="/home/user/stadt/assets/hdri/sky.hdr"):
    """Leuchtdecke über dem CT: Ausschnitt aus dem Himmel der Stadt."""
    import bpy
    h = bpy.data.images.load(quelle)
    b, t = h.size
    a = np.empty(b * t * 4, np.float32)
    h.pixels.foreach_get(a)
    a = a.reshape(t, b, 4)[int(t * .60):int(t * .60) + 640, 200:1053, :3][::-1]
    a = np.clip(a / np.percentile(a, 97), 0, 1) ** (1 / 2.2)
    sichern(Image.fromarray((a * 255).astype(np.uint8)).resize((1366, 1024), Image.LANCZOS), "mon_kl_himmel")


if __name__ == "__main__":
    bilder.LAGE.update(json.load(open(sys.argv[1])))
    bilder.FOTOS, bilder.ZIEL = sys.argv[2], sys.argv[3]
    for f in (mon_fw_einsatz, mon_fw_schulung, tafeln_fw, mon_kl_ekg, mon_kl_roentgen, mon_kl_ct, mon_kl_uebrige, tafeln_kl, mon_kl_himmel):
        f()
