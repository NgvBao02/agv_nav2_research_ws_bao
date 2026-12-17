#!/usr/bin/env bash
# Run from the repository root with a clean ROS Jazzy environment.
set -e
O=Viet_bao/journal/ver16
E="$PWD/$O/evidence"
R="$PWD"
T=$(mktemp -d)
git archive ef21273 src/adaptive_pivot_g2 src/adaptive_pivot_g2_benchmark | tar -x -C "$T"
cp src/adaptive_pivot_g2/test/*.cpp "$T/src/adaptive_pivot_g2/test/"
set +e
(cd "$T" && bash "$R/$O/scripts/test_core.sh") >"$T/pre" 2>&1
rc=$?
set -e
test "$rc" = 1
grep -q '6 FAILED TESTS' "$T/pre"
bash "$O/scripts/test_core.sh" >"$T/post" 2>&1
grep -q 'PASSED  ] 77 tests' "$T/post"
! grep -q 'runtime error' "$T/post"
cp src/adaptive_pivot_g2_benchmark/test/test_settle_protocol.py "$T/test_settle_protocol.py"
set +e
PYTHONPATH="$T/src/adaptive_pivot_g2_benchmark:$PYTHONPATH" python3 -m pytest -q "$T/test_settle_protocol.py" >"$T/pybefore" 2>&1
rc=$?
set -e
test "$rc" = 1
grep -q 'assert \[0, 1, 1\]' "$T/pybefore"
PYTHONPATH="$PWD/src/adaptive_pivot_g2_benchmark:$PYTHONPATH" python3 -m pytest -q src/adaptive_pivot_g2_benchmark/test >"$T/pyafter" 2>&1
for log in pre post pybefore pyafter;do
  sed 's/[[:space:]]*$//' "$T/$log" > "$E/$log.txt"
done
tail -2 "$T/post"
tail -2 "$T/pyafter"
