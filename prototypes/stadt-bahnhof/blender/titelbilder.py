"""Titelseiten für Presseladen und Weinetiketten: drei Bildtafeln für assets/bilder.
Aufruf: python titelbilder.py <stadtbilder> <flughafenbilder> <bahnhofbilder> <zugbilder> <zielordner>
Die Fotos auf den Heften sind Aufnahmen aus dem Spiel selbst."""
import os
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
S, F, B, Z, ZIEL = sys.argv[1:6]
BILDER = os.path.join(HIER, "..", "assets", "bilder")
W, H = 400, 560

# Titel, Schrift, Farbe des Titels, Foto, Bildmitte 0..1, Zeilen, Kasten
HEFTE = [
    ("Grande Ligne", "Playfair", "#f6efdf", (B, "z_aussen.png"), .60, ["Unter Dampf", "nach Saint-Malo"], "#8d1f1b"),
    ("RAILS", "BebasNeue", "#ffd23c", (B, "steig2.png"), .30, ["Der neue Éclair", "320 km/h im Test"], "#123a5a"),
    ("Façades", "AbrilFatface", "#ffffff", (S, "strasse.jpg"), .35, ["Hundert Jahre", "Stadtgeschichte"], "#31533f"),
    ("Maison", "Playfair", "#ffffff", (S, "pool.jpg"), .50, ["Wohnen am Wasser"], "#1f6f7d"),
    ("Jardins", "Lobster", "#fff4c2", (S, "garten.jpg"), .45, ["Der Hof im Sommer", "12 Ideen"], "#4d6b2a"),
    ("AÉRO", "BebasNeue", "#ffffff", (F, "regioT.jpg"), .45, ["Propeller sind zurück"], "#c2491d"),
    ("Cuisine", "Pacifico", "#ffffff", (S, "kueche.jpg"), .45, ["Kochen wie im Süden"], "#a63d23"),
    ("Le Bistro", "Lobster", "#ffe9b0", (S, "cafe_aussen.jpg"), .60, ["Die besten Cafés", "der Stadt"], "#5b1a22"),
    ("SKYLINE", "BebasNeue", "#ffffff", (S, "wolkenkratzer.jpg"), .50, ["Leben im 60. Stock"], "#1d2f49"),
    ("Atelier", "PoiretOne", "#ffffff", (S, "atelier.jpg"), .30, ["Räume mit Licht"], "#3a3a3a"),
    ("Livres", "Playfair", "#f3dfa8", (S, "laden_buch.jpg"), .45, ["Herbstlektüre", "40 Romane"], "#26402f"),
    ("FRET", "BebasNeue", "#ffffff", (B, "yard.png"), .70, ["Alles in Bewegung", "Container im Takt"], "#b8371f"),
    ("Voyages", "AbrilFatface", "#ffffff", (B, "hallein.png"), .50, ["Bahnhöfe", "zum Verweilen"], "#7a5a20"),
    ("Campagne", "Playfair", "#ffffff", (S, "wohnviertel.jpg"), .30, ["Backstein und", "blauer Himmel"], "#7b3522"),
    ("Fleurs", "Pacifico", "#ffe3ea", (S, "laden_blumen.jpg"), .40, ["Grün für drinnen"], "#325c3b"),
    ("MOTEUR", "BebasNeue", "#ffe14a", (S, "zeile_ost.jpg"), .45, ["Klassiker auf", "der Straße"], "#222222"),
    ("Place", "AbrilFatface", "#ffffff", (B, "vorplatz.png"), .48, ["Plätze, die", "atmen"], "#2f5d73"),
    ("Salon", "Limelight", "#f2d38b", (S, "salon.jpg"), .45, ["Art déco daheim"], "#1f3a37"),
    ("CABINE", "BebasNeue", "#ffffff", (B, "z_fuehrerstand.png"), .50, ["Im Führerstand"], "#0f4f6b"),
    ("Piloten", "Playfair", "#ffffff", (F, "vorfeld.jpg"), .55, ["Auf dem Vorfeld"], "#a4432a"),
    ("Le Vin", "Playfair", "#f3e2c0", (S, "cafe_innen.jpg"), .30, ["Bordeaux", "neu entdeckt"], "#5e1428"),
    ("Feu & Bois", "Lobster", "#ffd49a", (S, "feuer.jpg"), .60, ["Abende im Garten"], "#6d3012"),
    ("VILLE", "BebasNeue", "#ffffff", (S, "zentrum_luft.jpg"), .50, ["Die Stadt von oben"], "#2c4660"),
    ("Vapeur", "AbrilFatface", "#ffcf7a", (B, "depot.png"), .75, ["Werkstattbesuch"], "#4a1613"),
]
ROMANE = [("Der letzte Zug", "A. Lenoir", "gemaelde_1"), ("Nebel über Tours", "C. Marchand", "gemaelde_4"), ("Die Uhrmacherin", "H. Valois", "gemaelde_7"), ("Gleis Neun", "P. Rivière", "gemaelde_9"),
          ("Winter in Vichy", "M. Delorme", "gemaelde_12"), ("Das Haus am Kai", "J. Aubert", "gemaelde_14"), ("Rauchzeichen", "E. Colbert", "gemaelde_16"), ("Sommerfahrt", "L. Perrin", "gemaelde_18")]
WEINE = [("Château Valmont", "BORDEAUX", "2019", "#f3ead6", "#5a1220"), ("Clos du Quai", "BOURGOGNE", "2020", "#efe6cf", "#22362a"), ("Grand Quai", "BLANC DE BLANCS", "Brut", "#181818", "#d8b665"), ("Vieux Rail", "COGNAC", "XO", "#c9a24e", "#2a1608"),
         ("L'Abeille", "GIN SEC", "43 %", "#dfe9ec", "#1b4a66"), ("Pastis Cigale", "MARSEILLE", "45 %", "#ffd65a", "#0e4a7c"), ("Mirabelle", "EAU DE VIE", "40 %", "#f7e7a9", "#7a4a0c"), ("Rouge Amer", "APÉRITIF", "11 %", "#b3201c", "#fff1d8")]


def schrift(n, g):
    return ImageFont.truetype(os.path.join(HIER, "schriften", n + ".ttf"), int(g))


def passend(d, text, font, breite, g):
    while d.textlength(text, schrift(font, g)) > breite:
        g -= 2
    return schrift(font, g)


def ausschnitt(pfad, mitte, w, h, zoom=1.0):
    im = Image.open(pfad).convert("RGB")
    ch = im.height / zoom
    cw = ch * w / h
    if cw > im.width:
        cw, ch = im.width, im.width * h / w
    x = max(0, min(im.width - cw, im.width * mitte - cw / 2))
    y = (im.height - ch) * .4
    im = im.crop((int(x), int(y), int(x + cw), int(y + ch))).resize((w, h), Image.LANCZOS)
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.12)).enhance(1.18)


def heft(i):
    titel, font, farbe, (ordner, datei), mitte, zeilen, kasten = HEFTE[i]
    im = ausschnitt(os.path.join(ordner, datei), mitte, W, H)
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(170):
        d.line([(0, y), (W, y)], fill=(10, 12, 18, int(170 * (1 - y / 170))))
    f = passend(d, titel, font, W - 44, 118)
    d.text((W / 2, 72), titel, font=f, fill=farbe, anchor="mm")
    d.text((22, 134), f"N° {112 + i * 7}", font=schrift("BebasNeue", 20), fill="#ffffff")
    d.text((W - 22, 134), f"{4 + i % 4},{'50' if i % 2 else '90'} €", font=schrift("BebasNeue", 20), fill="#ffffff", anchor="ra")
    hh = 34 + 40 * len(zeilen)
    y = H - hh - 40
    d.rectangle((0, y, W * .78, y + hh), fill=kasten)
    for k, z in enumerate(zeilen):
        d.text((22, y + 17 + k * 40), z, font=passend(d, z, "Playfair" if font != "BebasNeue" else "BebasNeue", W * .78 - 40, 32 if font != "BebasNeue" else 38), fill="#ffffff")
    d.rectangle((W - 74, H - 70, W - 18, H - 22), fill="#ffffff")
    x = W - 70
    while x < W - 24:
        b = 1 + (x * 7 + i) % 3
        d.rectangle((x, H - 66, x + b - 1, H - 30), fill="#111111")
        x += b + 1 + (x * 3 + i) % 2
    return im


def buch(i):
    if i >= 8:
        return Image.open(os.path.join(BILDER, f"buch_{i - 7}.jpg")).convert("RGB").resize((W, H), Image.LANCZOS)
    titel, autor, bild = ROMANE[i]
    ton = ("#1c2b3a", "#4a1a1c", "#23402f", "#1b1b1d", "#33465a", "#5a3a1a", "#2d2a3c", "#7a3b1c")[i]
    im = Image.new("RGB", (W, H), ton)
    im.paste(ausschnitt(os.path.join(BILDER, bild + ".jpg"), .5, W - 60, 300), (30, 200))
    d = ImageDraw.Draw(im)
    d.rectangle((14, 14, W - 15, H - 15), outline="#d9bf85", width=2)
    d.text((W / 2, 54), autor, font=schrift("Playfair", 28), fill="#e9dcc0", anchor="mm")
    d.text((W / 2, 126), titel, font=passend(d, titel, "AbrilFatface", W - 70, 62), fill="#f6ecd2", anchor="mm")
    d.text((W / 2, H - 32), "ÉDITIONS DU QUAI", font=schrift("BebasNeue", 20), fill="#d9bf85", anchor="mm")
    return im


def etikett(i):
    n, art, jahr, grund, ton = WEINE[i]
    im = Image.new("RGB", (512, 384), grund)
    d = ImageDraw.Draw(im)
    d.rectangle((12, 12, 499, 371), outline=ton, width=4)
    d.rectangle((22, 22, 489, 361), outline=ton, width=1)
    d.text((256, 120), n, font=passend(d, n, "Playfair", 420, 84), fill=ton, anchor="mm")
    d.line((120, 186, 392, 186), fill=ton, width=2)
    d.text((256, 232), art, font=passend(d, art, "BebasNeue", 400, 56), fill=ton, anchor="mm")
    d.text((256, 306), jahr, font=schrift("Playfair", 54), fill=ton, anchor="mm")
    return im


KARTONS = [("Dampflok 1898", "dampflok_vorn", "#17402e"), ("Éclair 320", "eclair_kopf_vorn", "#0e4f66"), ("Elektrolok BB 9041", "elok_vorn", "#7c1820"), ("Regio", "regio_kopf_vorn", "#d2691e"),
           ("Diesellok Fret", "diesel_vorn", "#3a4048"), ("Rangierlok", "rangier_vorn", "#b5830f"), ("Kesselwagen", "kessel_vorn", "#5a5f66"), ("Containerwagen", "container_a_vorn", "#1f3d6d"),
           ("Tender", "tender_schraeg", "#17402e"), ("Salonwagen", "salon_schraeg", "#5b3a1c"), ("Holzwagen", "holz_vorn", "#6a4a22"), ("Schiebewandwagen", "schiebewand_schraeg", "#44566a")]


def karton(i):
    """Schachtel im Modellbahnladen, 480 x 320."""
    n, bild, ton = KARTONS[i]
    im = Image.new("RGB", (480, 320), ton)
    im.paste(ausschnitt(os.path.join(Z, bild + ".png"), .5, 480, 212, 1.35), (0, 54))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 50, 480, 55), fill="#e8c65a"), d.rectangle((0, 264, 480, 269), fill="#e8c65a")
    d.text((18, 26), "MODÈLES DU QUAI", font=schrift("BebasNeue", 34), fill="#ffffff", anchor="lm")
    d.text((462, 26), "H0  1:87", font=schrift("BebasNeue", 30), fill="#e8c65a", anchor="rm")
    d.text((18, 294), n, font=schrift("Playfair", 30), fill="#ffffff", anchor="lm")
    d.text((462, 294), f"{4100 + i * 37}", font=schrift("BebasNeue", 28), fill="#ffffff", anchor="rm")
    return im


def tafel(name, zellen, spalten, w, h):
    o = Image.new("RGB", (spalten * w, -(-len(zellen) // spalten) * h))
    for i, z in enumerate(zellen):
        o.paste(z, (i % spalten * w, i // spalten * h))
    o.save(os.path.join(ZIEL, name), quality=90)
    print(name, o.size)


tafel("bahn_hefte.jpg", [heft(i) for i in range(24)], 8, W, H)
tafel("bahn_buecher.jpg", [buch(i) for i in range(16)], 8, W, H)
tafel("bahn_etiketten.jpg", [etikett(i) for i in range(8)], 4, 512, 384)
tafel("bahn_kartons.jpg", [karton(i) for i in range(12)], 4, 480, 320)
