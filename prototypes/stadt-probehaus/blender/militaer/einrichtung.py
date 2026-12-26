"""Möbel, Werkstatt und Ausrüstung des Stützpunkts als Vorlagen (jede Gruppe ein Gegenstand, Boden bei z = 0, vorn = -y).
Aufruf: python3 einrichtung.py <ziel> moebel|geraet|waffen"""
from bau_kit import *


def kissen(k, x0, y0, z0, x1, y1, z1, mat, e=.45, m=None, falten=.0, **o):
    """Weicher Körper (Matratze, Kissen, Rucksackteil)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1)
    c, h = V((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2)
    for v in bm.verts:
        p = [math.copysign(abs(a) ** e, a) for a in v.co]
        w = 1 + falten * math.sin(p[0] * 9 + p[2] * 7) * math.sin(p[1] * 8 + 1)
        v.co = V(c.x + p[0] * h.x * w, c.y + p[1] * h.y * w, c.z + p[2] * h.z * w)
    k.add(bm, mat, m=m, **o)


def moebel():
    k = Bau('moebel')
    v = lambda n: k.gruppe(n, vorlage=True)
    r = k.rng
    v('bett')  # Etagenbett längs y, Mitte im Ursprung, Kopfende bei -y
    for x in (-.44, .44):
        for y in (-.98, .98):
            k.rohr([(x, y, 0), (x, y, 1.78)], .022, 'b_stahl_gruen', n=10, rund=0)
    for z in (.36, 1.30):
        for x in (-.44, .44):
            k.box(x - .015, -.98, z, x + .015, .98, z + .05, 'b_stahl_gruen', .004)
        for y in (-.98, .98):
            k.box(-.44, y - .015, z, .44, y + .015, z + .05, 'b_stahl_gruen', .004); k.rohr([(-.44, y, z + .38), (.44, y, z + .38)], .014, 'b_stahl_gruen', n=8, rund=0)
        kissen(k, -.42, -.95, z + .03, .42, .95, z + .17, 'b_matratze', .22)
        kissen(k, -.435, -.42, z + .10, .435, .965, z + .205, 'b_decke_oliv', .20, falten=.02)
        kissen(k, -.30, -.90, z + .15, .30, -.52, z + .29, 'b_laken', .5, falten=.04)
        k.box(-.436, -.46, z + .172, .436, -.36, z + .212, 'b_laken', .012)
    for i in range(4):
        k.rohr([(.44, .55, .50 + i * .22), (.44, .95, .50 + i * .22)], .012, 'b_stahl_gruen', n=8, rund=0)
    v('spind')
    k.box(-.40, -.25, .08, .40, .25, 1.88, 'b_stahl_gruen', .008)
    for s in (-1, 1):
        k.box(min(s * .01, s * .385), -.268, .11, max(s * .01, s * .385), -.248, 1.85, 'b_stahl_gruen', .005, ton=.5 + s * .3)
        for i in range(4):
            for z in (1.66, .22):
                k.box(s * .2 - .11, -.272, z + i * .03, s * .2 + .11, -.266, z + i * .03 + .010, 'b_schwarz', 0, klein=True)
        k.box(s * .06 - .012, -.285, .98, s * .06 + .012, -.266, 1.10, 'b_blank', .004); k.box(s * .2 - .05, -.272, 1.45, s * .2 + .05, -.267, 1.50, 'b_stahl_weiss', .001)
        for y in (-.2, .2):
            k.box(s * .36 - .02, y - .02, 0, s * .36 + .02, y + .02, .09, 'b_stahl_dunkel', .003)
    kissen(k, -.30, -.2, 1.88, .28, .2, 2.12, 'b_plane_s', .55, falten=.05)
    v('tisch')
    k.box(-.6, -.4, .72, .6, .4, .75, 'b_holz', .008)
    for x in (-.55, .55):
        k.rohr([(x, -.35, 0), (x, -.35, .7), (x, .35, .7), (x, .35, 0)], .015, 'b_stahl_dunkel', n=8)
    k.dreh_([(.0, .75), (.04, .75), (.045, .85), (.040, .85), (.036, .76), (0, .76)], 'b_stahl_gruen', n=18, m=at(.25, .1, 0), zu=False)
    k.box(-.35, -.15, .75, -.14, .14, .772, 'b_rot', .003); k.box(-.33, -.12, .772, -.12, .16, .788, 'b_stahl_weiss', .002, m=at(0, 0, 0))
    v('hocker')
    k.dreh_([(.17, .43), (.175, .45), (.17, .465), (0, .467)], 'b_holz', n=28); k.dreh_([(.15, .42), (.15, .432)], 'b_stahl_dunkel', n=28, zu=False)
    for i in range(4):
        w = math.radians(45 + 90 * i)
        k.rohr([(.12 * math.cos(w), .12 * math.sin(w), .43), (.19 * math.cos(w), .19 * math.sin(w), 0)], .011, 'b_stahl_dunkel', n=8, rund=0)
    v('bank')
    for y in (-.13, 0, .13):
        k.box(-.95, y - .055, .43, .95, y + .055, .46, 'b_holz', .008)
    for x in (-.75, .75):
        k.rohr([(x, -.17, 0), (x, -.15, .42), (x, .15, .42), (x, .17, 0)], .017, 'b_stahl_dunkel', n=8)
    v('rucksack')
    kissen(k, -.22, -.14, 0, .22, .14, .62, 'b_plane', .55, falten=.05); kissen(k, -.20, -.22, .06, .20, -.10, .34, 'b_plane', .6); kissen(k, -.31, -.10, .08, -.19, .10, .38, 'b_plane', .6); kissen(k, .19, -.10, .08, .31, .10, .38, 'b_plane', .6)
    kissen(k, -.21, -.17, .52, .21, .15, .68, 'b_plane', .5); k.plane((-.27, 0, .74), (.27, 0, .74), .075, 'b_plane_s')
    for x in (-.1, .1):
        k.box(x - .013, -.232, .10, x + .013, -.17, .60, 'b_gurt', .004)
    v('stiefel')
    for x in (-.07, .07):
        k.huelle([(x + sx * .045, y, z) for sx in (-1, 1) for y, z in ((-.17, .02), (-.17, .07), (-.05, .12), (.10, .02), (.10, .12))], 'b_schwarz', .018, seg=3)
        k.dreh_([(.052, .06), (.050, .26), (.043, .26), (.040, .10)], 'b_schwarz', n=16, m=at(x, .045, 0), zu=False); k.box(x - .05, -.18, 0, x + .05, .11, .022, 'b_gummi', .008)
    v('tafel')
    k.box(-.75, -.03, -.5, .75, 0, .5, 'b_holz', .008); k.box(-.71, -.034, -.46, .71, -.028, .46, 'b_kork', .002)
    for i in range(9):
        x, z = -.6 + (i % 5) * .29 + r.uniform(-.03, .03), (.18 if i < 5 else -.24) + r.uniform(-.06, .06)
        k.box(-.105, -.002, -.148, .105, 0, .148, ('b_papier', 'b_papier', 'b_gelb', 'b_papier')[i % 4], 0, m=at(x, -.035 - i * .0004, z) @ rot(0, r.uniform(-4, 4), 0))
        for j in range(6):
            k.box(-.085, -.0026, .10 - j * .035, .085 - r.uniform(0, .07), -.002, .108 - j * .035, 'b_schwarz', 0, m=at(x, -.035 - i * .0004, z), klein=True)
    v('loescher')
    k.dreh_([(0, -.28), (.07, -.27), (.075, -.24), (.075, .14), (.05, .20), (.02, .22), (.02, .26), (0, .26)], 'b_rot', n=22, m=at(0, -.10, 0), zu=False)
    k.box(-.02, -.16, .25, .02, -.06, .29, 'b_schwarz', .005); k.rohr([(.02, -.10, .24), (.10, -.10, .20), (.11, -.10, -.05), (.08, -.10, -.16)], .011, 'b_schwarz', n=8); k.box(-.13, -.004, .36, .13, 0, .62, 'b_rot', .002); k.box(-.05, -.006, .42, .05, -.004, .57, 'b_stahl_weiss', 0)
    v('waschbecken')
    k.huelle([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.28, 0, .88), (.28, -.42, .88), (.17, 0, .70), (.17, -.32, .70))], 'b_porzellan', .03, seg=3)
    k.box(-.22, -.37, .872, .22, -.07, .884, 'b_schwarz', .02) if False else k.dreh_([(.17, .883), (.14, .884), (.02, .884)], 'b_blank', n=24, m=at(0, -.22, 0), zu=False)
    k.rohr([(0, -.05, .88), (0, -.05, 1.02), (0, -.17, 1.02), (0, -.17, .97)], .012, 'b_blank', n=10); k.rohr([(0, -.15, .70), (0, -.15, .5), (0, -.01, .5)], .02, 'b_blank', n=10)
    k.box(-.25, -.02, 1.15, .25, 0, 1.75, 'spiegel', .004); k.box(-.26, -.12, 1.08, .26, 0, 1.095, 'b_blank', .003)
    v('schreibtisch')
    k.box(-.8, -.4, .72, .8, .4, .75, 'b_holz', .008); k.box(-.76, -.36, .05, -.35, .36, .72, 'b_stahl_weiss', .008); k.box(.72, -.36, 0, .76, .36, .72, 'b_stahl_weiss', .006)
    for z in (.08, .30, .52):
        k.box(-.75, .355, z, -.36, .375, z + .19, 'b_stahl_weiss', .005); k.box(-.62, .375, z + .13, -.49, .39, z + .145, 'b_blank', .003)
    k.box(-.20, -.20, .93, .36, -.17, 1.28, 'b_schwarz', .008); k.box(-.18, -.172, .95, .34, -.166, 1.26, 'display_bild', .001); k.box(.03, -.24, .75, .13, -.18, 1.0, 'b_schwarz', .006); k.box(-.03, -.28, .75, .19, -.12, .765, 'b_schwarz', .004)
    k.box(-.15, .02, .75, .30, .17, .772, 'b_schwarz', .006); k.box(.38, .05, .75, .44, .15, .775, 'b_schwarz', .01)
    for i in range(3):
        k.box(-.70 + i * .012, -.28, .75 + i * .03, -.42 + i * .012, .05, .775 + i * .03, ('b_stahl_gruen', 'b_papier', 'b_rot')[i], .003, m=rot(0, 0, 0))
    k.box(.50, -.30, .75, .72, -.10, .80, 'b_schwarz', .012); k.box(.52, -.22, .80, .70, -.18, .835, 'b_schwarz', .012); k.dreh_([(.038, .75), (.040, .84), (.036, .84), (.034, .76), (0, .76)], 'b_porzellan', n=18, m=at(.55, .2, 0), zu=False)
    v('buerostuhl')
    for i in range(5):
        w = TAU * i / 5
        k.rohr([(0, 0, .12), (.28 * math.cos(w), .28 * math.sin(w), .07)], .016, 'b_schwarz', n=8, rund=0); k.dreh_([(.03, -.02), (.03, .02)], 'b_schwarz', n=12, m=at(.28 * math.cos(w), .28 * math.sin(w), .03) @ rot(90, 0, 0))
    k.rohr([(0, 0, .1), (0, 0, .43)], .025, 'b_blank', n=12, rund=0); kissen(k, -.24, -.24, .42, .24, .24, .53, 'b_stoff_grau', .35); kissen(k, -.22, .19, .62, .22, .28, 1.05, 'b_stoff_grau', .35); k.rohr([(0, .1, .43), (0, .27, .45), (0, .28, .75)], .018, 'b_schwarz', n=8)
    v('aktenschrank')
    k.box(-.45, -.22, 0, .45, .22, 1.95, 'b_stahl_weiss', .008); k.box(-.43, -.235, .06, -.005, -.218, 1.90, 'b_stahl_weiss', .005); k.box(.005, -.235, .06, .43, -.218, 1.90, 'b_stahl_weiss', .005); k.box(-.04, -.25, .95, -.02, -.23, 1.10, 'b_blank', .003)
    for i in range(3):
        k.box(-.35 + i * .25, -.15, 1.95, -.15 + i * .25, .15, 2.18, ('b_kork', 'b_stahl_gruen', 'b_kork')[i], .006)
    v('kartentisch')
    k.box(-1.6, -.8, .82, 1.6, .8, .88, 'b_holz', .012); k.box(-1.55, -.75, .10, 1.55, .75, .16, 'b_holz', .01)
    for x in (-1.5, 1.5):
        for y in (-.7, .7):
            k.box(x - .05, y - .05, 0, x + .05, y + .05, .82, 'b_holz', .008)
    for i in range(9):
        x, y = r.uniform(-1.2, 1.2), r.uniform(-.55, .55)
        k.box(x - .03, y - .02, .884, x + .03, y + .02, .905, 'b_rot' if i % 2 else 'b_stahl_gruen', .003); k.rohr([(x, y, .905), (x, y, .97)], .002, 'b_blank', n=4, rund=0)
    k.box(1.1, .3, .88, 1.42, .55, .90, 'b_schwarz', .006)
    v('lagekarte')
    k.box(-1.35, -.03, -.85, 1.35, 0, .85, 'b_holz', .01)
    v('kantinentisch')
    k.box(-1.5, -.4, .72, 1.5, .4, .755, 'b_hell', .01)
    for x in (-1.2, 1.2):
        k.box(x - .03, -.05, .03, x + .03, .05, .72, 'b_stahl_dunkel', .005); k.box(x - .035, -.35, 0, x + .035, .35, .04, 'b_stahl_dunkel', .008)
    for x, y, w in ((-1.0, -.18, 0), (-.2, .17, 180), (.7, -.17, 4), (1.1, .18, 176)):
        m = at(x, y, .755) @ rot(0, 0, w)
        k.box(-.21, -.15, 0, .21, .15, .014, 'b_plastik', .006, m=m); k.dreh_([(0, .014), (.06, .014), (.10, .032), (.098, .036), (.06, .020), (0, .019)], 'b_porzellan', n=24, m=m @ at(-.04, 0, 0), zu=False); k.dreh_([(.03, .014), (.034, .10), (.031, .10), (.027, .02)], 'b_porzellan', n=16, m=m @ at(.14, .07, 0), zu=False)
        kissen(k, -.09, -.04, .02, .01, .05, .055, 'b_kork', .7, m=m)
        k.box(.09, -.10, .014, .105, .05, .018, 'b_blank', .001, m=m)
    v('kantinenbank')
    k.box(-1.5, -.14, .43, 1.5, .14, .46, 'b_hell', .01)
    for x in (-1.2, 1.2):
        k.box(x - .03, -.04, .03, x + .03, .04, .43, 'b_stahl_dunkel', .005); k.box(x - .03, -.14, 0, x + .03, .14, .03, 'b_stahl_dunkel', .006)
    v('ausgabe')
    k.box(-2.0, -.4, .08, 2.0, .4, .90, 'b_blank', .01); k.box(-2.02, -.45, .88, 2.02, .42, .92, 'b_blank', .008)
    for y in (-.52, -.60, -.68):
        k.rohr([(-2.0, y, .86), (2.0, y, .86)], .012, 'b_blank', n=8, rund=0)
    for i, mat in enumerate(('b_kork', 'b_gelb', 'b_wiese', 'b_rot', 'b_kork')):
        x = -1.55 + i * .78
        k.box(x - .33, -.28, .915, x + .33, .28, .935, 'b_blank', .006); kissen(k, x - .29, -.24, .91, x + .29, .24, .965, mat, .3, falten=.03)
    for x in (-1.9, 0, 1.9):
        k.rohr([(x, .2, .92), (x, .2, 1.42)], .014, 'b_blank', n=8, rund=0)
    k.flaeche([(-1.95, -.32, 1.18), (1.95, -.32, 1.18), (1.95, .18, 1.42), (-1.95, .18, 1.42)], 'glas', klein=True); k.box(-1.95, .1, 1.42, 1.95, .3, 1.46, 'b_blank', .006); k.box(-1.8, .14, 1.40, 1.8, .24, 1.42, 'innenlicht', .004)
    v('herd')
    k.box(-.6, -.45, .1, .6, .45, .88, 'b_blank', .01); k.box(-.55, -.47, .2, .55, -.44, .62, 'b_schwarz', .01); k.rohr([(-.5, -.47, .68), (-.5, -.52, .68), (.5, -.52, .68), (.5, -.47, .68)], .012, 'b_blank', n=8)
    for x in (-.3, .3):
        for y in (-.2, .2):
            k.dreh_([(.16, .88), (.16, .90), (.12, .90), (.11, .885)], 'b_schwarz', n=24, m=at(x, y, 0), zu=False)
    k.dreh_([(0, .905), (.15, .905), (.155, 1.18), (.15, 1.18), (.146, .92), (0, .92)], 'b_blank', n=28, m=at(-.3, .18, 0), zu=False); k.dreh_([(.16, 1.18), (.15, 1.21), (.02, 1.23), (.02, 1.26), (0, 1.26)], 'b_blank', n=28, m=at(-.3, .18, 0), zu=False)
    k.huelle([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.65, -.5, 2.0), (.65, .45, 2.0), (.65, -.5, 2.1), (.25, .1, 2.5), (.25, .45, 2.5))], 'b_blank', .01)
    v('regal')
    for x in (-.95, .95):
        for y in (-.22, .22):
            k.box(x - .02, y - .02, 0, x + .02, y + .02, 2.1, 'b_stahl', .002)
    for z in (.12, .60, 1.08, 1.56, 2.04):
        k.box(-.97, -.24, z, .97, .24, z + .03, 'b_stahl', .004)
    for z in (.15, .63, 1.11, 1.59):
        x = -.9
        while x < .72:
            w, h, mat = r.uniform(.16, .4), r.uniform(.16, .38), r.choice(['b_kork', 'b_stahl_gruen', 'b_kork', 'b_plastik', 'b_stahl_weiss', 'b_rot'])
            if r.random() < .85:
                if mat in ('b_kork', 'b_stahl_gruen', 'b_plastik'):
                    k.box(x, -.19, z, x + w, .18, z + h, mat, .006, ton=r.uniform(.2, .8))
                else:
                    for i in range(max(1, int(w / .11))):
                        k.dreh_([(.045, 0), (.05, .005), (.05, .12), (.045, .125), (0, .125)], mat, n=14, m=at(x + .05 + i * .11, -.1, z), zu=False); k.dreh_([(.045, 0), (.05, .005), (.05, .12), (.045, .125), (0, .125)], mat, n=14, m=at(x + .05 + i * .11, -.1, z + .125), zu=False)
            x += w + .03
    v('feldbett')
    for s in (-1, 1):
        k.rohr([(s * .35, -.95, .42), (s * .35, .95, .42)], .015, 'b_stahl', n=8, rund=0)
        for y in (-.8, 0, .8):
            k.rohr([(s * .35, y, .42), (-s * .30, y, .0)], .012, 'b_stahl', n=8, rund=0)
    kissen(k, -.345, -.95, .39, .345, .95, .435, 'b_plane', .16); kissen(k, -.30, -.30, .42, .30, .92, .54, 'b_decke_oliv', .35, falten=.05); kissen(k, -.22, -.90, .42, .22, -.55, .53, 'b_plane_s', .5, falten=.05)
    return k


def geraet():
    k = Bau('geraet')
    v = lambda n: k.gruppe(n, vorlage=True)
    r = k.rng
    v('werkbank')
    k.box(-1.25, -.4, .84, 1.25, .4, .90, 'b_holz', .012); k.box(-1.2, -.35, .06, -.55, .35, .84, 'b_stahl_gruen', .01)
    for i in range(4):
        k.box(-1.18, -.37, .10 + i * .185, -.57, -.345, .27 + i * .185, 'b_stahl_gruen', .006, ton=.3 + .1 * i); k.box(-1.0, -.39, .20 + i * .185, -.75, -.37, .215 + i * .185, 'b_blank', .003)
    for x in (.0, 1.17):
        for y in (-.34, .34):
            k.box(x - .03, y - .03, 0, x + .03, y + .03, .84, 'b_stahl_gruen', .004)
    k.box(0, -.34, .22, 1.17, .34, .25, 'b_holz', .006); k.box(-1.25, .37, .9, 1.25, .40, 1.85, 'b_stahl_gruen', .006)
    for i in range(13): # Werkzeug an der Lochwand
        x, l = -1.1 + i * .18, r.uniform(.16, .34)
        k.box(x - .012, .355, 1.62 - l, x + .012, .368, 1.62, 'b_blank', .003); k.dreh_([(.026, 0), (.026, .012), (.014, .012), (.014, 0)], 'b_blank', n=12, m=at(x, .368, 1.62) @ rot(90, 0, 0), zu=False)
        if i % 3 == 0: k.box(x - .017, .352, 1.60 - l - .10, x + .017, .371, 1.62 - l, 'b_rot', .006)
    k.box(.65, -.44, .90, .85, -.12, 1.06, 'b_stahl_dunkel', .015); k.box(.62, -.47, .98, .88, -.42, 1.09, 'b_stahl_dunkel', .008); k.rohr([(.63, -.52, 1.0), (.87, -.52, 1.0)], .009, 'b_blank', n=8, rund=0) # Schraubstock
    k.box(-.35, -.1, .9, .05, .15, 1.08, 'b_rot', .012); k.rohr([(-.28, .02, 1.08), (-.28, .02, 1.14), (-.02, .02, 1.14), (-.02, .02, 1.08)], .009, 'b_schwarz', n=6)
    k.dreh_([(.05, .9), (.055, 1.1), (.02, 1.13), (.02, 1.16), (0, 1.16)], 'b_gelb', n=16, m=at(.28, .2, 0), zu=False); k.box(.1, .28, .30, .9, -.28, .55, 'b_stahl_gruen', .01)
    k.box(-1.1, .30, 1.90, 1.1, .38, 1.96, 'innenlicht', .006)
    v('wagen')  # Werkstattwagen
    k.box(-.36, -.24, .14, .36, .24, .92, 'b_rot', .012); k.box(-.37, -.25, .92, .37, .25, .95, 'b_schwarz', .008)
    for i in range(6):
        k.box(-.34, -.255, .17 + i * .125, .34, -.238, .285 + i * .125, 'b_rot', .004, ton=.3 + (i % 3) * .2); k.box(-.30, -.27, .262 + i * .125, .30, -.254, .275 + i * .125, 'b_blank', .003)
    for x in (-.3, .3):
        for y in (-.18, .18):
            k.dreh_([(.06, -.02), (.06, .02)], 'b_schwarz', n=16, m=at(x, y, .06) @ rot(90, 0, 0))
    k.rohr([(.36, -.2, .8), (.45, -.2, .85), (.45, .2, .85), (.36, .2, .8)], .013, 'b_blank', n=8)
    for i in range(5):
        k.box(-.25 + i * .1, -.15, .95, -.235 + i * .1, .1, .962, 'b_blank', .003, m=rot(0, 0, 0))
    v('palette')
    for y in (-.36, -.18, 0, .18, .36):
        k.box(-.6, y - .055, .122, .6, y + .055, .144, 'b_holz', .004, ton=r.uniform(.2, .8))
    for x in (-.54, 0, .54):
        k.box(x - .05, -.4, .10, x + .05, .4, .122, 'b_holz', .003); k.box(x - .05, -.4, 0, x + .05, .4, .022, 'b_holz', .003)
        for y in (-.35, 0, .35):
            k.box(x - .05, y - .05, .022, x + .05, y + .05, .10, 'b_holz', .003)
    def mkiste(m, w=.9, t=.34, h=.30, mat='b_stahl_gruen', text="120 MM"):
        k.box(-w / 2, -t / 2, 0, w / 2, t / 2, h - .05, mat, .008, m=m, ton=r.uniform(.3, .7)); k.box(-w / 2 - .008, -t / 2 - .008, h - .055, w / 2 + .008, t / 2 + .008, h, mat, .006, m=m)
        for x in (-w * .3, w * .3):
            k.box(x - .02, -t / 2 - .02, h - .11, x + .02, -t / 2 - .004, h - .02, 'b_blank', .003, m=m)
        for s in (-1, 1):
            k.rohr([m @ V(s * w / 2, -.06, h * .6), m @ V(s * (w / 2 + .03), -.06, h * .5), m @ V(s * (w / 2 + .03), .06, h * .5), m @ V(s * w / 2, .06, h * .6)], .006, 'b_seil', n=6)
        k.schrift(text, m @ at(0, -t / 2 - .001, h * .42) @ rot(90, 0, 0), .07, 'b_gelb')
    v('munkiste'); mkiste(Matrix())
    v('munstapel')
    for y in (-.36, -.18, 0, .18, .36):
        k.box(-.6, y - .055, .122, .6, y + .055, .144, 'b_holz', .004)
    for x in (-.54, 0, .54):
        for y in (-.35, 0, .35):
            k.box(x - .05, y - .05, 0, x + .05, y + .05, .122, 'b_holz', .003)
    for j in range(3):
        for i in range(2):
            mkiste(at(r.uniform(-.02, .02), -.19 + i * .38 + r.uniform(-.01, .01), .144 + j * .302) @ rot(0, 0, 0 if i == 0 else 180), 1.0, .36, .30, text=("120 MM", "30 MM", "7,62 MM")[j])
    for x in (-.35, .35):
        for a in ((-.40, .144, -.39, 1.06), (.39, .144, .40, 1.06)):
            k.box(x - .02, a[0], a[1], x + .02, a[2], a[3], 'b_gurt', .002)
        k.box(x - .02, -.4, 1.05, x + .02, .4, 1.056, 'b_gurt', .001)
    v('granaten')  # 120-mm-Patronen in Gestell
    for i in range(8):
        for j in range(2):
            m = at(-.7 + i * .2, -.12 + j * .24, .06)
            k.dreh_([(0, 0), (.078, 0), (.078, .02), (.070, .025), (.070, .52), (.060, .56)], 'messing', n=22, m=m, zu=False); k.dreh_([(.060, .56), (.060, .74), (.05, .84), (.02, .96), (0, .98)], 'b_stahl_gruen' if (i + j) % 3 else 'b_gelb', n=22, m=m, zu=False)
    for z in (.10, .45):
        for y in (-.24, 0, .24):
            k.box(-.85, y - .012, z, .85, y + .012, z + .04, 'b_stahl_dunkel', .003)
    for x in (-.85, .85):
        k.box(x - .02, -.26, 0, x + .02, .26, .55, 'b_stahl_dunkel', .005)
    v('fass')
    k.dreh_([(0, .02), (.27, .02), (.285, 0), (.29, .015), (.285, .03), (.285, .28), (.295, .295), (.285, .31), (.285, .57), (.295, .585), (.285, .60), (.285, .86), (.29, .875), (.285, .89), (.27, .87), (0, .87)], 'b_stahl_gruen', n=36, zu=False)
    k.dreh_([(.035, .87), (.035, .885), (0, .887)], 'b_blank', n=14, m=at(.17, .05, 0), zu=False)
    v('fass_rot')
    k.dreh_([(0, .02), (.27, .02), (.285, 0), (.29, .015), (.285, .03), (.285, .28), (.295, .295), (.285, .31), (.285, .57), (.295, .585), (.285, .60), (.285, .86), (.29, .875), (.285, .89), (.27, .87), (0, .87)], 'b_rot', n=36, zu=False)
    v('kanister4')
    for i in range(4):
        k.kanister(at(-.33 + i * .22, 0, 0))
    v('raeder')  # Stapel Reservereifen
    for j in range(4):
        gm, k.g = k.g, k.g
        k.dreh_([(.30, -.15), (.42, -.17), (.55, -.15), (.60, -.10), (.61, 0), (.60, .10), (.55, .15), (.42, .17), (.30, .15), (.27, .09), (.40, 0), (.27, -.09), (.30, -.15)], 'b_gummi', n=40, m=at(r.uniform(-.05, .05), r.uniform(-.05, .05), .17 + j * .335), zu=False)
        for i in range(24):
            w = 360 * i / 24
            for s in (-1, 1):
                k.box(.565, -.045, s * .085 - .06, .625, .045, s * .085 + .06, 'b_gummi', .008, m=at(0, 0, .17 + j * .335) @ rot(0, 0, w + (7.5 if s > 0 else 0)), klein=True, seg=1)
    v('motor')  # Dieselmotor auf Montagebock
    for x in (-.5, .5):
        k.rohr([(x, -.45, .08), (x, .45, .08)], .03, 'b_blau', n=10, rund=0); k.rohr([(x, 0, .08), (x, 0, .55)], .03, 'b_blau', n=10, rund=0)
        for y in (-.42, .42):
            k.dreh_([(.07, -.025), (.07, .025)], 'b_schwarz', n=16, m=at(x, y, .07) @ rot(90, 0, 0))
    k.box(-.62, -.22, .52, .62, .22, .90, 'b_stahl_dunkel', .03); k.huelle([(sx * .6, y, z) for sx in (-1, 1) for y, z in ((-.18, .52), (.18, .52), (-.10, .36), (.10, .36))], 'b_schwarz', .02)
    for s in (-1, 1):
        m = at(0, 0, .82) @ rot(s * 42, 0, 0)
        k.box(-.60, -.13, .05, .60, .13, .42, 'b_stahl_dunkel', .02, m=m); k.box(-.58, -.11, .42, .58, .11, .50, 'b_stahl_gruen', .025, m=m)
        for i in range(4):
            x = -.44 + i * .29
            k.rohr([m @ V(x, -s * .13, .30), m @ V(x, -s * .24, .28), m @ V(x + .06, -s * .27, .12)], .035, 'b_rost', n=10); k.bolzen(m @ V(x, 0, .50), m.to_3x3() @ V(0, 0, 1), .02, .02, 'b_blank')
    k.dreh_([(.20, 0), (.20, .03), (.17, .03), (.17, .05), (.20, .05), (.20, .08), (.06, .085), (0, .09)], 'b_blank', n=32, m=at(.62, 0, .66) @ rot(0, 90, 0), zu=False); k.dreh_([(.14, 0), (.15, .1), (.10, .16), (0, .17)], 'b_blank', n=24, m=at(.0, 0, 1.24), zu=False)
    k.rohr([(-.5, 0, 1.18), (.0, 0, 1.30), (.55, 0, 1.18)], .05, 'b_blank', n=12)
    v('kegel')
    k.box(-.18, -.18, 0, .18, .18, .025, 'b_gummi', .008); k.dreh_([(.135, .025), (.10, .24)], 'b_orange', n=24, zu=False); k.dreh_([(.10, .24), (.066, .42)], 'b_stahl_weiss', n=24, zu=False); k.dreh_([(.066, .42), (.035, .70), (.02, .70)], 'b_orange', n=24, zu=False)
    v('trommel')  # Kabeltrommel
    for s in (-1, 1):
        k.dreh_([(.08, s * .34), (.62, s * .34), (.62, s * .40), (.08, s * .40), (.08, s * .34)], 'b_holz', n=40, m=at(0, 0, .62) @ rot(0, 90, 0), zu=False)
    k.dreh_([(.46, -.34)] + [(.46 + .02 * (i % 2), -.33 + i * .033) for i in range(21)] + [(.46, .34)], 'b_schwarz', n=36, m=at(0, 0, .62) @ rot(0, 90, 0), zu=False)
    v('container')  # Abfallbehälter
    k.huelle([(sx * a, y, z) for sx in (-1, 1) for a, y, z in ((.60, -.42, .18), (.60, .42, .18), (.68, -.52, 1.15), (.68, .52, 1.15))], 'b_stahl_gruen', .02)
    k.dreh_([(.53, -.68), (.53, .68)], 'b_stahl_dunkel', n=32, m=at(0, 0, 1.0) @ rot(0, 90, 0)); k.box(-.72, -.55, 1.10, .72, .55, 1.16, 'b_stahl_gruen', .015) if False else None
    for x in (-.5, .5):
        for y in (-.35, .35):
            k.dreh_([(.09, -.03), (.09, .03)], 'b_schwarz', n=16, m=at(x, y, .09) @ rot(90, 0, 0))
    v('seecontainer')
    k.box(-3.03, -1.22, .13, 3.03, 1.22, 2.56, 'b_well', .01)
    for x in (-3.03, 3.03):
        for y in (-1.22, 1.22):
            k.box(x - .08, y - .08, 0, x + .08, y + .08, 2.6, 'b_stahl_gruen', .01)
    for z in (.0, 2.46):
        for y in (-1.22, 1.22):
            k.box(-3.03, y - .06, z, 3.03, y + .06, z + .14, 'b_stahl_gruen', .008)
        for x in (-3.03, 3.03):
            k.box(x - .06, -1.22, z, x + .06, 1.22, z + .14, 'b_stahl_gruen', .008)
    k.box(3.0, -1.12, .16, 3.06, 1.12, 2.44, 'b_stahl_gruen', .008)
    for y in (-.8, -.3, .3, .8):
        k.rohr([(3.10, y, .12), (3.10, y, 2.48)], .018, 'b_blank', n=8, rund=0); k.box(3.08, y - .02, 1.0, 3.14, y + .28, 1.04, 'b_blank', .005)
    k.schrift("MIL 40177", at(1.6, -1.24, 2.0) @ rot(90, 0, 0), .20, 'b_stahl_weiss')
    v('planenstapel')  # abgedeckte Ladung
    bm = bmesh.new()
    g = []
    for j in range(17):
        z = []
        for i in range(23):
            x, y = -1.5 + 3.0 * i / 22, -1.0 + 2.0 * j / 16
            d = min(1.5 - abs(x), 1.0 - abs(y))
            h = (1.25 if x < .1 else .95) * min(1, max(0, d - .02) / .14) ** .6
            z.append(bm.verts.new((x + .02 * math.sin(y * 13), y + .02 * math.sin(x * 11), max(0, h - .05 * abs(math.sin(x * 3.7 + 1)) * abs(math.sin(y * 4.1)) + .012 * math.sin(x * 23 + y * 17)))))
        g.append(z)
    for j in range(16):
        for i in range(22):
            bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
    k.add(bm, 'b_plane')
    for x in (-.8, .6):
        h = 1.27 if x < 0 else .97
        k.rohr([(x, -1.02, .02), (x, -.86, h), (x, .86, h), (x, 1.02, .02)], .010, 'b_seil', n=6, rund=2)
    v('feldtisch')
    k.box(-.8, -.4, .70, .8, .4, .73, 'b_holz', .006)
    for x in (-.7, .7):
        for s in (-1, 1):
            k.rohr([(x, s * .35, .70), (x, -s * .35, 0)], .014, 'b_stahl', n=8, rund=0)
    k.box(-.6, -.2, .73, -.2, .12, .98, 'b_stahl_gruen', .012); k.box(-.55, -.205, .80, -.36, -.2, .93, 'display_bild', .001); k.rohr([(-.25, .05, .98), (-.25, .05, 1.9)], .004, 'b_schwarz', n=5, rund=0); k.box(.05, -.25, .73, .65, .15, .734, 'b_papier', 0); k.dreh_([(.035, .73), (.04, .82), (.036, .82), (.032, .74), (0, .74)], 'b_stahl_gruen', n=16, m=at(.55, .28, 0), zu=False)
    v('generator')
    k.box(-.75, -.42, .12, .75, .42, .95, 'b_stahl_gruen', .02); k.box(-.72, -.44, .3, -.1, -.41, .8, 'b_stahl_dunkel', .005)
    for i in range(8):
        k.box(-.68, -.452, .33 + i * .058, -.14, -.436, .355 + i * .058, 'b_stahl_gruen', .003)
    k.box(.1, -.43, .45, .6, -.415, .85, 'b_stahl_dunkel', .005); k.box(.15, -.434, .65, .35, -.428, .80, 'display_bild', .001); k.rohr([(.5, .2, .95), (.5, .2, 1.15), (.4, .2, 1.2)], .03, 'b_rost', n=10)
    for x in (-.65, .65):
        k.box(x - .06, -.45, 0, x + .06, .45, .12, 'b_stahl_dunkel', .008)
    v('oelwanne')
    k.box(-.45, -.3, 0, .45, .3, .10, 'b_stahl_dunkel', .02); k.box(-.41, -.26, .085, .41, .26, .102, 'b_oel', .004)
    v('bock')  # Unterstellbock
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.rohr([(sx * .18, sy * .18, 0), (sx * .05, sy * .05, .42)], .014, 'b_rot', n=8, rund=0)
    k.dreh_([(.04, .30), (.04, .60), (.08, .61), (.08, .64), (0, .64)], 'b_blank', n=14, zu=False)
    return k


def waffen():
    """Ausrüstung der Soldaten: Helm (Ursprung Kopfmitte), Weste (Ursprung Brustmitte), Gewehr (Ursprung Griff, Lauf nach -y)."""
    k = Bau('waffen')
    v = lambda n: k.gruppe(n, vorlage=True)
    v('helm')
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1)
    bmesh.ops.delete(bm, geom=[p for p in bm.verts if p.co.z < -.42], context='VERTS')
    for p in bm.verts:
        c = p.co
        unten = max(0, -c.z)
        p.co = V(c.x * (.122 + unten * .012), c.y * (.146 + unten * .012), c.z * .128 + .0 + (.035 * max(0, -c.y) * unten * 2))
    k.add(bm, 't_stoff')
    k.dreh_([(.98, 0), (1.03, .0), (1.03, .06), (.98, .06)], 'b_schwarz', n=40, m=at(0, 0, -.052) @ Matrix.Diagonal((.127, .151, .16, 1)), zu=False, klein=True)
    k.box(-.02, -.165, .02, .02, -.142, .06, 'b_schwarz', .006)
    for s in (-1, 1):
        k.rohr([(s * .118, .02, -.04), (s * .088, -.035, -.105), (s * .035, -.075, -.128), (0, -.080, -.130)], .005, 't_gurt', n=6); k.box(s * .122 - .012, -.04, -.035, s * .122 + .012, .06, -.005, 'b_schwarz', .005)
    v('muetze')                                             # Feldmütze, Ursprung wie beim Helm
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1)
    bmesh.ops.delete(bm, geom=[p for p in bm.verts if p.co.z < -.15], context='VERTS')
    for p in bm.verts:
        c = p.co
        p.co = V(c.x * .099, c.y * .121, min(c.z, .80 + .12 * c.z) * .115 - .006)
    k.add(bm, 't_stoff')
    k.dreh_([(.995, 0), (1.025, .0), (1.025, .16), (.995, .16)], 't_gurt', n=40, m=at(0, 0, -.030) @ Matrix.Diagonal((.099, .121, .16, 1)), zu=False, klein=True)
    k.huelle([(sx * a, y, z + d) for sx in (-1, 1) for d in (0, .004) for a, y, z in ((.078, -.082, -.022), (.066, -.145, -.036), (.030, -.178, -.046))], 't_stoff', .002)
    k.box(-.012, -.1225, .018, .012, -.112, .042, 'b_schwarz', .002)
    v('weste')
    for s, y0, y1 in ((-1, -.165, -.105), (1, .085, .135)):
        k.huelle([(sx * a, y, z) for sx in (-1, 1) for y in (y0, y1) for a, z in ((.155, -.22), (.165, .0), (.155, .12), (.10, .19))], 't_stoff', .022, seg=3)
        for i in range(4):
            k.box(-.15, min(y0, y1) - .003 if s < 0 else y1 - .003, -.19 + i * .085, .15, (y0 + .003) if s < 0 else y1 + .003, -.168 + i * .085, 't_gurt', .002)
    for s in (-1, 1):
        k.rohr([(s * .09, -.13, .17), (s * .105, -.05, .235), (s * .105, .05, .235), (s * .09, .13, .17)], .021, 't_gurt', n=8, rund=4)
        k.box(min(s * .15, s * .175), -.12, -.17, max(s * .15, s * .175), .12, -.02, 't_stoff', .012)
    for i in range(3):
        k.box(-.135 + i * .092, -.215, -.17, -.055 + i * .092, -.160, -.01, 't_stoff', .012); k.box(-.115 + i * .092, -.219, -.075, -.075 + i * .092, -.213, -.005, 't_gurt', .003)
    k.box(.07, -.195, .04, .125, -.155, .16, 'b_schwarz', .01); k.rohr([(.11, -.175, .16), (.115, -.17, .33)], .004, 'b_schwarz', n=5, rund=0)
    v('gewehr')
    k.box(-.018, -.30, .035, .018, .10, .095, 'b_schwarz', .006); k.box(-.022, -.52, .040, .022, -.28, .092, 'b_waffe', .010)
    k.rohr([(0, -.30, .068), (0, -.74, .068)], .0095, 'b_schwarz', n=10, rund=0); k.dreh_([(.014, 0), (.014, .06), (.006, .06)], 'b_schwarz', n=12, m=at(0, -.80, .068) @ rot(90, 0, 0) @ rot(180, 0, 0), zu=False)
    k.huelle([(sx * .016, y, z) for sx in (-1, 1) for y, z in ((.02, .035), (.065, .035), (.065, -.075), (.105, -.075))], 'b_waffe', .006)
    k.huelle([(sx * .013, y, z) for sx in (-1, 1) for y, z in ((-.10, .035), (-.045, .035), (-.14, -.125), (-.085, -.135))], 'b_schwarz', .005)
    k.huelle([(sx * .017, y, z) for sx in (-1, 1) for y, z in ((.10, .085), (.10, .045), (.34, .085), (.34, -.03), (.30, -.03))], 'b_waffe', .008); k.box(-.018, .335, -.032, .018, .350, .088, 'b_gummi', .005)
    k.box(-.010, -.45, .092, .010, .05, .102, 'b_schwarz', .002); k.dreh_([(.017, -.07), (.019, -.05), (.016, -.03), (.016, .03), (.019, .05), (.017, .07)], 'b_schwarz', n=16, m=at(0, -.06, .13) @ rot(90, 0, 0)); k.dreh_([(.015, .071), (0, .071)], 'optik', n=14, m=at(0, -.06, .13) @ rot(90, 0, 0), zu=False)
    for y in (-.09, -.03):
        k.box(-.012, y - .01, .10, .012, y + .01, .122, 'b_schwarz', .003)
    k.rohr([(0, -.03, .035), (0, -.035, -.005), (0, .02, -.005), (0, .03, .03)], .003, 'b_schwarz', n=5)
    v('gewehrstaender')
    k.box(-.8, -.2, 0, .8, .2, .06, 'b_holz', .008); k.box(-.8, .10, .06, -.74, .16, .85, 'b_holz', .006); k.box(.74, .10, .06, .8, .16, .85, 'b_holz', .006); k.box(-.8, .08, .72, .8, .16, .78, 'b_holz', .006)
    return k


if __name__ == '__main__':
    n = sys.argv[2]
    ausgeben(globals()[n](), n)
