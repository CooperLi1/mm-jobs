# JOB v2_arm_soapcovers37: wrist covers rev 8 (rev 7 pods with a shallow hub cap + head roof over KP_J6T as part of the CV5 halves). About 90 min.

**Owner:** the arm covers session. Everything as `cloud_jobs/v2_arm_soapcovers36/JOB.md` (which builds on job 34's; read both). This job stands alone. Differences:

- J = `$R/cloud_jobs/v2_arm_soapcovers37`, branch `cloud/v2_arm_soapcovers37`, inputs / MANIFEST of THIS job. `soap_wrist.py` rev 8 has NEVER run (no CAD kernel; `ast.parse` + pyflakes + numpy). Crash-only patches; never a dimension, gate or tap.
- Steps 0 .. 4 as job 36. Planned switches (not geometry edits), each only if needed and time allows:
  - 3b `XE_EXT=0 OUTSUB=xe0` full run: rev 5 head front end, if `CV5 vs link 6` / `CV5 own` is under its need.
  - 3c `ROOF=0 OUTSUB=noroof` full run: head without the roof, if the roof is invalid / multi-solid, or to show the cable rows without it.
  - 3d `CV4_PODS=0 OUTSUB=plates` full run: rev 6 flat plates, if a pod is invalid.
  - Step 3c of job 36 (`DOME_T=1.2`) does NOT exist any more: do not run it.
- New in rev 8, expected (hand / numpy):
  - `head shell valid ... roof {...}` line: copy it. CV5 halves top z about 351.44 (rev 7: 331.84). Roof = turret x 628.0..648.45, half-width 16.1 -> 20.5, lid z 350.64..351.44 with a d12.4 hole at (640.2, 0), open rear. `one_solid` for both halves is the first thing to check (the walls join the vault only through the front wall and lid).
  - `tab wedge` line: margin >= 0 needed (hand: 0.35 at the roof's rear end).
  - Own: KP_J6T about 1.2 (lid) / 1.3 (walls) / 1.4 (front); assumed tie bodies and `J6_AC2_plug_tail` (new assumed body, 14 above the lid).
  - Cables CV5: numpy says free loop J5u is 1.8 INSIDE the lid's rear -y corner at q5 +90 (cable pt about (631.2, -17.8, 352.3), link-5 frame); USB T4u->C4b 6.3; plug tail 12.2. So `cables_ge_3` is expected False on loop J5u: report gap, pose, both points and both cloud variants in full.
  - `CV5 vs link 4 + CV4 over q5`: the roof sweeps over the B4 tab top, KP_J5 (riser), CAP5 and the USB tie plate: report the eight lowest with poses.
  - Pods: face now y 72.0 (3.0 off the leg), hub cap top y 72.8 with a cone flank r 21 -> 17.3; `CV4 own` h_B4j4 about 0.8; new key `dome_under_gripper_plane_2`. Tap table has five entries (W6 dropped; W5 requested, unused). Screw heads stand about flush in their recesses (0.13 deep).
- RESULT.md as job 36 plus the roof line, and say plainly from the renders what is still bare.
- Renders new: `CV5_q5_m90_top`, `CV5_roof_pair_rear_iso`, `CV5_roof_pair_front_iso`, `CV5_roof_L_inside`. LOOK: is the roof one piece with each half, does the plug-tail hole sit on the split, how big are the open wedges beside the walls and the open rear, does the hub cap read as a shallow blended cap.
