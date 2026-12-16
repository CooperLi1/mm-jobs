"""Lift rev 5: clearance of the column to the PARKED arms (user park pose: arms facing forward, folded backward beside the column).
The arm (rev 7) is mid-build, so this uses the nominal parked box from the brief: +-35 mm about a plane at |y| 225..238, i.e. inner face at
|y| >= 190, and reads the lift's real half-width behind the crossbar from out/checks.json (checks.py envelope_check, 5 carriage heights).
python arm_clearance.py -> out/arm_clearance.json"""
import json
import os

import params_lift as P

ARM_INNER = 225.0 - 35.0


def main():
    chk = json.load(open(os.path.join(P.HERE, 'out', 'checks.json')))
    out = dict(arm_inner_face=ARM_INNER, rule_mm=30.0, rows={})
    for k, rows in chk['envelope'].items():
        above_foot = [r for r in rows if not r[1].startswith(('foot_bracket', 'REF'))]
        worst = above_foot[0]
        out['rows'][k] = dict(widest_part=worst[1], half_width=worst[0], clearance=round(ARM_INNER - worst[0], 1), foot_half_width=max([r[0] for r in rows if r[1].startswith('foot_bracket')] or [0.0]))
    out['min_clearance'] = min(v['clearance'] for v in out['rows'].values()); out['ok'] = out['min_clearance'] >= 30.0
    json.dump(out, open(os.path.join(P.HERE, 'out', 'arm_clearance.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
