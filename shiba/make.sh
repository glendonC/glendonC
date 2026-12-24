#!/bin/bash
# Renders every piece by day and by night, then builds the cards into ../assets. About 40 minutes on 4 cores.
# First time: python3.11 -m venv venv && venv/bin/pip install bpy==4.5.18 pillow fonttools
# When only the timing or the words change, cards.py alone is enough.
set -e; cd "$(dirname "$0")"; P=${PYTHON:-venv/bin/python}; S=${1:-32}      # samples: 4 for a quick look, 32 for the real thing
mapfile -t NAMES < <($P -c 'from cards import CARDS; print(*[c["name"] for c in CARDS], sep="\n")')
for T in day night; do
  O=out/$T; mkdir -p $O; export TIME=$T
  { $P hop.py $O 2 $S; if [ $T = night ]; then $P hop.py $O 2 $S moon; fi; $P boxes.py $O 2 $S; $P letters.py "$O/t-#.png" 3 $S 4.6 "${NAMES[@]}"; } > $O/hop.log & A=$!                                                          # the shiba, what it lands on, the names
  { $P peaks.py $O/peaks.png 2 $S wide; $P peaks.py $O/peaks-tall.png 2 $S tall; $P peaks.py $O/bank.png 2 $S bank; $P moon.py $O/moon.png 2 $S; } > $O/peaks.log & B=$!      # Seorak
  { $P meadow.py $O/meadow.png 2 $S; $P dig.py $O 2 $S wide; $P dig.py $O 2 $S tall; } > $O/dig.log & C=$!                                                                     # its meadow, and Salidium
  wait $A; wait $B; wait $C; echo "$T is ready"
done
$P cards.py
