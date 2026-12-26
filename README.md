# Library F  •  Offline reconstruction check

[Open bounty 3](https://developer.deeprobotics.cn/community/t/3-15-000-libraryf/338) · [Change under test](https://github.com/ggggzj/lightning-lm-deep-robotics/commit/a221a18f78b6552d5536a25e1440849296a29027)

Reference on the left, submitted version on the right. The bottom row shows the same bend from the side. Blue and orange distinguish the two visits. Every panel uses measured keyframe points and the corresponding final poses before global voxel filtering. Neither the exported map nor any keyframe has been manually edited.

![Matched plan and side views](comparison.png)

| Diagnostic | Reference | Candidate |
| --- | ---: | ---: |
| LIO updates | 10,903 | 11,094 |
| Backward-header errors | 191 | 0 |
| Keyframes | 718 | 717 |
| Largest estimated deviation from a right angle | 14.37° | 1.91° |
| Comparable revisit cells | 533 | 1,439 |
| Median absolute Z difference | 0.238 m | 0.148 m |
| 90th percentile absolute Z difference | 2.961 m | 0.247 m |
| Readable indexed tiles with finite XYZ | 14/14 | 14/14 |

These are diagnostics for one run per revision. Wall angles come from independent fits. The candidate's south-wall fit has support in only 14 one-metre bins, so use the visual comparison alongside the angle estimate. Revisit statistics compare two time windows in a fixed region. The overlapping cells differ across versions. The large double layer is no longer visible in the illustrated section. Residual differences remain.

The incremental graph test passed conflict, exclusion, all-level, reactivation and repeat-exclusion checks. In the candidate's actual map, six of seven loop constraints remained active.

[Raw metrics](metrics.txt) · [Run summaries and checksums](checks.txt)

## Reproduce

Use two clean checkouts with the upstream dependencies from `scripts/install_dep.sh`. Start each build in a fresh shell. The test used Ubuntu 22.04.5 ARM64 in Lima with 4 vCPUs, 4 GiB, ROS 2 Humble, GCC 11.4 and the Release build. The original SQLite file needs a writable parent for its WAL sidecars. The file itself was read-only. Its size was 12,143,210,496 bytes and its SHA-256 was `2d94aebf7d43c017c54a88d80d1420b68a8a0a9e542e912e8ef21fccfe9834a0`. For local storage it was compressed in lossless blocks. Reading through the test mount gave the same SHA-256.

Run from a disposable directory. Set `DB` to the absolute path of the M20 recording. Keep exactly the two output names used below. The Python package environment is for analysis after both ROS builds.

```bash
git clone -b libraryf-evidence --single-branch https://github.com/ggggzj/lightning-lm-deep-robotics.git evaluation
git clone https://github.com/ggggzj/lightning-lm-deep-robotics.git ref
git -C ref checkout --detach 9eb9f9381ca5aea8d3d0008a3ca94e6265c9ecbf
git clone https://github.com/ggggzj/lightning-lm-deep-robotics.git candidate
git -C candidate checkout --detach a221a18f78b6552d5536a25e1440849296a29027
bash evaluation/run.sh ref "$DB" baseline
bash evaluation/run.sh candidate "$DB" v7
bash evaluation/graphcheck.sh candidate
python3 -m venv evalenv
evalenv/bin/python -m pip install numpy scipy matplotlib python-lzf
evalenv/bin/python evaluation/pcd.py baseline/map v7/map
evalenv/bin/python evaluation/metrics.py baseline v7
evalenv/bin/python evaluation/comparison.py baseline v7
```

Both runs use their own `config/m20_pro.yaml` with only `system.with_ui` set to false in a temporary copy. The submission disables the optional gyro rate limiter. The inertial motion model, sensor calibration, all six pose coordinates and the strict 0.6 NDT score gate are retained. To run without instrumentation, skip `instrument.py` and the final two lines of `run.sh`. The native map, tile index and localization index are still generated.

The recorded runs used one baseline executable and two builds of the shared mapping library, checked with `ldd`. The candidate library was rebuilt incrementally with CMake in the same workspace, then selected with a process-local library path. The test-only instrumentation is identical on the two builds. It writes the local points and both poses after processing queues drain, before map assembly. The scripts above rebuild from scratch for independence. Binary hashes can vary with paths and compiler versions.

## Reading the measurements

- The first optimized keyframe defines a single rigid coordinate frame per run. All poses of a run receive the same transform. There is no local adjustment between visits or facades. The upper panel marks the X range 100–155 m, Y range −40–20 m used in the side view.
- The wall diagnostic votes for lines in four fixed boxes. It caps votes per metre along each line and refines a fit within a narrowing band. The angle differences between adjacent walls measure departure from perpendicularity. The south wall has a short supported span in the candidate box. The four angles are approximate and cannot certify dimensions. Check the complete outline visually.
- The revisit diagnostic covers X from 0 to 155 m and Y from −40 to 20 m. It uses time windows 0–145 s and 790–935 s after Unix second 1722373472. For each pass, take points 0.2–1.4 m below the sensor. Compare median Z in common 1 m XY cells with at least five returns on each pass. The cell sets depend on alignment. The scripts report support and signed regional quantiles. This proxy can include objects and slopes. It is not survey ground truth.
- `graphcheck.cc` puts conflicting 1 m and 9 m measurements into an incremental graph with a fixed origin. It checks rejection, all levels, reactivation and renewed rejection. Columns in `graphcheck.log` give the active level, expected X and measured XYZ.
- All spatial boxes, sensor times and plotting limits are confined to evaluation. Neither the estimator nor registration has access to them. The recording's TF poses are not used by the mapper or these measurements.

## Limits

One complete headless offline mapping run per displayed version. This recording was used during development. Early runs that changed only timing, filtering and local registration did not reliably close the upper revisit. The occupancy search and graph checks were then added. No held-out routes, localization, live display, on-robot throughput or physical robot testing are claimed. The other six recordings and the full upstream 28-workflow qualification remain untested. The backend is shared with Mid360. The tighter search bounds may miss weak revisits. Unfiltered gyro data may also expose spikes. New recordings and hardware checks are necessary.

The test used OpenAI Codex for implementation and analysis.
