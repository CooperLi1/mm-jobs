# Cloud job sbB_exact_clearance (2026-12-16). Owner: electrical local_c0110cfc. NOT launched; main launches.

**What this is.** It is the exact BRep clearance check of the SB-RACK release candidate (v3): the splitter bracket B base and its 4 trays, the 4 real XT30 splitter boards, the M8 rack screws and washers, and the modelled plugs, boots and leads. It checks them against the placed carriage neighbours from the Onshape export. That export comes from version 6cbedb3c 'SB-RACK RC inserted (not released)', at mid stroke. The run also checks against the fixed crown and lift at 3 bar heights, and it covers plug pull-out, M8 driver access and lift-out. It replaces the local single-pose run (74 pairs, 0 overlaps), which had no boards, plugs, leads, bar heights or sweeps. It is self-contained: no GitHub branch, no `/Users` paths, and no other repo files are read.

Write only under `cloud_jobs/sbB_exact_clearance/out/`. Change no inputs. If a step fails, stop and put the failing step and the log tail in `out/RESULT.md`.

## Inputs (all in `inputs/`, 100 MB in total, largest file 45.7 MB; md5s in `inputs/MD5.txt`, 63 files; run.sh stops on any mismatch)
| File | md5 (first 8) | What |
|---|---|---|
| rack/SB_base.step, SB_tray_INpY.step, SB_tray_INmY.step, build.json | 7341baff / 2476c353 / bd6defb9 | v3 release-candidate STEPs (carriage frame) and the tray placements (dx 0/20/40/60) |
| rack/SB_rack_asm_carriage.step | 028800e6 | v3 assembly (reference only) |
| sbB_rack.py | 8db8ab04 | geometry(): board, plug and boot boxes, wiring4() lead tubes, obst_cables(), obst_boxes() (numpy only) |
| xt30_splitter.step | fdd888f2 | rev 2 board (PCB 31 x 33 x 1.44 in the STEP; IN edge = KiCad x 0) |
| crown.step | 08d8e6f9 | covers26 crown, robot frame, column-fixed |
| lift_5.3d.step | 67581772 | frozen lift 5.3d. Fixed solids are those taller than 900 or with their top below z 300 |
| placed/*.step + manifest.json | see MD5.txt | 53 placed neighbours from the Onshape export, robot frame at mid stroke (crossbar top z 784.45) |

Board placement was verified locally on 12-16 (board section only): the PCB bboxes match `sbB_rack.geometry()` within 0.16 mm (the STEP PCB is 1.44 thick against 1.6 nominal), and the components face +x.

## Setup
Python 3.11+ with `pip install -r requirements.txt` (cadquery 2.8.0, numpy). GNU `time` is optional (it gives peak memory).

## Command
```
bash mobile_manipulator/cloud_jobs/sbB_exact_clearance/run.sh
```
**Time: estimated 30-90 min, 2-4 GB RAM** (BRep Common + Extrema on about 1,500 pairs; the lift-out loop is the slowest part). **Hard stop: 150 min.** If it is near the limit, stop it and commit what is in `out/check.log`.

## Checks (in `run.py`; frames: carriage dz = z - 784.45)
- **C1/C2:** rack parts, boards, M8 screws + washers and plug/boot boxes against every placed neighbour, plus the missing -y mast screws (each +y M8 SHCS / washer that has no -y partner is mirrored). Also the modelled EC1 / chain boxes from obst_boxes(). Pass: overlap 0 and gap >= 1.0. The SB_base pads and flange on the crossbar are contact by design.
- **C1:** plugs against rack parts other than their own board and tray. Pass >= 1.0.
- **C2:** everything above, plus the leads, against the crown and the fixed lift solids at bars 384.45 / 784.45 / 1192.45. Pass >= 1.0.
- **C3:** leads (wiring4 tubes, OD 6.2 / 6.9) against rigid parts (>= 0.5) and against the other cables in obst_cables() (U0, stereo USB, W10, Ethernet, chain tails). Report only.
- **C4:** each plug + boot swept 15 mm further along its pull direction against rigid parts. Pass: overlap 0.
- **C5:** M8 driver, a d10 x 120 cylinder up from the head top with the lid off: no overlap. Also report the gap from the M8 heads to the crown at the 3 bars.
- **C6:** lift-out with the lid off: the rack, boards and plugs move up in 2 mm steps to 60 mm. Report the first contact (screws, T-nuts and crossbar excluded).

## Commit to branch `cloud/sbB_exact_clearance`
`out/RESULT.md`, `out/gaps.csv`, `out/result.json`, `out/check.log`, `out/run_stdout.log`, `out/time_stderr.log`, `out/md5_check.txt`, `out/inputs_md5_got.txt`. **Not `inputs/`.**

## RESULT.md (first line = verdict)
`PASS`, or `FLAGS: n pair(s)`, followed by the flagged table, the smallest gap per check, the lift-out result and the run time.
