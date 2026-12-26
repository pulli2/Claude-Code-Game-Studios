"""Einzelne Bauteile für die Sichtprüfung: python muster.py <ziel.glb> (nur Prüfwerkzeug, wird nicht ausgeliefert)."""
import sys
import bpy
import schule as s
import kita as ki
from kit import to_mesh
bpy.ops.wm.read_factory_settings(use_empty=True)
P = s.Ort_("muster")
K = dict(kaufladen=(ki.kaufladen, .002), handtuecher=(ki.handtuchleiste, 0), hocker=(ki.tritthocker, .003), tuer=(lambda: ki.kabinentuer('k_senf'), .003), aquarium=(ki.aquarium, 0), maltisch=(ki.tisch, .002), regal33=(ki.regal, .003), lade=(lambda: ki.lade("k_taube", "klotz", 1), .002), buchstaender=(ki.buchstaender, .003), rundteppich=(ki.rundteppich, 0), spielteppich=(ki.spielteppich, 0),
         farbglaeser=(ki.farbglaeser, 0), lampion=(lambda: ki.lampion("papier_creme"), 0), waldrelief=(lambda: ki.waldrelief(2.2, 5), .001), messlatte=(ki.messlatte, .001), bahntisch=(ki.bahntisch, .002),
         puppenhaus=(ki.puppenhaus, .002), schaukelpferd=(ki.schaukelpferd, .003), podest=(s.loft_platform, .003), garderobe=(lambda: s.cubbies(6, 2), .002), zelt=(s.tipi, 0), sitzsack=(lambda: ki.sitzsack("stoff_ziegel"), 0),
         rundtisch=(s.round_kids_table, .003), sonne=(s.wall_sun, .002), regenbogen=(s.rainbow, .002), fisch=(lambda: s.wall_fish("k_ziegel", "k_senf"), .002), schal=(lambda: ki._schal(2.0, "leinen_senf", 5, -1), 0),
         bett=(lambda: s.mo.bed(.72, 1.40, "kiefer", "stoff_taube", "stoff_weiss", .55, 30, 1), .003), rutsche=(lambda: s.slide(s.SLIDE_K, .52, "k_creme", .14, "k_ziegel"), 0), globusfuss=(s.globe_stand, 0), kork=(lambda: s.frame_board(2.4, 1.2, "eiche", False, "kork"), .003))
for n, (f, b) in K.items():
    P.put(to_mesh(f(), n, b), name=n)
s.h.export([P.root], sys.argv[1])
