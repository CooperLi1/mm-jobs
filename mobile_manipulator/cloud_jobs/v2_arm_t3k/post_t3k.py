"""T3K post-processor (JOB.md, written in stage SA 2026-12-15): .frd / .dat / contact readers, linearisation, gates, selections.
usage:
  python3 post_t3k.py job <jobdir>        -> <jobdir>/<job>_summary.json + 'GATE <job> ...' lines on stdout
  python3 post_t3k.py g0 <out>            -> out/G0.txt, out/TIER.txt (needs J0, J2, B1, lam1, lam2, Kn, B3 summaries + steps.txt)
  python3 post_t3k.py select <stage> <out> -> out/SELECT_S2.json / SELECT_S3.json (lowest margin / need per gated quantity)
  python3 post_t3k.py final <out>         -> GATES report on stdout
All gates are JOB.md's absolute FEA margins; the hand-model comparison is report-only."""
import os, sys, json, re, math, glob
import numpy as np
J = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, J)
import build_t3k as B
SY_AL, SY_SS, MC = 159.0, 205.0, 1.035
RM, KF_A, RP02 = 1220.0, 2.2, 1080.0
ASV = {'POST': 59.5, 'M5': 63.75, 'M4': 70.1}; D3 = {'POST': 4.773, 'M5': 4.019, 'M4': 3.141}
SEAT_A = 13.534; PG = 624.0
WARN_KEYS = ('tied', 'not connected', 'overclosure', 'no master')

# ------------------------------------------------------------------ readers
def read_frd(path, want=('DISP', 'STRESS', 'CONTACT', 'PE')):
    """ASCII .frd -> list of dict(time (= step index - 1 + step time), name, ids (n,), vals (n, k)). Only blocks in 'want'.
    ccx writes the STEP time in the 100C record: per block name, a step time <= the previous one of that name starts a new step."""
    out = []; cur = None; t = 0.0; last = {}; nstep = {}
    with open(path, errors='replace') as f:
        for line in f:
            if line.startswith('  100C'):
                t = float(line[12:24]); cur = dict(tstep=t, name=None, ids=[], vals=[])
            elif line.startswith(' -4') and cur is not None:
                nm = line.split()[1]; cur['name'] = nm
                if nm not in last or t <= last[nm] + 1e-12: nstep[nm] = nstep.get(nm, 0) + 1
                last[nm] = t; cur['step'] = nstep[nm]; cur['time'] = nstep[nm] - 1 + t
                if nm in want: out.append(cur)
                else: cur = None
            elif line.startswith(' -1') and cur is not None and cur['name'] in want:
                cur['ids'].append(int(line[3:13])); s = line[13:].rstrip('\n'); cur['vals'].append([float(s[i:i + 12]) for i in range(0, len(s) - 11, 12)])
            elif line.startswith(' -3'): cur = None
    for b in out: b['ids'] = np.array(b['ids'], int); b['vals'] = np.array(b['vals'], float).reshape(len(b['ids']), -1) if len(b['ids']) else np.zeros((0, 6))
    return out

HDR = re.compile(r'^\s*(.+?) for (?:surface set|set|surface) (\S+) and time\s+(\S+)')
def read_dat(path):
    """-> list of dict(kind, set, time, rows=[[floats]...])"""
    out = []; cur = None
    for line in open(path, errors='replace'):
        m = HDR.match(line)
        if m:
            cur = dict(kind=m.group(1).strip(), set=m.group(2).upper(), time=float(m.group(3)), rows=[], text=[]); out.append(cur); continue
        if cur is None: continue
        s = line.strip()
        if not s: continue
        try: cur['rows'].append([float(v) for v in s.split()])
        except ValueError: cur['text'].append(s)
    return out

def sections(dat):
    """SECTION PRINT blocks (ccx 2.21 order: F + M about the origin (6), cg + mean normal (6), M about the cg (3), area / N / V / T / Mb (5))
    -> {name: [(time, F(3), M_cg(3), area)]}"""
    res = {}
    for b in dat:
        if not b['kind'].startswith('statistics'): continue
        r6 = [r for r in b['rows'] if len(r) == 6]; r3 = [r for r in b['rows'] if len(r) == 3]; r5 = [r for r in b['rows'] if len(r) == 5]
        if not r6: continue
        F = np.array(r6[0][:3]); M = np.array(r3[0]) if r3 else np.array(r6[0][3:]); A = r5[0][0] if r5 else float('nan')
        res.setdefault(b['set'], []).append((b['time'], F, M, A))
    for k in [k for k in res if k.startswith('S_')]: res['P_' + k] = res[k]      # ccx prints the surface name, the inp names them P_<surface>
    return res

def totals(dat, kind='total force'):
    res = {}
    for b in dat:
        if b['kind'].startswith(kind) and b['rows']: res.setdefault(b['set'], []).append((b['time'], np.array(b['rows'][0][-3:])))
    return res

# ------------------------------------------------------------------ helpers
def step_of(meta, t):
    k = max(1, int(math.ceil(t - 1e-9))); return meta['steps'][k - 1] if k - 1 < len(meta['steps']) else '?%d' % k
def last_per_step(blocks, meta):
    d = {}
    for b in blocks: d[step_of(meta, b['time'])] = b
    return d
def vm(s): return np.sqrt(0.5 * ((s[:, 0] - s[:, 1]) ** 2 + (s[:, 1] - s[:, 2]) ** 2 + (s[:, 2] - s[:, 0]) ** 2) + 3 * (s[:, 3] ** 2 + s[:, 4] ** 2 + s[:, 5] ** 2))
def vm1(s): return float(vm(np.atleast_2d(s))[0])
def nominal(F, M, d, axis=1):
    A = math.pi * d * d / 4; W = math.pi * d ** 3 / 32; N = F[axis]; Mb = math.hypot(*[M[i] for i in range(3) if i != axis]); return N / A, Mb / W, N, Mb

class Field:
    """nodal stress interpolation on the corner nodes (read3-style linear interpolation in the located tet)."""
    def __init__(self, mesh, ids, S):
        from scipy.spatial import cKDTree
        self.m = mesh; self.S = np.full((len(mesh.X), 6), np.nan); k = ids <= len(mesh.X); self.S[ids[k] - 1] = S[k, :6]
        el = np.nonzero(mesh.B == 0)[0]; self.el = el; self.cen = mesh.X[mesh.T[el, :4]].mean(1); self.kd = cKDTree(self.cen)
    def at(self, p):
        _, cand = self.kd.query(p, k=30)
        for c in np.atleast_1d(cand):
            e = self.el[c]; v = self.m.X[self.m.T[e, :4]]; Jm = (v[1:] - v[0]).T
            try: l = np.linalg.solve(Jm, p - v[0])
            except np.linalg.LinAlgError: continue
            L = np.r_[1 - l.sum(), l]
            if L.min() > -1e-6:
                s = L @ self.S[self.m.T[e, :4]]; return None if np.isnan(s).any() else s
        return None
    def linearise(self, p, n, t=4.75):
        """17 points through the thickness along -n from the surface point p; Pm+Pb as tt3/read3.linearise (vM of membrane +- bending)."""
        for e in (0.02, 0.1, 0.25):
            s = np.linspace(e, t - e, 17); P = [self.at(p - si * n) for si in s]
            if all(q is not None for q in P):
                P = np.array(P); span = s[-1] - s[0]; sm = np.trapezoid(P, s, axis=0) / span; xi = s - (s[0] + s[-1]) / 2
                sb = np.trapezoid(P * xi[:, None], s, axis=0) * 6 / span ** 2; return max(vm1(sm + sb), vm1(sm - sb))
        return None

def wall_sections(mesh, field):
    """JOB.md fixed sections: T3H SECB grid + SEC_X x SEC_Z (B2u wall), washer-rim rings r 4.5 + 0.5 every 30 deg round each M4, one line per gate point,
    notch band x 123.25 z 119..131, hole webs. Through-thickness direction = normal of the nearest B2 exterior face (fea_b linearise rule)."""
    pts = []
    secb = '100,129.5;102,129.5;104,129.5;106,129.5;108,129.5;100,130.5;102,130.5;104,130.5;106,130.5;108,130.5;100,131.5;102,131.5;104,131.5;106,131.5;108,131.5;91.3,144.0;110.3,135.7'
    for q in secb.split(';'): x, z = map(float, q.split(',')); pts.append(('SECB', (x, B.Y_U_OUT, z)))
    for x in range(108, 114):
        for z in range(132, 138): pts.append(('SECB', (float(x), B.Y_U_OUT, float(z))))
    for x in (82, 86, 90, 94, 98, 102, 106):
        for z in (140.0, 142.0, 143.4): pts.append(('SECXZ', (float(x), B.Y_U_OUT, z)))
    for (a, c) in B.M4X:
        for ang in range(0, 360, 30): pts.append(('RIM', (a + 5.0 * math.cos(math.radians(ang)), B.Y_U_OUT, c + 5.0 * math.sin(math.radians(ang)))))
    for gp in B.GATES: pts.append(('GATE', gp))
    for z in (119, 122, 125, 128, 131): pts.append(('NOTCH', (123.25, B.Y_C_OUT, float(z))))
    for (a, c) in B.M5X: pts.append(('WEB', (a, B.Y_C_OUT, (c - 3.2 + 118.13) / 2))); pts.append(('WEB', (a + (6.0 if a < 120 else -6.0) / 2, B.Y_C_OUT, c)))
    b2 = mesh.fb == 0; fc = mesh.fc[b2]; fn = mesh.fn_[b2]
    from scipy.spatial import cKDTree
    kd = cKDTree(fc); res = []
    for nm, p in pts:
        p = np.array(p, float); _, i = kd.query(p); x0 = fc[i]; n = fn[i]
        v = field.linearise(x0, n)
        res.append(dict(kind=nm, at=[round(float(q), 2) for q in p], surf=[round(float(q), 2) for q in x0], pmpb=None if v is None else round(v, 2)))
    return res

def gap_min(mesh, U, a_sel, b_sel):
    from scipy.spatial import cKDTree
    a = np.nonzero(a_sel)[0]; b = np.nonzero(b_sel)[0]
    if not len(a) or not len(b): return None
    Xa = mesh.X[a] + U[a]; Xb = mesh.X[b] + U[b]; d, _ = cKDTree(Xb).query(Xa); return float(d.min())

# ------------------------------------------------------------------ one job
def job(d):
    d = os.path.abspath(d); name = os.path.basename(d); meta = json.load(open(os.path.join(d, 'meta.json'))); mesh = B.Mesh(meta['tag'])
    S = dict(job=name, kind=meta['kind'], combo=meta['combo'], g=meta['g'], tag=meta['tag'], gates={}, notes=[])
    log = open(os.path.join(d, 'ccx.log'), errors='replace').read() if os.path.exists(os.path.join(d, 'ccx.log')) else ''
    warns = [l.strip() for l in log.splitlines() if 'WARNING' in l.upper() or 'ERROR' in l.upper()]
    S['warnings'] = sorted(set(warns))[:40]; bad = [w for w in warns if any(k in w.lower() for k in WARN_KEYS)]
    nst = len(meta['steps']); dat = read_dat(os.path.join(d, name + '.dat')) if os.path.exists(os.path.join(d, name + '.dat')) else []
    tmax = max([b['time'] for b in dat], default=0.0); done = tmax >= nst - 1e-6 and '*ERROR' not in log
    S['converged'] = bool(done); S['t_end'] = tmax; S['steps_done'] = int(math.floor(tmax + 1e-9))
    cvg = os.path.join(d, name + '.cvg')
    if os.path.exists(cvg):
        rows = [l.split() for l in open(cvg) if re.match(r'^\s+\d+\s+\d+\s+\d+\s+\d+', l)]
        S['increments'] = len({(r[0], r[1]) for r in rows}); S['iterations'] = len(rows); S['cutbacks'] = sum(1 for r in rows if r[2] != '1' and r[3] == '1')
    S['gates']['converged'] = 'PASS' if done else 'FAIL (step not converged / not finished: t %.3f of %d)' % (tmax, nst)
    sec = sections(dat); tot = totals(dat)
    S['sections_last'] = {k: dict(t=v[-1][0], F=v[-1][1].round(2).tolist(), M=v[-1][2].round(1).tolist()) for k, v in sec.items()}
    frd = read_frd(os.path.join(d, name + '.frd')) if os.path.exists(os.path.join(d, name + '.frd')) else []
    disp = [b for b in frd if b['name'] == 'DISP']; strs = [b for b in frd if b['name'] == 'STRESS']; cont = [b for b in frd if b['name'] == 'CONTACT']
    S['frd_blocks'] = dict(DISP=len(disp), STRESS=len(strs), CONTACT=len(cont))
    def Ufull(b):
        U = np.zeros((len(mesh.X), 3)); k = b['ids'] <= len(mesh.X); U[b['ids'][k] - 1] = b['vals'][k, :3]; return U
    # preload checks after A / B / C (thermal-shrink fallback: target +-2 %)
    def band_force(b, t):
        v = [r for r in sec.get('X_%s_BAND' % b, []) if abs(r[0] - t) < 1e-6]; return abs(v[0][1][1]) if v else None
    def thr_force(b, t):
        k = 'X_%s_THR' % b; v = [r for r in sec.get(k, []) if abs(r[0] - t) < 1e-6]; return abs(v[0][1][1]) if v else None
    pre = {}
    for st in ('A', 'B', 'C'):
        if st not in meta['steps']: continue
        t = meta['steps'].index(st) + 1.0
        for b, tg in meta['targets'].items():
            fb = band_force(b, t); ft = thr_force(b, t); tgt = tg[st]
            pre.setdefault(st, {})[b] = dict(target=tgt, band=None if fb is None else round(fb, 1), thread=None if ft is None else round(ft, 1),
                                             err_band=None if fb is None else round(fb / tgt - 1, 4), err_thr=None if (ft is None or fb is None) else round(ft / fb - 1, 4))
        ifc = {}
        for k in ('P_S_PBS_U', 'P_S_PBC_D', 'P_S_SEAT'):
            v = [r for r in sec.get(k, []) if abs(r[0] - t) < 1e-6]
            if v: ifc[k] = round(float(v[0][1][1]), 1)
        pre.setdefault(st, {})['_interfaces_Fy'] = ifc
    S['preload'] = pre
    if pre:
        errs = [abs(v['err_band']) for st in pre for b, v in pre[st].items() if not b.startswith('_') and v['err_band'] is not None and v['target'] > 60]
        errt = [abs(v['err_thr']) for st in pre for b, v in pre[st].items() if not b.startswith('_') and v['err_thr'] is not None and v['target'] > 60]
        tol = 0.01 if meta.get('preload_method', 'mpc') == 'mpc' else 0.02
        S['gates']['preload_force'] = ('PASS' if errs and max(errs) <= tol else 'FAIL') + ' (max |section/target - 1| %s; tolerance %g %%, method %s)' % (round(max(errs), 4) if errs else None, tol * 100, meta.get('preload_method'))
        S['gates']['first_thread'] = ('PASS' if errt and max(errt) <= 0.02 else 'FAIL') + ' (max |thread/band - 1| %s)' % (round(max(errt), 4) if errt else None)
        nrm = {'P_S_PBS_U': 1.0, 'P_S_PBC_D': -1.0, 'P_S_SEAT': 1.0}      # outward normal (y) of each surface: compressive contact -> F.n < 0
        comp = all(v * nrm[k] < 0 for st in pre for k, v in pre[st]['_interfaces_Fy'].items()) if any(pre[st]['_interfaces_Fy'] for st in pre) else None
        S['gates']['interfaces_compressive'] = 'n/a' if comp is None else ('PASS' if comp else 'CHECK SIGN (section Fy %s)' % {st: pre[st]['_interfaces_Fy'] for st in pre})
    # zero-load step (J0)
    if meta['kind'] == 'J0' and 'Z0' in meta['steps']:
        t0 = meta['steps'].index('Z0') + 1.0
        sz = [b for b in strs if abs(b['time'] - t0) < 1e-6]; smax = float(np.abs(sz[-1]['vals'][:, :6]).max()) if sz else None
        rf = max([float(np.abs(v[1]).max()) for k, l in tot.items() for v in l if abs(v[0] - t0) < 1e-6], default=None)
        cz = [b for b in cont if abs(b['time'] - t0) < 1e-6]; cp = float(cz[-1]['vals'][:, 3].max()) if cz and cz[-1]['vals'].shape[1] > 3 else 0.0
        ok = smax is not None and smax < 0.5 and rf is not None and rf < 0.05 and cp <= 0.1 and not bad
        S['J0'] = dict(max_abs_S=smax, max_abs_RF=rf, max_CPRESS=cp, bad_warnings=bad)
        S['gates']['J0_zero_load'] = ('PASS' if ok else 'FAIL') + ' (max|S| %s < 0.5, max|RF| %s < 0.05, max p %s <= 0.1, bad warnings %d)' % (smax, rf, cp, len(bad))
        mj = json.load(open(os.path.join(B.OUT, 'mesh', meta['tag'] + '.json')))
        S['gates']['coupling_nodes'] = ('PASS' if all(v['ok'] for v in mj['coupling'].values()) else 'FAIL') + ' %s' % {k: (v['merged'], v['need']) for k, v in mj['coupling'].items()}
    # must-stay-open pairs (geometric minimum gap on the deformed mount, every output increment)
    if disp:
        X = mesh.X; BB = mesh.B; nb = lambda b: np.isin(np.arange(len(X)), np.unique(mesh.T[BB == B.BODIES.index(b)]))
        rp = np.hypot(X[:, 0] - B.PAX[0], X[:, 2] - B.PAX[1]); dx, dz = mesh.off
        post, b2, pbc = nb('POST'), nb('B2'), nb('PBC')
        sel = {'post/B2c notch': (post & (X[:, 1] < B.Y_C_IN + 0.5) & (X[:, 1] > B.Y_C_OUT - 0.5), b2 & (rp < 8) & (X[:, 1] < B.Y_C_IN + 0.1)),
               'PBC/B2u': (pbc & (X[:, 1] > B.Y_PBC1 - 0.01), b2 & (X[:, 1] > B.Y_PBC1 + 0.05) & (X[:, 0] > 100) & (X[:, 0] < 142)),
               'post/B2 (B2u lap side, y > -33.25)': (post, b2 & (rp < 12) & (X[:, 1] > B.Y_C_IN - 0.01) & (X[:, 1] < 19.0))}
        for i, (a, c) in enumerate(B.M5X):
            r5 = np.hypot(X[:, 0] - a, X[:, 2] - c)
            sel['M5 shank/B2c hole %d' % i] = (nb('M5_%d' % i) & (X[:, 1] > B.Y_C_OUT + 0.05) & (X[:, 1] < B.Y_C_IN - 0.05), b2 & (r5 < 4.5) & (X[:, 1] > B.Y_C_OUT - 0.01) & (X[:, 1] < B.Y_C_IN + 0.01))
        mg = {}
        for b in disp:
            U = Ufull(b)
            for k, (sa, sb) in sel.items():
                g_ = gap_min(mesh, U, sa, sb)
                if g_ is not None: mg[k] = min(mg.get(k, 1e9), g_)
        S['must_open_min_gap'] = {k: round(v, 4) for k, v in mg.items()}
        S['gates']['must_stay_open'] = ('PASS' if all(v > 1e-3 for v in mg.values()) else 'FAIL') + ' %s' % S['must_open_min_gap']
    # contact: per pair slip, pressure / open area, seat sectors (RUN jobs)
    lam = meta['lam']
    if cont and meta.get('slaves'):
        cid = cont[0]['ids']; pairs = {}
        for nm, nodes in meta['slaves'].items():
            pos = np.nonzero(np.isin(cid, np.array(nodes)))[0]; pairs[nm] = pos
        S['contact_ncomp'] = int(cont[0]['vals'].shape[1])
        def irr(b, pos):
            v = b['vals'][pos]; slip = v[:, 1:3]; tau = v[:, 4:6]; return slip - tau / lam, v[:, 3], v[:, 0]
        steps = meta['steps']; byst = {}
        for b in cont: byst.setdefault(step_of(meta, b['time']), []).append(b)
        res = {}
        for nm, pos in pairs.items():
            if not len(pos): continue
            r = dict(nodes=int(len(pos)))
            endC = byst.get('C', [None])[-1]
            if endC is not None:
                s0, p0, _ = irr(endC, pos); r['p_after_C_max'] = round(float(p0.max()), 2); r['frac_closed_after_C'] = round(float((p0 > 0).mean()), 3)
            prev = s0 if endC is not None else None; cyc = []
            for k in range(1, 6):
                Ls = [s_ for s_ in steps if s_.startswith('L%d_' % k)]; Us = [s_ for s_ in steps if s_.startswith('U%d_' % k)]
                if not Ls or Ls[0] not in byst or not Us or Us[0] not in byst: break
                incs = byst[Ls[0]] + byst[Us[0]]; arr = np.array([irr(b, pos)[0] for b in incs])
                endU = arr[-1]; drift = float(np.linalg.norm(endU - prev, axis=1).max()) * 1e3 if prev is not None else None
                travel = float(np.linalg.norm(arr - arr[:1], axis=2).max()) * 1e3
                pL = irr(byst[Ls[0]][-1], pos)[1]; xy = mesh.X[np.array(meta['slaves'][nm])[np.isin(np.array(meta['slaves'][nm]), cid[pos])] - 1]
                cyc.append(dict(cycle=k, drift_um=None if drift is None else round(drift, 4), travel_um=round(travel, 4), frac_open_L=round(float((pL <= 0).mean()), 3),
                                residual_um=round(float(np.linalg.norm(endU - (s0 if endC is not None else 0), axis=1).max()) * 1e3, 4)))
                prev = endU
            r['cycles'] = cyc; res[nm] = r
        S['contact'] = res
        # seat: 30 deg sectors at the last L step
        sn = np.array(meta['slaves'].get('seat', []));
        Ls = [s_ for s_ in steps if s_.startswith('L')]
        if len(sn) and Ls and Ls[-1] in byst:
            b = byst[Ls[-1]][-1]; pos = pairs['seat']; ids = cid[pos]; xy = mesh.X[ids - 1]
            ann = np.hypot(xy[:, 0] - B.PAX[0], xy[:, 2] - B.PAX[1]) >= B.POST['seat_r_in'] - 1e-3     # bearing annulus only (inside r 3.2135 is over the PBS hole)
            pos, ids, xy = pos[ann], ids[ann], xy[ann]; ang = np.degrees(np.arctan2(xy[:, 2] - B.PAX[1], xy[:, 0] - B.PAX[0])) % 360
            p = b['vals'][pos, 3]; secs = [round(float((p[(ang >= a) & (ang < a + 30)] > 0).mean()), 3) if ((ang >= a) & (ang < a + 30)).any() else None for a in range(0, 360, 30)]
            frac = float((p > 0).mean()); S['seat'] = dict(frac_closed=round(frac, 3), sectors=secs, p_peak=round(float(p.max()), 1))
            S['gates']['seat_contact'] = ('PASS' if frac >= 0.5 and all(s_ is None or s_ > 0 for s_ in secs) else 'FAIL') + ' (closed %.3f, sectors %s)' % (frac, secs)
        # stack within 3 mm of each M4 axis, prop joint within 3 mm of each M5 axis (last L and P15)
        chk = {}
        for stp in [s_ for s_ in (Ls[-1:] if Ls else []) + [s_ for s_ in steps if s_.startswith('P15')] if s_ in byst]:
            b = byst[stp][-1]
            for nm, axes in (('B2u/PBT', B.M4X), ('PBT/PBS', B.M4X), ('B2c/PBC', [(a + mesh.off[0], c + mesh.off[1]) for a, c in B.M5X])):
                if nm not in pairs: continue
                pos = pairs[nm]; xy = mesh.X[cid[pos] - 1]; p = b['vals'][pos, 3]; ok = True
                for (a, c) in axes:
                    m_ = np.hypot(xy[:, 0] - a, xy[:, 2] - c) < 3.0 + (2.25 if nm != 'B2c/PBC' else 2.16)
                    if m_.any() and (p[m_] <= 0).any(): ok = False
                chk['%s@%s' % (nm, stp)] = dict(all_closed_near_axes=ok, frac_open=round(float((p <= 0).mean()), 3))
        S['separation'] = chk
        if chk: S['gates']['separation'] = ('PASS' if all(v['all_closed_near_axes'] for v in chk.values()) else 'FAIL') + ' %s' % chk
        # shakedown
        sh = {}
        for nm, r in res.items():
            c = r.get('cycles', [])
            if len(c) >= 3 and c[1]['drift_um'] is not None:
                d3, d2 = c[2]['drift_um'], c[1]['drift_um']; sh[nm] = bool(d3 <= 0.05 and d3 <= 0.25 * max(d2, 1e-12) or d3 <= 0.05 and d2 <= 0.05) and c[2]['residual_um'] <= 5.0
        if sh: S['gates']['shakedown'] = ('PASS' if all(sh.values()) else 'FAIL') + ' %s' % sh
        elif res: S['gates']['shakedown'] = 'n/a (fewer than 3 cycles)'
    # prop reaction R, post neck / thread fatigue over the stabilised (last) cycle
    hole = sec.get('P_S_PBC_HOLE', [])
    if hole: S['prop_R'] = [(round(t, 3), F.round(2).tolist()) for t, F, M, A in hole]
    def cyc_rows(nm):
        rows = sec.get(nm, []); Ls = [i for i, s_ in enumerate(meta['steps']) if re.match(r'^L\d+_', s_)]
        if not Ls or not rows: return []
        k = max(int(s_.split('_')[0][1:]) for s_ in meta['steps'] if re.match(r'^L\d+_', s_))
        st = [i + 1 for i, s_ in enumerate(meta['steps']) if s_.startswith(('L%d_' % k, 'U%d_' % k))]
        return [r for r in rows if any(s_ - 1 < r[0] <= s_ + 1e-9 for s_ in st)] + [r for r in rows if abs(r[0] - (min(st) - 1)) < 1e-6]
    fat = {}
    for nm, kind, d_ in [('X_POST_NECK', 'POST', 4.40), ('X_POST_THR', 'POST', D3['POST'])] + [('X_M4_%d_THR' % i, 'M4', D3['M4']) for i in range(4)] + [('X_M5_%d_THR' % i, 'M5', D3['M5']) for i in range(2)]:
        rows = cyc_rows(nm)
        if len(rows) < 2: continue
        # tension sign: sections whose faces belong to the elements on the +y side have outward normal -y (tension -> F_y < 0); build_t3k plane_faces side
        sd = -1.0 if (nm.endswith('_THR') and not nm.startswith('X_M4')) or nm.endswith('_PLANE') else 1.0
        sig = np.array([-sd * F[1] / (math.pi * d_ * d_ / 4) + nominal(F, M, d_)[1] for t, F, M, A in rows]); sa = (sig.max() - sig.min()) / 2; sm = (sig.max() + sig.min()) / 2
        if nm == 'X_POST_NECK':
            sA = 0.45 * RM * 0.9 * 0.95 * (1 - sm / RM); mg = sA / (sa * KF_A) if sa > 0 else float('inf'); fat['neck_route_a'] = dict(sa=round(sa, 2), sm=round(sm, 1), sigma_A=round(sA, 1), margin=round(mg, 2))
        else:
            mg = ASV[kind] / sa if sa > 0 else float('inf'); fat[nm] = dict(sa=round(sa, 3), sm=round(sm, 1), asv=ASV[kind], margin=round(mg, 2) if mg != float('inf') else 'inf')
    if fat:
        S['fatigue'] = fat; mins = [v['margin'] for v in fat.values() if v['margin'] != 'inf']
        S['gates']['fatigue'] = ('PASS' if all(m_ >= 1.5 for m_ in mins) else 'FAIL') + ' (min %s; route (b) fillet K_t: %s)' % (min(mins) if mins else 'inf', 'not evaluated in SA' )
    loss = [(b, v) for b, v in (pre.get('C', {}) or {}).items() if not b.startswith('_')]
    if loss and meta['kind'] == 'RUN':
        Us = [i + 1 for i, s_ in enumerate(meta['steps']) if s_.startswith('U')]
        if Us:
            t = float(max(Us)); fl = {}
            for b, v in loss:
                f_ = band_force(b, t)
                if f_ is not None and v['band']: fl[b] = round(f_ / v['band'], 4)
            S['preload_retained'] = fl
            if 'POST' in fl: S['gates']['post_preload_loss'] = ('PASS' if fl['POST'] >= 0.90 else 'FAIL') + ' (F_after_last_U / F_after_C = %s)' % fl['POST']
    # seat mean pressure
    seat = sec.get('P_S_SEAT', [])
    if seat: pm = max(abs(F[1]) for t, F, M, A in seat) / SEAT_A; S['seat_mean_p'] = round(pm, 1); S['gates']['seat_mean_pressure'] = ('PASS' if pm <= PG else 'FAIL') + ' (%.1f <= %.0f MPa)' % (pm, PG)
    # walls: linearised Pm+Pb at the fixed sections, at the end of each L / P15 step
    if strs and meta['kind'] in ('RUN', 'J2'):
        need = json.load(open(os.path.join(B.OUT, 'cases_t3k.json')))['cases']; wall = {}
        last = last_per_step(strs, meta)
        for stp, b in last.items():
            if not (stp.startswith('L') or stp.startswith('P15')): continue
            fld = Field(mesh, b['ids'], b['vals']); ws = wall_sections(mesh, fld); v = [w for w in ws if w['pmpb']]
            if not v: continue
            w = max(v, key=lambda q: q['pmpb']); c = stp.split('_', 1)[1]; nd = need[c]['need']
            wall[stp] = dict(gov=w, margin=round(SY_AL / w['pmpb'] / MC, 2), need=nd, n_sections=len(ws), n_read=len(v))
        S['wall'] = wall
        if wall: S['gates']['wall'] = ('PASS' if all(v['margin'] >= v['need'] for v in wall.values()) else 'FAIL') + ' %s' % {k: (v['margin'], v['need']) for k, v in wall.items()}
    if meta['kind'] == 'J2':
        rf = {k: [(t, v.round(2).tolist()) for t, v in l] for k, l in tot.items()}; S['reactions'] = rf
        # J2: far-field points vs T3H TT3 W1 (within 15 %): T3H 'masked' read-out entries within 3 mm of the point, same line direction
        t3h = os.path.join(B.MM, 'cloud_jobs', 'v2_arm_t3h', 'out_B2', 'v2b_B2_t3h_W1_tt3.json'); cmp_ = {}
        if os.path.exists(t3h) and strs:
            TT = json.load(open(t3h))['cases']; last = last_per_step(strs, meta)
            for stp, b in last.items():
                c = stp.split('_', 1)[1]; fld = Field(mesh, b['ids'], b['vals'])
                for fp in B.FAR:
                    ent = [e for e in TT.get(c, {}).get('masked', []) + TT.get(c, {}).get('unmasked', []) if 'direction' in e and e.get('stress') and np.linalg.norm(np.array(e['at']) - fp) < 3.0]
                    if not ent: continue
                    e = max(ent, key=lambda q: q['stress']); n = np.array(e['direction']); o = np.array(e['origin'])
                    v = None
                    for sg in (1, -1):
                        v = fld.linearise(o, -sg * n, e['span'])
                        if v is not None: break
                    cmp_['%s@%s' % (c, fp)] = dict(t3h=round(e['stress'], 1), ccx=None if v is None else round(v, 1), ratio=None if v is None else round(v / e['stress'], 3))
        S['J2_farfield'] = cmp_
        rr = [q['ratio'] for q in cmp_.values() if q['ratio'] is not None]
        S['gates']['J2_farfield_15pct'] = ('PASS' if rr and all(abs(r_ - 1) <= 0.15 for r_ in rr) else 'FAIL') + ' (%d points compared, ratios %s)' % (len(rr), rr)
    # gap after A / B / C (prop functional gap: min post shoulder to PBC hole wall, deformed)
    if disp and 'C' in meta['steps']:
        X = mesh.X; rp = np.hypot(X[:, 0] - B.PAX[0], X[:, 2] - B.PAX[1]); nbP = np.unique(mesh.T[mesh.B == B.BODIES.index('POST')]); nbC = np.unique(mesh.T[mesh.B == B.BODIES.index('PBC')])
        a = np.zeros(len(X), bool); a[nbP] = True; a &= (np.abs(rp - B.POST['sh_r']) < 1e-3) & (X[:, 1] > B.Y_C_IN) & (X[:, 1] < B.Y_PBC1)
        bsel = np.zeros(len(X), bool); bsel[nbC] = True; bsel &= (np.abs(np.hypot(X[:, 0] - B.PAX[0] - mesh.off[0], X[:, 2] - B.PAX[1] - mesh.off[1]) - 4.1) < 1e-3)
        lp = last_per_step(disp, meta); gaps = {}
        def rgap(U):
            # radial gap: min over PBC hole-wall nodes of (distance to the deformed post axis) - shoulder radius (post axis moves with the mean shoulder U)
            c = np.array([B.PAX[0], B.PAX[1]]) + U[a][:, [0, 2]].mean(0); P = (X[bsel] + U[bsel])[:, [0, 2]]
            return float(np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]).min() - B.POST['sh_r'])
        for st in ('A', 'B', 'C'):
            if st in lp: gaps[st] = rgap(Ufull(lp[st]))
        g0 = rgap(np.zeros_like(X)); S['prop_gap'] = dict(initial_mesh=round(g0, 4), **{k: round(v, 4) for k, v in gaps.items() if v is not None})
        if 'C' in gaps and gaps['C'] is not None and abs(meta['g'] - 0.02) < 1e-9:
            S['gates']['gap_after_torque'] = ('PASS' if gaps['C'] <= 0.02 + 1e-4 else 'FAIL') + ' (%.4f <= 0.02; radial gap hole-wall nodes to the deformed shoulder axis; initial %.4f)' % (gaps['C'], g0)
    # ---- S0b outputs (S0_RELAUNCH_SPEC 2): (1) section force vs reference after every step, (2) rigid-group rotations, (3) grounding-spring sums
    try:
        steps = meta['steps']; kst = meta.get('kstab', 0.1)
        # (1) bolt band section force / current reference (target of the last assembly stage <= this step) after every step
        sv = {}
        for si, stn in enumerate(steps):
            t = si + 1.0; row = {}
            for b, tg in meta['targets'].items():
                fb = band_force(b, t)
                if fb is None: continue
                ref = tg[stn] if stn in tg else tg['C']; row[b] = dict(section=round(fb, 1), ref=ref, ratio=round(fb / ref, 4))
            sv[stn] = row
        S['section_vs_ref'] = sv
        # (2) rigid rotations: MASTER_ROT and PIN_ROT rotation dofs (rad), max per step
        rot = {}; dsp = [b for b in dat if b['kind'].startswith('displacements')]
        for si, stn in enumerate(steps):
            t = si + 1.0; r = {}
            for nm in ('NMASTER_ROT', 'NPIN_ROT'):
                blk = [b for b in dsp if b['set'] == nm and abs(b['time'] - t) < 1e-6]
                if blk and blk[-1]['rows']: r[nm] = float(np.abs(np.array(blk[-1]['rows'])[:, -3:]).max())
            rot[stn] = r
        S['rigid_rot_rad'] = rot; mrot = max([v for r in rot.values() for v in r.values()], default=None)
        S['gates']['rigid_rotation'] = ('n/a' if mrot is None else ('PASS' if mrot <= 0.01 else 'FLAG linearisation suspect')) + ' (max rotation %s rad; flag > 0.01; per step %s)' % (None if mrot is None else '%.2e' % mrot, {k: {a: float('%.2e' % c) for a, c in v.items()} for k, v in rot.items()})
        # (3) grounding springs: force = -k * U on each of 3 dofs per node; summed vector and sum of |F| per group per step
        gs = {}; gname = [b['set'] for b in dsp if b['set'].startswith('NSTAB_') or b['set'].startswith('STAB_')]
        for si, stn in enumerate(steps):
            t = si + 1.0; g_ = {}
            for nm in sorted(set(gname)):
                blk = [b for b in dsp if b['set'] == nm and abs(b['time'] - t) < 1e-6]
                if not blk or not blk[-1]['rows']: continue
                U = np.array(blk[-1]['rows'])[:, -3:]; g_[nm] = dict(sum_vec=float(np.linalg.norm(kst * U.sum(0))), sum_abs=float(kst * np.abs(U).sum()))
            gs[stn] = g_
        S['spring_sums'] = gs
        # smallest applied load in each step
        cj = json.load(open(os.path.join(B.OUT, 'cases_t3k.json'))); cc = cj['cases'] if 'cases' in cj else cj
        def fmin(stn):
            if stn in ('A', 'B'): return 50.0
            if stn == 'C': return 853.0
            c = stn.split('_', 1)[1] if '_' in stn else None
            if c in cc: return float(np.linalg.norm(cc[c]['F']))
            return 50.0
        worst = 0.0; bad_ = []
        for stn, g_ in gs.items():
            lim = min(0.5, 0.001 * fmin(stn))
            for nm, v in g_.items():
                worst = max(worst, v['sum_vec'])
                if v['sum_vec'] > lim: bad_.append((stn, nm, round(v['sum_vec'], 4), round(lim, 4)))
        S['gates']['grounding_springs'] = ('n/a' if not gs else ('PASS' if not bad_ else 'FAIL')) + ' (max |sum F| per group %.4f N; limit min(0.5 N, 0.1%% of smallest load in step); exceed: %s; per step %s)' % (worst, bad_[:6], {k: {a: round(c['sum_vec'], 4) for a, c in v.items()} for k, v in gs.items()})
    except Exception as e:
        S['notes'].append('S0b extra outputs failed: %r' % e)
    # verdict line
    fails = [k for k, v in S['gates'].items() if str(v).startswith('FAIL')]
    S['verdict'] = 'FAIL' if fails else 'PASS'
    json.dump(S, open(os.path.join(d, name + '_summary.json'), 'w'), indent=1, default=float)
    for k, v in S['gates'].items(): print('GATE %s %s: %s' % (name, k, v))
    print('GATE %s overall: %s%s' % (name, S['verdict'], (' (failed: %s)' % ', '.join(fails)) if fails else ''))
    return S

def g0(out):
    """G0 (end of S0): J0 and J2 pass, B1/B3 converge -> tier from s1, s3 and RSS; else STOP."""
    sm = {os.path.basename(p).replace('_summary.json', ''): json.load(open(p)) for p in glob.glob(os.path.join(out, 'jobs', '*', '*_summary.json'))}
    st = {}
    if os.path.exists(os.path.join(out, 'steps.txt')):
        for l in open(os.path.join(out, 'steps.txt')):
            p = l.split()
            if len(p) >= 7 and p[0] != 'job': st[p[0]] = dict(start=int(p[1]), end=int(p[2]), rc=int(p[3]), rss_kb=int(p[6]) if p[6].isdigit() else 0)
    need = ['J0', 'J2', 'B1', 'B3']; lines = []; ok = True
    for k in need:
        s = sm.get(k)
        if s is None: lines.append('%s: NOT RUN' % k); ok = False; continue
        good = s['verdict'] == 'PASS' if k in ('J0', 'J2') else s['converged']
        lines.append('%s: %s' % (k, 'PASS' if good else 'FAIL')); ok &= good
    ram = os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES') / 1024
    def per_step(k):
        s = sm.get(k); t = st.get(k)
        if not s or not t: return None
        n = max(1, len([x for x in s.get('steps', [])]) or s.get('steps_done', 1)); return (t['end'] - t['start']) / 60.0 / max(1, s.get('steps_done', 1))
    s1, s3 = per_step('B1'), per_step('B3'); rss = st.get('B1', {}).get('rss_kb', 0)
    tier = 'STOP'
    if ok:
        mem_ok = rss * 4 <= 0.8 * ram
        if s1 is not None and s3 is not None:
            tier = 'A' if (s1 <= 2.5 and s3 <= 12) else ('B' if (s1 <= 5 and s3 <= 25) else 'C')
            if not mem_ok: tier = {'A': 'B', 'B': 'C', 'C': 'C'}[tier]
    lines.append('s1 %s min/step, s3 %s min/step, B1 RSS %s kB x 4 vs 0.8 RAM %d kB' % (s1, s3, rss, 0.8 * ram))
    lines.append('G0 %s, TIER %s' % ('PASS' if ok else 'FAIL', tier))
    open(os.path.join(out, 'G0.txt'), 'w').write('\n'.join(lines) + '\n')
    if tier in ('A', 'B', 'C') and ok: open(os.path.join(out, 'TIER.txt'), 'w').write(tier + '\n')
    print('\n'.join(lines)); return tier

def select(stage, out):
    """lowest margin / need per gated quantity across finished runs -> SELECT_S2.json (top-2 spring-on cases) or SELECT_S3.json (top-4 triples)."""
    sm = [json.load(open(p)) for p in glob.glob(os.path.join(out, 'jobs', '*', '*_summary.json'))]; rows = []
    for s in sm:
        for stp, w in (s.get('wall') or {}).items(): rows.append(('wall', stp.split('_', 1)[1], s['combo'], s['g'], w['margin'] / w['need']))
        for k, v in (s.get('fatigue') or {}).items():
            if v['margin'] != 'inf': rows.append(('fatigue:' + k, s.get('case', s['job']), s['combo'], s['g'], v['margin'] / 1.5))
    rows.sort(key=lambda r: r[4]); sel = []
    for r in rows:
        if (r[1], r[2], r[3]) not in [(q[1], q[2], q[3]) for q in sel]: sel.append(r)
    n = 2 if stage == 'S2' else 4; js = dict(stage=stage, triples=[dict(quantity=q[0], case=q[1], combo=q[2], g=q[3], ratio=round(q[4], 3)) for q in sel[:n]])
    json.dump(js, open(os.path.join(out, 'SELECT_%s.json' % stage), 'w'), indent=1); print(json.dumps(js)); return js

def final(out):
    sm = sorted(glob.glob(os.path.join(out, 'jobs', '*', '*_summary.json'))); fails = []
    for p in sm:
        s = json.load(open(p)); print('%-16s %-4s combo %s g %s mesh %s: %s' % (s['job'], s['kind'], s['combo'], s['g'], s['tag'], s['verdict']))
        for k, v in s['gates'].items():
            print('    %-22s %s' % (k, v))
            if str(v).startswith('FAIL'): fails.append((s['job'], k))
    print('T3K GATE %s' % ('FAIL (%d failed checks)' % len(fails) if fails or not sm else 'PASS'))

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'job': job(a[1])
    elif a[0] == 'g0': g0(a[1] if len(a) > 1 else B.OUT)
    elif a[0] == 'select': select(a[1], a[2] if len(a) > 2 else B.OUT)
    elif a[0] == 'final': final(a[1] if len(a) > 1 else B.OUT)
    else: raise SystemExit(__doc__)
