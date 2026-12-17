#!/usr/bin/env bash
set -eu
A=src/adaptive_pivot_g2
X=$(mktemp -d)
g++ -std=c++17 -O1 -g0 -I"$A/include" -fsanitize=undefined,float-cast-overflow,float-divide-by-zero \
  "$A"/src/*.cpp "$A"/test/*.cpp -lgtest -lgtest_main -pthread -o "$X/core"
"$X/core"
