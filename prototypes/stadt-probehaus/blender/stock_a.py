"""Buchhandlung (Librairie des Quais), Obergeschosse: Buchhändlerpaar, Studenten-WG, Schriftsteller."""
from stockmoebel import *  # noqa: F401,F403
from stockwerke import T, Y1


def buch2(E):
    """2. OG: Wohnung des Buchhändlerpaars. Bibliothek zur Straße, Küche in der Kammer, ruhiges Schlafzimmer zum Hof."""
    U, K0, K1, B = E.U, E.K0, E.K1, E.hof
    E.huelle(kammer=E.tuer(4.4, "+", "+", "glas"))
    E.wand("y", 5.20, 0, U, E.tuer(U - 1.3, "+", "-", "glas"))
    E.wand("y", 7.30, 0, U, E.tuer(B - .75, "+", "+"), E.tuer(U - 1.05, "+", "-"))
    E.wand("u", B - .02, 7.44, Y1)
    # Bibliothek
    R = E.raum("wohnen", 0, T, U, 5.20, "tapete_damast_gruen", "parkett", stuck=.16, stoff="leinen_natur", gardine=True)
    R.lampe("Chandelier_01", 2.45, 2.9, 1.5, 7.0, .75)
    for y, s in ((1.48, 3), (4.17, 4)):
        buecherwand(R.an("B", y), 2.0, 2.45, "eiche_dunkel", 7, s)
    R.an("B", 2.825).p("vintage_grandfather_clock_01", 0, -.23, scale=.85, an="klang:gong")
    R.an("N", 1.75).p("Sofa_01", 0, -.62, scale=1.25)
    R.an("N", 1.75).p("throw_pillows_01", -.50, -.46, .50, 12, first=True, solid=False, scale=.9)
    R.bild("N", 1.75, 1.72, "gemaelde_2", 1.1, .8)
    R.teppich(.85, 1.55, 3.75, 4.05, "teppich")
    o = R.frei(2.05, 2.75, "F", .012)
    o.p("CoffeeTable_01")
    o.p("chess_set", -.38, 0, .52, 8, mass=1.0, scale=.75)
    buchstapel(o, 4, .45, .12, .52, 5)
    o.p("round_spectacles", .42, -.22, .52, 30, mass=.1)
    for y, d in ((2.2, -78), (3.45, -104)):
        R.frei(3.62, y, d, .012).p("ArmChair_01")
    R.frei(3.72, 2.82, "B", .012).p("side_table_tall_01", mass=5.0, scale=.72)
    R.frei(3.72, 2.82, "B", .012).p("vintage_oil_lamp", 0, 0, .547, an="licht", lz=.28, scale=.62, energie=.6, solid=False)
    o = R.an("F", 1.62)
    o.p("GothicCommode_01", 0, -.32)
    globus(o, -.32, -.30, 1.212)
    o.p("marble_bust_01", .34, -.30, 1.212, -12, mass=6.0, scale=.72)
    R.an("F", 2.95).p("potted_plant_02", 0, -.40, 0, 40, scale=.95)
    R.an("F", 1.62).p("fancy_picture_frame_02", 0, 0, 1.98, mode="wall")
    # Diele
    R = E.raum("diele", 0, 5.34, U, 7.30, "wand_flur", "parkett", paneel=.95, paneelfarbe="k_salbei")
    R.lampe(u=U - 1.4)
    R.lampe(u=1.4)
    buecherwand(R.an("B", 6.32), 1.8, 2.45, "eiche_dunkel", 7, 8)
    R.an("S", 1.75).p("chinese_console_table", 0, -.24, scale=.9)
    R.an("S", 1.75).p("antique_ceramic_vase_01", -.55, -.22, .595, 0, mass=2.0, scale=.9)
    R.an("S", 1.75).p("ornate_mirror_01", .1, 0, 1.55, mode="wall", scale=1.2)
    buchstapel(R.an("S", 1.75), 5, .45, -.2, .595, 9)
    garderobe(R.an("F", 5.78), .6, 2, 1)
    schuhe(R.an("F", 5.78), "leder", 0, -.2)
    R.teppich(1.0, 5.9, 4.2, 6.8, "teppich_rot")
    # Schlafzimmer
    R = E.raum("schlafen", 0, 7.44, B - .02, Y1, "tapete_streifen_blau", "parkett", stuck=.12, stoff="leinen_taube", gardine=True)
    R.lampe()
    bett(R.an("B", 10.0), 1.6, "eiche_dunkel", "stoff_salbei")
    schrank(R.an("S", .95))
    R.teppich(1.0, 8.6, 2.75, 10.9, "teppich_blau")
    R.an("F", 9.7).p("chinese_stool", 0, -.32, mass=4.0, scale=.8)
    buchstapel(R.an("F", 9.7), 3, 0, -.3, .505, 12)
    R.bild("B", 10.0, 1.75, "gemaelde_5", .9, .66)
    # Bad
    R = E.raum("bad", B + .12, 7.44, U, Y1, "wand_bad", "boden_bad", kachel=("fliesen", 1.45), stuck=.06, vorhang="rollo", stoff="stoff_weiss", heizung=False)
    R.lampe(energie=1.0, reichweite=4.5)
    wanne(R.an("N", (B + .12 + U) / 2 - .06))
    waschbecken(R.an("F", 9.55))
    wc(R.an("F", 8.65))
    handtuch(R.an("B", 9.4), "stoff_taube")
    R.an("B", 10.35).p("side_table_01", 0, -.26, mass=5.0, scale=.8)
    R.an("B", 10.35).p("rubber_duck_toy", 0, -.24, .44, 200, mass=.2, scale=.4)
    # Küche
    R = E.raum("kueche", K0, T, K1, 5.86, "wand_kueche", "boden_schach", vorhang="gardine", stoff="vorhang_b", stuck=.10)
    R.lampe(u=K0 + 1.2, y=1.9)
    R.lampe(u=K0 + 1.35, y=4.4)
    kueche(R.an("F", 3.0).neu(-1.2), "lack_petrol", "eiche", "fliesen", "porzellan", "l")
    o = R.an("B", 1.75, .42)
    tisch(o.neu(0, 0, 0, HALF), .74, 1.0)
    for x, d in ((-.72, 90), (.72, -90)):
        o.p("painted_wooden_chair_01", x, 0, 0, d, mass=4.0)
    o.p("jug_01", -.05, .12, .752, 30, mass=.8)
    o.p("wooden_bowl_01", .12, -.12, .752, 0, mass=.5)
    o.p("food_apple_01", .13, -.10, .79, 0, mass=.15, scale=.85)
    R.an("N", K0 + 1.0).p("painted_wooden_cabinet_02", 0, -.40, scale=.92)
    R.an("B", 2.95).p("wall_clock", 0, 0, 1.95, mode="wall")


PLAN = {("buch", 2): buch2}
