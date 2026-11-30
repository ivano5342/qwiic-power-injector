#!/usr/bin/env bash
# Rebuild one board from nothing: schematic -> ERC -> PCB -> place -> route -> DRC -> variant DRC.
#   bash build.sh qwinject                  (4 layers, the hwproject.json default)
#   bash build.sh qwinject2l --layers 2     (extra arguments go to sync_pcb.py)
# Close the board in KiCad first. The output is byte-identical run to run, so any diff in
# the .kicad_pcb after a rebuild is a real change.
set -euo pipefail
cd "$(dirname "$0")"
BOARD="${1:?usage: bash build.sh <board> [sync_pcb args]}"; shift
KPY="/c/Program Files/KiCad/10.0/bin/python.exe"
kpy() { "$KPY" "$@" 2> >(grep -v "memory leak\|image handler" >&2); }
D=hardware/$BOARD
B=$D/$BOARD
python scripts/gen_schematic.py $D/design.py
bash scripts/erc.sh $B.kicad_sch
rm -f $B.kicad_pcb
kpy scripts/sync_pcb.py $B.kicad_pcb --size 40x30 "$@"
kpy $D/place.py
kpy scripts/route.py $B.kicad_pcb
bash scripts/drc.sh $B.kicad_pcb
kpy scripts/drc_variants.py $B.kicad_pcb
