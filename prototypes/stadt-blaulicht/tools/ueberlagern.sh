#!/bin/bash
# legt Stadt, Bahnhof und Blaulicht als Verweise in ein Godot-Projekt zusammen
P=/home/user/claude-code-game-studios/prototypes; S=/home/user/stadt
cp $P/stadt-probehaus/project.godot $S/project.godot
for d in stadt-probehaus stadt-bahnhof stadt-blaulicht stadt-gewerbe; do [ -d $P/$d ] || continue; for q in src tools; do mkdir -p $S/$q; cp -rsf $P/$d/$q/. $S/$q/; done; done
