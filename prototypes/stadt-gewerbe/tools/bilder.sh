#!/bin/bash
# Prüfbilder als JPG: bash tools/bilder.sh <bau> <ordner> <breite> <punkte …>   (siehe stadt-blaulicht/tools/wachbild.gd)
cd /home/user/stadt; mkdir -p $2; rm -f $2/*.png
XDG_RUNTIME_DIR=/tmp timeout ${ZEIT:-3000} xvfb-run -a /home/user/w/godot --fixed-fps 10 -s tools/${WERK:-wachbild}.gd -- "$@" 2>&1 | grep -v "ALSA\|^$\|godot-cpu\|audio\|CANT_OPEN\|init_output"
/home/user/w/v/bin/python - "$2" <<'P'
import glob, sys, os
from PIL import Image
for f in glob.glob(sys.argv[1] + "/*.png"):
    Image.open(f).convert("RGB").save(f[:-3] + "jpg", quality=90); os.remove(f)
P
