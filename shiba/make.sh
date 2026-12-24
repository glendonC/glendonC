#!/bin/bash
# Renders every piece by day and by night, then builds the cards into ../assets. A few minutes on 4 cores.
# First time: python3.11 -m venv venv && venv/bin/pip install bpy==4.5.18 pillow fonttools
# When only the timing or the words change, cards.py alone is enough.
set -e; cd "$(dirname "$0")"; P=${PYTHON:-venv/bin/python}; S=${1:-36}      # samples: 4 for a quick look, 36 for the real thing
mapfile -t NAMES < <($P -c 'from cards import CARDS; print(*[c["name"] for c in CARDS], sep="\n")')
for T in day night; do
  O=out/$T; mkdir -p $O; export TIME=$T
  $P hop.py $O 2 $S > $O/hop.log & A=$!
  { $P land.py $O/land.png 2 $S; $P cloud.py "$O/cloud#.png" 2 $S; $P moon.py $O/moon.png 3 $S; } > $O/far.log & B=$!
  { $P boxes.py $O 2 $S; $P pine.py $O 2 $S; $P gem.py "$O/gem-#.png" 2 $S; $P meadow.py $O/meadow.png 2 $S; $P letters.py "$O/t-#.png" 3 $S 4.6 "${NAMES[@]}"; } > $O/near.log & C=$!
  wait $A; wait $B; wait $C; echo "$T is ready"
done
$P cards.py
