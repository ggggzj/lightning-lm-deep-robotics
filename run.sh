#!/usr/bin/env bash
# Run from a fresh shell with no other workspace overlays.
set -eo pipefail
if (( $# != 3 )); then echo "Usage: bash run.sh CHECKOUT DB3 NAME"; exit 2; fi
tools=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$1" && pwd)
db=$(realpath "$2")
dest="$PWD/$3"
mkdir "$dest"
cd "$repo"
git rev-parse HEAD >"$dest/commit.txt"
git diff --exit-code -- src/core/system/slam.cc
python3 "$tools/instrument.py" "$repo"
source /opt/ros/humble/setup.bash
export CMAKE_BUILD_PARALLEL_LEVEL=2 CCACHE_DISABLE=1
bash scripts/build.sh >"$dest/build.log" 2>&1
source scripts/setup.bash
export ROS_LOCALHOST_ONLY=1 ROS_DOMAIN_ID=111 S10_TRACE_FRAMES=1
sed 's/with_ui: true/with_ui: false/' config/m20_pro.yaml >"$dest/conf.yaml"
exe="$repo/install/lightning/lib/lightning/run_slam_offline"
cd "$dest"
sha256sum "$exe" "$repo/install/lightning/lib/liblightning.libs.so" conf.yaml >hashes.txt
"$exe" --config "$dest/conf.yaml" --input_bag "$db" --map_path "$dest/map" >log.txt 2>&1
test -s keyframes.bin
ln -s "$dest/keyframes.bin" "$dest.bin"
tail -1 log.txt
