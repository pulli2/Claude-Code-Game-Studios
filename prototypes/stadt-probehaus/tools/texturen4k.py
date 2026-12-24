"""Eigene PBR-Texturen in 4K: python tools/texturen4k.py assets/textures [name,name]

Jede Textur wird aus einer Höhenkarte in Metern aufgebaut (Stein für Stein, Korn für Korn), daraus entstehen Normale und
Verschattung. Alle Kacheln sind nahtlos. Je Ordner: diff.jpg (4K), nor.jpg (4K, OpenGL), arm.jpg (2K: Verschattung, Rauheit, 0)
und für Mauerwerk form.png (2K) und stein.png (1K) mit dem Aufbau aus tools/mauerkarten.py. Braucht numpy, scipy, Pillow.
"""
import os
import sys
import zlib

import numpy as np
from PIL import Image
from scipy import fft, ndimage as nd
from scipy.spatial import cKDTree

N = 4096
F = np.float32
IMPORT = """[remap]

importer="texture"
type="CompressedTexture2D"

[params]

compress/mode={mode}
compress/high_quality=true
compress/normal_map={nm}
mipmaps/generate={mip}
process/fix_alpha_border=false
detect_3d/compress_to=0
"""


# ---- Rauschen, alles nahtlos

def rauschen(rng, fein, grob, steil=1.0, sx=1.0, sy=1.0, n=N):
    """Rauschen aus Wellenlängen zwischen fein und grob (Kachelanteile), Mittel 0, Streuung 1; sx, sy strecken es."""
    fx, fy = fft.rfftfreq(n, 1 / n).astype(F) * sx, fft.fftfreq(n, 1 / n).astype(F)[:, None] * sy
    k = np.sqrt(fx * fx + fy * fy)
    k[0, 0] = 1
    a = k ** -steil * np.exp(-(k * fein) ** 2) * (1 - np.exp(-(k * grob) ** 2))
    a[0, 0] = 0
    z = fft.irfft2(a * np.exp(2j * np.pi * rng.random(a.shape, F)).astype(np.complex64), s=(n, n), workers=2).astype(F)
    return z / z.std()


def stufe(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def weich(h, s):
    return nd.gaussian_filter(h, s, mode="wrap", truncate=3)


def grobweich(h, s):
    """Große Weichzeichnung auf Viertelgröße."""
    k = h.reshape(N // 4, 4, N // 4, 4).mean((1, 3))
    return nd.zoom(np.pad(weich(k, s / 4), 1, mode="wrap"), 4, order=1, grid_mode=True, mode="nearest")[4:-4, 4:-4]


def ziehen(h, dx, dy):
    """Bild an verschobenen Stellen lesen (Bildpunkte)."""
    y, x = np.mgrid[0:N, 0:N].astype(F)
    return nd.map_coordinates(h, (y + dy, x + dx), order=1, mode="grid-wrap", output=F)


def koerner(rng, dichte, gross, n=N):
    """Abstand zum nächsten Korn in Kornabständen und Zufallszahl des Korns; dichte = Körner je Kachelseite."""
    g = (np.stack(np.meshgrid(np.arange(dichte), np.arange(dichte)), -1).reshape(-1, 2) + rng.random((dichte * dichte, 2))) / dichte
    baum = cKDTree(g, boxsize=1.0)
    y, x = np.mgrid[0:n, 0:n]
    d, i = baum.query(np.stack([(x.ravel() + .5) / n, (y.ravel() + .5) / n], -1), workers=3)
    z = rng.random(len(g)).astype(F)
    return (d.reshape(n, n) * dichte / gross).astype(F), z[i].reshape(n, n)


def risse(rng, zahl, laenge, breite, wackeln=.35):
    """Feine Haarrisse als Linienzüge; Rückgabe 0..1."""
    from PIL import ImageDraw
    b = Image.new("L", (N, N))
    z = ImageDraw.Draw(b)
    for _ in range(zahl):
        x, y, a = rng.random() * N, rng.random() * N, rng.random() * 6.283
        for _ in range(int(rng.uniform(.3, 1) * laenge / 14)):
            u, v = x + np.cos(a) * 14, y + np.sin(a) * 14
            for ox in (0, N, -N):
                for oy in (0, N, -N):
                    if -20 < x + ox < N + 20 and -20 < y + oy < N + 20:
                        z.line((x + ox, y + oy, u + ox, v + oy), 255, breite)
            x, y, a = u % N, v % N, a + rng.normal() * wackeln
    return np.asarray(b, F) / 255


# ---- Ausgabe

def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)


def linear(c):
    c = np.asarray(c, F)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(F)


def importdatei(p, nm=2, mode=2, mip="true"):
    if not os.path.exists(p + ".import"):
        open(p + ".import", "w").write(IMPORT.format(mode=mode, mip=mip, nm=nm))


def speichern(ziel, name, farbe, h, rauh, groesse, tiefe=1.0, ao_kraft=1.0, wie=None, form=None, stein=None):
    """farbe linear (n, n, 3), h in Metern, groesse Kachel in Metern; wie = Mittelfarbe, damit die Tönungen im Spiel stimmen."""
    d = os.path.join(ziel, name)
    os.makedirs(d, exist_ok=True)
    if wie is not None:
        farbe = farbe * (np.asarray(wie, F) / farbe.reshape(-1, 3).mean(0))
    out = {}
    out["diff"] = Image.fromarray((srgb(farbe) * 255 + .5).astype(np.uint8))
    px = groesse / N
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px) * tiefe
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px) * tiefe
    l = 1 / np.sqrt(gx * gx + gy * gy + 1)
    nor = np.stack([-gx * l, gy * l, l], -1)
    out["nor"] = Image.fromarray((nor * 127.5 + 128).astype(np.uint8))
    ao = np.ones_like(h)
    for r, k in ((.0012, .28), (.004, .34), (.015, .30)):
        s = max(r / px, 1)
        ao -= k * np.clip(((weich(h, s) if s < 12 else grobweich(h, s)) - h) / r * 1.5, 0, 1)
    ao = np.clip(1 - (1 - ao) * ao_kraft, .1, 1)
    arm = np.stack([ao, np.clip(rauh, .03, 1), np.zeros_like(ao)], -1)
    out["arm"] = Image.fromarray((arm * 255 + .5).astype(np.uint8)).resize((N // 2, N // 2), Image.BOX)
    for k, b in out.items():
        p = f"{d}/{k}.jpg"
        b.save(p, quality=94, subsampling=0)
        importdatei(p, 1 if k == "nor" else 2)
    for k, b in (("form", form), ("stein", stein)):
        if b is not None:
            b.save(f"{d}/{k}.png")
            importdatei(f"{d}/{k}.png", 2, 0 if k == "stein" else 2, "false" if k == "stein" else "true")
    print("fertig", name, flush=True)


# ---- Mauerwerk

def verband(art, rng, lagen, laenge):
    """Liste (Lage, x0, x1) in Metern."""
    L, aus = laenge, []
    for r in range(lagen):
        if art == "kreuz":                                     # Läufer und Binder im Wechsel, jede zweite Läuferlage versetzt
            if r % 2:
                m, o = .5, .25
            else:
                m, o = 1.0, .5 * (r % 4 == 2)
            n = round(L / m)
            aus += [(r, (i + o) * m, (i + 1 + o) * m) for i in range(n)]
        elif art == "laeufer":
            aus += [(r, i + .5 * (r % 2), i + 1 + .5 * (r % 2)) for i in range(L)]
        elif art == "wild":                                    # wilder Verband: Läufer und Binder gemischt, Fugen nie übereinander
            for _ in range(400):
                teile = [1.0] * rng.integers(L // 2, L) if L > 3 else [1.0] * L
                teile += [.5] * round((L - sum(teile)) * 2)
                rng.shuffle(teile)
                o = rng.integers(0, 4) * .25
                f = {round((o + t) % L, 3) for t in np.cumsum(teile)}
                if not aus or not (f & alt):
                    break
            alt = f
            x = o
            for t in teile:
                aus.append((r, x, x + t))
                x += t
        else:                                                  # Quader verschieden lang
            t = rng.uniform(.8, 1.25, L)
            t = np.cumsum(t / t.sum() * L)
            o = .5 * (r % 2) + rng.uniform(-.12, .12)
            aus += [(r, o + a, o + b) for a, b in zip(np.r_[0, t[:-1]], t)]
    return aus


def mauer(ziel, name, seed, groesse, lagen, laenge, art, fuge, palette, moertel, wie, rauh=.86, quader=False, falten=.6, brand=.3, pore=.5,
          rund=.004, schief=.0010, tief=.0045):
    """Steine einzeln bauen: eigene Kanten, Neigung, Falten, Brand und Farbe je Stein."""
    rng = np.random.default_rng(seed)
    px, hr = groesse / N, groesse / lagen
    fein, mittel, sand = rauschen(rng, .0004, .004, .5), rauschen(rng, .002, .05, 1.2), rauschen(rng, .0003, .0009, 0)
    wolke, bieg = rauschen(rng, .01, .3, 1.4), rauschen(rng, .006, .05, 1.2)
    streif = ziehen(rauschen(rng, .0009, .035, 1.1, sx=1, sy=2.4), bieg * 34, wolke * 22)            # Falten vom Einschlagen in die Form
    kx, ky = rauschen(rng, .0035, .08, 1.5), rauschen(rng, .0035, .08, 1.5)
    loch = rauschen(rng, .0011, .006, .3)
    # Mörtelbett: sandig, leicht verstrichen
    hm = -tief + mittel * .00035 + fein * .00022 + sand * .00012 + wolke * .0003
    H, S = hm.copy(), np.full((N, N), -9.0, F)
    ID = np.zeros((N, N), np.int32)
    C = np.asarray(linear(moertel), F) * (1 + .10 * sand + .07 * fein + .09 * wolke)[..., None]
    C *= (np.where((np.roll(sand, 77, 0) > 2.0), .55, 1) * (1 - .38 * stufe(-.3, 1.5, np.roll(wolke, 900, 1) + .5 * mittel)))[..., None]
    R, V = np.full((N, N), .94, F), np.zeros((N, N), F)
    steine = verband(art, rng, lagen, laenge)
    P = [linear(p) for p in palette]
    zuf = np.stack([rng.permutation(len(steine)) * 97 % 251 + 2, rng.integers(0, 256, len(steine))], -1)
    m0, summe, zahl = int(.012 / px), 0, 0
    for i, (r, a, b) in enumerate(steine):
        x0, x1 = a * groesse / laenge / px, b * groesse / laenge / px
        y0, y1 = r * hr / px, (r + 1) * hr / px
        X = np.arange(int(x0) - m0, int(x1) + m0) % N
        Y = np.arange(int(y0) - m0, int(y1) + m0) % N
        o = np.ix_(Y, X)
        w = lambda f, s=1: f[np.ix_((Y + int(zuf[i, 0]) * 53 * s) % N, (X + int(zuf[i, 1]) * 91 * s) % N)]
        xx = (np.arange(int(x0) - m0, int(x1) + m0) + .5).astype(F)[None, :]
        yy = (np.arange(int(y0) - m0, int(y1) + m0) + .5).astype(F)[:, None]
        g = fuge / 2 / px
        j = rng.uniform(-1, 1, 6) * (.0012 if not quader else .0006) / px
        kr = (.0009 if not quader else .0007) / px
        u = np.minimum(xx - x0 - g - j[0], x1 - g - j[1] - xx) + w(kx) * kr
        v = np.minimum(yy - y0 - g - j[2] - (xx - x0) / (x1 - x0) * j[4], y1 - g - j[3] - yy + (xx - x0) / (x1 - x0) * j[5]) + w(ky) * kr
        e = rund * rng.uniform(.6, 1.5) / px
        ku, kv = np.maximum(e - u, 0), np.maximum(e - v, 0)
        s = (e - np.sqrt(ku * ku + kv * kv)) + np.minimum(np.maximum(u - e, 0), np.maximum(v - e, 0))   # Abstand zur Kante, innen positiv
        sm = s * px
        drin = stufe(-.0004, .0006, sm)
        t = np.clip(1 - sm / rund, 0, 1)
        f1, m1, w1, st, l1 = w(fein), w(mittel), w(wolke), w(streif), w(loch, 3)
        h = -t * t * rund * .55
        h = h + rng.uniform(-1, 1) * schief + (xx - (x0 + x1) / 2) * px * rng.normal() * .003 + (yy - (y0 + y1) / 2) * px * rng.normal() * .012
        if quader:                                             # scharrierte Fläche mit Randschlag
            sch = np.sin((xx * .98 + yy * .20 + w(bieg, 5) * 2.2) * px * 2 * np.pi / .0095 + m1 * .35)
            innen = stufe(.018, .026, sm)
            h = h + innen * (.0009 + sch * .00042 * stufe(-1.2, .8, w1 + w(kx, 3) * .7)) + m1 * .00035 + f1 * .00016
        else:
            ruhe = .12 + .88 * stufe(-.5, 1.1, w(bieg, 4) * .7 + w(wolke, 8) + rng.normal() * .6)     # glatte und raue Partien
            tal = stufe(.16, .0, np.abs(st)) * stufe(-.2, 1.2, w(bieg, 11))                            # scharfe Faltentäler
            h = h - tal * .0016 * falten + st * .00022 * falten * ruhe + w(bieg, 6) * .00035 + m1 * .00036 * ruhe + f1 * .00017 * ruhe + w(sand) * .00004 * ruhe
        poren = stufe(1.75 - pore * .5, 2.7, l1) * (.35 + .65 * stufe(-.5, 1.0, w1))
        h = h - poren * (.0022 if quader else .0018)
        kerbe = stufe(1.3, 2.1, w(kx, 7) + .5 * f1) * stufe(.010, .0, sm)                            # abgestoßene Kanten
        h = h - kerbe * .0025
        # Farbe
        q = rng.random() * (len(P) - 1)
        c = P[int(q)] * (1 - q % 1) + P[min(int(q) + 1, len(P) - 1)] * (q % 1)
        c = c * rng.uniform(.84, 1.14)
        ton = 1 + .07 * m1 + .045 * f1 + .05 * w1
        c = c[None, None] * ton[..., None]
        if not quader:
            dunkel = stufe(.2, 1.9, w1 + (rng.random() - .55) * 2.4) * brand * rng.uniform(.4, 1.2)      # Brandschatten
            c = c * (1 - dunkel[..., None] * np.array([.62, .55, .48], F))
            c = np.where((w(sand, 5) + .4 * f1 > 2.9)[..., None], c * .30, c)                            # Eisenflecken
            c = np.where((w(sand, 7) + .5 * w1 > 3.15)[..., None], c * .5 + .28, c)                      # Kalkeinschlüsse
            c = c * (1 - .42 * np.minimum(falten, 1) * tal)[..., None] * (1 + np.array([.05, -.02, -.07], F) * w(bieg, 13)[..., None] + .07 * w(wolke, 10)[..., None])
        else:
            schicht = np.sin((yy * px * 60 + m1 * .5 + w1 * 1.6 + rng.random() * 9))                    # Lagen im Stein
            c = c * (1 + .045 * schicht + .05 * w1)[..., None] * (1 + np.array([.016, 0, -.028], F) * (w(wolke, 3))[..., None])
        c = c * (1 - .55 * poren)[..., None]
        c = c * (1 + .13 * (t * drin))[..., None] * (1 + .12 * kerbe)[..., None]
        schleier = stufe(.9, 2.2, w(mittel, 9) + w(wolke, 6) * .8) * stufe(.022, .0, sm) * .55         # Mörtelschleier am Rand
        neu = s > S[o]
        for A, B in ((H, hm[o] * (1 - drin) + np.maximum(h, hm[o] - .002) * drin), (S, s), (ID, np.full(s.shape, i + 1))):
            Z = A[o]
            Z[neu] = np.broadcast_to(B, Z.shape)[neu]
            A[o] = Z
        summe += c[drin > .5][::7].sum(0); zahl += len(c[drin > .5][::7])
        Z = C[o]
        Z[neu] = (Z * (1 - drin[..., None]) + c * drin[..., None])[neu]
        C[o] = Z
        Z = V[o]
        Z[neu] = (schleier * drin)[neu]
        V[o] = Z
        Z = R[o]
        Z[neu] = (.94 * (1 - drin) + (rauh + .05 * m1 - .06 * (f1 > 1)) * drin)[neu]
        R[o] = Z
    v = np.asarray(wie, F) / (summe / zahl)                    # Steine auf die gewünschte Helligkeit, Farbton halb angleichen
    v = v ** .5 * v.mean() ** .5
    C *= 1 + (v - 1) * stufe(-.0004, .0006, S * px)[..., None]
    C = C * (1 - V[..., None]) + linear(moertel) * (.85 + .1 * sand[..., None]) * V[..., None]
    k = N // 2
    abst = np.clip(.5 + S[::2, ::2] * px / (48 / 2048 * groesse), 0, 1)
    fu = 1 - stufe(-.001, .0015, S[::2, ::2] * px)
    hoch = np.clip(.5 + H[::2, ::2] / .02, 0, 1)
    form = Image.fromarray((np.stack([hoch, abst, fu], -1) * 255 + .5).astype(np.uint8))
    ids = ID[::2, ::2]
    sx, sy = np.array([a for _, a, _ in steine]) * k / laenge, np.array([(b - a) for _, a, b in steine]) * k / laenge
    x = np.arange(k)[None, :] + .5
    j = np.maximum(ids - 1, 0)
    # Stein beginnt links in der Nachbarkachel: Pixel liegt vor dem Steinanfang modulo Kachel
    naht = (np.floor((sx[j] - 40) / k) < np.floor((sx[j] + sy[j] + 40) / k)) & (x < k / 2)
    code = np.where(naht, 128, 0)
    zz = zuf[j]
    stein = Image.fromarray(np.stack([zz[..., 0], zz[..., 1], code], -1).astype(np.uint8)[::2, ::2])   # 1K genügt, liegt unkomprimiert im Speicher
    speichern(ziel, name, C, H, R, groesse, form=form, stein=stein)


# ---- Putz, Beton, Lack

def putz(ziel, name, seed, groesse, wie, korn=430, kornhoehe=.0011, kelle=.0006, haar=26):
    """Gestrichener Reibeputz: Körner unter Farbe, Reibespuren, Haarrisse, ausgebesserte Stellen."""
    rng = np.random.default_rng(seed)
    d, z = koerner(rng, korn, 1.0)
    k = np.clip(1 - (d / (.42 + .30 * z)) ** 2, 0, 1) ** .7 * (.45 + .55 * z)
    d, z = koerner(rng, int(korn * 2.3), 1.0)
    k2 = np.clip(1 - (d / .6) ** 2, 0, 1) * z
    welle, fein, wolke = rauschen(rng, .006, .12, 1.3), rauschen(rng, .0004, .003, .4), rauschen(rng, .03, .5, 1.3)
    strich = ziehen(rauschen(rng, .0006, .02, .9, sx=.35, sy=2.2), wolke * 60, welle * 16)              # Bogenzüge des Reibebretts
    strich *= stufe(-.4, 1.4, rauschen(rng, .02, .2, 1.4))
    dichte = stufe(-1.6, .9, welle + .5 * wolke)
    h = weich(k * kornhoehe * (.35 + .65 * dichte) + k2 * kornhoehe * .35, 1.3)
    h += strich * kelle * .13 + welle * .0009 + wolke * .0012 + fein * .00004
    flick = stufe(1.2, 2.6, rauschen(rng, .02, .16, 1.6) + .10 * strich)                             # glatt ausgebesserte Stellen
    h = h * (1 - flick * .65) + flick * .0009
    r = risse(rng, haar, 900, 2)
    h -= weich(r, .8) * .0007
    c = 1 + .05 * wolke + .035 * welle + .03 * fein + .05 * (weich(k, 2) - .3) - .30 * weich(r, .9) + .03 * flick
    c *= 1 - .08 * stufe(.4, 1.8, -strich) * (1 - flick)
    speichern(ziel, name, c[..., None] * np.array([.62, .60, .56], F), h, .88 + .03 * fein - .06 * flick, groesse, wie=wie)


def kratzputz(ziel, name, seed, groesse, wie):
    """Kratzputz: herausgerissene Körner, waagerecht und in Bögen gekratzt."""
    rng = np.random.default_rng(seed)
    d, z = koerner(rng, 300, 1.0)
    grub = np.clip(1 - (d / (.35 + .45 * z)) ** 2, 0, 1) * (z > .45) * z
    d, z = koerner(rng, 620, 1.0)
    korn = np.clip(1 - (d / (.5 + .3 * z)) ** 2, 0, 1) * (.4 + .6 * z)
    welle, fein, wolke = rauschen(rng, .006, .12, 1.2), rauschen(rng, .0004, .003, .4), rauschen(rng, .03, .5, 1.3)
    zug = ziehen(rauschen(rng, .0008, .03, .8, sx=.3, sy=2.2), wolke * 50, welle * 12)
    h = weich(korn * .0009 - grub * .0020, 1.2) + zug * .00016 + welle * .0006 + wolke * .0009 + fein * .00007
    c = 1 + .06 * wolke + .05 * welle + .04 * fein - .20 * weich(grub, 1.5) + .05 * zug + .10 * (weich(korn, 1) - .3)
    speichern(ziel, name, c[..., None] * np.array([.60, .57, .52], F), h, .93 + .02 * fein, groesse, wie=wie)


def beton(ziel, name, seed, groesse, wie, brett=False):
    """Sichtbeton: Luftblasen, Schalungsmaserung, Wolken, Schlieren, feine Risse."""
    rng = np.random.default_rng(seed)
    d, z = koerner(rng, 60, 1.0)
    e = np.zeros((N, N), F)
    e = np.maximum(e, np.clip(1 - (d / (.03 + .12 * z ** 6)) ** 2, 0, 1) * (z > .35))
    d, z = koerner(rng, 210, 1.0)
    e = np.maximum(e, .5 * np.clip(1 - (d / (.10 + .16 * z ** 4)) ** 2, 0, 1) * (z > .55))
    fein, wolke, mittel = rauschen(rng, .0004, .003, .4), rauschen(rng, .02, .5, 1.4), rauschen(rng, .004, .07, 1.1)
    lauf = rauschen(rng, .002, .12, 1.1, sx=.25, sy=2.2)
    sand = rauschen(rng, .0003, .0008, 0)
    h = wolke * .0008 + mittel * .00025 + fein * .00010 + sand * .00004 - np.sqrt(e) * .0024
    c = 1 + .10 * wolke + .07 * mittel + .04 * fein + .025 * sand + .06 * lauf - .42 * stufe(.1, .7, e)
    r = risse(rng, 9, 1500, 2, .22)
    h -= weich(r, .8) * .0006
    c -= .25 * weich(r, 1.2)
    abrieb = stufe(1.1, 2.2, mittel + .7 * wolke)                                                     # freigelegter Sand
    h += abrieb * (fein * .0003 + sand * .00012 - .0004)
    c = c[..., None] * (np.array([.50, .485, .455], F) * (1 - abrieb[..., None] * .16) + np.array([.010, .004, -.006], F) * lauf[..., None])
    speichern(ziel, name, c, h, .80 + .05 * mittel + .12 * abrieb, groesse, wie=wie)


def lack(ziel, name, seed, groesse, wie):
    """Von Hand gestrichener Lack: Pinselzüge, Läufer, Staubkörner, Orangenhaut."""
    rng = np.random.default_rng(seed)
    pinsel = rauschen(rng, .0007, .012, .6, sx=5, sy=.10)
    zug = rauschen(rng, .003, .05, 1.0, sx=3, sy=.3)
    welle, fein = rauschen(rng, .01, .2, 1.3), rauschen(rng, .0012, .005, .3)
    d, z = koerner(rng, 90, 1.0)
    staub = np.clip(1 - (d / (.02 + .03 * z)) ** 2, 0, 1) * (z > .7)
    h = pinsel * .000050 + zug * .00006 + welle * .00016 + fein * .000022 + weich(staub, 1.5) * .0003
    c = 1 + .02 * pinsel + .03 * welle + .02 * zug
    speichern(ziel, name, c[..., None] * np.array([.6, .6, .6], F), h, .40 + .05 * pinsel + .05 * welle, groesse, wie=wie)


# ---- Dächer

def dach(ziel, name, seed, groesse, spalten, reihen, art, palette, wie, moos=.5, versatz=.5, rauh=.88):
    """Gedeckte Dächer Stück für Stück: "pfanne" (Hohlpfanne), "biber" (Biberschwanz), "schiefer". Traufe unten im Bild."""
    rng = np.random.default_rng(seed)
    px, b, r = groesse / N, groesse / spalten, groesse / reihen
    fein, mittel, sand = rauschen(rng, .0004, .004, .5), rauschen(rng, .003, .05, 1.2), rauschen(rng, .0003, .0009, 0)
    wolke, kx, loch = rauschen(rng, .02, .4, 1.3), rauschen(rng, .003, .05, 1.2), rauschen(rng, .0012, .006, .3)
    bruch = ziehen(rauschen(rng, .002, .08, 1.0, sx=.45, sy=1.5), wolke * 26, wolke * 14)                # Spaltflächen im Schiefer
    y, x = np.mgrid[0:N, 0:N].astype(F)
    x, y = (x + .5) * px, (y + .5) * px
    H, C, KANTE = np.full((N, N), -9.0, F), np.zeros((N, N, 3), F), np.zeros((N, N), F)
    P = [linear(p) for p in palette]
    ueber = {"pfanne": .25, "biber": 1.15, "schiefer": 1.0}[art]
    dick = {"pfanne": .014, "biber": .013, "schiefer": .006}[art]
    m = int(.012 / px)
    for j in range(reihen):
        for i in range(spalten):
            u0, v1 = (i + versatz * (j % 2)) * b + rng.normal() * b * .008, (j + 1) * r + rng.normal() * r * (.012 if art != "schiefer" else .03)
            lang = r * (1 + ueber)
            X = np.arange(int(u0 / px) - m * 3, int((u0 + b) / px) + m * 3)
            Y = np.arange(int((v1 - lang) / px), int(v1 / px) + m)
            o = np.ix_(Y % N, X % N)
            q1, q2 = rng.integers(0, N, 2)
            w = lambda f, s=1: f[np.ix_((Y + q1 * s) % N, (X + q2 * s) % N)]
            a, d = (X + .5)[None, :] * px - u0, v1 - (Y + .5)[:, None] * px                            # von links, Abstand zur Unterkante
            a, d = np.broadcast_to(a, (len(Y), len(X))).astype(F), np.broadcast_to(d, (len(Y), len(X))).astype(F)
            dreh = rng.normal() * .008
            a, d = a + d * dreh, d - a * dreh + w(kx) * (.0009 if art != "schiefer" else .0022)
            neig = dick * 2.1 / r
            h = dick * 2 - d * neig + w(mittel) * .0003 + w(fein) * .00012 + rng.normal() * .0008
            if art == "pfanne":
                t = np.clip(a / b, -.12, 1.12)
                h = h + .030 * np.cos((t - .12) * 2 * np.pi) * (.65 + .35 * stufe(0, r, d)) + .006 * np.cos((t - .12) * 4 * np.pi)
                rand = np.minimum(np.minimum(a + .1 * b, b * 1.03 - a), d)
            elif art == "biber":
                rr = b * .62
                bogen = np.where(d < b * .28, b / 2 - .002 - np.abs(a - b / 2) - (b * .16) * (1 - np.clip(d / (b * .28), 0, 1)) ** 2, b / 2 - .002 - np.abs(a - b / 2))
                rund = d - (rr - np.sqrt(np.maximum(rr * rr - (a - b / 2) ** 2, 0)))
                rand = np.minimum(bogen, rund)
                h = h + .0012 * np.cos((a / b - .5) * np.pi) - .0005 * stufe(.6, 1.0, np.cos(a / b * 2 * np.pi * 5))
            else:
                rand = np.minimum(np.minimum(a - .0015, b - .0015 - a) + w(kx, 3) * .0012, d)
                h = h + w(bruch) * .00020 + stufe(.2, .9, w(bruch, 5) * .5 + w(mittel, 5)) * .0007 - np.clip(.006 - d, 0, 1) * .5
            drin = rand > 0
            kante = np.clip(1 - rand / .006, 0, 1)
            h = h - kante ** 2 * dick * (.35 if art != "schiefer" else .15)
            poren = stufe(1.7, 2.8, w(loch)) * (art != "schiefer")
            h = h - poren * .0012
            q = rng.random() * (len(P) - 1)
            c = (P[int(q)] * (1 - q % 1) + P[min(int(q) + 1, len(P) - 1)] * (q % 1)) * rng.uniform(.80, 1.18)
            c = c * (1 + .08 * w(mittel) + .05 * w(fein) + .09 * w(wolke, 3) + (.10 * w(bruch) if art == "schiefer" else 0) - .4 * poren + .10 * kante)[..., None]
            Z = H[o]
            neu = drin & (h > Z)
            Z[neu] = h[neu]
            H[o] = Z
            Z = C[o]
            Z[neu] = c[neu]
            C[o] = Z
            Z = KANTE[o]
            Z[neu] = d[neu]
            KANTE[o] = Z
    H = np.where(H < -1, 0, H)
    v = np.asarray(wie, F) / C.reshape(-1, 3).mean(0)
    C *= v ** .4 * v.mean() ** .6
    tief = np.clip((grobweich(H, 60) - H) / .010, 0, 1)
    # Schmutz sammelt sich unter der Überdeckung, Moos in den Fugen, Flechten als Flecken
    oben = stufe(r * .55, r * 1.0, KANTE)
    C *= (1 - .45 * oben * (.6 + .4 * stufe(-1, 1, wolke)))[..., None]
    mo = stufe(1.2 - moos, 2.1 - moos, wolke * .8 + mittel * .5 + tief * 1.5 + oben * .6 + .25 * fein) 
    gr = linear((.30, .31, .19)) * (1 + .22 * fein + .18 * mittel)[..., None]
    C = C * (1 - mo[..., None] * .8) + gr * mo[..., None] * .8
    H = H + mo * (.0015 + np.maximum(fein, 0) * .0009)
    d_, z_ = koerner(rng, 46, 1.0)
    fl = stufe(.05, -.03, d_ - (.08 + .30 * z_ ** 5) + .045 * fein + .05 * mittel) * (z_ > .62) * stufe(-.6, .8, wolke) * .55
    C = C * (1 - .7 * fl[..., None]) + linear((.70, .70, .60)) * .7 * fl[..., None]
    H = H + fl * .0004
    speichern(ziel, name, C, H, rauh + .08 * mo + .04 * mittel, groesse)


# ---- Böden und Möbel

def linoleum(ziel, name, seed, groesse, wie):
    """Marmoriertes Linoleum mit Laufspuren: gezogene Schlieren, Kratzer, Gummistriche, stumpf getretene Wege."""
    rng = np.random.default_rng(seed)
    welle, wolke, fein = rauschen(rng, .01, .12, 1.4), rauschen(rng, .05, .5, 1.3), rauschen(rng, .0005, .003, .4)
    mar = [ziehen(rauschen(rng, .0012, .02, .8, sx=1.6, sy=.35), welle * 40, wolke * 60) for _ in range(3)]
    kr, st = weich(risse(rng, 520, 700, 1, .02), .6), weich(risse(rng, 16, 420, 13, .05), 3.0)
    tritt = stufe(-.6, 1.4, wolke + .4 * welle)
    c = np.ones((N, N, 3), F) * (1 + .05 * wolke)[..., None]
    for m, f in zip(mar, ((.22, .20, .16), (-.17, -.15, -.12), (-.03, .05, .10))):
        c *= 1 + stufe(.5, 1.7, m)[..., None] * np.asarray(f, F)
    st = st * stufe(-.4, 1.2, fein * .5 + welle)
    c *= (1 + .22 * kr - .62 * st - .05 * tritt)[..., None]
    h = fein * .000012 + welle * .00016 - kr * .00006 + mar[0] * .000006
    speichern(ziel, name, c * .5, h, .42 + .16 * tritt + .20 * kr + .05 * fein - .05 * st, groesse, wie=wie)


def granulat(ziel, name, seed, groesse, wie, farben):
    """Fallschutzbelag aus verklebtem Gummigranulat, 1 bis 4 mm."""
    rng = np.random.default_rng(seed)
    d, z = koerner(rng, int(groesse / .0032), 1.0)
    d2, z2 = koerner(rng, int(groesse / .0021), 1.0)
    fein, wolke, welle = rauschen(rng, .0004, .002, .3), rauschen(rng, .03, .5, 1.3), rauschen(rng, .006, .08, 1.2)
    k, k2 = np.clip(1 - d ** 2 * 1.5, 0, 1), np.clip(1 - d2 ** 2 * 1.8, 0, 1) * .8
    oben = k * (.5 + z * .7) > k2 * (.5 + z2 * .7)
    zz = np.where(oben, z, z2)
    h = np.where(oben, k * (.5 + z * .7), k2 * (.5 + z2 * .7)) * .0016
    P = np.stack([linear(f) for f in farben])
    c = P[(zz * 977 % 1 * len(P)).astype(int) % len(P)] * (.82 + .36 * (zz * 313 % 1))[..., None]
    tritt = stufe(.2, 1.8, wolke + .3 * welle)
    c *= (.55 + .55 * h / .0016)[..., None] * (1 + .05 * fein + .06 * wolke)[..., None]
    c = c * (1 - .10 * tritt[..., None]) + linear((.50, .44, .38)) * .10 * tritt[..., None]
    speichern(ziel, name, c, h * (1 - .35 * tritt) + wolke * .0008 + welle * .0004 + fein * .00005, .90 + .03 * fein, groesse, wie=wie)


def holz(ziel, name, seed, groesse, bretter, wie, ring=.0045, astig=.5, fuge=.0004, dunkel=.40):
    """Bretter aus Stämmen geschnitten: Jahrringe als Schnitt durch den gewachsenen Stamm, Äste, Poren, Kratzer. Maserung senkrecht."""
    rng = np.random.default_rng(seed)
    px, b = groesse / N, groesse / bretter
    faser = rauschen(rng, .0004, .006, .5, sx=.6, sy=14)
    pore = rauschen(rng, .0005, .0016, .1, sx=.8, sy=7)
    wx, wolke, fein = rauschen(rng, .02, .30, 1.6, sx=1, sy=2.0), rauschen(rng, .05, .5, 1.3), rauschen(rng, .0004, .002, .3)
    C, H = np.zeros((N, N, 3), F), np.zeros((N, N), F)
    y = ((np.arange(N) + .5) * px).astype(F)[:, None]
    hell, tief = np.array([1.05, 1.0, .92], F), np.array([.80, .66, .48], F)
    for i in range(bretter):
        X = np.arange(round(i * N / bretter), round((i + 1) * N / bretter))
        x = ((X + .5) * px - i * b).astype(F)[None, :]
        roll = int(rng.integers(0, N))
        W = np.roll(wx, roll, 0)[:, X]
        mitte, ab = b * rng.uniform(-.2, 1.2), rng.uniform(.004, .05)                                  # Lage zum Kern
        achse = ab + .030 * np.sin(2 * np.pi * (y / groesse + rng.random())) * rng.uniform(.4, 1.0)      # Stamm wächst krumm: Fladern
        dx = x - mitte + W * .004
        R_ = np.sqrt(dx * dx + achse * achse) + W * .0012
        ast = np.zeros_like(R_)
        for _ in range(rng.poisson(astig * 2)):
            ax, ay, ar = rng.uniform(.15, .85) * b, rng.uniform(0, groesse), rng.uniform(.004, .011)
            dy = (y - ay + groesse / 2) % groesse - groesse / 2
            e = np.sqrt((x - ax) ** 2 + (dy * .62) ** 2)
            R_ = R_ + .012 * np.exp(-(e / (ar * 2.2)) ** 2)
            ast = np.maximum(ast, stufe(ar * 1.15, ar * .85, e) * (.75 + .25 * np.sin(e / ar * 14)))
        p = R_ / ring * rng.uniform(.8, 1.2)
        s = p % 1
        spaet = stufe(.35, .93, s) * (1 - stufe(.94, 1.0, s))                                          # weiches Frühholz, harte dunkle Kante
        sp = spaet * (.55 + .45 * np.sin(np.floor(p) * 2.4) ** 2)
        c = (hell * (1 - sp[..., None] * dunkel) + tief * sp[..., None] * dunkel) * rng.uniform(.86, 1.12)
        c = c * (1 + .035 * np.roll(faser, roll, 0)[:, X] + .018 * wolke[:, X])[..., None]
        c = c * (1 - .75 * ast[..., None]) + np.array([.36, .22, .12], F) * .75 * ast[..., None]
        po = stufe(1.3, 2.4, np.roll(pore, roll, 0)[:, X]) * (1 - ast)
        C[:, X] = c * (1 - .30 * po)[..., None]
        k = np.minimum(x, b - x)
        f = np.clip(1 - k / (fuge * 2.5), 0, 1)
        H[:, X] = sp * .00006 - po * .00009 - f * fuge
        C[:, X] *= (1 - .5 * f)[..., None]
    kr = weich(risse(rng, 230, 500, 1, .03), .6)
    H = H - kr * .00010 + wolke * .0002 + faser * .000012
    C *= (1 + .16 * kr)[..., None]
    speichern(ziel, name, C * .5, H, .52 + .05 * faser + .12 * kr + .03 * wolke, groesse, wie=wie)


def gebrauch(ziel, name, seed, groesse, wie=None):
    """Spurenkarte für Lack, Holz und Kunststoff: R Kratzer, G Schmutz und Griffspuren, B Stellen, an denen der Lack abplatzt."""
    rng = np.random.default_rng(seed)
    kr = np.maximum(weich(risse(rng, 800, 600, 1, .02), .5), .9 * weich(risse(rng, 120, 900, 3, .03), .8))
    kr = np.maximum(kr, .55 * weich(risse(rng, 2600, 160, 1, .05), .5))
    fein, mittel, wolke = rauschen(rng, .0008, .006, .8), rauschen(rng, .004, .05, 1.2), rauschen(rng, .03, .4, 1.3)
    kr *= stufe(-1.0, 1.0, wolke + .5 * mittel) * .85 + .15
    schmutz = np.clip(.42 + .16 * wolke + .11 * mittel + .05 * fein, 0, 1)
    d, z = koerner(rng, 16, 1.0)                                                                      # verschmierte Handflecken
    schmutz = np.clip(schmutz + .22 * stufe(.5, .1, d + .10 * mittel) * (z > .55), 0, 1)
    ab = np.clip(.5 + .17 * mittel + .12 * wolke + .11 * fein + .16 * (kr > .5), 0, 1)
    d = os.path.join(ziel, name)
    os.makedirs(d, exist_ok=True)
    Image.fromarray((np.stack([np.clip(kr, 0, 1), schmutz, ab], -1) * 255 + .5).astype(np.uint8)).save(d + "/spuren.png")
    importdatei(d + "/spuren.png")
    print("fertig", name, flush=True)


SAETZE = {
    "eigen_pfanne": (dach, dict(seed=31, groesse=2.15, spalten=10, reihen=6, art="pfanne", versatz=0, moos=.05, wie=(.20, .085, .05),
        palette=[(.62, .31, .22), (.68, .37, .26), (.55, .27, .20), (.47, .26, .21), (.66, .40, .30)])),
    "eigen_biber": (dach, dict(seed=32, groesse=2.16, spalten=12, reihen=14, art="biber", moos=.0001, wie=(.23, .095, .055),
        palette=[(.64, .32, .22), (.71, .39, .27), (.55, .26, .19), (.45, .25, .21), (.69, .43, .31)])),
    "eigen_schiefer": (dach, dict(seed=33, groesse=2.25, spalten=9, reihen=12, art="schiefer", moos=-.1, rauh=.62, wie="grey_roof_tiles_02",
        palette=[(.38, .40, .43), (.44, .45, .47), (.33, .35, .39), (.46, .45, .44), (.36, .37, .38)])),
    "eigen_linoleum": (linoleum, dict(seed=41, groesse=2.4, wie="linoleum_brown")),
    "eigen_granulat": (granulat, dict(seed=42, groesse=1.3, wie="rubberized_track", farben=[(.52, .22, .18), (.60, .28, .22), (.46, .18, .15), (.30, .16, .15), (.64, .36, .28)])),
    "eigen_holz": (holz, dict(seed=43, groesse=1.2, bretter=10, wie="oak_veneer_01")),
    "eigen_gebrauch": (gebrauch, dict(seed=44, groesse=1.5, wie=None)),
    "eigen_ziegel_rot": (mauer, dict(seed=11, groesse=2.08, lagen=28, laenge=8, art="kreuz", fuge=.010, falten=.5, brand=.45, pore=.55,
        palette=[(.60, .29, .21), (.68, .36, .25), (.54, .23, .17), (.71, .42, .30), (.47, .21, .17)], moertel=(.62, .59, .54), wie="red_brick")),
    "eigen_ziegel_gelb": (mauer, dict(seed=12, groesse=2.08, lagen=28, laenge=8, art="wild", fuge=.010, falten=.7, brand=.30, pore=.5,
        palette=[(.80, .66, .43), (.86, .73, .52), (.74, .57, .36), (.83, .66, .47), (.70, .56, .40)], moertel=(.66, .63, .57), wie="yellow_brick")),
    "eigen_klinker": (mauer, dict(seed=13, groesse=2.0, lagen=26, laenge=8, art="wild", fuge=.009, falten=.25, brand=.85, pore=.25, rauh=.62, rund=.003,
        palette=[(.42, .20, .17), (.34, .17, .16), (.50, .25, .19), (.30, .19, .20), (.46, .20, .15)], moertel=(.58, .56, .53), wie="red_brick_03")),
    "eigen_ziegel_bunt": (mauer, dict(seed=14, groesse=2.20, lagen=30, laenge=8, art="wild", fuge=.011, falten=1.1, brand=.65, pore=.6, schief=.0018, rund=.005,
        palette=[(.60, .30, .22), (.72, .47, .34), (.48, .25, .20), (.74, .56, .42), (.42, .27, .25), (.66, .36, .24)], moertel=(.63, .60, .54), wie="mixed_brick_wall")),
    "eigen_ziegel_brand": (mauer, dict(seed=17, groesse=2.08, lagen=28, laenge=8, art="kreuz", fuge=.012, falten=.9, brand=.55, pore=.8, schief=.0022, rund=.006, tief=.0065,
        palette=[(.58, .30, .23), (.66, .40, .30), (.50, .25, .20), (.70, .48, .37)], moertel=(.70, .67, .61), wie="brick_4")),
    "eigen_quader": (mauer, dict(seed=15, groesse=2.6, lagen=6, laenge=4, art="quader", fuge=.007, quader=True, rund=.006, schief=.0012, rauh=.90, tief=.007, pore=.35,
        palette=[(.76, .68, .53), (.81, .73, .58), (.71, .62, .47), (.78, .67, .50)], moertel=(.70, .66, .58), wie="sandstone_blocks_08")),
    "eigen_quader_hell": (mauer, dict(seed=16, groesse=3.0, lagen=5, laenge=3, art="quader", fuge=.006, quader=True, rund=.005, schief=.0009, rauh=.86, tief=.006, pore=.9,
        palette=[(.84, .80, .72), (.87, .84, .77), (.80, .75, .66), (.85, .80, .70)], moertel=(.74, .71, .65), wie=(.60, .55, .46))),
    "eigen_putz": (putz, dict(seed=21, groesse=2.6, wie="painted_plaster_wall")),
    "eigen_kratzputz": (kratzputz, dict(seed=22, groesse=2.2, wie="plastered_wall")),
    "eigen_beton": (beton, dict(seed=23, groesse=2.4, wie="concrete_wall_008")),
    "eigen_lack": (lack, dict(seed=24, groesse=1.2, wie="painted_plaster_wall")),
}


def main(ziel, namen=None):
    for n in namen or SAETZE:
        f, k = SAETZE[n]
        k = dict(k)
        if isinstance(k["wie"], str):
            k["wie"] = linear(np.asarray(Image.open(f"{ziel}/{k['wie']}/diff.jpg").convert("RGB").resize((512, 512), Image.BOX), F) / 255).reshape(-1, 3).mean(0)
        f(ziel, n, **k)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2].split(",") if len(sys.argv) > 2 else None)
