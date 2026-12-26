#!/bin/bash
# Legt den Code aller Teile dieses Zweigs in einen Projektordner, in dem die Assets aus den Zips schon liegen.
# Aufruf: tools/zusammenbauen.sh <projektordner>
set -e
ziel=${1:?Projektordner fehlt}
hier=$(cd "$(dirname "$0")/../.." && pwd)
for teil in stadt-probehaus stadt-blaulicht stadt-gewerbe stadt-bahnhof stadt-flughafen stadt-ringorte stadt-steuern; do
	for o in src tools; do
		if [ -d "$hier/$teil/$o" ]; then
			cp -r "$hier/$teil/$o" "$ziel/"
		fi
	done
done
cp "$hier/stadt-probehaus/project.godot" "$ziel/"
