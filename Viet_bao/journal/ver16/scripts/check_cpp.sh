#!/usr/bin/env bash
set -eu
a=src/adaptive_pivot_g2
u=src/adaptive_pivot_g2_nav2
timeout 180 cppcheck --std=c++17 --enable=warning,performance,portability --quiet \
  '--library=googletest' -I "$a/include" -I "$u/include" \
  "$a/src" "$u/src" "$a/test" "$u/test"
