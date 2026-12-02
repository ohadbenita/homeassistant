#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
FAB="$ROOT/fabrication"
BOARD=USB_C_Power_Hub_V2.kicad_pcb
IMAGE=kicad/kicad:10.0.8

mkdir -p "$FAB/gerbers" "$FAB/drill"
python3 - "$FAB" <<'PY'
import sys
from pathlib import Path

fabrication = Path(sys.argv[1])
for directory in (fabrication / "gerbers", fabrication / "drill"):
    for path in directory.iterdir():
        if path.is_file():
            path.unlink()
for name in ("positions.csv", "CPL_JLCPCB.csv", "USB_C_Power_Hub_V2_JLCPCB.zip"):
    path = fabrication / name
    if path.exists():
        path.unlink()
PY

python3 "$ROOT/tools/generate_bom.py"

docker run --rm --platform linux/amd64 -v "$ROOT:/work" -w /work "$IMAGE" \
  kicad-cli pcb export gerbers \
  --output /work/fabrication/gerbers \
  --layers F.Cu,B.Cu,In1.Cu,In2.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts \
  --board-plot-params --check-zones "$BOARD"

docker run --rm --platform linux/amd64 -v "$ROOT:/work" -w /work "$IMAGE" \
  kicad-cli pcb export drill \
  --output /work/fabrication/drill \
  --drill-origin absolute --excellon-units mm --excellon-zeros-format decimal \
  --excellon-separate-th --generate-map --map-format pdf "$BOARD"

docker run --rm --platform linux/amd64 -v "$ROOT:/work" -w /work "$IMAGE" \
  kicad-cli pcb export pos \
  --output /work/fabrication/positions.csv \
  --side both --format csv --units mm "$BOARD"

docker run --rm --platform linux/amd64 -v "$ROOT:/work" -w /work "$IMAGE" \
  kicad-cli pcb render \
  --output /work/USB_C_Power_Hub_V2_preview.png \
  --width 1600 --height 1000 --side top --quality high --background opaque "$BOARD"

python3 "$ROOT/tools/generate_cpl.py" \
  "$FAB/BOM_JLCPCB.csv" "$FAB/positions.csv" "$FAB/CPL_JLCPCB.csv"

zip -j -q "$FAB/USB_C_Power_Hub_V2_JLCPCB.zip" "$FAB"/gerbers/* "$FAB"/drill/*.drl
echo "Fabrication files written to $FAB"
