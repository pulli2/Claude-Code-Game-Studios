#!/bin/bash
# bild.sh script args...  (Software-Vulkan)
cd /home/user/work/stadt/stadt
timeout ${ZEIT:-280} xvfb-run -a /home/user/work/bin/Godot_v4.8-stable_linux.x86_64 --audio-driver Dummy --rendering-driver vulkan --resolution 1280x720 -s "$@" 2>&1 | grep -vE "^$|Vulkan|Godot Engine|WARNING: lavapipe|XDG" | tail -${ZEILEN:-30}
