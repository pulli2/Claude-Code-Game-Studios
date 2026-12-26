"""Gemeinsamer Baukasten für Bank, Supermarkt, Tankstelle und Ladepark: Ausschnitte der Bildtafeln, Schilder, Menschen, Außenmöbel.

Baut auf `../../stadt-blaulicht/blender` auf. Koordinaten: x entlang der Straße, y vom Gehweg nach hinten, z hoch; Ursprung = Mitte des
Grundstücks. Möbel: Blick und Bedienseite nach -y. Bildtafeln: assets/bilder/gewerbe/ware.jpg und schild.jpg (tools/etiketten.py).
"""
import json
import os
import sys

GEWERBE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(GEWERBE, "..", "..", "stadt-blaulicht", "blender"))
from klinikteile import *  # noqa: E402,F401,F403
from krankenhaus import boden, kuebel_gross, sessel  # noqa: E402,F401
from leben import aktenstapel, aushang, blumenkuebel, fahrrad, flasche, garderobe, geher, notizen, person, rucksack, snackautomat, teppich, wimpel, zeitschriften  # noqa: E402,F401
from polizei import container, fahrradbuegel, kamera, lampe_aussenwand, sitzbank, zwei  # noqa: E402,F401

SEITE = 4096.0
ETIKETT = json.load(open(os.path.join(GEWERBE, "etiketten.json")))


def uv(key, rand=2):
    """(u0, v0, u1, v1) eines Ausschnitts; rand schützt vor Farben des Nachbarn."""
    _, x, y, w, h = ETIKETT[key]
    return (x + rand) / SEITE, 1 - (y + h - rand) / SEITE, (x + w - rand) / SEITE, 1 - (y + rand) / SEITE


def teil_uv(key, a0, b0, a1, b1):
    """Teilstück eines Ausschnitts in Anteilen von links und unten."""
    u0, v0, u1, v1 = uv(key)
    return u0 + (u1 - u0) * a0, v0 + (v1 - v0) * b0, u0 + (u1 - u0) * a1, v0 + (v1 - v0) * b1


def aufdruck(q, key, x0, z0, x1, z1, y, mat=None, ruv=None):
    """Bild in der xz-Ebene, lesbar von -y."""
    blatt(q, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], (0, -1, 0), ruv or uv(key), mat or ETIKETT[key][0])
    return q


def liegend(q, key, x0, y0, x1, y1, z, mat=None):
    """Bild in der xy-Ebene, lesbar von oben mit Blick nach +y."""
    blatt(q, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (0, 0, 1), uv(key), mat or ETIKETT[key][0])
    return q


def tafel(H, T, key, w, h=None, rahmen="gestell_schwarz", dick=.03, br=.02, licht=False, zone="schilder"):
    """Schild oder Bildschirm mit Rahmen; Mitte bei T, Rückseite an der Wand."""
    _, _, _, a, c = ETIKETT[key]
    h = h or w * c / a
    q = Netz().rbox((0, -dick / 2, 0), (w + 2 * br, dick, h + 2 * br), rahmen, min(.006, dick * .3), 1)
    aufdruck(q, key, -w / 2, -h / 2, w / 2, h / 2, -dick - .0012, "schild_licht" if licht else None)
    H.z(zone).add(q, T)


def aufsteller(H, x, y, key, rz=0.0, w=.60):
    """Klappaufsteller vor der Tür mit Plakat auf beiden Seiten."""
    h = w * ETIKETT[key][4] / ETIKETT[key][3]
    def netz():
        q = Netz()
        for e in (0, math.pi):
            p = Netz().rbox((0, 0, h / 2 + .10), (w + .07, .025, h + .10), "alu_hell", .006, 1)
            aufdruck(p, key, -w / 2, .10, w / 2, h + .10, -.0135)
            for x_ in (-w / 2, w / 2):
                p.rbox((x_, 0, .03), (.03, .03, .06), "gummi", .004, 1)
            q.add(p, at(0, 0, 0, e) @ at(0, -.21, 0, 0, -.17))
        return q
    H.viel("aufsteller_" + key, netz, at(x, y, 0, rz))
    H.wand(x - w / 2, y - .25, 0, x + w / 2, y + .25, h)


def innen(H, p0, p1, h, ma, mi, loecher=(), t=.2, z0=0.0, **kw):
    return mauer(H, "bau_innen", p0, p1, z0, h, t, ma, mi, loecher, **kw)


def pendel(H, x, y, z, decke, mat="platte_nacht", r=.18, e=.9, reich=5.0, warm=True):
    """Pendelleuchte mit Metallschirm."""
    def netz():
        q = Netz().revolve([(.02, .30), (.05, .29), (r * .95, .04), (r, 0), (r - .012, 0), (.05, .25), (.02, .26)], mat, 32, "z")
        return q.revolve([(.0005, -.02), (.045, .01), (.05, .06), (.03, .12), (.0005, .14)], "leuchte_aussen", 18, "z")
    H.viel(f"pendel_{mat}_{round(r * 100)}", netz, at(x, y, z))
    H.z("pendel").tube([(x, y, z + .30), (x, y, decke)], .004, "gestell_schwarz", 6).revolve([(.0005, 0), (.05, 0), (.05, .02)], "gestell_schwarz", 16, "z", (x, y, decke - .02))
    H.lampe(x, y, z - .05, e, reich)


class Bau(Bau):  # noqa: F811
    """Wie im Baukasten der Einsatzgebäude; Zahlen aus numpy werden für die JSON-Datei umgewandelt."""

    def lampe(self, x, y, z, e=1.0, r=9.0, **o):
        super().lampe(float(x), float(y), float(z), e, r, **o)

    def ding(self, n, x, y, z=0, deg=0, **o):
        super().ding(n, float(x), float(y), float(z), float(deg), **o)
