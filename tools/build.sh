#!/usr/bin/env bash
# Full rebuild: CAD -> STLs + checks -> renders. Fails on any FAIL line.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CMD="${FREECAD_CMD:-$(command -v astocadcmd-iso || command -v freecadcmd)}"
BLENDER="${BLENDER:-blender}"
mkdir -p "$ROOT/build" "$ROOT/images"
SERVO_CASE_ROOT="$ROOT" "$CMD" -c "__file__='$ROOT/cad/servo_tester_case.py';exec(open(__file__).read())" > "$ROOT/build/freecad.out" 2>&1 || true
grep -q "BUILD DONE" "$ROOT/build/build.log" || { echo "CAD build did not finish, see build/freecad.out"; exit 1; }
if grep -q "^FAIL" "$ROOT/build/build.log"; then grep "^FAIL" "$ROOT/build/build.log"; exit 1; fi
echo "CAD: all checks pass"
[ "${1:-}" = "--skip-renders" ] && exit 0
"$BLENDER" -b --factory-startup -P "$ROOT/tools/render_asm.py" -- "$ROOT/images" "$ROOT/build" > "$ROOT/build/blender.log" 2>&1
echo "renders -> images/"
