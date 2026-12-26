"""Obergeschosse der Altbaustraße ab dem 2. OG (Kino: ab dem 1. OG): Wohnungen, Praxen, Büros, Ateliers.

Aufruf: python stockwerke.py <zielordner> [haus,haus…]   schreibt je Haus <haus>.glb und <haus>.json.
Die Häuser selbst (Fassade, Fenster, Treppen, Decken) kommen aus strasse.py; hier entstehen Wände, Türen,
Böden, Vorhänge und Einrichtung. Die Grundrisse stehen in stock_*.py, eine Funktion je Etage.

Grundriss-Koordinaten einer Etage: u = Meter ab der Brandwand Richtung Treppenhaus, y = Meter ab der Straßenfront.
So gelten Grundrisse unabhängig davon, auf welcher Seite das Treppenhaus liegt.
Wandseiten eines Raumes: S Straße, N Hof, B Brandwand (kleines u), F Flurseite (großes u).
"""
import importlib
import json
import math
import os
import sys

import bpy
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import house as h  # noqa: E402
import kita as ki  # noqa: E402
import laeden as la  # noqa: E402
import moebel as mo  # noqa: E402
import schule as sc  # noqa: E402
import strasse as st  # noqa: E402
from kit import *  # noqa: E402,F403

T, Y1, t, e = st.T, st.D - st.T, st.t, .008
HALF = math.pi / 2
piece = h.piece

GRUPPEN = ("stock_a", "stock_b", "stock_c", "stock_d", "stock_e")  # Module mit PLAN = {(haus, geschoss): funktion}


class Ort(la.Ort):
    """Wie laeden.Ort (x nach rechts, wenn man davorsteht; y in die Wand; Front -y), liefert aber Objektnamen."""

    def move(self, me, x, y, z, how, rot=0.0):
        return self.H.put(me, *self.at(x, y, z), self.rot + rot, move=how).name

    def neu(self, x=0, y=0, z=0, rot=0.0):
        return Ort(self.H, *self.at(x, y, z), self.rot + rot)

    def geraet(self, art, teil=None, x=0, y=0, z=0, **k):
        """Funktion für src/stockwerke.gd: art = wasser, dusche, spuelung, tv, herd, klang …; teil = Name aus move()."""
        self.H.geraete.append(dict(art=art, teil=teil, x=round(self.at(x, y, z)[0], 4), y=round(self.at(x, y, z)[1], 4), z=round(self.at(x, y, z)[2], 4), deg=round(math.degrees(self.rot), 1), **k))


class Raum:
    def __init__(self, E, name, r, **k):
        self.E, self.name, self.r, self.k = E, name, r, k     # r = (u0, y0, u1, y1)

    @property
    def box(self):
        a, c = sorted((self.E.x(self.r[0]), self.E.x(self.r[2])))
        return a, self.r[1], c, self.r[3]

    def an(self, seite, pos, ab=0.0, z=0.0):
        """Ort an einer Wand: pos = u (S, N) oder y (B, F), ab = Abstand von der Wand."""
        E, (u0, y0, u1, y1) = self.E, self.r
        x, y = {"S": (E.x(pos), y0 + e), "N": (E.x(pos), y1 - e), "B": (E.x(u0 + e), pos), "F": (E.x(u1 - e), pos)}[seite]
        o = Ort(E.H, x, y, E.z + E.fb + z, E.rot(seite))
        return o.neu(0, -ab) if ab else o

    def frei(self, u, y, blick="S", z=0.0):
        """Ort mitten im Raum. blick: Seite, zu der die Front zeigt, oder Grad (0 = Straße, 90 = Flurseite, -90 = Brandwand)."""
        E = self.E
        if isinstance(blick, str):
            r = E.rot({"S": "N", "N": "S", "F": "B", "B": "F"}[blick])
        else:
            r = math.radians(blick) * E.s
        return Ort(E.H, E.x(u), y, E.z + E.fb + z, r)

    def lampe(self, modell=None, u=None, y=None, energie=1.2, reichweite=6.0, tief=.8):
        """Lampe an der Decke; tief = Abstand des Lichts unter der Decke. Schaltbar über den Schalter an der Tür.
        Ohne Modell: Hängelampe, in Räumen unter 2,95 m eine flache Deckenleuchte ("decke")."""
        if modell is None:
            modell = "modern_ceiling_lamp_01" if self.E.hoehe >= 2.95 else "decke"
        if modell == "decke":
            tief = .28
        u0, y0, u1, y1 = self.r
        u, y = (u0 + u1) / 2 if u is None else u, (y0 + y1) / 2 if y is None else y
        self.E.H.lamps.append([modell, round(self.E.x(u), 3), round(y, 3), round(self.E.zt, 3), energie, reichweite, tief, self.name])

    def teppich(self, u0, y0, u1, y1, stoff="teppich"):
        a, c = sorted((self.E.x(u0), self.E.x(u1)))
        self.E.H.rugs.append([a, y0, c, y1, stoff, round(self.E.z + self.E.fb, 4)])

    def bild(self, seite, pos, z, n, w, hh, holz=True):
        """Bild aus assets/bilder (z. B. gemaelde_1 … 20, foto_0 … 3), z = Bildmitte über dem Boden."""
        self.an(seite, pos).p("bild:" + n, 0, 0, z, w=w, h=hh, **(dict(holz=1) if holz else {}))


class Etage:
    """Eine Etage. Ablauf: Räume mit raum(), Zwischenwände mit wand(), dann Möbel; fertig() baut Wände und Leisten."""
    fb = .006                                                 # Bodenbelag über der Rohdecke

    def __init__(self, S, k):
        self.S, self.k, self.haus = S, k, S["name"]
        F = S["F"]
        self.z, self.zt = F[k], (F[k + 1] - st.SLAB if k + 1 < len(F) else S["top"] - .25)
        self.hoehe = self.zt - self.z
        self.H = H = st.Bau(dict(S, name=f"{S['name']}_{k}"))
        H.P = P = st.layout(S)
        H.props, H.lamps, H.rugs, H.fruit, H.lights, H.geraete = [], [], [], [], [], []
        self.X0, self.X1 = T - .1, S["W"] - T + .1
        self.kino, self.rechts = bool(P.get("kino")), P.get("right", True)
        self.s = 1 if self.rechts else -1
        if self.kino:
            self.U = self.X1 - self.X0
        else:
            self.U = P["shop"][2] - P["shop"][0]              # Breite von der Brandwand bis zur Treppenhauswand
            self.K0, self.K1 = self.U + t, self.X1 - self.X0  # Kammer vor dem Treppenhaus, y bis 5,86
            self.breit = P["wide"]
            self.hof = (P["bed"][2] - P["bed"][0]) if P["wide"] else self.U   # hier endet das Zimmer mit dem großen Hoffenster
        self.raeume, self.waende, self.oeffnungen, self.b = {}, [], [], MeshBuilder()
        self.fenster = self._fenster()

    # ---- Lage ---------------------------------------------------------------------------------------------------------
    def x(self, u):
        return self.X0 + u if self.rechts else self.X1 - u

    def u(self, x):
        return x - self.X0 if self.rechts else self.X1 - x

    def rot(self, seite):
        w = {"N": "N", "S": "S", "B": "W" if self.rechts else "O", "F": "O" if self.rechts else "W"}[seite]
        return dict(N=0.0, S=math.pi, W=HALF, O=-HALF)[w]

    def _fenster(self):
        """Fenster der Etage: dict(seite, u, w, z0, z1 über Boden, form, tuer, art)."""
        S, k, out = self.S, self.k, []
        for kk, _, x, z, q in st.upper_openings(S):
            if kk == k:
                out.append(dict(seite="S", x=x, u=self.u(x), w=q["w"], z0=z - self.z, z1=z - self.z + q["h"], art=q.get("t", "std"), tuer=q.get("s", 1) < .1, rise=q.get("rise", q["w"] / 2) if q.get("t") == "arch" else 0))
        er = S.get("erker")
        if er and k in er["k"]:
            out.append(dict(seite="S", x=er["x"], u=self.u(er["x"]), w=2.0, z0=.02, z1=st.erker_h(S, k), art="erker", tuer=True, rise=0))
        for x, z, w, hh in st.rear_windows(S, self.H.P):
            if self.z < z < self.zt and (self.kino or not self.H.P["hall"][0] < x < self.H.P["hall"][2]):
                out.append(dict(seite="N", x=x, u=self.u(x), w=w, z0=z - self.z, z1=z - self.z + hh, art="hof", tuer=False, rise=0))
        return out

    # ---- Räume und Wände ----------------------------------------------------------------------------------------------
    def raum(self, name, u0, y0, u1, y1, wand="wand_innen", boden="parkett", kachel=None, stuck=.10, sockel=True, paneel=None, paneelfarbe="lack_weiss",
             vorhang="schal", stoff="vorhang_b", gardine=False, schalter=None, waende=None, heizung=True):
        """Raum von Wandfläche zu Wandfläche. wand: Material, waende: Abweichungen je Seite {'S': …}.
        kachel = (Material, Höhe) Fliesenspiegel. vorhang: 'schal' (beweglich), 'gardine' (fest mit Store), 'rollo' (beweglich) oder None.
        schalter = (seite, pos) falls die Automatik neben der Tür nicht passt."""
        R = Raum(self, name, (u0, y0, u1, y1), wand=wand, boden=boden, kachel=kachel, stuck=stuck, sockel=sockel, paneel=paneel, pf=paneelfarbe,
                 vorhang=vorhang, stoff=stoff, gardine=gardine, schalter=schalter, waende=waende or {}, heizung=heizung)
        self.raeume[name] = R
        return R

    def wand(self, achse, bei, von, bis, *tueren):
        """Zwischenwand, 14 cm dick. achse 'u': steht bei u = bei … bei+0,14 und läuft über y von … bis; achse 'y' entsprechend.
        tueren: Ergebnisse von tuer()."""
        self.waende.append((achse, bei, von, bis, tueren))
        for d in tueren:
            self.oeffnungen.append(dict(achse=achse, bei=bei, **d))

    @staticmethod
    def tuer(pos, nach="+", band="-", art="tuer", mat="lack_weiss", w=.9, hh=2.1):
        """Tür mit Mitte bei pos. nach: Seite, zu der sie aufgeht (+ = großes u bzw. y); band: Seite des Türbands.
        art: 'tuer', 'glas' (Lichtausschnitt), 'wohnung' (Eingangstür), 'durchgang' (nur Zarge, w und hh frei)."""
        return dict(pos=pos, nach=nach, band=band, art=art, mat=mat, w=w, hh=hh)

    def huelle(self, eingang=None, kammer=None):
        """Wand zum Treppenhaus mit Wohnungstür bei y = 6,6 und, wenn gewünscht, Tür zur Kammer (y-Position)."""
        E = [eingang or self.tuer(6.6, "-", "-", "wohnung", "eiche_dunkel")]
        if kammer:
            E.insert(0, kammer if isinstance(kammer, dict) else self.tuer(kammer, "+", "-"))
        self.wand("u", self.U, T, Y1, *E)
        self.wand("y", 5.86, self.K0, self.K1)

    def _tuer(self, achse, bei, d):
        H, z = self.H, self.z
        plus = lambda s: (s == "+") == (achse == "y" or self.rechts)     # Richtung quer zur Wand in Hauskoordinaten
        laengs = lambda s: (s == "+") == (achse == "u" or self.rechts)
        w, hh = d["w"], d["hh"]
        if achse == "y":
            x, lo = self.x(d["pos"]), bei
            if not laengs(d["band"]):
                o, deg = Ort(H, x, lo, z, 0), 88 if plus(d["nach"]) else -88
            else:
                o, deg = Ort(H, x, lo + t, z, math.pi), -88 if plus(d["nach"]) else 88
        else:
            lo = min(self.x(bei), self.x(bei + t))
            if not laengs(d["band"]):
                o, deg = Ort(H, lo + t, d["pos"], z, HALF), -88 if plus(d["nach"]) else 88
            else:
                o, deg = Ort(H, lo, d["pos"], z, -HALF), 88 if plus(d["nach"]) else -88
        o.fix(piece(f"zarge_{w}x{hh}", lambda: h.door_frame(w, hh, t), .003))
        sill = lambda: self._quader(-w / 2 + .03, 0, 0, w / 2 - .03, t, .009, "eiche_dunkel")
        o.fix(piece(f"schwelle_{w}", sill, .002))
        if d["art"] == "durchgang":
            return
        art, m, L = d["art"], d["mat"], w - .08
        lay, gl = {"glas": ((.36,), 1), "wohnung": ((.16, .42, .74), 0)}.get(art, ((.18, .46, .78), 0))
        o.move(piece(f"innentuer_{art}_{m}_{L:.2f}", lambda: panel_door(L, hh - .05, m, lay, glazed=gl), .003), -L / 2, .07, .012, ("dreh", deg))

    @staticmethod
    def _quader(x0, y0, z0, x1, y1, z1, m):
        b = MeshBuilder()
        b.box(x0, y0, z0, x1, y1, z1, m)
        return b

    # ---- Ausbau -------------------------------------------------------------------------------------------------------
    def _loecher(self, R, seite):
        """Öffnungen einer Raumseite in Hauskoordinaten: (Türen [(a, c, z)], Fenster [dict])."""
        u0, y0, u1, y1 = R.r
        T_, F_ = [], []
        for d in self.oeffnungen:
            lage = d["bei"] + t / 2
            if (d["achse"] == "y") != (seite in "SN"):
                continue
            kante = {"S": y0, "N": y1, "B": u0, "F": u1}[seite]
            lo, hi = (u0, u1) if seite in "SN" else (y0, y1)
            if abs(lage - kante) < .16 and lo - .01 < d["pos"] < hi + .01:
                a, c = d["pos"] - d["w"] / 2, d["pos"] + d["w"] / 2
                if seite in "SN":
                    a, c = sorted((self.x(a), self.x(c)))
                T_.append((a, c, d["hh"], d))
        if (seite == "S" and y0 < T + .02) or (seite == "N" and y1 > Y1 - .02):
            F_ = [f for f in self.fenster if f["seite"] == seite and u0 < f["u"] < u1]
        return sorted(T_, key=lambda q: q[0]), F_

    def _flaeche(self, R, seite, m, z0, z1, d0=0.0, d1=e):
        """Farb- oder Fliesenschicht vor einer Wand, mit Aussparungen für Türen und Fenster; z über dem Boden."""
        x0, y0, x1, y1 = R.box
        tueren, fenster = self._loecher(R, seite)
        a, c = (x0, x1) if seite in "SN" else (y0, y1)
        notch = [(max(q[0], a + .002), min(q[1], c - .002), self.z + min(q[2], z1)) for q in tueren if q[2] > z0]
        holes = []
        for f in fenster:
            lo, hi, zl, zh = f["x"] - f["w"] / 2, f["x"] + f["w"] / 2, f["z0"], f["z1"]
            if zl >= z1 or zh <= z0:
                continue
            if zl <= z0 + .03 or zh >= z1:                     # reicht über den Rand der Schicht
                if zl <= z0 + .03:
                    notch.append((lo, hi, self.z + min(zh, z1)))
                    continue
                holes.append(rect(lo, self.z + zl, hi, self.z + z1 - .002))
            elif f["rise"]:
                holes.append(st.arch(f["x"], self.z + zl, f["w"], zh - zl, f["rise"]))
            else:
                holes.append(rect(lo, self.z + zl, hi, self.z + zh))
        lage = {"S": lambda u, v, d: (u, y0 + d, v), "N": lambda u, v, d: (u, y1 - d, v)}
        wx = self.x(R.r[0] if seite == "B" else R.r[2])
        inn = 1 if wx < (x0 + x1) / 2 else -1
        to = lage.get(seite) or (lambda u, v, d: (wx + inn * d, u, v))
        zb, zc = self.z + z0, self.z + z1
        stuecke, p, lo = [], [(a, zb)], a                      # durchgehende Öffnungen teilen die Fläche
        for q0, q1, zz in sorted(notch):
            if zz >= zc - .004:
                stuecke.append((lo, q0, p + [(q0, zb), (q0, zc), (lo, zc)]))
                p, lo = [(q1, zb)], q1
            else:
                p += [(q0, zb), (q0, zz), (q1, zz), (q1, zb)]
        stuecke.append((lo, c, p + [(c, zb), (c, zc), (lo, zc)]))
        for lo, hi, p in stuecke:
            if hi - lo > .004:
                self.b.prism(p, [l for l in holes if lo < l[0][0] < hi], d1, d0, to, m)

    def fertig(self):
        H, b, z = self.H, self.b, self.z
        for achse, bei, von, bis, tueren in self.waende:
            hs = sorted((d["pos"] - d["w"] / 2, d["pos"] + d["w"] / 2, z + d["hh"]) for d in tueren)
            if achse == "u":
                x0, x1 = sorted((self.x(bei), self.x(bei + t)))
                b.prism(notched(von, z, bis, self.zt, hs), [], x0, x1, side(), "wand_treppe" if bei == getattr(self, "U", -1) else "wand_innen")
            else:
                x0, x1 = sorted((self.x(von), self.x(bis)))
                hs = sorted((*sorted((self.x(a), self.x(c))), zz) for a, c, zz in hs)
                b.prism(notched(x0, z, x1, self.zt, hs), [], -bei, -bei - t, front(), "wand_innen")
            for d in tueren:
                self._tuer(achse, bei, d)
        if not self.kino:                                     # Treppenhausseite des Podests
            P = H.P["hall"]
            b.box(P[0], 6.0, z, P[2], 6.0 + e, self.zt, "wand_treppe")
        leisten = MeshBuilder()
        for R in self.raeume.values():
            self._ausbau(R, leisten)
        H.w(to_mesh(b, "kern"))
        H.z(to_mesh(leisten, "leisten", 0))
        for R in self.raeume.values():
            self._schalter(R)
        H.finish()
        return H

    def _ausbau(self, R, leisten):
        b, k, z = self.b, R.k, self.z
        x0, y0, x1, y1 = R.box
        b.box(x0, y0, z - .002, x1, y1, z + self.fb, k["boden"])
        gaps, zf = [], self.fb
        for s in "SNBF":
            m = k["waende"].get(s, k["wand"])
            if k["kachel"]:
                self._flaeche(R, s, k["kachel"][0], zf, k["kachel"][1], 0, .014)
                self._flaeche(R, s, m, k["kachel"][1], self.hoehe)
            else:
                self._flaeche(R, s, m, zf, self.hoehe)
            tueren, fenster = self._loecher(R, s)
            w = dict(S="S", N="N", B="W" if self.rechts else "O", F="O" if self.rechts else "W")[s]
            gaps += [(w, q[0] - .10, q[1] + .10) for q in tueren]
            gaps += [(w, f["x"] - f["w"] / 2 - .02, f["x"] + f["w"] / 2 + .02) for f in fenster if f["tuer"]]
            for f in fenster:
                self._fensterbau(R, s, f)
        h.room_trim(leisten, x0 + e, y0 + e, x1 - e, y1 - e, z + zf, self.hoehe - zf, gaps, max(k["stuck"], .02) if k["stuck"] else .02, bool(k["sockel"]) and not k["kachel"], k["paneel"], k["pf"])

    def _fensterbau(self, R, s, f):
        """Fensterbank, Heizkörper, Vorhänge und Tageslicht eines Fensters."""
        k, o = R.k, R.an(s, f["u"])
        w, z0, z1 = f["w"], f["z0"] - self.fb, f["z1"] - self.fb
        nx, ny = 0, 1 if s == "S" else -1
        self.H.licht.append([round(f["x"], 3), round(R.r[1] if s == "S" else R.r[3], 3), round(self.z + f["z0"], 3), w, round(z1 - z0, 3), nx, ny, R.name])
        if f["art"] == "erker":
            return
        if not f["tuer"]:
            bank = lambda: self._quader(-w / 2 - .06, -.055, -.03, w / 2 + .06, .22 if s == "S" else .16, .0, "lack_weiss")
            o.fix(piece(f"fensterbank_{s}_{w}", bank, .004), 0, 0, z0 + .002, solid=False)
            if k["heizung"] and z0 > .62 and w > .85:
                o.fix(piece(f"heizkoerper_{w:.1f}", lambda: radiator(max(.6, round((w - .1) / .1) * .1), .55), 0), 0, -.012)
        art, m = k["vorhang"], k["stoff"]
        oben = min(z1 + .12, self.hoehe - k["stuck"] - .10)
        if not art:
            return
        ab = -.20 if k["heizung"] and z0 > .62 else -.11
        if art == "gardine":
            hh = oben - .02
            o.fix(piece(f"gardine_{m}_{w}_{hh:.2f}_{f['tuer']}", lambda: curtain_set(w, hh, m, 2, not f["tuer"]), 0), 0, ab, oben, solid=False)
        elif art == "rollo":
            hh = oben - z0 + .02
            def tuch():
                b = MeshBuilder()
                b.box(-w / 2 - .05, -.002, -hh, w / 2 + .05, .002, -.03, m)
                b.box(-w / 2 - .05, -.007, -hh - .012, w / 2 + .05, .007, -hh + .012, "eiche")
                return b
            def kasten():
                b = MeshBuilder()
                b.tube([(-w / 2 - .06, 0, 0), (w / 2 + .06, 0, 0)], .026, m, 14)
                for q in (-1, 1):
                    b.box(q * (w / 2 + .07) - .008, -.03, -.035, q * (w / 2 + .07) + .008, .06, .03, "lack_weiss")
                return b
            o.fix(piece(f"rollokasten_{m}_{w}", kasten, 0), 0, -.06, oben, solid=False)
            o.move(piece(f"rollo_{m}_{w}_{hh:.2f}", tuch, 0), 0, -.06, oben, ("rollo", 14))
        else:
            X = w / 2 + .20
            seiten = []                                       # Schal weglassen, wo keine Wand neben dem Fenster ist
            for q in (-1, 1):
                p = self.u(o.at(q * (X + .1), 0, 0)[0])
                if R.r[0] + .02 < p < R.r[2] - .02:
                    seiten.append(q)
            hh, full = oben - .035, (X + .01) / .34
            o.fix(piece(f"stange_{X:.2f}", lambda: _stange(X), 0), 0, ab, oben, solid=False)
            for q in seiten:
                me = piece(f"schal_{m}_{hh:.2f}_{'l' if q < 0 else 'r'}", lambda: ki._schal(hh, m, 5 + (q > 0) * 3, q), 0)
                o.move(me, q * X, ab, oben - .018, ("vorhang", round(full * 100)))
            if k["gardine"]:
                o.fix(piece(f"store_{w}_{hh:.2f}", lambda: _store(w, z1 - z0 + .1 if not f["tuer"] else hh), 0), 0, ab + .065, oben - .02, solid=False)

    def _schalter(self, R):
        if not any(q[7] == R.name for q in self.H.lamps):
            return
        if R.k["schalter"]:
            o = R.an(*R.k["schalter"])
        else:
            o = None
            for s in "FSNB":
                for a, c, hh, d in self._loecher(R, s)[0]:
                    lo, hi = (R.r[0], R.r[2]) if s in "SN" else (R.r[1], R.r[3])
                    q = 1 if d["band"] == "-" else -1
                    for p in (d["pos"] + q * (d["w"] / 2 + .17), d["pos"] - q * (d["w"] / 2 + .17)):
                        if o is None and lo + .08 < p < hi - .08:
                            o = R.an(s, p)
            if o is None:
                print("  ohne Schalter:", self.haus, self.k, R.name)
                return
        sc.light_switch(self.H, *o.at(0, -.006 if R.k["kachel"] else 0, 1.08), o.rot, R.name)

    def daten(self):
        H = self.H
        r = {n: [*[round(v, 3) for v in R.box], round(self.z, 3), round(self.zt, 3)] for n, R in self.raeume.items()}
        return dict(haus=self.haus, k=self.k, name=H.name, z=self.z, zt=self.zt, raeume=r, dinge=H.props, lampen=H.lamps, teppiche=H.rugs, fenster=H.licht, geraete=H.geraete)


def _stange(X):
    b = MeshBuilder()
    b.tube([(-X - .08, 0, 0), (X + .08, 0, 0)], .013, "messing", 10)
    for q in (-1, 1):
        k = MeshBuilder()
        k.lathe([(.013, 0), (.026, .015), (.030, .035), (.020, .055), (.004, .064)], 0, 0, "messing", 14)
        b.add(k, Matrix.Translation((q * (X + .08), 0, 0)) @ Matrix.Rotation(q * HALF, 4, "Y"))
        b.box(q * (X + .03) - .008, 0, -.012, q * (X + .03) + .008, .115, .008, "messing")
    return b


def _store(w, hh):
    b = MeshBuilder()
    b.add(curtain(w + .1, hh, 3, 14, "gardine", .013, (6, 8)), Matrix.Translation((-w / 2 - .05, 0, 0)))
    return b


def haus(name):
    return next(S for S in st.NORD + st.SUED if S and S["name"] == name)


def plan():
    out = {}
    for g in GRUPPEN:
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), g + ".py")):
            out.update(importlib.import_module(g).PLAN)
    return out


def main(out, only=None):
    os.makedirs(out, exist_ok=True)
    P = plan()
    for name in dict.fromkeys(n for n, _ in P):
        if only and name not in only:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        h.CACHE.clear()
        roots, data = [], []
        for (n, k), fn in sorted(P.items()):
            if n != name:
                continue
            E = Etage(haus(n), k)
            E.H.licht = []
            fn(E)
            H = E.fertig()
            roots.append(H.root)
            data.append(E.daten())
            tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in H.root.children)
            print(f"{H.name:14s} {tris:7d} Dreiecke, {len(H.root.children)} Objekte, {len(H.props)} Gegenstände, Räume: {', '.join(E.raeume)}")
        bpy.context.view_layer.update()
        h.export(roots, os.path.join(out, name + ".glb"))
        json.dump(data, open(os.path.join(out, name + ".json"), "w"), ensure_ascii=False, separators=(",", ":"))


if __name__ == "__main__":
    sys.modules["stockwerke"] = sys.modules["__main__"]
    main(sys.argv[1], set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None)
