#!/usr/bin/env bash
# Build against the same local flags and libraries as the offline mapper.
set -eo pipefail
tools=$(cd "$(dirname "$0")" && pwd)
cd "$1"
source /opt/ros/humble/setup.bash
source scripts/setup.bash
tmp=$(mktemp -d)
trap 'rm -f "$tmp/check.o" "$tmp/check";rmdir "$tmp"' EXIT
cd build/lightning/src/app
dir=CMakeFiles/run_slam_offline.dir
flags=$(sed -n 's/^CXX_[A-Z]* = //p' "$dir/flags.make" | tr '\n' ' ')
c++ $flags -O1 -c "$tools/graphcheck.cc" -o "$tmp/check.o"
sed "s|CMakeFiles/run_slam_offline.dir/run_slam_offline.cc.o|$tmp/check.o|;s|../../../../bin/run_slam_offline|$tmp/check|" "$dir/link.txt" | bash
"$tmp/check"
