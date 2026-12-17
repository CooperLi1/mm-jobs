"""agg17.py: one verdict for wrist rev 17 from the part JSONs of job 65 (Astra finding 9: in job 62 part A5 never finished and nothing failed because of it).
Reads <root>/out_<PART>/json/soap_wrist_<PART>.json (part C: soap_wrist_own.json). Fails (exit 1, last line AGG17 ... all_true False) if
  - a part of the PLAN has no JSON, or its JSON is not rev 17, or script / arm md5 differ between parts (or from --script-md5 / --arm-md5),
  - a part did not run the units the PLAN assigns to it (gate_units.spec, units_hit), or the range splits of a row do not add up to the whole range,
  - any gate a part evaluated is False (part C: pass_own_only), or a gate was evaluated by NO part,
  - an STL wall probe / export / heal result is given (--export <export65.json>) and is not ok.
Information only (printed, never part of all_true): cables_ge_3_incl_excluded_loops, the DECLARED EXCEPTION list (must be identical in every part).
A3 (inboard fork-leg cover and the four fork-leg screws against the forearm) is in the PLAN. To take it from an older job instead: --take A3=<json> ; it is then
printed as TAKEN FROM with that file's rev / md5 and the verdict line says so.
A part that had to be re-cut (time limit): --drop A5b --plan A5c=L5@CV4_out#7/8 --plan A5d=L5@CV4_out#8/8 (run with SWEEPS=A5c SWUNITS='L5@CV4_out#7/8'); the range
check then needs the new pieces to tile the row exactly.
numpy not needed.  Run: python3 agg17.py <root> [--script-md5 X] [--arm-md5 Y] [--export f.json] [--take PART=json ...] [--drop PART] [--plan PART=units]"""
import sys, os, json
from fractions import Fraction
PLAN = dict(C='', A1='L3@CV4_out#1/2,L6', A2='L3@CV4_out#2/2', A3='L3@CV4_in+CV4_screws', A4='L5@CV4_out#1/2', A5a='L5@CV4_out#3/4', A5b='L5@CV4_out#4/4', A6='L5@CV4_in+CV4_screws', A7='CAB,PK4',
            B1='H4#1/4', B2='H4#2/4', B3='H4#3/4', B4='H4#4/4', B5='H6,H3,PK5')
INFO = ('cables_ge_3_incl_excluded_loops',)
def units(spec):
    out = []
    for u in [x.strip() for x in spec.split(',') if x.strip()]:
        fr = (1, 1); tr = ''
        if '#' in u: u, f = u.split('#'); fr = tuple(int(x) for x in f.split('/'))
        if '@' in u: u, tr = u.split('@')
        out.append((u, tr, fr))
    return out
def main(argv):
    root = argv[0]; opt = dict(take={}); i = 1
    while i < len(argv):
        if argv[i] == '--take': p, f = argv[i + 1].split('=', 1); opt['take'][p] = f
        elif argv[i] == '--plan': p, f = argv[i + 1].split('=', 1); PLAN[p] = f; print('PLAN changed on the command line: part %s = %s' % (p, f))
        elif argv[i] == '--drop': PLAN.pop(argv[i + 1]); print('PLAN changed on the command line: part %s dropped (its units must be covered by --plan parts, or the range check fails)' % argv[i + 1])
        else: opt[argv[i].lstrip('-')] = argv[i + 1]
        i += 2
    bad = []; J = {}; taken = {}
    for p in PLAN:
        f = opt['take'].get(p) or os.path.join(root, 'out_' + p, 'json', 'soap_wrist_own.json' if p == 'C' else 'soap_wrist_%s.json' % p)
        if not os.path.exists(f): bad.append('%s: NO JSON (%s): the part did not finish or was not run' % (p, f)); continue
        try: J[p] = json.load(open(f))
        except Exception as e: bad.append('%s: JSON not readable (%r)' % (p, e)); continue
        if p in opt['take']: taken[p] = dict(file=f, rev=J[p].get('rev'), script_md5=J[p].get('script_md5'), arm=J[p].get('arm'))
    md = {}; evald = set(); seen = set(); cover = {}; dexs = {}
    for p, r in J.items():
        V = r.get('pass_own_only') if p == 'C' else r.get('verdict', {})
        if V is None: bad.append('%s: no verdict in the JSON (the run stopped before its checks)' % p); continue
        seen |= set(k for k, v in V.items() if isinstance(v, bool))
        if p in taken:                                                    # an older part: only its own verdict counts, no rev 17 bookkeeping
            if not V.get('all_true_' + p): bad.append('%s (taken from %s): all_true_%s is not True' % (p, taken[p]['file'], p))
            evald |= set(k for k, v in V.items() if isinstance(v, bool) and k not in V.get('not_evaluated_here', []))
            for u, tr, fr in units(PLAN[p]): cover.setdefault((u, tr), []).append((fr, p))
            continue
        if r.get('rev') != 17: bad.append('%s: rev %r, not 17' % (p, r.get('rev')))
        md.setdefault((r.get('script_md5'), r.get('arm')), []).append(p)
        gu = r.get('gate_units')
        if not gu: bad.append('%s: no gate_units record (not a rev 17 run to its end)' % p); continue
        if gu.get('part') != p: bad.append('%s: the JSON says part %r' % (p, gu.get('part')))
        if (gu.get('spec') or '') != PLAN[p]: bad.append('%s: ran units %r, the plan assigns %r' % (p, gu.get('spec'), PLAN[p]))
        need_hit = sorted(set(u for u, tr, fr in units(PLAN[p]) if u != 'CAB'))
        if sorted(gu.get('units_hit', [])) != need_hit: bad.append('%s: sweep units that ran %s, assigned %s' % (p, gu.get('units_hit'), need_hit))
        if 'CAB' in PLAN[p] and not gu.get('cables_in_this_part'): bad.append('%s: the cable unit did not run' % p)
        for u, tr, fr in units(PLAN[p]): cover.setdefault((u, tr), []).append((fr, p))
        if gu.get('gates_false'): bad.append('%s: gates False: %s' % (p, gu['gates_false']))
        fl = sorted(k for k, v in V.items() if isinstance(v, bool) and not v and k not in gu.get('gates_not_evaluated_here', []) and k not in INFO and not k.startswith('all_true'))
        if fl and fl != sorted(gu.get('gates_false', [])): bad.append('%s: gates False in the verdict: %s' % (p, fl))
        if p != 'C' and not V.get('all_true_' + p): bad.append('%s: all_true_%s is not True' % (p, p))
        evald |= set(gu.get('gates_evaluated', [])); dexs[p] = [(e.get('name'), e.get('used')) for e in gu.get('declared_exceptions', [])]
        print('PART %-3s units %-28s ran %-22s evaluated %3d not here %2d False %s | info %s' % (p, PLAN[p] or 'own gates (OWNONLY)', gu.get('units_hit'), len(gu.get('gates_evaluated', [])), len(gu.get('gates_not_evaluated_here', [])), gu.get('gates_false'), gu.get('information_only')))
    for p, t in taken.items(): print('PART %-3s TAKEN FROM %s' % (p, t))
    if len(md) > 1: bad.append('script / arm md5 differ between parts: %s' % {str(k): v for k, v in md.items()})
    for k in md:
        if opt.get('script-md5') and k[0] != opt['script-md5'][:8]: bad.append('script md5 %s, expected %s (parts %s)' % (k[0], opt['script-md5'][:8], md[k]))
        if opt.get('arm-md5') and k[1] != opt['arm-md5'][:8]: bad.append('arm md5 %s, expected %s (parts %s)' % (k[1], opt['arm-md5'][:8], md[k]))
    for (u, tr), lst in sorted(cover.items()):                             # the range pieces of one row must tile 0 .. 1 exactly
        if u == 'CAB': continue
        iv = sorted((Fraction(a - 1, b), Fraction(a, b), p) for (a, b), p in lst); pos = Fraction(0)
        for a, b, p in iv:
            if a != pos: bad.append('row %s@%s: range %s .. %s is %s (parts %s)' % (u, tr, pos, a, 'missing' if a > pos else 'run twice', [x[2] for x in iv])); break
            pos = b
        else:
            if pos != 1: bad.append('row %s@%s: range %s .. 1 missing' % (u, tr, pos))
    never = sorted(k for k in seen - evald if k not in INFO and not k.startswith('all_true'))
    if never: bad.append('gates evaluated by NO part: %s' % never)
    names = set(tuple(v) for v in dexs.values())
    if len(names) > 1: print('NOTE the DECLARED EXCEPTION lists differ between parts (values differ by job; names / needs should not): counts', {p: len(v) for p, v in dexs.items()})
    ex = None
    if opt.get('export'):
        try:
            ex = json.load(open(opt['export']))
            if not ex.get('stl_walls_ok'): bad.append('STL wall probe not ok: %s' % {n: (w.get('min_wall'), w.get('under_need'), w.get('lowest', [])[:3]) for n, w in ex.get('walls', {}).items() if not w.get('ok')})
        except Exception as e: bad.append('export65.json not readable (%r)' % e)
    info = {p: (J[p].get('verdict', {}) or {}).get('information_only_not_in_all_true') for p in J if 'CAB' in PLAN[p]}
    for b in bad: print('AGG17 FAIL', b)
    print('AGG17 parts %d of %d | taken from older jobs %s | information only %s | STL walls %s | failures %d | all_true %s' % (len(J), len(PLAN), sorted(taken), info, None if ex is None else ex.get('stl_walls_ok'), len(bad), not bad))
    return 0 if not bad else 1
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
