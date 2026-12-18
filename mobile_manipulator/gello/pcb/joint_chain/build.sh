#!/bin/bash
# Run here with bash build.sh. Use --export-only to recheck a saved board.
set -euo pipefail
cd "$(dirname "$0")"
app=/Applications/KiCad/KiCad.app/Contents
python="$app/Frameworks/Python.framework/Versions/Current/bin/python3"
cli="/Applications/KiCad 10/KiCad.app/Contents/MacOS/kicad-cli"
export KICAD9_3DMODEL_DIR="$app/SharedSupport/3dmodels"
board=joint_chain.kicad_pcb
if [[ ${1:-} != --export-only ]]; then
    "$python" -B make_pcb.py
fi
"$cli" pcb drc --refill-zones --save-board --exit-code-violations -o drc.rpt "$board"
grep -q 'Found 0 unconnected pads' drc.rpt
mkdir -p fab
"$cli" pcb export gerbers -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts -o fab/ "$board"
"$cli" pcb export drill --excellon-separate-th -o fab/ "$board"
"$cli" pcb export pos --smd-only --units mm --format csv -o positions.csv "$board"
"$cli" pcb export step -f -o joint_chain.step "$board"
render() {
    "$cli" pcb render --width 1200 --height 960 --zoom "$4" -o "$1.png" --side "$2" --rotate "$3" "$board"
}
render top top 0,0,0 1.05
render bottom bottom 0,0,0 1.05
render iso bottom 32,0,25 0.86
"$python" -B verify.py
"$python" -B budgets.py
