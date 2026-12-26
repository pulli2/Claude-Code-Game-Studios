"""Verpackungen, Schilder und Bildschirme für Tankstelle, Supermarkt, Bank und Ladepark.

Aufruf: python3 tools/etiketten.py <ordner mit Freistellern> <ordner mit @fontsource-Paketen> <zielordner>
Schreibt ware.jpg und schild.jpg (je 4096 x 4096) sowie blender/etiketten.json mit den Ausschnitten in Bildpunkten.
Freisteller: blender/lebensmittel.py. Schriften: OFL (Poppins, Montserrat, Oswald, Lilita One, Archivo Black, Fredoka, DM Serif Display, Barlow Condensed,
Caveat Brush, Inter, Bree Serif, Righteous). Alle Marken sind erfunden. Gezeichnet wird mit Chromium (Playwright für Node).
"""
import base64
import glob
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageEnhance

HIER = os.path.dirname(os.path.abspath(__file__))
SEITE = 4096
F = {"pop": ("poppins", 700), "pops": ("poppins", 500), "mon": ("montserrat", 800), "osw": ("oswald", 600), "lil": ("lilita-one", 400), "arc": ("archivo-black", 400), "fre": ("fredoka", 600),
     "dm": ("dm-serif-display", 400), "bar": ("barlow-condensed", 600), "bars": ("barlow-condensed", 500), "cav": ("caveat-brush", 400), "int": ("inter", 500), "intb": ("inter", 700),
     "bre": ("bree-serif", 400), "rig": ("righteous", 400)}


def zutaten(seed=0):
    return ("Zutaten: siehe Verpackungsboden. Kühl und trocken lagern. Nach dem Öffnen bald verbrauchen. Hergestellt für die Region Sunrock. "
            "Durchschnittliche Nährwerte je 100 g: Brennwert 1.%d kJ, Fett %d g, Kohlenhydrate %d g, Eiweiß %d g, Salz 0,%d g. " % (100 + seed * 37 % 800, seed * 7 % 30, 20 + seed * 11 % 60, 3 + seed % 14, 1 + seed % 9))


# ---- Verpackungen: Schlüssel, Breite, Höhe (Bildpunkte), Aufbau, Angaben ------------------------------------------
W = []


def ware(key, w, h, art, marke, sorte, bild, a, b, schrift="lil", c="#fff", menge="", zeile="", **k):
    W.append(dict(key=key, w=w, h=h, art=art, marke=marke, sorte=sorte, bild=bild, a=a, b=b, f=schrift, c=c, menge=menge, zeile=zeile, **k))


# Kartons
ware("muesli_beere", 380, 580, "schwung", "Morgenkorn", "Knusper Erdbeere", "muesli", "#e8352b", "#ffd9a0", "lil", menge="500 g", zeile="Mit Vollkorn und echten Früchten")
ware("muesli_schoko", 380, 580, "schwung", "Morgenkorn", "Schoko Crunch", "schokolade", "#4a2413", "#f2b25a", "lil", menge="475 g", zeile="Knusprig gebacken")
ware("muesli_honig", 380, 580, "strahlen", "Goldringe", "Honig & Nuss", "muesli", "#f6a81c", "#fff0b8", "fre", "#7a2c05", "450 g", "Das Original seit 1974")
ware("fusilli", 250, 400, "fenster", "Nonna Rosa", "Fusilli N° 12", "nudeln", "#123a7c", "#f5efe0", "dm", menge="500 g", zeile="Hartweizengrieß, 9 Minuten")
ware("reis", 230, 380, "fenster", "Perla", "Basmati Reis", "reis", "#0f6b4b", "#f3efe2", "dm", menge="1 kg", zeile="Duftend und locker")
ware("kekse", 380, 270, "schwung", "Krümel & Co.", "Choc Cookies", "kekse", "#1f8f8a", "#ffe9c4", "lil", menge="200 g", zeile="Mit 30 % Schokostücken")
ware("tee", 300, 190, "natur", "Abendruh", "Ingwer Zitrone", "ingwer", "#f1ead6", "#6f8f3a", "bre", "#3c4f1c", "20 Beutel", "Kräutertee")
ware("tee_beere", 300, 190, "natur", "Abendruh", "Waldbeere", "heidelbeere", "#efe3ea", "#6b2f63", "bre", "#4a1c46", "20 Beutel", "Früchtetee")
ware("pizza", 520, 520, "rund", "Forno Blu", "Pizza Pomodoro", "tomate", "#173e8c", "#e6402e", "lil", menge="350 g", zeile="Im Steinofen gebacken")
ware("pizza_kaese", 520, 520, "rund", "Forno Blu", "Quattro Formaggi", "kaese", "#173e8c", "#f0a526", "lil", menge="365 g", zeile="Im Steinofen gebacken")
ware("waschpulver", 460, 560, "strahlen", "Klarello", "Vollwaschmittel", None, "#1263c8", "#bfe8ff", "arc", menge="70 Wäschen", zeile="Strahlend rein ab 20 °C")
ware("fisch", 380, 280, "schwung", "Fjordgold", "Lachsfilets", "lachs", "#0b4f77", "#d6eef5", "arc", menge="250 g", zeile="Zart und grätenfrei")
ware("eis", 400, 250, "rund", "Gelato Lido", "Sommer Trio", "eis", "#f4b7c3", "#fff3e6", "cav", "#8b1d3d", "900 ml", "Vanille, Erdbeere, Schoko")
ware("kuchen", 380, 280, "fenster", "Backfee", "Möhrenkuchen", "moehrenkuchen", "#e87722", "#fff4e0", "bre", menge="400 g", zeile="Backmischung")
ware("torte", 400, 280, "rund", "Backfee", "Erdbeertorte", "erdbeerkuchen", "#b3123c", "#ffe1e6", "bre", menge="750 g", zeile="Tiefgekühlt")
ware("tuecher", 380, 190, "muster", "Wölkchen", "Taschentücher", None, "#7cc4d9", "#ffffff", "fre", "#155a72", "150 Stück", "Sanft zur Haut")
ware("schoko_vm", 330, 165, "tafel", "Cacaoro", "Vollmilch", "schokolade", "#5b2a86", "#d9b56a", "dm", "#f7e3b0", "100 g")
ware("schoko_nuss", 330, 165, "tafel", "Cacaoro", "Haselnuss", "schokolade", "#1c6b4a", "#d9b56a", "dm", "#f7e3b0", "100 g")
ware("schoko_beere", 330, 165, "tafel", "Cacaoro", "Erdbeere", "erdbeere", "#a5183a", "#d9b56a", "dm", "#f7e3b0", "100 g")
# Dosen (Banderole, wird zweimal um die Dose gelegt)
ware("d_tomate", 340, 330, "banderole", "Nonna Rosa", "Pelati", "tomate", "#c4201b", "#f6e7c4", "dm", menge="400 g", zeile="Geschälte Tomaten")
ware("d_erbsen", 340, 330, "banderole", "Gartenglück", "Junge Erbsen", "erbsen", "#2d7a36", "#eef3d0", "bre", menge="420 g", zeile="Extra fein")
ware("d_mais", 340, 330, "banderole", "Gartenglück", "Goldmais", "mais", "#1f6f4a", "#fff0b0", "bre", menge="340 g", zeile="Süß und knackig")
ware("d_birne", 340, 330, "banderole", "Obstgarten", "Birnenhälften", "birne", "#dfe6b8", "#7a9a2e", "bre", "#3d5210", "410 g", "In leichtem Saft")
ware("d_cola", 330, 350, "limo", "Brisa", "Cola", None, "#a30d14", "#ffffff", "cav", menge="330 ml")
ware("d_orange", 330, 350, "limo", "Brisa", "Orange", "orange", "#f07f13", "#ffffff", "cav", menge="330 ml")
ware("d_zitrone", 330, 350, "limo", "Brisa", "Zitrone", "zitrone", "#e9cf14", "#1c7a3d", "cav", "#14572b", menge="330 ml")
ware("d_energy", 330, 350, "blitz", "BLITZZ", "Energy", None, "#0d0f14", "#c8f31d", "arc", "#c8f31d", "500 ml")
ware("d_bier", 330, 350, "banderole", "Hafenbräu", "Pils", None, "#e9e2cc", "#0f3d2e", "dm", "#0f3d2e", "0,5 l", "Gebraut in Sunrock")
ware("d_kaffee", 330, 350, "limo", "Nero", "Eiskaffee", "bohnen", "#3b2316", "#ecd9b8", "dm", "#ecd9b8", "250 ml")
# Flaschenbanderolen
ware("f_wasser", 400, 170, "band", "Quellklar", "Still", None, "#1773b8", "#dff3ff", "mon", menge="1,5 l", zeile="Natürliches Mineralwasser")
ware("f_wasser2", 400, 170, "band", "Quellklar", "Spritzig", None, "#0f7f74", "#dffaf3", "mon", menge="1,5 l", zeile="Natürliches Mineralwasser")
ware("f_cola", 400, 190, "band", "Brisa", "Cola", None, "#a30d14", "#ffffff", "cav", menge="1,5 l")
ware("f_orange", 400, 190, "band", "Brisa", "Orange", "orange", "#f07f13", "#ffffff", "cav", menge="1,5 l")
ware("f_apfel", 400, 190, "band", "Obstgarten", "Apfelsaft", "apfel", "#f3ead0", "#b7352a", "bre", "#7f1c14", "1 l", "100 % Direktsaft")
ware("f_oel", 260, 300, "wappen", "Oliveto", "Natives Olivenöl", "avocado", "#f0ead2", "#4c5a1c", "dm", "#3c4614", "0,75 l", "Erste Kaltpressung")
ware("f_ketchup", 260, 330, "wappen", "Pomodo", "Tomatenketchup", "tomate", "#c71f16", "#ffffff", "lil", menge="500 ml")
ware("f_shampoo", 240, 330, "pflege", "Lumera", "Shampoo Kiwi", "kiwi", "#e6f3d6", "#5c8a2b", "pop", "#335016", "300 ml", "Für jeden Tag")
ware("f_dusch", 240, 330, "pflege", "Lumera", "Duschgel Granatapfel", "granatapfel", "#fbe0e4", "#b22747", "pop", "#7c1730", "250 ml", "Pflegend")
ware("f_spuel", 240, 330, "pflege", "Klarello", "Spülmittel Limette", "limette", "#ddf5c4", "#2b8f3c", "arc", "#14602a", "500 ml", "Löst Fett sofort")
ware("f_weich", 330, 400, "strahlen", "Klarello", "Weichspüler", None, "#8d6cc7", "#f0e3ff", "arc", menge="1,5 l", zeile="Lavendelfrisch")
ware("f_motoroel", 330, 400, "technik", "KORALL", "Motoröl 5W-30", None, "#0f2f38", "#ff5a43", "arc", menge="1 l", zeile="Vollsynthetisch")
ware("f_scheibe", 420, 330, "technik", "KORALL", "Scheibenreiniger", None, "#1a7fc4", "#ffffff", "arc", menge="5 l", zeile="Bis -20 °C")
# Getränkekartons
ware("k_milch", 220, 520, "tetra", "Almwiese", "Frische Milch", "milch", "#ffffff", "#1f6fb5", "bre", "#1f4f8a", "1 l", "3,8 % Fett")
ware("k_milch_l", 220, 520, "tetra", "Almwiese", "Leichte Milch", "milch", "#ffffff", "#3aa35a", "bre", "#1f6b38", "1 l", "1,5 % Fett")
ware("k_orange", 220, 520, "tetra", "Sonnenhain", "Orangensaft", "orange", "#fff3d6", "#f07f13", "fre", "#a34700", "1 l", "Ohne Zuckerzusatz")
ware("k_multi", 220, 520, "tetra", "Sonnenhain", "Banane Kiwi", "banane", "#fdf6c9", "#4f9e2f", "fre", "#2f6a17", "1 l", "Vitaminreich")
# Beutel
ware("b_chips_p", 360, 480, "tuete", "Knax", "Paprika Chips", "chips", "#d8261c", "#ffcf3a", "lil", menge="175 g", zeile="Knusprig geröstet")
ware("b_chips_s", 360, 480, "tuete", "Knax", "Meersalz Chips", "chips", "#1b5fae", "#ffffff", "lil", menge="175 g", zeile="Knusprig geröstet")
ware("b_chips_z", 360, 480, "tuete", "Knax", "Zwiebel Chips", "zwiebel", "#2f8d3c", "#ffe98a", "lil", menge="175 g", zeile="Knusprig geröstet")
ware("b_kaffee", 260, 420, "wappen", "Aroma Nero", "Ganze Bohne", "bohnen", "#23150e", "#c99a4b", "dm", "#e8c98c", "500 g", "Dunkel geröstet")
ware("b_kaffee2", 260, 420, "wappen", "Aroma Nero", "Crema Mild", "bohnen", "#8a1a1a", "#e8c98c", "dm", "#ffe9c0", "500 g", "Mild geröstet")
ware("b_erbsen", 330, 400, "tuete", "Gartenglück", "Erbsen", "erbsen", "#d8ecf4", "#2f8d3c", "bre", "#1b5c28", "750 g", "Tiefgekühlt")
ware("b_beeren", 330, 400, "tuete", "Gartenglück", "Beerenmix", "heidelbeere", "#dfe6f6", "#5a3a96", "bre", "#38216a", "500 g", "Tiefgekühlt")
ware("b_mehl", 260, 380, "natur", "Mühlenhof", "Weizenmehl", None, "#f4ecd8", "#b5762a", "bre", "#6b3f0f", "1 kg", "Type 405")
ware("b_zucker", 260, 380, "natur", "Mühlenhof", "Zucker", None, "#ffffff", "#2a6fb5", "bre", "#164a80", "1 kg", "Feinkörnig")
ware("b_gummi", 300, 380, "tuete", "Fruchtis", "Fruchtgummi", "erdbeere", "#ffd21f", "#e3342b", "fre", "#c01e1e", "300 g", "Mit echtem Fruchtsaft")
ware("b_penne", 280, 420, "fenster", "Nonna Rosa", "Eliche", "nudeln", "#8c1b1b", "#f5efe0", "dm", menge="500 g", zeile="Aus Italien")
ware("b_toast", 300, 380, "natur", "Mühlenhof", "Burger Buns", "broetchen", "#f7e2b4", "#a03c1a", "bre", "#70260c", "6 Stück", "Weich und luftig")
# Becher und Gläser
ware("j_erdbeer", 340, 190, "becher", "Almwiese", "Erdbeere", "erdbeere", "#ffffff", "#e0304a", "bre", "#b0162f", "150 g", "Joghurt mild")
ware("j_blau", 340, 190, "becher", "Almwiese", "Heidelbeere", "heidelbeere", "#ffffff", "#4a3f96", "bre", "#33297a", "150 g", "Joghurt mild")
ware("j_banane", 340, 190, "becher", "Almwiese", "Banane", "banane", "#ffffff", "#f0b51c", "bre", "#8a5b00", "150 g", "Joghurt mild")
ware("t_butter", 340, 200, "becher", "Almwiese", "Streichzart", None, "#ffe58a", "#1f6fb5", "bre", "#1f4f8a", "250 g", "Mit Joghurt")
ware("g_erdbeer", 340, 200, "wappen", "Obstgarten", "Erdbeere", "erdbeere", "#fff6ea", "#b0162f", "dm", "#8c1026", "340 g", "Fruchtaufstrich")
ware("g_orange", 340, 200, "wappen", "Obstgarten", "Bitterorange", "orange", "#fff6ea", "#d96a0c", "dm", "#8a3f00", "340 g", "Fruchtaufstrich")
ware("g_pesto", 340, 200, "wappen", "Nonna Rosa", "Sugo Pomodoro", "tomate", "#fff6ea", "#a51c14", "dm", "#7c120c", "400 g", "Nach Hausrezept")
ware("p_kaese", 340, 260, "fenster", "Almwiese", "Bergkäse", "kaese", "#184f3a", "#fff3cf", "bre", menge="200 g", zeile="In Scheiben, 6 Monate gereift")
ware("p_lachs", 340, 260, "fenster", "Fjordgold", "Räucherlachs", "lachs", "#10222e", "#e9f1f4", "dm", "#e8c98c", "100 g", "Über Buche geräuchert")
ware("klo", 460, 380, "muster", "Wölkchen", "Toilettenpapier", "rollen", "#dff0f8", "#ffffff", "fre", "#1b6a8c", "8 Rollen", "3-lagig, extra weich")
ware("kueche", 330, 420, "muster", "Wölkchen", "Küchenrolle", "rollen", "#fdeec8", "#ffffff", "fre", "#a8640a", "4 Rollen", "Saugstark")
ware("r_nuss", 300, 90, "riegel", "PICCO", "Nuss", None, "#e0a11b", "#5b2a12", "arc", "#4a1f0a")
ware("r_schoko", 300, 90, "riegel", "PICCO", "Schoko", None, "#5b2a12", "#ffd27a", "arc", "#ffd27a")
ware("r_kokos", 300, 90, "riegel", "PICCO", "Kokos", None, "#1b86b8", "#ffffff", "arc")
ware("kaugummi", 200, 90, "riegel", "MINTO", "", None, "#17a07a", "#ffffff", "arc")
# Glatte Farbfelder für Deckel, Flaschenkörper und Folien
FARBEN = dict(weiss="#f1f1ee", schwarz="#17181a", rot="#b3161a", blau="#165aa8", gruen="#1f7a3a", gelb="#f0b51c", orange="#ef7d12", silber="#b9bcc0", gold="#c9a04a", cola="#1b0a05", orangensaft="#f08a18",
              apfelsaft="#d9992b", oel="#8d8a1c", ketchup="#a3140d", wasser="#bfe0ee", wasser2="#a9dccb", lila="#7d5bb8", kiwi="#8dbb4a", beere="#c2405d", limette="#63b63c", marm_rot="#6e0b14", marm_orange="#c45a08",
              sugo="#8e1c10", petrol="#0f2f38", koralle="#ff5a43", braun="#3a2214", karton="#b58a5a", scheibe="#3c9fdc")


def hell(f):
    """Ist die Farbe #rrggbb zu hell für weiße Schrift?"""
    r, g, b = (int(f[i:i + 2], 16) for i in (1, 3, 5))
    return .3 * r + .59 * g + .11 * b > 165


def verlauf(a, b, w=150):
    return f"linear-gradient({w}deg,{a},{b})"


def paket(p, B):
    """HTML einer Verpackung; 1em = 1 % der kürzeren Seite."""
    a, b, c, art = p["a"], p["b"], p["c"], p["art"]
    img = lambda s, extra="": f'<img src="{B[p["bild"]]}" style="position:absolute;width:{s}em;height:{s}em;object-fit:contain;{extra}">' if p["bild"] else ""
    marke = lambda g, extra="": f'<div class="{p["f"]}" style="position:absolute;left:0;right:0;text-align:center;font-size:{g}em;line-height:.95;color:{c};{extra}">{p["marke"]}</div>'
    sorte = lambda g, col=c, extra="", f="pop": f'<div class="{f}" style="position:absolute;left:4%;right:4%;text-align:center;font-size:{g}em;line-height:1.02;color:{col};{extra}">{p["sorte"]}</div>'
    klein = lambda g, col=c, extra="": f'<div class="pops" style="position:absolute;left:4%;right:4%;text-align:center;font-size:{g}em;line-height:1.1;color:{col};{extra}">{p["zeile"]}</div>'
    menge = lambda col=c, extra="right:7%;bottom:3%": f'<div class="intb" style="position:absolute;font-size:5em;color:{col};{extra}">{p["menge"]}</div>'
    schatten = "filter:drop-shadow(0 1.6em 1.4em rgba(0,0,0,.35));"
    n = max(3, len(p["marke"]))
    q = p["w"] / min(p["w"], p["h"])                          # Breite in kurzen Seiten
    g = min(24, 100 * q * .86 / (n * .56))                    # Markenschrift füllt die Breite
    gs = min(12, 100 * q * .9 / (max(6, len(p["sorte"])) * .60))
    rand = lambda s: f'<div style="position:absolute;inset:0;background:{s}"></div>'
    hoch = p["h"] / min(p["w"], p["h"]) * 100
    if art == "schwung":
        return rand(verlauf(b, "#fff", 200)) + f'<div style="position:absolute;left:-30%;right:-30%;top:-30%;height:78%;background:{verlauf(a, a)};border-radius:0 0 50% 50%;box-shadow:0 1em 0 #fff8, 0 1.6em 3em #0004"></div>' \
            + marke(g, "top:7%;text-shadow:0 .06em 0 #0005") + sorte(gs, c, f"top:{7 + g * 100 / hoch * 1.12}%") + img(min(82 * q, hoch * .52), f"left:50%;transform:translateX(-50%);bottom:4%;{schatten}") + menge(a if a != "#fff" else "#333", "right:5%;bottom:2%") \
            + f'<div class="pops" style="position:absolute;left:5%;bottom:2.4%;font-size:3.6em;color:#222;width:46%;line-height:1.1">{p["zeile"]}</div>'
    if art == "strahlen":
        return rand(f"repeating-conic-gradient(from 0deg at 50% 60%,{a} 0 9deg,color-mix(in srgb,{a} 82%,white) 9deg 18deg)") + f'<div style="position:absolute;left:8%;right:8%;top:36%;bottom:15%;border-radius:50%;background:radial-gradient(#fff,{b} 72%);box-shadow:0 0 5em #fff"></div>' \
            + marke(g, "top:8%;text-shadow:0 .05em 0 #0003") + sorte(gs * .95, c, "top:26%") + (img(min(66 * q, hoch * .46), f"left:50%;transform:translateX(-50%);bottom:15%;{schatten}") or
              ''.join(f'<div style="position:absolute;left:{18 + (i * 37) % 60}%;top:{42 + (i * 23) % 34}%;width:{8 + i * 5 % 17}em;height:{8 + i * 5 % 17}em;border-radius:50%;background:radial-gradient(circle at 32% 30%,#fff 0 9%,#ffffff55 24%,{a}55 88%,#fff 100%)"></div>' for i in range(11))) \
            + klein(4.4, c, "bottom:8%") + menge(c)
    if art == "fenster":
        return rand(a) + f'<div style="position:absolute;left:9%;right:9%;top:42%;bottom:12%;border-radius:5em;overflow:hidden;background:radial-gradient({b},color-mix(in srgb,{b} 80%,#a98 ))">{img(110 * q * .82 if q > 1.15 else 92, "left:50%;top:50%;transform:translate(-50%,-50%)")}</div>' \
            + f'<div style="position:absolute;left:9%;right:9%;top:4.5%;height:.7em;background:{b};opacity:.8"></div>' + marke(g * .95, "top:8%") + sorte(gs * .92, b, "top:27%") + klein(4, b, "bottom:4.6%")
    if art == "natur":
        return rand(a) + f'<div style="position:absolute;inset:3.5em;border:.7em solid {b};border-radius:3em"></div>' + marke(min(g, 19), "top:11%") + f'<div class="pop" style="position:absolute;left:14%;right:14%;top:{34 if hoch > 110 else 33}%;background:{b};color:#fff;text-align:center;font-size:{min(gs, 8.5)}em;padding:.3em 0;border-radius:.3em">{p["sorte"]}</div>' \
            + (img(min(60 * q, hoch * .42), f"left:50%;transform:translateX(-50%);bottom:12%;{schatten}") or f'<div style="position:absolute;left:30%;right:30%;top:52%;height:{hoch * .28}em;border-radius:50%;background:{b};opacity:.85"></div>') + klein(4.4, c, "bottom:7%")
    if art == "rund":
        return rand(f"radial-gradient({a},color-mix(in srgb,{a} 70%,black))") + f'<div style="position:absolute;left:50%;top:60%;width:{min(76 * q, hoch * .72)}em;height:{min(76 * q, hoch * .72)}em;transform:translate(-50%,-50%);border-radius:50%;background:radial-gradient(#fff5e0 30%,{b} 75%);box-shadow:0 0 0 1em #fff5,0 2em 5em #0006"></div>' \
            + img(min(78 * q, hoch * .66), f"left:50%;top:60%;transform:translate(-50%,-50%);{schatten}") + marke(min(g, 21), "top:4%;text-shadow:0 .05em 0 #0004") + f'<div class="pop" style="position:absolute;left:0;bottom:6%;background:{b};color:{(a if not hell(a) else c) if hell(b) else "#fff"};font-size:{min(gs, 7.5)}em;padding:.25em 1em .25em .8em;border-radius:0 2em 2em 0">{p["sorte"]}</div>' + menge(c)
    if art == "tafel":
        return rand(verlauf(a, f"color-mix(in srgb,{a} 65%,black)", 120)) + f'<div style="position:absolute;inset:3em;border:.6em solid {b}"></div>' + img(80, f"right:3%;top:10%;{schatten}") + f'<div class="dm" style="position:absolute;left:7%;top:17%;font-size:26em;line-height:1;color:{c}">{p["marke"]}</div><div class="pop" style="position:absolute;left:7.5%;top:56%;font-size:13em;color:{c}">{p["sorte"]}</div>'
    if art == "banderole":
        return rand(a) + f'<div style="position:absolute;left:0;right:0;top:0;height:5%;background:{b}"></div><div style="position:absolute;left:0;right:0;bottom:0;height:5%;background:{b}"></div>' \
            + (f'<div style="position:absolute;left:0;right:0;top:44%;bottom:5%;background:radial-gradient(#fff,{b})"></div>' + img(56, f"left:50%;transform:translateX(-50%);bottom:4%;{schatten}") if p["bild"] else
               f'<div style="position:absolute;left:22%;right:22%;top:38%;bottom:12%;border-radius:50% 50% 45% 45%;background:{b};color:{a};text-align:center"><div style="font-size:44em;line-height:1.05" class="dm">H</div></div>') \
            + marke(min(g, 18), "top:9%") + sorte(min(gs, 9), c, "top:28%") + menge("#222" if p["bild"] else c, "right:4%;bottom:7%")
    if art in ("limo", "blitz"):
        d = f'<svg style="position:absolute;inset:0" viewBox="0 0 100 100" preserveAspectRatio="none"><path d="M0 78 C25 60 40 92 65 74 S90 62 100 70 V84 C80 74 70 90 50 90 S20 78 0 92Z" fill="{b}"/><path d="M0 74 C25 56 40 88 65 70 S90 58 100 66 V68 C88 61 80 66 65 73 S25 60 0 78Z" fill="{b}" opacity=".5"/></svg>' if art == "limo" else \
            f'<svg style="position:absolute;inset:0" viewBox="0 0 100 100" preserveAspectRatio="none"><path d="M58 4 L22 56 H46 L36 96 L80 38 H54 L70 4Z" fill="{b}" opacity=".22"/><path d="M0 88 L30 70 L26 82 L60 66 L56 78 L100 58 V64 L52 86 L56 76 L22 92 L26 82 L0 96Z" fill="{b}"/></svg>'
        return rand(verlauf(a, f"color-mix(in srgb,{a} 70%,black)", 180)) + d + (img(46, f"right:2%;bottom:3%;{schatten}") if p["bild"] else "") + marke(min(g, 34) * (1 if art == "limo" else .85), "top:16%;transform:rotate(-7deg);text-shadow:0 .05em 0 #0004") + sorte(11, c, "top:52%", "osw") + menge(c, "left:6%;top:4%")
    if art == "band":
        return rand(verlauf(a, f"color-mix(in srgb,{a} 78%,{b})", 90)) + f'<div style="position:absolute;left:0;right:0;top:0;height:6%;background:{b}"></div><div style="position:absolute;left:0;right:0;bottom:0;height:6%;background:{b}"></div>' + (img(64, f"right:3%;top:18%;{schatten}") if p["bild"] else "") \
            + f'<div class="{p["f"]}" style="position:absolute;left:6%;top:15%;font-size:{min(36, 150 / n / .62)}em;line-height:1;color:{c}">{p["marke"]}</div><div class="pop" style="position:absolute;left:7%;top:56%;font-size:14em;line-height:1;color:{c}">{p["sorte"]}</div><div class="pops" style="position:absolute;left:7%;top:76%;font-size:8em;color:{c}">{p["zeile"]} {p["menge"]}</div>'
    if art == "wappen":
        return rand(a) + f'<div style="position:absolute;inset:2.5em;border:.5em solid {b}"></div><div style="position:absolute;inset:4em;border:.25em solid {b}"></div>' + marke(min(g * .84, 19), "top:9%") + sorte(min(gs * .85, 8.5), c, f"top:{9 + min(g * .84, 19) * 112 / hoch}%", "bre") \
            + img(min(56 * q, hoch * .46), f"left:50%;transform:translateX(-50%);bottom:11%;{schatten}") + klein(4.6, c, "bottom:6.5%")
    if art == "pflege":
        return rand(verlauf("#ffffff", a, 200)) + f'<div style="position:absolute;left:-10%;right:-10%;bottom:-8%;height:46%;border-radius:50% 50% 0 0;background:{b};opacity:.9"></div>' + marke(min(g, 19), "top:9%") + sorte(7.6, c, "top:27%") + klein(5, c, "top:44%") + img(62, f"left:50%;transform:translateX(-50%);bottom:7%;{schatten}") + menge("#fff")
    if art == "technik":
        return rand(verlauf(a, f"color-mix(in srgb,{a} 70%,black)", 160)) + f'<div style="position:absolute;left:-20%;right:-20%;top:46%;height:26%;background:{b};transform:rotate(-9deg)"></div>' + marke(min(g, 20), "top:11%") + f'<div class="osw" style="position:absolute;left:0;right:0;top:51%;text-align:center;font-size:{min(gs * 1.15, 13)}em;color:{a};transform:rotate(-9deg)">{p["sorte"]}</div>' + klein(6, c, "bottom:16%") + menge(c)
    if art == "tetra":
        return rand(a) + f'<div style="position:absolute;left:0;right:0;bottom:0;height:46%;background:{b}"></div><div style="position:absolute;left:-20%;right:-20%;bottom:36%;height:20%;border-radius:50%;background:{b}"></div>' + marke(min(g, 19), "top:16%") + sorte(min(gs, 11), c, "top:26%") + klein(6.4, c, "top:39%") \
            + f'<div style="position:absolute;left:10%;right:10%;bottom:9%;height:92em;border-radius:50%;background:radial-gradient(#ffffffcc,#ffffff00 70%)"></div>' + img(92, f"left:4%;bottom:7%;{schatten}") + menge("#fff", "right:7%;bottom:2%")
    if art == "tuete":
        return rand(f"radial-gradient(circle at 50% 62%,color-mix(in srgb,{a} 60%,white),{a} 62%)") + f'<div style="position:absolute;left:-10%;right:-10%;top:10%;height:27%;background:{b};transform:rotate(-5deg);box-shadow:0 1em 2em #0004"></div>' + f'<div class="{p["f"]}" style="position:absolute;left:0;right:0;top:11%;text-align:center;font-size:{min(g * 1.05, 32)}em;line-height:1;color:{a if c == "#fff" else "#fff"};transform:rotate(-5deg)">{p["marke"]}</div>' \
            + sorte(min(gs, 10), c, "top:39%", "pop") + img(min(74 * q, hoch * .50), f"left:50%;transform:translateX(-50%);bottom:7%;{schatten}") + klein(4.6, c, "bottom:4%")
    if art == "becher":
        return rand(a) + f'<div style="position:absolute;left:0;right:0;bottom:0;height:30%;background:{b}"></div>' + (img(64, f"right:3%;top:22%;{schatten}") if p["bild"] else f'<div style="position:absolute;right:8%;top:16%;width:44em;height:44em;border-radius:50%;background:{b}"></div>') \
            + f'<div class="bre" style="position:absolute;left:6%;top:8%;font-size:21em;line-height:1;color:{c}">{p["marke"]}</div><div class="pop" style="position:absolute;left:6.5%;top:40%;font-size:14em;line-height:1;color:{c}">{p["sorte"]}</div><div class="pops" style="position:absolute;left:6.5%;bottom:8%;font-size:10em;color:#fff">{p["zeile"]} {p["menge"]}</div>'
    if art == "muster":
        k = ''.join(f'<div style="position:absolute;left:{(i * 29) % 100}%;top:{(i * 47) % 100}%;width:14em;height:9em;border-radius:5em;background:{b};opacity:.75;box-shadow:6em -2.5em 0 {b}"></div>' for i in range(14))
        return rand(a) + k + f'<div style="position:absolute;left:8%;right:8%;top:10%;height:{40 if p["bild"] else 74}%;background:#fff;border-radius:9em;box-shadow:0 1em 3em #0002"></div>' + marke(min(g * .84, 20), f"top:{14 if p['bild'] else 24}%") + sorte(min(gs, 9), c, f"top:{34 if p['bild'] else 54}%") + img(min(62 * q, hoch * .46), f"left:50%;transform:translateX(-50%);bottom:3%;{schatten}") + klein(4.4, c, f"top:{43 if p['bild'] else 70}%")
    if art == "riegel":
        return rand(verlauf(a, f"color-mix(in srgb,{a} 75%,black)", 180)) + f'<div class="{p["f"]}" style="position:absolute;left:7%;top:12%;font-size:62em;line-height:1.1;color:{c};transform:skewX(-10deg)">{p["marke"]}</div><div class="osw" style="position:absolute;right:7%;bottom:10%;font-size:30em;color:{b}">{p["sorte"]}</div>'
    raise ValueError(art)


# ---- Schilder, Plakate, Bildschirme ------------------------------------------------------------------------------
S = []


def schild(key, w, h, html):
    S.append(dict(key=key, w=w, h=h, html=html))


KOR, PET, SAND = "#ff5a43", "#0f2f38", "#f6efe2"
GRU, GOLD = "#1f5c3d", "#e9b949"
NAVY, MESS = "#13253f", "#c8a45c"


def welle(f1, f2):
    """Zeichen der Marke KORALL: Fächerkoralle aus Bögen."""
    s = ""
    for i, a in enumerate((-60, -36, -12, 12, 36, 60)):
        s += f'<g transform="rotate({a} 50 88)"><path d="M50 88 V{26 if abs(a) < 40 else 34}" stroke="{f1}" stroke-width="7" stroke-linecap="round"/><circle cx="50" cy="{20 if abs(a) < 40 else 28}" r="7.5" fill="{f2}"/></g>'
    return f'<svg viewBox="-12 4 124 100" style="width:100%;height:100%">{s}<circle cx="50" cy="88" r="7" fill="{f1}"/></svg>'


def blitz(f):
    return f'<svg viewBox="0 0 100 100" style="width:100%;height:100%"><path d="M58 6 L22 56 H46 L38 94 L80 40 H54 L66 6Z" fill="{f}"/></svg>'


def el(x, y, w, h, inhalt="", s=""):
    return f'<div style="position:absolute;left:{x}%;top:{y}%;width:{w}%;height:{h}%;{s}">{inhalt}</div>'


def t(x, y, g, txt, c="#fff", f="intb", s=""):
    return f'<div class="{f}" style="position:absolute;left:{x}%;top:{y}%;font-size:{g}em;line-height:1.08;color:{c};white-space:nowrap;{s}">{txt}</div>'


def m(y, g, txt, c="#fff", f="intb", s=""):
    return f'<div class="{f}" style="position:absolute;left:0;right:0;top:{y}%;text-align:center;font-size:{g}em;line-height:1.08;color:{c};{s}">{txt}</div>'


def schilder(B):
    bg = lambda c: el(0, 0, 100, 100, "", f"background:{c}")
    pic = lambda n, x, y, w, h, s="": f'<img src="{B[n]}" style="position:absolute;left:{x}%;top:{y}%;width:{w}%;height:{h}%;object-fit:contain;filter:drop-shadow(0 1.5em 1.5em #0005);{s}">'
    # Tankstelle
    schild("korall_logo", 512, 512, bg(KOR) + el(14, 8, 72, 72, welle("#fff", "#ffd7c9")) + m(80, 13, "KORALL", "#fff", "arc"))
    sorten = [("Super E10", "1,68", "#2f9e4f"), ("Super 95", "1,74", "#2f9e4f"), ("Premium 98", "1,89", "#1766b3"), ("Diesel", "1,59", "#16181b")]
    schild("preismast", 640, 1000, bg(PET) + ''.join(el(6, 4 + i * 19, 88, 16.5, f'<div class="bar" style="position:absolute;left:4%;top:16%;font-size:9.4em;color:#fff">{n}</div><div style="position:absolute;left:4%;bottom:12%;width:22em;height:3.4em;border-radius:2em;background:{f}"></div><div class="intb" style="position:absolute;right:4%;top:14%;font-size:16.5em;color:#ffb02e;letter-spacing:-.02em;text-shadow:0 0 .25em #ff8a0088">{p}<sup style="font-size:.5em">9</sup></div>', "background:#071a20;border-radius:2em") for i, (n, p, f) in enumerate(sorten))
           + el(6, 81, 88, 15.5, f'<div style="position:absolute;left:3%;top:10%;height:80%;aspect-ratio:1">{blitz("#7dffb0")}</div><div class="bar" style="position:absolute;left:20%;top:32%;font-size:8em;color:#fff">Strom kWh</div><div class="intb" style="position:absolute;right:4%;top:14%;font-size:16.5em;color:#7dffb0;letter-spacing:-.02em">0,49</div>', "background:#071a20;border-radius:2em"))
    schild("zapf_schirm", 512, 400, bg("#0a1a20") + t(5, 6, 7, "KORALL", KOR, "arc") + t(68, 7, 6, "Säule {n}".format(n="·"), "#9fc3cc") + el(5, 19, 90, 1, "", "background:#1f4450") + t(6, 25, 7, "Betrag", "#9fc3cc", "int") + t(36, 21, 19, "62,41 €") + t(6, 49, 7, "Liter", "#9fc3cc", "int") + t(36, 45, 19, "35,68") + t(6, 73, 7, "Preis / l", "#9fc3cc", "int") + t(36, 71, 12, "1,749 €", "#ffb02e") + el(0, 90, 100, 10, m(16, 5.4, "Danke! Bitte an der Kasse zahlen", PET, "pop"), f"background:{KOR}"))
    for i, (n, p, f) in enumerate(sorten):
        schild(f"sorte_{i}", 200, 200, bg(f) + m(14, 23 if len(n) < 9 else 18, n.replace(" ", "<br>"), "#fff", "osw") + m(76, 14, p + "9", "#ffe9a8"))
    schild("saeule_nr", 512, 128, bg(PET) + ''.join(el(i * 25, 0, 25, 100, m(6, 80, str(i + 1), "#fff", "arc")) for i in range(4)))
    schild("saeule_nr2", 512, 128, bg(PET) + ''.join(el(i * 25, 0, 25, 100, m(6, 80, str(i + 5), "#fff", "arc")) for i in range(4)))
    schild("p_kaffee", 480, 680, bg("linear-gradient(160deg,#4a2817,#170c06)") + pic("bohnen", -8, 48, 116, 60) + pic("croissant", 14, 26, 74, 40) + m(5, 15, "Kaffee &amp;<br>Croissant", "#fff3dd", "cav") + el(56, 72, 38, 25, m(34, 8.6, "3,90 €", "#fff", "arc", "transform:rotate(-8deg)"), f"background:{KOR};border-radius:50%"))
    schild("p_waesche", 480, 680, bg("linear-gradient(170deg,#0c86c4,#063a63)") + ''.join(el((i * 31) % 92, 38 + (i * 17) % 56, 6 + i % 9, 5 + i % 7, "", "border-radius:50%;background:radial-gradient(circle at 30% 30%,#fff,#ffffff44 30%,#ffffff14 75%,#ffffffaa)") for i in range(26)) + m(6, 17, "Glanz<br>in 5 Minuten", "#fff", "lil") + el(12, 54, 76, 26, m(12, 9, "Programm Komfort", PET, "pop") + m(44, 17, "9,90 €", KOR, "arc"), "background:#ffffffee;border-radius:4em"))
    schild("waesche_tafel", 420, 620, bg(PET) + m(4, 11, "WASCHPARK", KOR, "arc") + ''.join(el(7, 18 + i * 19, 86, 16, f'<div class="intb" style="position:absolute;left:5%;top:12%;font-size:8.5em;color:#fff">{a}</div><div class="int" style="position:absolute;left:5%;top:56%;font-size:5em;color:#a9ccd4">{b}</div><div class="arc" style="position:absolute;right:5%;top:22%;font-size:10em;color:{KOR}">{p}</div>', "background:#17434f;border-radius:2.4em") for i, (a, b, p) in enumerate((("Basis", "Bürsten, Trocknen", "6,90"), ("Komfort", "plus Schaum und Felgen", "9,90"), ("Glanz", "plus Heißwachs", "12,90"), ("Premium", "plus Unterboden, Politur", "15,90")))))
    schild("shop_wort", 700, 128, bg(PET) + t(3, 12, 72, "SHOP", "#fff", "arc") + t(42, 22, 55, "Café · Bistro", KOR, "bar"))
    schild("rauchverbot", 200, 200, bg("#fff") + '<svg viewBox="0 0 100 100" style="position:absolute;inset:0"><circle cx="50" cy="50" r="40" fill="none" stroke="#c4161c" stroke-width="9"/><rect x="24" y="48" width="40" height="8" fill="#111"/><rect x="66" y="48" width="4" height="8" fill="#111"/><rect x="72" y="48" width="4" height="8" fill="#111"/><path d="M68 44 C68 36 76 38 74 30 M74 44 C75 38 81 38 79 32" stroke="#111" stroke-width="3" fill="none"/><path d="M22 22 L78 78" stroke="#c4161c" stroke-width="9"/></svg>')
    schild("motor_aus", 200, 200, bg("#fff") + '<svg viewBox="0 0 100 100" style="position:absolute;inset:0"><circle cx="50" cy="50" r="46" fill="#0d56a6"/></svg>' + m(28, 17, "Motor<br>abstellen", "#fff", "pop"))
    schild("luft", 300, 420, bg(PET) + m(5, 15, "LUFT", KOR, "arc") + m(21, 8, "&amp; Wasser", "#fff", "pop") + el(12, 36, 76, 30, m(22, 26, "2,5 bar", "#ffb02e"), "background:#071a20;border-radius:3em") + el(14, 72, 32, 20, m(8, 26, "−", PET), "background:#e9eef0;border-radius:3em") + el(54, 72, 32, 20, m(8, 26, "+", PET), "background:#e9eef0;border-radius:3em"))
    schild("kaffee_tafel", 760, 330, bg("#1d1a18") + t(3, 4, 12, "Frisch gebrüht", "#ffd9a0", "cav") + ''.join(t(4 + i % 2 * 50, 32 + i // 2 * 21, 9.5, a, "#fff", "pop") + t(38 + i % 2 * 50, 32 + i // 2 * 21, 9.5, b, KOR, "pop") for i, (a, b) in enumerate((("Espresso", "1,90"), ("Cappuccino", "2,90"), ("Caffè Crema", "2,40"), ("Latte Macchiato", "3,20"), ("Heiße Schokolade", "2,80"), ("Croissant", "1,60")))))
    # Ladepark
    schild("volta_logo", 400, 400, bg("#0c2a24") + el(16, 6, 68, 68, blitz("#5dffa8")) + m(76, 14, "STROMTAL", "#fff", "mon"))
    schild("volta_wort", 900, 150, bg("#0c2a24") + el(2, 8, 12, 84, blitz("#5dffa8")) + t(14, 14, 62, "STROMTAL", "#fff", "mon") + t(68, 24, 42, "Ladepark", "#5dffa8", "pops"))
    schild("lade_schirm", 440, 620, bg("linear-gradient(170deg,#0e3a31,#061a16)") + t(7, 4, 7, "STROMTAL", "#5dffa8", "mon") + t(74, 4.4, 6, "CCS 1", "#b9d8cf", "pop") + f'<svg viewBox="0 0 100 100" style="position:absolute;left:14%;top:14%;width:72%"><circle cx="50" cy="50" r="42" fill="none" stroke="#174d42" stroke-width="7"/><circle cx="50" cy="50" r="42" fill="none" stroke="#5dffa8" stroke-width="7" stroke-linecap="round" stroke-dasharray="190 264" transform="rotate(-90 50 50)"/></svg>' + m(29, 22, "72 %") + m(47, 6.4, "Akku", "#b9d8cf", "pop")
           + ''.join(el(7 + i * 29.6, 70, 27, 15, m(14, 8.4, a) + m(62, 4.6, b, "#b9d8cf", "pop"), "background:#12443a;border-radius:2em") for i, (a, b) in enumerate((("187 kW", "Leistung"), ("38,4", "kWh"), ("9 min", "bis 80 %")))) + el(7, 89, 86, 8, m(20, 5.6, "Laden beenden", "#062019", "pop"), "background:#5dffa8;border-radius:3em"))
    schild("lade_frei", 440, 620, bg("linear-gradient(170deg,#0e3a31,#061a16)") + t(7, 4, 7, "STROMTAL", "#5dffa8", "mon") + el(25, 15, 50, 36, blitz("#5dffa8")) + m(55, 11, "Bereit zum Laden") + m(65, 6.2, "Stecker wählen und verbinden", "#b9d8cf", "pop") + ''.join(el(7 + i * 44, 77, 42, 17, m(14, 10, a) + m(62, 5.4, b, "#b9d8cf", "pop"), "background:#12443a;border-radius:2em") for i, (a, b) in enumerate((("CCS", "bis 300 kW"), ("CCS", "bis 300 kW")))))
    schild("lade_platz", 300, 300, bg("#0f7a54") + el(18, 6, 64, 64, blitz("#fff")) + m(72, 13, "Nur Elektro", "#fff", "pop") + m(86, 8, "während des Ladens", "#d5f5e6", "pop"))
    schild("lade_preis", 520, 720, bg("#0c2a24") + t(7, 4, 11, "STROMTAL", "#5dffa8", "mon") + t(7, 14, 7, "Ladepark Sunrock", "#fff", "pop") + ''.join(el(7, 25 + i * 17, 86, 14.5, f'<div class="intb" style="position:absolute;left:5%;top:14%;font-size:7.4em;color:#fff">{a}</div><div class="int" style="position:absolute;left:5%;top:56%;font-size:4.6em;color:#b9d8cf">{b}</div><div class="intb" style="position:absolute;right:5%;top:20%;font-size:11em;color:#5dffa8">{p}</div>', "background:#12443a;border-radius:2em") for i, (a, b, p) in enumerate((("Schnellladen", "Gleichstrom bis 300 kW, je kWh", "0,49 €"), ("Normalladen", "Wechselstrom 22 kW, je kWh", "0,39 €"), ("Mit Karte", "Bankkarte oder App", "ok")))) + m(79, 5.4, "100 % Strom aus Sonne und Wind", "#fff", "pop") + m(87, 4.4, "Hilfe rund um die Uhr: Ruftaste an jeder Säule", "#b9d8cf", "int"))
    # Supermarkt
    schild("verano_logo", 512, 512, bg(GRU) + '<svg viewBox="0 0 100 100" style="position:absolute;left:20%;top:8%;width:60%"><circle cx="50" cy="50" r="26" fill="#ffc93c"/>' + ''.join(f'<path d="M50 12 L55 22 H45Z" fill="#ffc93c" transform="rotate({i * 30} 50 50)"/>' for i in range(12)) + '<path d="M50 74 C28 66 30 44 34 38 C48 42 54 56 50 74Z" fill="#8fd14f"/><path d="M50 74 C72 66 70 48 66 42 C54 46 48 58 50 74Z" fill="#5fae34"/></svg>' + m(70, 19, "Verano", "#fff", "bre") + m(90, 5.4, "Dein Markt", "#cfe8b8", "pop"))
    for key, titel, bild, f in (("obst", "Obst &amp; Gemüse", "apfel", "#3f8f34"), ("back", "Backstube", "croissant", "#a85f1c"), ("kaese", "Käse &amp; Feinkost", "kaese", "#b8860b"), ("kuehl", "Kühlregal", "milch", "#1b6fa8"), ("tk", "Tiefkühl", "eis", "#3d63ad"),
                                ("getr", "Getränke", "orange", "#c75a12"), ("suess", "Süßes &amp; Snacks", "schokolade", "#8a2350"), ("vorrat", "Nudeln &amp; Konserven", "nudeln", "#7a5a1c"), ("frueh", "Frühstück", "muesli", "#c0452a"), ("haus", "Haushalt &amp; Pflege", "zitrone", "#2c7f86")):
        schild("sm_" + key, 620, 160, bg(f) + pic(bild, 1, 4, 24, 92) + t(26, 30, min(40, 330 / len(titel.replace("&amp;", "&")) * 2.05), titel, "#fff", "bre"))
    schild("sm_kassen", 512, 128, bg(GRU) + ''.join(el(i * 25, 0, 25, 100, m(6, 80, str(i + 1), "#fff", "bre")) for i in range(4)))
    plakate = (("ernte", "Frisch vom Feld", "Tomaten aus der Region", "1,99", "tomate", "#6fae3a", "#2c6b1f"), ("brot", "Ofenwarm", "Croissant, Stück", "0,89", "croissant", "#f0b35a", "#8a4a12"),
               ("beeren", "Beerenzeit", "Erdbeeren, 500 g", "2,49", "erdbeere", "#ffb3bd", "#c21f3a"), ("saft", "Volle Sonne", "Orangen, 1 kg", "1,79", "orange", "#ffd36b", "#e86a0a"))
    for key, a, b, p, bild, f1, f2 in plakate:
        schild("sp_" + key, 460, 640, bg(f"linear-gradient(170deg,{f1},{f2})") + m(5, 14, a, "#fff", "cav", "text-shadow:0 .05em .2em #0006") + pic(bild, 4, 20, 92, 56) + el(0, 78, 100, 22, t(5, 20, min(7, 58 / len(b) * 1.62), b, "#fff", "pop") + t(5, 52, 5, "Nur diese Woche", "#e2f2cf", "pop") + el(62, -38, 34, 110, m(33, 14, p, "#fff", "arc") + m(60, 5, "Euro", "#fff", "pop"), "background:#e0301e;border-radius:50%"), f"background:{GRU}"))
    schild("sm_angebot", 1000, 300, bg(GRU) + ''.join(el(2 + i * 24.5, 8, 22.5, 84, pic(b, 8, 4, 84, 54) + m(60, 8, n, "#222", "pop") + m(73, 14, p, "#e0301e", "arc"), "background:#fffdf6;border-radius:4em") for i, (n, p, b) in enumerate((("Tomaten", "1,99", "tomate"), ("Bergkäse", "2,79", "kaese"), ("Lachsfilets", "4,49", "lachs"), ("Erdbeeren", "2,49", "erdbeere")))))
    schild("kasse_schirm", 440, 330, bg("#f7f9f6") + el(0, 0, 100, 14, t(4, 18, 7, "Verano Kasse", "#fff", "pop"), f"background:{GRU}") + ''.join(t(4, 19 + i * 9, 5.4, a, "#222", "int") + t(44, 19 + i * 9, 5.4, b, "#222") for i, (a, b) in enumerate((("Fusilli N° 12", "0,99"), ("Pelati 400 g", "1,19"), ("Bergkäse", "2,79"), ("Tomaten 0,6 kg", "1,19"), ("Croissant x 2", "1,78")))) + t(4, 78, 7, "Summe", "#222") + t(30, 76, 9, "7,94 €", GRU) + ''.join(el(62 + i % 3 * 12.4, 19 + i // 3 * 19, 11, 16, m(24, 8, str((i + 1) % 10) if i < 10 else "OK", "#fff"), f"background:{GRU if i < 11 else '#e0301e'};border-radius:1.4em") for i in range(12)))
    schild("sb_schirm", 440, 330, bg(GRU) + m(10, 11, "Willkommen", "#fff", "bre") + m(27, 5.4, "Artikel scannen, um zu beginnen", "#cfe8b8", "pop") + pic("apfel", 6, 42, 26, 44) + pic("croissant", 37, 42, 26, 44) + pic("banane", 68, 42, 26, 44) + el(28, 86, 44, 11, m(20, 5.6, "Obst ohne Code", GRU, "pop"), "background:#ffc93c;border-radius:3em"))
    schild("oeffnung", 300, 400, bg("#ffffff") + m(6, 13, "Verano", GRU, "bre") + m(23, 8, "Geöffnet", "#222", "pop") + m(37, 8, "Mo bis Sa<br><b>7 bis 22 Uhr</b>", "#222", "int") + m(62, 8, "Backstube auch<br>So 8 bis 12 Uhr", "#222", "int") + m(85, 5.4, "Hunde warten bitte draußen", "#666", "int"))
    schild("pfand", 420, 560, bg("#0f6f5a") + m(5, 15, "Pfand", "#fff", "bre") + '<svg viewBox="0 0 100 100" style="position:absolute;left:18%;top:20%;width:64%"><path d="M42 8 H58 V22 C58 30 66 32 66 44 V86 Q66 92 60 92 H40 Q34 92 34 86 V44 C34 32 42 30 42 22Z" fill="#dff6ec"/><path d="M20 62 A32 32 0 0 0 80 62" fill="none" stroke="#ffc93c" stroke-width="7"/><path d="M74 50 L82 64 L88 50Z" fill="#ffc93c"/></svg>' + m(76, 7, "Flaschen und Dosen<br>bitte einzeln einlegen", "#fff", "pop"))
    # Bank
    schild("bank_logo", 512, 512, bg(NAVY) + f'<svg viewBox="0 0 100 100" style="position:absolute;left:18%;top:9%;width:64%"><circle cx="50" cy="50" r="46" fill="none" stroke="{MESS}" stroke-width="3"/><circle cx="50" cy="50" r="41" fill="none" stroke="{MESS}" stroke-width="1"/><path d="M22 74 V34 L36 52 L50 28 L64 52 L78 34 V74Z" fill="none" stroke="{MESS}" stroke-width="6" stroke-linejoin="round"/></svg>' + m(76, 12, "MERIDIAN", MESS, "dm") + m(90, 5.4, "Bankhaus seit 1887", "#e8d9b0", "bre"))
    schild("atm_schirm", 440, 340, bg("linear-gradient(170deg,#17345c,#0b1a30)") + t(5, 6, 8, "MERIDIAN", MESS, "dm") + m(20, 9, "Bitte wählen Sie", "#fff", "pop") + ''.join(el(5 + i % 2 * 47, 37 + i // 2 * 20, 43, 16, m(26, 6.6, a, NAVY, "pop"), "background:#e8d9b0;border-radius:2em") for i, a in enumerate(("Auszahlung", "Kontostand", "Einzahlung", "Karte sperren", "PIN ändern", "Abbruch"))))
    schild("atm_kopf", 440, 90, bg(NAVY) + t(4, 10, 60, "Geldautomat", MESS, "dm"))
    schild("kurse", 760, 460, bg("#0a1424") + t(3, 5, 9, "Devisen und Märkte", MESS, "dm") + t(80, 6, 7, "14:35", "#fff") + ''.join(t(4, 21 + i * 10, 6.4, a, "#fff", "int") + t(34, 21 + i * 10, 6.4, b) + t(50, 21 + i * 10, 6.4, d, "#5fe08a" if d[0] == "+" else "#ff6b5e") for i, (a, b, d) in enumerate((("EUR / USD", "1,1624", "+0,3 %"), ("EUR / CHF", "0,9381", "-0,1 %"), ("EUR / GBP", "0,8702", "+0,2 %"), ("Gold, Unze", "3.914", "+1,1 %"), ("Silber, Unze", "46,20", "+0,8 %"), ("Sunrock 30", "9.812", "-0,4 %"), ("Rohöl, Fass", "64,10", "-0,9 %"))))
           + '<svg viewBox="0 0 100 60" preserveAspectRatio="none" style="position:absolute;left:67%;top:22%;width:30%;height:66%"><path d="M0 48 L8 42 L16 45 L24 33 L32 37 L40 26 L48 30 L56 19 L64 23 L72 12 L80 17 L90 7 L100 10 V60 H0Z" fill="#c8a45c44"/><path d="M0 48 L8 42 L16 45 L24 33 L32 37 L40 26 L48 30 L56 19 L64 23 L72 12 L80 17 L90 7 L100 10" fill="none" stroke="#e8c98c" stroke-width="1.6"/></svg>')
    schild("schalter_nr", 512, 128, bg(NAVY) + ''.join(el(i * 25, 0, 25, 100, m(2, 80, str(i + 1), MESS, "dm")) for i in range(4)))
    schild("p_anlage", 460, 640, bg("linear-gradient(170deg,#1c3a63,#0b1a30)") + m(6, 14, "Werte,<br>die bleiben", "#f3e6c4", "dm") + '<svg viewBox="0 0 100 80" style="position:absolute;left:8%;top:34%;width:84%">' + ''.join(f'<path d="M{x} {y} l5 -9 h22 l5 9 z" fill="#ffe08a"/><path d="M{x} {y} h32 l-3 9 h-26 z" fill="#c8901f"/>' for x, y in ((2, 62), (34, 62), (66, 62), (18, 44), (50, 44), (34, 26))) + "</svg>" + m(80, 7, "Goldsparplan ab 25 Euro", "#fff", "pop") + m(90, 5.4, "MERIDIAN Bankhaus", MESS, "dm"))
    schild("p_haus", 460, 640, bg("linear-gradient(170deg,#e9dcc0,#b98f4f)") + m(6, 14, "Zuhause<br>beginnt hier", NAVY, "dm") + f'<svg viewBox="0 0 100 80" style="position:absolute;left:10%;top:34%;width:80%"><path d="M50 6 L94 42 H84 V76 H16 V42 H6Z" fill="{NAVY}"/><rect x="42" y="50" width="16" height="26" fill="#e8c98c"/><rect x="24" y="48" width="12" height="12" fill="#e8c98c"/><rect x="64" y="48" width="12" height="12" fill="#e8c98c"/></svg>' + m(80, 7, "Baukredit in 48 Stunden", NAVY, "pop") + m(90, 5.4, "MERIDIAN Bankhaus", NAVY, "dm"))
    schild("schein_50", 300, 156, bg("linear-gradient(100deg,#e8a15a,#f6d6a8 45%,#d98338)") + t(5, 6, 30, "50", "#7a3a0c", "dm") + t(70, 60, 30, "50", "#7a3a0c", "dm") + f'<svg viewBox="0 0 100 52" style="position:absolute;inset:0;opacity:.55">' + ''.join(f'<circle cx="56" cy="26" r="{4 + i * 3}" fill="none" stroke="#9a4d14" stroke-width=".5"/>' for i in range(8)) + '<path d="M44 40 V22 a12 12 0 0 1 24 0 V40Z" fill="#a8581c"/></svg>' + t(5, 78, 9, "SUNROCK", "#7a3a0c", "intb"))
    schild("schein_100", 300, 156, bg("linear-gradient(100deg,#6fb07a,#cfe8cc 45%,#4f8f5c)") + t(5, 6, 30, "100", "#17431f", "dm") + t(62, 60, 30, "100", "#17431f", "dm") + f'<svg viewBox="0 0 100 52" style="position:absolute;inset:0;opacity:.55">' + ''.join(f'<circle cx="54" cy="26" r="{4 + i * 3}" fill="none" stroke="#205a2c" stroke-width=".5"/>' for i in range(8)) + '<path d="M42 40 V20 L54 10 L66 20 V40Z" fill="#2f7a3f"/></svg>' + t(5, 78, 9, "SUNROCK", "#17431f", "intb"))
    schild("tresor_schild", 420, 160, bg("#b9bcc0") + m(16, 26, "TRESORRAUM", "#1a1c1f", "osw") + m(58, 15, "Zutritt nur in Begleitung", "#a3161a", "pop"))
    schild("kamera", 240, 300, bg("#ffd21f") + '<svg viewBox="0 0 100 100" style="position:absolute;left:12%;top:8%;width:76%"><path d="M14 34 L70 20 L78 46 L24 62Z" fill="#111"/><circle cx="76" cy="34" r="9" fill="#111"/><path d="M40 60 V80 H20" stroke="#111" stroke-width="7" fill="none"/></svg>' + m(76, 11, "Video-<br>überwachung", "#111", "pop"))
    schild("monitor", 440, 280, bg("#dfe6ee") + el(0, 0, 100, 11, t(3, 14, 6, "Meridian Konto", "#fff", "pop"), f"background:{NAVY}") + el(2, 15, 22, 80, ''.join(el(8, 6 + i * 15, 84, 10, "", "background:#c2cedb;border-radius:1em") for i in range(6)), "background:#fff") + el(26, 15, 72, 80, ''.join(el(3, 5 + i * 11, 40 + i * 13 % 26, 6, "", "background:#c2cedb;border-radius:.6em") + el(80, 5 + i * 11, 16, 6, "", f"background:{'#5fb37a' if i % 3 else '#d9786e'};border-radius:.6em") for i in range(8)), "background:#fff"))
    schild("notausgang", 300, 150, bg("#0b8a4a") + '<svg viewBox="0 0 100 50" style="position:absolute;inset:0"><rect x="58" y="7" width="22" height="36" fill="#fff"/><circle cx="38" cy="11" r="4.4" fill="#fff"/><path d="M36 17 L46 20 L52 27 M37 18 L34 30 L42 36 L40 44 M34 30 L26 38 L18 38 M37 19 L27 21 L23 28" stroke="#fff" stroke-width="4.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/><path d="M86 25 l8 0 m-4 -4 l4 4 l-4 4" stroke="#fff" stroke-width="2.6" fill="none"/></svg>')
    schild("wc", 200, 200, bg("#2b3a42") + '<svg viewBox="0 0 100 100" style="position:absolute;inset:8%"><g fill="#fff"><circle cx="28" cy="18" r="8"/><path d="M16 30 H40 V58 H35 V88 H21 V58 H16Z"/><circle cx="72" cy="18" r="8"/><path d="M64 30 H80 L90 64 H79 V88 H65 V64 H54Z"/></g><path d="M50 12 V88" stroke="#fff" stroke-width="2"/></svg>')


def packen(teile, rand):
    """Setzt Rechtecke reihenweise auf die Seite."""
    x = y = rand
    zeile = 0
    for p in sorted(teile, key=lambda p: (-p["h"], -p["w"])):
        if x + p["w"] + rand > SEITE:
            x, y, zeile = rand, y + zeile + 2 * rand, 0
        p["x"], p["y"] = x, y
        x += p["w"] + 2 * rand
        zeile = max(zeile, p["h"])
    unten = y + zeile + rand
    print("belegt bis", unten)
    assert unten <= SEITE, "Seite voll"


# Läuft in der Seite: Schrift verkleinern, bis sie in ihr Feld passt und keine andere Schrift desselben Feldes berührt.
PASSEN = """()=>{for(const box of document.body.children){if(box.tagName!='DIV')continue;
const T=[...box.querySelectorAll('div')].filter(d=>[...d.childNodes].some(n=>n.nodeType==3&&n.data.trim()));
const R=d=>{const r=document.createRange();r.selectNodeContents(d);return r.getBoundingClientRect()};
const klein=(d,f)=>{d.style.fontSize=parseFloat(getComputedStyle(d).fontSize)*f+'px'};
const treffer=(a,b)=>Math.min(a.right,b.right)-Math.max(a.left,b.left)>1&&Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top)>Math.min(a.height,b.height)*.12;
for(const d of T){d.classList.add('txt');const w=box.getBoundingClientRect();let e=d.parentElement;while(e!==box&&!/background/.test(e.getAttribute('style')||''))e=e.parentElement;const p=e.getBoundingClientRect();
const m=Math.min(p.width,w.width)*.02;for(let i=0;i<30;i++){const r=R(d);if(r.left>=Math.max(p.left,w.left)+m-1&&r.right<=Math.min(p.right,w.right)-m+1)break;klein(d,.95)}}
for(let i=0;i<16;i++){let neu=false;for(const a of T)for(const b of T)if(a!==b&&!a.contains(b)&&!b.contains(a)&&treffer(R(a),R(b))){const x=parseFloat(getComputedStyle(a).fontSize)>=parseFloat(getComputedStyle(b).fontSize)?a:b;klein(x,.94);neu=true}if(!neu)break}}}"""


def zuschneiden(frei, tmp):
    """Freisteller auf ihren Inhalt beschneiden und etwas kräftiger färben."""
    B = {}
    for f in glob.glob(frei + "/*.png"):
        im = Image.open(f).convert("RGBA")
        im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox())
        a = im.getchannel("A")
        im = ImageEnhance.Color(ImageEnhance.Brightness(im.convert("RGB")).enhance(1.22)).enhance(1.18)
        im.putalpha(a)
        ziel = os.path.join(tmp, os.path.basename(f))
        im.save(ziel)
        B[os.path.basename(f)[:-4]] = "file://" + os.path.abspath(ziel)
    return B


def main(frei, fonts, ziel):
    B = zuschneiden(frei, tempfile.mkdtemp())
    css = ""
    for k, (n, g) in F.items():
        f = glob.glob(f"{fonts}/fontsource-{n}-*/package/files/{n}-latin-{g}-normal.woff2")
        assert f, n
        css += f"@font-face{{font-family:{k};src:url(data:font/woff2;base64,{base64.b64encode(open(f[0], 'rb').read()).decode()})}}.{k}{{font-family:{k}}}"
    for i, (k, f) in enumerate(FARBEN.items()):
        W.append(dict(key="f:" + k, w=56, h=56, farbe=f))
    schilder(B)
    aus = {}
    for name, teile in (("ware", W), ("schild", S)):
        packen(teile, 6)
        html = ""
        for p in teile:
            inhalt = f'<div style="position:absolute;inset:0;background:{p["farbe"]}"></div>' if "farbe" in p else p.get("html") or paket(p, B)
            html += f'<div style="position:absolute;left:{p["x"]}px;top:{p["y"]}px;width:{p["w"]}px;height:{p["h"]}px;overflow:hidden;font-size:{min(p["w"], p["h"]) / 100}px">{inhalt}</div>'
            aus[p["key"]] = [name, p["x"], p["y"], p["w"], p["h"]]
        seite = os.path.join(ziel, name + ".html")
        open(seite, "w").write(f'<meta charset="utf-8"><style>{css}*{{box-sizing:border-box}}body{{margin:0;background:#888;width:{SEITE}px;height:{SEITE}px;position:relative;font-size:1px}}.txt{{z-index:3}}</style>{html}')
        js = f"""const{{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:{SEITE},height:{SEITE}}}}});
await p.goto('file://{os.path.abspath(seite)}');await p.evaluate(()=>document.fonts.ready);await p.evaluate({PASSEN});await p.screenshot({{path:'{os.path.abspath(ziel)}/{name}.jpg',type:'jpeg',quality:93}});await b.close()}})()"""
        subprocess.run(["node", "-e", js], check=True)
        os.remove(seite)
    json.dump(aus, open(os.path.join(HIER, "..", "blender", "etiketten.json"), "w"), separators=(",", ":"))


if __name__ == "__main__":
    main(*sys.argv[1:4])
