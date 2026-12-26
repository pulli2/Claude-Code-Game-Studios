#!/bin/bash
# baut ein Haus und übernimmt es in das Godot-Projekt: bash tools/bau.sh bank
G=$(cd "$(dirname "$0")/.." && pwd); S=/home/user/stadt
/home/user/w/v/bin/python $G/blender/$1.py $S/assets/haus 2>&1 | grep -v "INFO\|^$" ; python3 $G/tools/materialien.py $S/assets/haus/$1.glb
bash $G/../stadt-blaulicht/tools/ueberlagern.sh
cd $S && timeout 300 /home/user/w/godot --headless --import > /tmp/import.log 2>&1; grep -i "error" /tmp/import.log | head
