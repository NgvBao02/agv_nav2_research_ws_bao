#!/usr/bin/env bash
# Temporary XML catalog for the ROS 3 schema. Source /opt/ros/jazzy/setup.bash first.
set -eu
ROOT=$PWD
TEMP=$1
BENCH=${2:-$ROOT/src/adaptive_pivot_g2_benchmark}
mkdir -p "$TEMP"
cd "$TEMP"
for f in package_format3.xsd package_common.xsd; do
  curl -fsSL --max-time 25 https://raw.githubusercontent.com/ros-infrastructure/rep/master/xsd/"$f" -o "$f"
done
cat >schema.xml <<EOF
<catalog xmlns="urn:oasis:names:tc:entity:xmlns:xml:catalog">
<rewriteSystem systemIdStartString="http://download.ros.org/schema/" rewritePrefix="file://$PWD/"/>
<rewriteURI uriStartString="http://download.ros.org/schema/" rewritePrefix="file://$PWD/"/>
</catalog>
EOF
export XML_CATALOG_FILES=$PWD/schema.xml
export CMAKE_BUILD_PARALLEL_LEVEL=2 MAKEFLAGS=-j2
paths=(--base-paths "$ROOT/src/adaptive_pivot_g2" "$ROOT/src/adaptive_pivot_g2_nav2" "$BENCH" --executor sequential)
colcon build "${paths[@]}"
colcon test "${paths[@]}"
colcon test-result --verbose
set +u
source install/setup.bash
python3 -m pytest -q "$BENCH/test"
