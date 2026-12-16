# Cloud job v2_arm_ss4park (arm session, 2026-12-16)
Goal: clearance in park (q2 186, q3 -181.5, q4 85 and 92) between the J4 wrist-pitch shoulder-screw head (ISO 7379 d8, real head 13 x 6.0 mm) and the lift carriage: the deck-guard and curtain point clouds (carriage_static_j1L.npz, left-arm J1 frame) and the 4080 crossbar box.
Setup: `bash handoff/cloud_env_setup.sh` (CadQuery, numpy, scipy). Then `bash cloud_jobs/v2_arm_ss4park/run.sh`. It md5-checks every input and stops on a mismatch. Builds the arm in LIB mode (no renders, about 5-15 min).
Deliverable: the text of RESULT.txt as the final message (rc, SS4 line, park lines with guard / curtain / bar distances in mm and the head bbox). Do not commit or push. Never call anything ready.
