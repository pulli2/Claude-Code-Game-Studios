#!/bin/bash
# Bilder einer Etage: bild.sh <ordner> <haus> <breite> <modi> "<ansicht>" "<ansicht>" …   (Format siehe tools/etage.gd)
# Startet den Bilddienst für <ordner> bei Bedarf; "bild.sh <ordner> aus" beendet ihn (nach Änderungen an .gd-Dateien nötig).
D=$1; mkdir -p $D; P=$(cd "$(dirname "$0")/.." && pwd); G=${GODOT:-$P/../godot}
if [ "$2" = aus ]; then [ -f $D/pid ] && kill $(cat $D/pid) 2>/dev/null; rm -f $D/pid $D/auftrag $D/fertig; exit; fi
exec 9> $D/lock; flock 9                                    # mehrere Aufrufer teilen sich einen Dienst nacheinander
if [ -f $D/pid ]; then                                       # Speicher begrenzen: Dienst ab 7 GB neu starten
  M=$(ps -o rss= -p $(cat $D/pid) 2>/dev/null); [ ${M:-0} -gt 7000000 ] && { kill $(cat $D/pid); rm -f $D/pid; sleep 1; }
fi
if ! { [ -f $D/pid ] && kill -0 $(cat $D/pid) 2>/dev/null; }; then
  rm -f $D/auftrag $D/fertig; cd $P
  export VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json
  xvfb-run -a -s "-screen 0 1920x1200x24" bash -c 'echo $$ > '$D'/pid; exec '$G' --audio-driver Dummy -s tools/etage.gd -- '$D > $D/log 2>&1 < /dev/null 9>&- &
  sleep 1
fi
rm -f $D/fertig; L=$(wc -l < $D/log); H="$2 $3 $4"; shift 4
{ echo "$H"; printf '%s\n' "$@"; } > $D/auftrag.neu; mv $D/auftrag.neu $D/auftrag
for i in $(seq 1 ${WARTE:-1100}); do
  [ -f $D/fertig ] && break
  tail -n +$((L+1)) $D/log | grep -aq "SCRIPT ERROR\|Parse Error\|Failed to load" && { sleep .3; kill $(cat $D/pid); break; }
  sleep .1
done
tail -n +$((L+1)) $D/log | grep -av "^$\|^Vulkan\|^Godot\|^     *at: \|GDScript backtrace" | awk '!s[$0]++' | head -40
[ -f $D/fertig ] || echo "noch nicht fertig (Dienst läuft weiter, später $D ansehen)"
