#!/usr/bin/env python3
"""Beamte, Feuerwehrleute und Klinikpersonal aus demselben Baukasten wie die Passanten (stadt-probehaus/tools/menschen.py).
Neu sind Köpfe, Uniformfarben, Leuchtstreifen, Aufdrucke, Schutzweste, Gürtel und Kittel. Gehen, Reden und Sitzen kommen aus den fertigen Passanten.
Aufruf: python uniformen.py <ara3d-data/assets> <assets/menschen> [name,name]      braucht numpy und Pillow"""
import json, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HIER, "../../stadt-probehaus/tools"))
NUR = sys.argv[3].split(",") if len(sys.argv) > 3 else None
sys.argv = sys.argv[:3]
import menschen as M  # noqa: E402

B = M.BLEIBT.index
SCHRIFT = os.path.join(HIER, "../blender/schriften/")
FETT = next(SCHRIFT + f for f in sorted(os.listdir(SCHRIFT)) if "ExtraBold" in f or "Bold" in f and f.endswith("ttf"))
N = 2048
FERTIG = set()
GELB, SILBER = (0.80, 0.86, 0.10), (0.72, 0.74, 0.75)
HELL = {"caucasian": 1.0}
mann = lambda **k: dict(dict(g="male", muskel=.6, gewicht=.5, groesse=.55, herkunft=HELL, auge="brown", braue="eyebrow001", schuh="shoes06"), **k)
frau = lambda **k: dict(dict(g="female", muskel=.52, gewicht=.44, groesse=.5, herkunft=HELL, auge="brown", braue="eyebrow006", schuh="shoes05"), **k)
NAVY, NACHT = "2b3a52", "1c2432"
PERSONEN = {
    "pol_a": mann(hoehe=1.83, alter=.30, haut="middleage_caucasian_male", auge="blue", haar="short04", haarton="5a4632", kleid="male_casualsuit03", farben=(NAVY, NACHT), vorbild="m_anzug", dienst="polizei"),
    "pol_b": frau(hoehe=1.72, alter=.16, haut="young_caucasian_female2", auge="green", haar="ponytail01", haarton="8a5a34", kleid="female_casualsuit01", farben=(NAVY, NACHT), vorbild="f_jeans", dienst="polizei"),
    "pol_c": mann(hoehe=1.78, alter=.5, gewicht=.62, herkunft={"african": 1.0}, haut="old_african_male", haar="short01", braue="eyebrow002", kleid="male_casualsuit03", farben=(NAVY, NACHT), vorbild="m_sakko", dienst="polizei_innen"),
    "fw_a": mann(hoehe=1.85, alter=.22, muskel=.72, haut="young_caucasian_male2", auge="blue", haar="short04", haarton="3a2a1e", kleid="male_worksuit01", farben=("4c4a40", None), vorbild="m_pulli", dienst="einsatz"),
    "fw_b": mann(hoehe=1.79, alter=.42, gewicht=.58, herkunft={"asian": 1.0}, haut="middleage_asian_male", haar="short02", kleid="male_casualsuit04", farben=("26324a", "202632"), vorbild="m_shirt", dienst="wache"),
    "fw_c": frau(hoehe=1.74, alter=.18, muskel=.66, herkunft={"african": .8, "caucasian": .2}, haut="young_african_female", haar="rehmanpolanski_hair_bun_brown", braue="eyebrow008", kleid="female_casualsuit01", farben=("26324a", "202632"), vorbild="f_sport", dienst="wache"),
    "kl_a": frau(hoehe=1.67, alter=.24, haut="middleage_caucasian_female", auge="blue", haar="ponytail01", haarton="c09a5c", kleid="female_casualsuit01", farben=("2f8f8f", "e4e8e8"), vorbild="f_jeans", dienst="pflege"),
    "kl_b": mann(hoehe=1.81, alter=.2, herkunft={"african": 1.0}, haut="young_african_male", haar="short01", braue="eyebrow002", kleid="male_casualsuit04", farben=("2f8f8f", "e4e8e8"), vorbild="m_shirt", dienst="pflege", schuh="shoes05"),
    "kl_c": frau(hoehe=1.65, alter=.36, herkunft={"asian": 1.0}, haut="middleage_asian_female", haar="bob01", kleid="female_casualsuit01", farben=("7fa6b8", "3a4450"), vorbild="f_sport", dienst="arzt"),
    "kl_d": mann(hoehe=1.80, alter=.52, haut="old_caucasian_male", auge="blue", haar="short02", haarton="9a9893", kleid="male_casualsuit03", farben=("9fb6c8", "3a4048"), vorbild="m_hemd", dienst="arzt", schuh="shoes01"),
}


# --- Lage jedes Bildpunkts auf dem Körper -----------------------------------------------------------------------
def lagekarte(teil, n=N):
    """Für jeden Bildpunkt des Schnittmusters: Ort in Ruhehaltung (Meter), Normale, belegt."""
    _, v, no, t, j, w, ix, _ = teil
    ort, nor, da = np.zeros((n, n, 3), np.float32), np.zeros((n, n, 3), np.float32), np.zeros((n, n), bool)
    for a in ix.reshape(-1, 3):
        p = t[a] * n
        x0, y0 = np.floor(p.min(0)).astype(int) - 1
        x1, y1 = np.ceil(p.max(0)).astype(int) + 2
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, n), min(y1, n)
        d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
        if abs(d) < 1e-6 or x1 <= x0 or y1 <= y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        b = ((X - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (Y - p[0, 1])) / d
        c = ((p[1, 0] - p[0, 0]) * (Y - p[0, 1]) - (X - p[0, 0]) * (p[1, 1] - p[0, 1])) / d
        m = (b >= -.02) & (c >= -.02) & (b + c <= 1.02)
        k = np.stack([1 - b - c, b, c], -1)[m]
        ort[y0:y1, x0:x1][m], nor[y0:y1, x0:x1][m], da[y0:y1, x0:x1][m] = k @ v[a], k @ no[a], True
    return ort, nor, da


def male(bild, maske, farbe, deck=1.0, relief=.55):
    """Farbe auflegen; Falten bleiben als Helligkeit sichtbar."""
    l = M.hell(bild)
    grob = np.asarray(Image.fromarray((l * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(24)), np.float32) / 255
    rel = np.clip(l / np.maximum(grob, .02), .6, 1.5) ** relief
    d = (maske * deck)[..., None]
    return bild * (1 - d) + np.clip(np.asarray(farbe) * rel[..., None], 0, 1) * d


def aufdruck(bild, ort, nor, text, mitte, hoehe, vorn, farbe, breite=None):
    """Schrift waagerecht auf Brust oder Rücken projizieren. mitte = (x, y) in Metern."""
    f = ImageFont.truetype(FETT, 200)
    x0, y0, x1, y1 = f.getbbox(text)
    s = Image.new("L", (x1 - x0 + 20, y1 - y0 + 20))
    ImageDraw.Draw(s).text((10 - x0, 10 - y0), text, font=f, fill=255)
    s = np.asarray(s, np.float32) / 255
    b = hoehe * s.shape[1] / s.shape[0] if breite is None else breite
    u = (ort[..., 0] - mitte[0]) / b * (1 if vorn else -1) + .5
    w = .5 - (ort[..., 1] - mitte[1]) / hoehe
    m = (u > 0) & (u < 1) & (w > 0) & (w < 1) & ((nor[..., 2] > .15) if vorn else (nor[..., 2] < -.15))
    a = np.zeros(m.shape, np.float32)
    a[m] = s[(w[m] * (s.shape[0] - 1)).astype(int), (u[m] * (s.shape[1] - 1)).astype(int)]
    return male(bild, a, farbe, 1.0, .4)


def band(y, mitte, halb):
    return np.clip((halb - abs(y - mitte)) / .0015 + .5, 0, 1)


def leuchtstreifen(bild, y, da, mitte, extra=1.0):
    bild = male(bild, band(y, mitte, .034) * da * extra, GELB)
    return male(bild, band(y, mitte, .016) * da * extra, SILBER)


def kasten(q, r):
    """Gleitender Mittelwert über (2r + 1)² Bildpunkte."""
    for a in (0, 1):
        c = np.cumsum(np.pad(q.astype(np.float64), [(r + 1, r) if a == b else (0, 0) for b in (0, 1)]), a)
        q = (np.take(c, range(2 * r + 1, c.shape[a]), a) - np.take(c, range(c.shape[a] - 2 * r - 1), a)) / (2 * r + 1)
    return q


def uniform(name, p, teil):
    """Schnittmuster umfärben und bedrucken."""
    kid, h = p["kleid"], p["hoehe"]
    ein = next(i for i in M.KAT["outfits"] if i["id"] == kid)["material"]
    ort, nor, da = lagekarte(teil)
    if p["dienst"] == "einsatz":
        roh = np.asarray(Image.open(M.QUELLE + "textures/" + ein["diffuse"]).convert("RGB").resize((N, N), Image.LANCZOS), np.float32) / 255
        latz = (roh[..., 2] - roh[..., 0]) > .10
        l = M.hell(roh)
        bild = np.where(latz[..., None], np.array([.40, .335, .20]) * (np.clip(l / np.median(l[latz]), .3, 1.6) ** .9)[..., None], np.array([.115, .15, .22]) * np.clip(.8 + .4 * (l / .95), .3, 1.25)[..., None])
    else:
        bild = np.asarray(M.faerben(kid, *p["farben"]).resize((N, N), Image.LANCZOS), np.float32) / 255
        hose = np.asarray(Image.fromarray(M.hosenmaske(kid, 1024, 1024).astype(np.uint8) * 255).resize((N, N))) > 127
        ton = np.array([int(p["farben"][1][i:i + 2], 16) / 255 for i in (0, 2, 4)])
        l = M.hell(bild)
        flach = ton * (np.clip(l / max(np.median(l[hose]), .01), .4, 1.6) ** .35)[..., None]   # keine ausgewaschenen Jeans an der Uniform
        bild = np.where(hose[..., None], flach, bild)
        if kid == "male_casualsuit03":                          # Streifen aus dem Hemd nehmen
            ob = np.array([int(p["farben"][0][i:i + 2], 16) / 255 for i in (0, 2, 4)])
            weich = np.asarray(Image.fromarray((l * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(9)), np.float32) / 255
            bild = np.where(hose[..., None], bild, ob * (np.clip(weich / max(np.median(weich[~hose]), .01), .6, 1.35))[..., None])
    y, x = ort[..., 1], ort[..., 0]
    bein = da & (y < .47 * h) & (abs(x) < .20 * h)
    if p["dienst"] == "einsatz":
        for m in (.20 * h, .245 * h):
            bild = leuchtstreifen(bild, y, bein, m)
        bild = aufdruck(bild, ort, nor, "FEUERWEHR", (0, .765 * h), .036, False, SILBER)
    if p["dienst"] == "wache":
        bild = aufdruck(bild, ort, nor, "FEUERWEHR", (0, .760 * h), .040, False, (.86, .87, .86))
        bild = aufdruck(bild, ort, nor, "FEUERWEHR", (.075, .775 * h), .016, True, (.86, .87, .86))
        aermel = da & (abs(x) > .125 * h) & (y > .6 * h)
        bild = male(bild, band(abs(x), .155 * h, .012) * aermel, (.62, .05, .04))
    if p["dienst"].startswith("polizei"):
        bild = aufdruck(bild, ort, nor, "POLIZEI", (0, .765 * h), .052, False, (.86, .88, .90))
        bild = aufdruck(bild, ort, nor, "POLIZEI", (-.075, .770 * h), .017, True, (.86, .88, .90))
        naht = da & (y < .55 * h) & (abs(nor[..., 0]) > .93) & (abs(ort[..., 2] - np.median(ort[..., 2][bein])) < .012)
        bild = male(bild, naht * 1.0, (.42, .50, .62))
    if p["dienst"] == "pflege":
        bild = aufdruck(bild, ort, nor, "PFLEGE", (.075, .765 * h), .015, True, (.92, .95, .95))
    # Ränder der Nahtinseln ausfließen lassen, sonst blitzt in der Ferne der Grund durch
    fuell = bild * da[..., None]
    g = da.astype(np.float32)
    for r in (3, 9, 27):
        k = [kasten(q, r) for q in (*np.moveaxis(fuell, -1, 0), g)]
        neu = (g < .5) & (k[3] > .01)
        for c in range(3):
            fuell[..., c][neu] = k[c][neu] / k[3][neu]
        g[neu] = 1
    Image.fromarray((np.clip(fuell, 0, 1) * 255).astype(np.uint8)).save(M.ZIEL + f"kleid_{name}.jpg", quality=91)
    FERTIG.add(f"kleid_{name}.jpg")                             # bauen() würde danach das unbedruckte Schnittmuster darüberschreiben


# --- Aufgesetzte Teile --------------------------------------------------------------------------------------------
def schale(teil, wahl, dick, runden=8, rand=.004):
    """Zweite Hülle über der Kleidung: gewählte Dreiecke verschweißen, glätten, nach außen setzen. Sie folgt denselben Knochen."""
    _, v, no, t, j, w, ix, _ = teil
    uni, inv = np.unique(np.round(v, 4), axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    erst = np.zeros(len(uni), int)
    erst[inv] = np.arange(len(v))
    p, kn, ge = v[erst].astype(float), j[erst], w[erst]
    d = inv[ix.reshape(-1, 3)]
    d = d[wahl(p)[d].all(1) & (d[:, 0] != d[:, 1]) & (d[:, 1] != d[:, 2]) & (d[:, 0] != d[:, 2])]
    k = np.concatenate([d[:, [0, 1]], d[:, [1, 2]], d[:, [2, 0]]])
    s = np.sort(k, 1)
    _, inn, zahl = np.unique(s, axis=0, return_index=True, return_counts=True)
    offen = k[inn[zahl == 1]]
    am_rand = np.zeros(len(p), bool)
    am_rand[offen.ravel()] = True
    norm = np.zeros_like(p)
    f = np.cross(p[d[:, 1]] - p[d[:, 0]], p[d[:, 2]] - p[d[:, 0]])
    for i in range(3):
        np.add.at(norm, d[:, i], f)
    if (norm[d.ravel()] * no[erst][d.ravel()]).sum() < 0:
        d, norm, offen = d[:, ::-1], -norm, offen[:, ::-1]
    norm /= np.maximum(np.linalg.norm(norm, axis=1, keepdims=True), 1e-9)
    q = p + norm * dick
    beide = np.concatenate([k, k[:, ::-1]])
    grad = np.maximum(np.bincount(beide[:, 0], minlength=len(p)), 1)[:, None]
    for r in range(runden):
        m = np.stack([np.bincount(beide[:, 0], q[beide[:, 1], c], minlength=len(p)) for c in range(3)], 1) / grad
        q = np.where(am_rand[:, None], q * .6 + m * .4 if r < 2 else q, m)
        tief = ((q - p) * norm).sum(1)
        q += norm * np.maximum(dick * .75 - tief, 0)[:, None]
    innen = p + norm * rand
    # Rand nach innen schließen
    r = []
    for a, b in offen:
        r += [(a, b + len(p), b), (a, a + len(p), b + len(p))]
    return np.concatenate([q, innen]), np.concatenate([d, np.array(r)]), np.concatenate([kn, kn]), np.concatenate([ge, ge])


def ablegen(netz, stoff, v, d, kn, ge, uv):
    n = np.zeros_like(v)
    f = np.cross(v[d[:, 1]] - v[d[:, 0]], v[d[:, 2]] - v[d[:, 0]])
    for i in range(3):
        np.add.at(n, d[:, i], f)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    netz.teile.append((stoff, v.astype("<f4"), n.astype("<f4"), uv.astype("<f4"), kn.astype("u1"), ge.astype("<f4"), d.reshape(-1).astype("<u4"), True))


def eben(v, h, vorn):
    """Abwicklung für Weste und Kittel: Vorderseite links im Bild, Rückseite rechts."""
    u = np.where(vorn, .25 + v[:, 0] / h * .9, .75 - v[:, 0] / h * .9)
    return np.stack([u, 1 - (v[:, 1] / h - .30) / .60], 1)


def trennen(v, d, kn, ge, h):
    """Dreiecke in vorn und hinten teilen, damit die Abwicklung an der Seite nicht verschmiert."""
    c = np.cross(v[d[:, 1]] - v[d[:, 0]], v[d[:, 2]] - v[d[:, 0]])[:, 2] > 0
    out = []
    for s in (True, False):
        e = d[c == s]
        k, i = np.unique(e, return_inverse=True)
        out.append((v[k], i.reshape(-1, 3), kn[k], ge[k], eben(v[k], h, s)))
    n = len(out[0][0])
    return np.concatenate([out[0][0], out[1][0]]), np.concatenate([out[0][1], out[1][1] + n]), *[np.concatenate([out[0][i], out[1][i]]) for i in (2, 3, 4)]


def kiste(netz, stoff, teil, mitte, mass, rund=.25):
    """Tasche oder Funkgerät, fest an den Knochen des nächsten Kleidungspunkts, nach der Fläche dort ausgerichtet."""
    _, v, no, _, j, w, _, _ = teil
    i = int(np.argmin(((v - mitte) ** 2).sum(1)))
    z = no[i] * [1, 0, 1]
    z /= np.linalg.norm(z)
    x = np.cross([0, 1, 0], z)
    a, b, c = np.array(mass) / 2
    r = min(a, b) * rund
    ring = [(sx * (a - r) + r * np.cos(t), sy * (b - r) + r * np.sin(t)) for sx, sy, t0 in ((1, 1, 0), (-1, 1, np.pi / 2), (-1, -1, np.pi), (1, -1, 3 * np.pi / 2)) for t in np.linspace(t0, t0 + np.pi / 2, 4)]
    lagen = [(1, -c), (1, c * .55), (.93, c * .9), (.80, c)]
    p = np.array([v[i] + x * q[0] * s + np.array([0, 1, 0]) * q[1] * s + z * (t + c) for s, t in lagen for q in ring] + [v[i] + z * 2 * c])
    m = len(ring)
    d = [(l * m + k, l * m + (k + 1) % m, (l + 1) * m + (k + 1) % m) for l in range(3) for k in range(m)] + [(l * m + k, (l + 1) * m + (k + 1) % m, (l + 1) * m + k) for l in range(3) for k in range(m)] + [(3 * m + k, 3 * m + (k + 1) % m, 4 * m) for k in range(m)]
    ablegen(netz, stoff, p, np.array(d), np.tile(j[i], (len(p), 1)), np.tile(w[i], (len(p), 1)), p[:, :2] * 6)


def guertel(netz, teil, h, stoff="ausr_leder"):
    v, d, kn, ge = schale(teil, lambda p: (abs(p[:, 1] - .565 * h) < .030) & (abs(p[:, 0]) < .125 * h), .011, 4)
    ablegen(netz, stoff, v, d, kn, ge, v[:, :2] * 5)
    for x, z, m in ((.155, .02, (.075, .13, .045)), (-.15, .05, (.06, .10, .04)), (-.12, -.09, (.07, .09, .035)), (.10, -.10, (.05, .12, .04)), (.07, .12, (.05, .075, .03))):
        kiste(netz, stoff, teil, np.array([x, .555 * h, z]), m)
    kiste(netz, "ausr_metall", teil, np.array([0, .565 * h, .14]), (.055, .040, .022))


def weste(netz, name, teil, h):
    hals = lambda p: (p[:, 1] > .795 * h) & (abs(p[:, 0]) < .055 * h)
    v, d, kn, ge = schale(teil, lambda p: (p[:, 1] > .605 * h) & (p[:, 1] < .835 * h) & (abs(p[:, 0]) < .098 * h) & ~hals(p), .021, 14)
    ablegen(netz, "ausr_weste_" + name, *trennen(v, d, kn, ge, h))
    for x, y, m in ((.085, .665, (.062, .105, .030)), (.018, .665, (.062, .105, .030)), (-.052, .665, (.062, .105, .030))):
        kiste(netz, "ausr_stoff", teil, np.array([x, y * h, .20]), m)
    kiste(netz, "ausr_leder", teil, np.array([-.105, .765 * h, .20]), (.052, .095, .034))
    b = Image.new("RGB", (1024, 1024), (24, 29, 38))
    r = np.random.default_rng(3)
    a = np.asarray(b, np.float32) + r.normal(0, 2.2, (1024, 1024, 1))
    z = ImageDraw.Draw(b := Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    f = lambda g: ImageFont.truetype(FETT, g)
    oben = lambda y: (1 - (y - .30) / .60) * 1024
    for y in np.arange(.62, .80, .0165):                         # Schlaufenband
        z.line([(0, oben(y)), (1024, oben(y))], fill=(17, 21, 28), width=9)
        for x in range(0, 1024, 22):
            z.line([(x, oben(y) - 5), (x, oben(y) + 5)], fill=(34, 40, 51), width=2)
    for x, y, g, w in ((768, .745, 52, 226), (256, .772, 26, 118)):
        z.rounded_rectangle([x - w / 2, oben(y) - g * .72, x + w / 2, oben(y) + g * .72], 8, fill=(18, 24, 36), outline=(60, 68, 82), width=3)
        z.text((x, oben(y)), "POLIZEI", font=f(g), fill=(222, 226, 230), anchor="mm")
    b.save(M.ZIEL + f"ausr_weste_{name}.jpg", quality=92)


def kittel(netz, name, teil, h):
    """Offener Arztkittel: Hülle über Rumpf und Ärmeln, darunter ein Schoß bis zum Knie, vorn offen."""
    offen = lambda p: (p[:, 2] > np.median(p[:, 2])) & (abs(p[:, 0]) < .030 * h + np.clip(p[:, 1] / h - .70, 0, 1) * .22 * h)
    v, d, kn, ge = schale(teil, lambda p: (p[:, 1] > .565 * h) & ~offen(p) & ~((p[:, 1] > .825 * h) & (abs(p[:, 0]) < .045 * h)), .013, 6)
    ablegen(netz, "ausr_kittel", v, d, kn, ge, v[:, :2] * 3)
    _, p0, _, _, _, _, _, _ = teil
    guert = p0[(abs(p0[:, 1] - .575 * h) < .02) & (abs(p0[:, 0]) < .13 * h)]
    mx, mz = guert[:, [0, 2]].mean(0)
    ax, az = np.ptp(guert[:, 0]) / 2 + .016, np.ptp(guert[:, 2]) / 2 + .016
    w0 = np.arcsin(min(.9, .034 * h / ax))
    wi = np.linspace(w0, 2 * np.pi - w0, 49)
    hose = p0[(p0[:, 1] < .56 * h) & (p0[:, 1] > .28 * h) & (abs(p0[:, 0]) < .2 * h)]
    P, K, G = [], [], []
    hoehen = np.linspace(.59, .30, 12)
    for k, y in enumerate(hoehen):
        s = 1 + .20 * (k / 11) + .015
        nah = hose[abs(hose[:, 1] - y * h) < .03 * h]              # der Schoß bleibt überall weiter als Hüfte und Beine
        rx, rv, rh = max(ax * s, abs(nah[:, 0] - mx).max() + .03), max(az * (s + .10), (nah[:, 2] - mz).max() + .035 + .05 * k / 11), max(az * s, (mz - nah[:, 2]).max() + .025)
        for a in wi:
            falte = 1 + .035 * (k / 11) * np.sin(a * 9)
            P.append((mx + np.sin(a) * rx * falte, y * h, mz + np.cos(a) * (rv if np.cos(a) > 0 else rh) * falte))
            t = np.clip((k - 1) / 10, 0, 1) * .85
            li = np.clip(.5 + np.sin(a) * .9, 0, 1)
            K.append((B("root"), B("upperleg01.L"), B("upperleg01.R"), 0)), G.append((1 - t, t * li, t * (1 - li), 0))
    m = len(wi)
    D = [q for k in range(11) for i in range(m - 1) for q in ((k * m + i, k * m + i + 1, (k + 1) * m + i + 1), (k * m + i, (k + 1) * m + i + 1, (k + 1) * m + i))]
    P = np.array(P)
    ablegen(netz, "ausr_kittel", P, np.array(D), np.array(K), np.array(G), np.stack([np.tile(wi, 12) * .4, P[:, 1] * 3], 1))
    for x in (.10, -.10):
        kiste(netz, "ausr_kittel", teil, np.array([x, .60 * h, .16]), (.10, .12, .006), .1)
    kiste(netz, "ausr_schild", teil, np.array([.085, .745 * h, .2]), (.075, .045, .010), .15)


# --- Bewegungen der Passanten übernehmen ----------------------------------------------------------------------------
def vorbild(datei, namen, fig):
    b = open(datei, "rb").read()
    n = struct.unpack_from("<I", b, 12)[0]
    g, blob = json.loads(b[20:20 + n]), b[28 + n:]
    def lies(i):
        a = g["accessors"][i]
        s = g["bufferViews"][a["bufferView"]]
        k = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
        return np.frombuffer(blob, "<f4", a["count"] * k, s.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)
    huefte = g["nodes"][0]["translation"][1]
    out = {}
    for an in g["animations"]:
        name = an["name"].removesuffix("-loop")
        if name not in namen:
            continue
        zeit = lies(an["samplers"][0]["input"])[:, 0]
        q = np.zeros((len(zeit), len(M.BLEIBT), 4), np.float32)
        for k in an["channels"]:
            x = lies(an["samplers"][k["sampler"]]["output"])
            if k["target"]["path"] == "rotation":
                q[:, k["target"]["node"]] = x
            else:
                weg = x.copy()
        if name.startswith("sitzen"):
            weg = weg + [0, (fig.ruhe[0][1] - huefte) * .25, 0]
        else:
            weg = weg * (fig.ruhe[0][1] / huefte)
        out[name] = (q, weg, float(zeit[-1]), fig.ruhe[0][1] / huefte)
    return out


_glb = M.glb
_quat = M.quat


def glb(datei, netz, fig, clips, name):
    p = PERSONEN[name]
    teil = next(t for t in netz.teile if t[0] == "kleid_" + name)
    uniform(name, p, teil)
    h = p["hoehe"]
    if p["dienst"].startswith("polizei"):
        guertel(netz, teil, h)
    if p["dienst"] == "polizei":
        weste(netz, name, teil, h)
    if p["dienst"] == "arzt":
        kittel(netz, name, teil, h)
    if p["dienst"] in ("pflege", "wache"):
        kiste(netz, "ausr_schild", teil, np.array([-.085, .745 * h, .2]), (.070, .042, .008), .15)
    farbe = "schwarz" if p["dienst"] not in ("pflege", "arzt") else "weiss" if p["dienst"] == "pflege" else None
    if farbe:                                                    # Diensthalbschuhe schwarz, Klinikschuhe weiß
        netz.teile = [(t[0].replace("schuh_", f"ausr_{farbe}_"), *t[1:]) for t in netz.teile]
    for n, (q, weg, dauer, _) in vorbild(M.ZIEL + p["vorbild"] + ".glb", ("gehen", "gehen_handy", "reden", "reden_2", "sitzen"), fig).items():
        clips[n] = ([(list(a), [w]) for a, w in zip(q, weg)], dauer, clips[n][2] if n in clips else 0.0)
    M.quat = lambda R: R if np.ndim(R) == 1 else _quat(R)
    _glb(datei, netz, fig, clips, name)
    M.quat = _quat


if __name__ == "__main__":
    M.glb, M.PERSONEN = glb, PERSONEN
    M.bilder()
    sichern = Image.Image.save
    Image.Image.save = lambda s, z, *a, **k: None if os.path.basename(str(z)) in FERTIG else sichern(s, z, *a, **k)
    datei = M.ZIEL + "menschen.json"
    tempo = json.load(open(datei))
    for n, p in PERSONEN.items():
        if NUR and n not in NUR:
            continue
        i = M.bauen(n, dict(p, farben=("808080", "808080") if None in p["farben"] else p["farben"]))
        v = tempo[p["vorbild"]]
        tempo[n] = {"gehen": v["gehen"] * p["hoehe"] / 1.76, "gehen_handy": v["gehen_handy"] * p["hoehe"] / 1.76, "frau": i["frau"]}
        json.dump(tempo, open(datei, "w"), indent=1)
