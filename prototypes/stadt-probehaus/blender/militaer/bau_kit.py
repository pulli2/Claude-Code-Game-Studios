"""Bauteile für die Gebäude des Stützpunkts: Wände mit echten Öffnungen, Fenster, Türen, Treppen, Dächer, Geländer.
Koordinaten wie mil_kit: x rechts, y nach hinten/vorn, z hoch, Meter. Fußboden EG = 0."""
import math, sys
from mil_kit import *
from mil_aufbau import schreiben

INNEN_H = 3.0


class Bau(Modell):
    oelsockel = ()  # (Fußboden, Oberkante) je Geschoss: abwaschbarer Anstrich unten an Innenwänden

    trennen = False  # Kleinteile in eigene Gruppe '<name>_fein', die Godot in der Ferne ausblendet

    def add(self, bm, mat, *a, **k):
        g = self.g
        if self.trennen and k.get('klein') and g not in self.vorlagen:
            self.gruppe(g + '_fein', self.dreh[g], g)
        super().add(bm, mat, *a, **k)
        self.g = g

    def flaeche(self, q, mat, **o):
        """Viereck, sichtbar von der Seite, von der die Punkte gegen den Uhrzeiger laufen."""
        bm = bmesh.new()
        bm.faces.new([bm.verts.new(p) for p in q])
        o.setdefault('glatt', False)
        self.add(bm, mat, **o)

    def wand(self, a, b, z0, z1, dick, oeffn=(), aussen='b_putz', innen='b_wand', laibung=None, kopf=True, enden=True):
        """Wand von a nach b (Grundriss). Außen liegt rechts der Laufrichtung, die Linie ist die Außenkante.
        oeffn: (s0, s1, z0, z1) in Metern ab a. Eine Fläche je Seite, daher keine Stöße."""
        a, b = Vector((*a, 0)), Vector((*b, 0))
        L = (b - a).length
        t = (b - a) / L
        n = V(t.y, -t.x, 0)
        band = [q for q in self.oelsockel if q[0] >= z0 - .5 and q[1] < z1] if innen == 'b_wand' or aussen == 'b_wand' else []
        S = sorted({0, L, *[x for o in oeffn for x in o[:2]]})
        Z = sorted({z0, z1, *[z for o in oeffn for z in o[2:]], *[q[1] for q in band], *[q[0] - .15 for q in band if q[0] - .15 > z0 + .3]})
        P = lambda s, z, d: a + t * s - n * d + V(0, 0, z)
        drin = lambda s, z: any(o[0] < s < o[1] and o[2] < z < o[3] for o in oeffn)
        for d, mat in ((0, aussen), (dick, innen)):
            gruppen = {}
            for i in range(len(S) - 1):
                for j in range(len(Z) - 1):
                    if not drin((S[i] + S[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2):
                        zm = (Z[j] + Z[j + 1]) / 2
                        ma = 'b_oelfarbe' if mat == 'b_wand' and any((q[0] - .16 if q[0] > z0 + .5 else z0) < zm < q[1] for q in band) else mat
                        bm, vs = gruppen.setdefault(ma, (bmesh.new(), {}))
                        f = []
                        for u, w in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                            if (u, w) not in vs:
                                vs[(u, w)] = bm.verts.new(P(S[u], Z[w], d))
                            f.append(vs[(u, w)])
                        bm.faces.new(f if d == 0 else f[::-1])
            for ma, (bm, _) in gruppen.items():
                self.add(bm, ma, glatt=False)
        lm = laibung or aussen
        for s0, s1, u, o in oeffn:
            if u > z0 + 1e-4:
                self.flaeche([P(s0, u, 0), P(s1, u, 0), P(s1, u, dick), P(s0, u, dick)], lm)
            self.flaeche([P(s0, o, dick), P(s1, o, dick), P(s1, o, 0), P(s0, o, 0)], lm)
            self.flaeche([P(s0, u, 0), P(s0, u, dick), P(s0, o, dick), P(s0, o, 0)], lm)
            self.flaeche([P(s1, u, dick), P(s1, u, 0), P(s1, o, 0), P(s1, o, dick)], lm)
        if kopf:
            self.flaeche([P(0, z1, 0), P(L, z1, 0), P(L, z1, dick), P(0, z1, dick)], lm)
        if enden:
            self.flaeche([P(0, z0, dick), P(0, z0, 0), P(0, z1, 0), P(0, z1, dick)], lm)
            self.flaeche([P(L, z0, 0), P(L, z0, dick), P(L, z1, dick), P(L, z1, 0)], lm)
        return Matrix((( t.x, -n.x, 0, a.x), (t.y, -n.y, 0, a.y), (0, 0, 1, 0), (0, 0, 0, 1)))

    def fenster(self, m, s0, s1, z0, z1, tief=.14, rahmen='b_stahl_weiss', teile=2, bank=True, vorhang=None, gitter=False, sims='b_beton_glatt'):
        """Fenster in einer Öffnung; m aus wand(): x entlang, y nach innen."""
        r = .055
        B = lambda x0, y0, z0_, x1, y1, z1_, mat, f=.006, **k: self.box(x0, y0, z0_, x1, y1, z1_, mat, f, m=m, **k)
        for q in ((s0, z0, s1, z0 + r), (s0, z1 - r, s1, z1), (s0, z0, s0 + r, z1), (s1 - r, z0, s1, z1)):
            B(q[0], tief, q[1], q[2], tief + .07, q[3], rahmen, klein=True)
        w = (s1 - s0) / teile
        for i in range(teile):
            if i:
                B(s0 + i * w - .04, tief - .005, z0, s0 + i * w + .04, tief + .075, z1, rahmen, klein=True)
            a, b = s0 + i * w + .05, s0 + (i + 1) * w - .05
            for q in ((a, z0 + .05, b, z0 + .10), (a, z1 - .10, b, z1 - .05), (a, z0 + .05, a + .045, z1 - .05), (b - .045, z0 + .05, b, z1 - .05)):
                B(q[0], tief + .015, q[1], q[2], tief + .055, q[3], rahmen, .004, klein=True)
            B(b - .035, tief + .055, (z0 + z1) / 2 - .06, b - .015, tief + .10, (z0 + z1) / 2 + .06, 'b_blank', .003, klein=True)
        bm = bmesh.new()
        bm.faces.new([bm.verts.new(m @ V(x, tief + .035, z)) for x, z in ((s0, z0), (s1, z0), (s1, z1), (s0, z1))])
        self.add(bm, 'glas', klein=True, glatt=False)
        if bank:
            B(s0 - .06, -.06, z0 - .05, s1 + .06, tief, z0 + .004, sims, .008)
        if vorhang:
            for q0, q1 in vorhang:
                n = max(4, int((q1 - q0) / .055))
                bm = bmesh.new()
                v = [[bm.verts.new(m @ V(q0 + (q1 - q0) * i / n, tief + .20 + .022 * math.sin(i * 1.9) + .012 * math.sin(i * .7), z)) for i in range(n + 1)] for z in (z0 - .12, z1 + .03)]
                for i in range(n):
                    bm.faces.new((v[0][i], v[0][i + 1], v[1][i + 1], v[1][i]))
                self.add(bm, 'b_vorhang', klein=True)
        if gitter:
            for i in range(int((s1 - s0) / .13)):
                x = s0 + .07 + i * .13
                self.rohr([m @ V(x, .05, z0), m @ V(x, .05, z1)], .009, 'b_stahl_dunkel', n=6, rund=0)

    def tuer(self, m, s0, s1, z0, z1, tief=.12, mat='b_stahl_gruen', offen=0, glas=True, rahmen='b_stahl_dunkel', name=None):
        """Tür mit Zarge; offen in Grad (nach innen)."""
        r = .05
        for q in ((s0, z1 - r, s1, z1), (s0, z0, s0 + r, z1), (s1 - r, z0, s1, z1)):
            self.box(q[0], tief - .03, q[1], q[2], tief + .11, q[3], rahmen, .006, m=m, klein=True)
        a, b = s0 + r + .004, s1 - r - .004
        t = m @ at(a, tief + .04, 0) @ rot(0, 0, offen)
        w = b - a
        if glas:
            for q in ((0, z0 + .01, w, z0 + 1.0), (0, z1 - .18, w, z1 - r - .004), (0, z0 + 1.0, .13, z1 - .18), (w - .13, z0 + 1.0, w, z1 - .18)):
                self.box(q[0], -.022, q[1], q[2], .022, q[3], mat, .004, m=t)
            for y in (0,):
                bm = bmesh.new()
                bm.faces.new([bm.verts.new(t @ V(x, y, z)) for x, z in ((.13, z0 + 1.0), (w - .13, z0 + 1.0), (w - .13, z1 - .18), (.13, z1 - .18))])
                self.add(bm, 'glas', klein=True, glatt=False)
        else:
            self.box(0, -.022, z0 + .01, w, .022, z1 - r - .004, mat, .004, m=t)
        for s in (-1, 1):
            self.box(w - .10, s * .022, z0 + .93, w - .05, s * .03, z0 + 1.13, 'b_blank', .002, m=t, klein=True)
            self.rohr([t @ V(w - .075, s * .02, z0 + 1.05), t @ V(w - .075, s * .07, z0 + 1.05), t @ V(w - .20, s * .07, z0 + 1.05)], .009, 'b_blank', n=8)
        for z in (z0 + .25, z1 - .35):
            self.zyl(t @ V(-.004, -.028, z), .012, .11, 'b_blank', 'z', n=8, klein=True)

    def raum(self, x0, y0, x1, y1, z0, z1, boden='b_linol', decke='b_decke'):
        self.flaeche([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], boden)
        self.flaeche([(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], decke)

    def innenwand(self, a, b, z0, z1, oeffn=(), dick=.12, mat='b_wand', mat2=None):
        """Mittellinie a-b."""
        a_, b_ = Vector((*a, 0)), Vector((*b, 0))
        t = (b_ - a_).normalized()
        n = V(t.y, -t.x, 0) * dick / 2
        return self.wand((a_ + n).xy, (b_ + n).xy, z0, z1, dick, oeffn, mat, mat2 or mat, kopf=False, enden=True)

    def treppe(self, x, y, z0, z1, breit, tritt=.28, richtung=1, mat='b_beton_glatt', gelaender=True, untersicht=True):
        """Gerader Lauf ab (x..x+breit, y) in Richtung ±y."""
        n = round((z1 - z0) / .172)
        h = (z1 - z0) / n
        for i in range(n):
            y0, y1 = y + richtung * i * tritt, y + richtung * ((i + 1) * tritt + .02)
            self.box(x, min(y0, y1), z0 + (i + 1) * h - (.05 if not untersicht else h + .06), x + breit, max(y0, y1), z0 + (i + 1) * h, mat, .008)
        if gelaender:
            for s in (x + .04, x + breit - .04):
                self.rohr([(s, y, z0 + .95), (s, y + richtung * n * tritt, z1 + .95)], .021, 'b_stahl_dunkel', n=8, rund=0)
                for i in range(0, n + 1, 2):
                    yy = y + richtung * i * tritt
                    self.rohr([(s, yy, z0 + i * h - .02), (s, yy, z0 + i * h + .95)], .011, 'b_stahl_dunkel', n=6, rund=0)
        return y + richtung * n * tritt

    def gelaender(self, pts, h=1.1, r=.021, mat='b_gelb', knie=True, fuss=True, abstand=1.5):
        P = [Vector(p) for p in pts]
        for z in ([h, h * .52] if knie else [h]):
            self.rohr([p + V(0, 0, z) for p in P], r, mat, n=8, rund=2)
        for a, b in zip(P, P[1:]):
            n = max(1, round((b - a).length / abstand))
            for i in range(n + 1):
                p = a.lerp(b, i / n)
                self.rohr([p, p + V(0, 0, h)], r, mat, n=8, rund=0)
            if fuss:
                d = (b - a).normalized()
                self.box(0, -.004, 0, (b - a).length, .004, .12, mat, 0, m=Matrix.Translation(a) @ d.to_track_quat('X', 'Z').to_matrix().to_4x4(), klein=True)

    def traeger(self, a, b, h=.3, breit=.16, mat='b_stahl_gruen', steg=.012, flansch=.018, hoch=(0, 0, 1)):
        """I-Träger."""
        a, b = Vector(a), Vector(b)
        x = (b - a).normalized()
        z = Vector(hoch)
        y = z.cross(x).normalized()
        z = x.cross(y)
        m = Matrix(((x.x, y.x, z.x, a.x), (x.y, y.y, z.y, a.y), (x.z, y.z, z.z, a.z), (0, 0, 0, 1)))
        L = (b - a).length
        self.box(0, -steg / 2, -h / 2, L, steg / 2, h / 2, mat, 0, m=m, glatt=False)
        for s in (-1, 1):
            self.box(0, -breit / 2, min(s * h / 2, s * (h / 2 - flansch)), L, breit / 2, max(s * h / 2, s * (h / 2 - flansch)), mat, .003, seg=1, m=m, glatt=False)

    def rinne(self, a, b, r=.07, mat='b_stahl'):
        a, b = Vector(a), Vector(b)
        x = (b - a).normalized()
        y = V(0, 0, 1).cross(x)
        bm = bmesh.new()
        ri = []
        for p in (a, b):
            for q in (r, r - .006):
                ri.append([bm.verts.new(p + y * math.cos(math.pi + math.pi * i / 8) * q + V(0, 0, math.sin(math.pi + math.pi * i / 8) * q)) for i in range(9)])
        for i in range(8):
            bm.faces.new((ri[0][i], ri[0][i + 1], ri[2][i + 1], ri[2][i]))
            bm.faces.new((ri[1][i + 1], ri[1][i], ri[3][i], ri[3][i + 1]))
        for u, v in ((0, 1), (2, 3)):
            for i in range(8):
                bm.faces.new((ri[u][i], ri[v][i], ri[v][i + 1], ri[u][i + 1]))
        for i in (0, 8):
            bm.faces.new((ri[0][i], ri[2][i], ri[3][i], ri[1][i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self.add(bm, mat, klein=True)

    def fallrohr(self, x, y, z1, weg=(0, 1), z0=.12, r=.05, mat='b_stahl'):
        """Fallrohr an einer Wand; weg zeigt von der Wand nach außen."""
        w = V(weg[0], weg[1], 0)
        p = V(x, y, 0)
        self.rohr([p + w * .35 + V(0, 0, z1), p + w * .35 + V(0, 0, z1 - .18), p + w * .09 + V(0, 0, z1 - .50), p + w * .09 + V(0, 0, z0 + .15), p + w * .24 + V(0, 0, z0)], r, mat, n=10, rund=3)
        for z in (z0 + .8, (z0 + z1) / 2, z1 - .9):
            self.dreh_([(r + .008, 0), (r + .008, .03)], mat, n=12, m=at(*(p + w * .09 + V(0, 0, z))), klein=True)

    def bogen_lampe(self, x, y, z, weg=(0, 1), licht='innenlicht'):
        """Wandleuchte mit Schirm."""
        w = V(weg[0], weg[1], 0)
        p = V(x, y, z)
        self.rohr([p, p + w * .10 + V(0, 0, .12), p + w * .34 + V(0, 0, .12), p + w * .40 + V(0, 0, .02)], .014, 'b_stahl_dunkel', n=8)
        self.dreh_([(.04, .08), (.06, .04), (.17, -.04), (.165, -.045), (.05, .03)], 'b_stahl_dunkel', n=20, m=at(*(p + w * .40)), klein=True, zu=False)
        self.dreh_([(0, -.05), (.05, -.02), (.05, .02)], licht, n=12, m=at(*(p + w * .40)), klein=True, zu=False)


def ausgeben(k, name, ao=2048, proben=24):
    k.info['vorlagen'] = k.vorlagen
    schreiben(k, sys.argv[1], name, ao=ao, proben=proben)
