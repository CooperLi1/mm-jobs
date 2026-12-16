"""Minimal Onshape assembly push for cqw.asm.Assembly (v0.2): instances + PART_ORIGIN mate connectors + native mates.

    AP = AssemblyPush(A, ws, sources={'rail': (<part studio eid>, <partId or None>), ...}, state='out/x.asm.json')
    AP.push(name='CQW asm demo')          # creates the assembly tab once (resumable through the state file)
    AP.verify()                          # relative occurrence transforms vs the cqw solver at the mates' default values

Conventions: a connector is a frame in PART coordinates; cqw.asm mates the child's connector to the parent's with Z
opposed and X aligned. Live (2026-11-06) Onshape mated two PART_ORIGIN+transform connectors Z-ALIGNED (child = parent,
not parent·Rx(180)), so the connector of the CHILD side of a mate is sent rotated by Rx(180); a connector that is the
child of one mate and the parent of another cannot be expressed this way and raises. A connector frame is sent
as the instance's PART_ORIGIN connector plus the native transform parameters (translation + ONE rotation about X|Y|Z
+ flipPrimary); frames that need more than that raise at compile time, so pick `x=` accordingly.
Not done: fixing an instance (UI only), limits beyond min/max, sub-assemblies, vendor parts (insert them first).
"""
import json, math, os, time
import numpy as np
from .onshape import fb, TOOLS

_AX = {'X': np.array([1.0, 0, 0]), 'Y': np.array([0, 1.0, 0]), 'Z': np.array([0, 0, 1.0])}

def _rot(axis, deg):
    from .asm import rot
    return rot(axis, deg)[:3, :3]

def connector_transform(M):
    """(axis, angle, flip, translation) reproducing the 3x3 frame of M with Onshape's single-rotation connector transform:
    frame = R_axis(angle) @ (Rx(180) if flip else I). Raises if no combination matches."""
    R = np.asarray(M, float)[:3, :3]
    for axis in 'XYZ':
        for ang in (0, 90, -90, 180):
            for flip in (False, True):
                F = _rot(axis, ang) @ (_rot('X', 180) if flip else np.eye(3))
                if np.allclose(F, R, atol=1e-6): return axis, ang, flip, tuple(float(x) for x in np.asarray(M)[:3, 3])
    raise ValueError('connector frame needs more than one rotation about X/Y/Z (+ flip); choose z= and x= so that it is a single-axis rotation of the part axes')

def mate_connector_origin(name, path, M):
    """Assembly mate connector at the instance's part origin, moved to frame M (part coordinates, mm)."""
    axis, ang, flip, t = connector_transform(M)
    f = json.load(open(os.path.join(TOOLS, 'templates', 'mate_connector_instance_origin.json')))
    f['name'] = name; f['isHidden'] = False
    for p in f['parameters']:
        pid = p['parameterId']
        if pid == 'originQuery':
            q = p['queries'][0]; q['path'] = [path]; q['inferenceType'] = 'PART_ORIGIN'; q['entityQuery'] = ''; q['deterministicIds'] = []
        elif pid == 'transform': p['value'] = bool(ang or any(abs(x) > 1e-9 for x in t))
        elif pid in ('translationX', 'translationY', 'translationZ'):
            v = t['XYZ'.index(pid[-1])]; p['expression'] = f'{v:g} mm'; p['value'] = v / 1000
        elif pid == 'rotationType': p['value'] = f'ABOUT_{axis}'
        elif pid == 'rotation': p['expression'] = f'{ang:g} deg'; p['value'] = math.radians(ang)
        elif pid == 'flipPrimary': p['value'] = bool(flip)
        for k in ('nodeId',): p.pop(k, None)
    return f

def _limits(m):
    if not m['limits']: return None
    u = 'deg' if m['type'] == 'REVOLUTE' else 'mm'; ax = 'limitAxialZ' if u == 'deg' else 'limitZ'
    return {f'{ax}Min': f'{m["limits"][0]} {u}', f'{ax}Max': f'{m["limits"][1]} {u}'}

class AssemblyPush:
    def __init__(self, A, ws, sources, state=None, log=print):
        self.A, self.w, self.sources, self.state_path, self.log = A, ws, sources, state, log
        self.st = json.load(open(state)) if state and os.path.exists(state) else {}
        missing = [n for n in A.parts if n not in sources]
        if missing: raise ValueError(f'sources needed for parts {missing}: {{name: (part studio element id, partId or None)}}')
    def save(self):
        if self.state_path: os.makedirs(os.path.dirname(os.path.abspath(self.state_path)), exist_ok=True); json.dump(self.st, open(self.state_path, 'w'), indent=1)
    def _ids(self):
        tgt = self.w.target; did = tgt.split('/documents/')[1].split('/')[0]; wid = tgt.split('/w/')[1].split('/')[0]; return did, wid
    def definition(self):
        c, b, _ = self.w.explorer('Assembly', 'getAssemblyDefinition', intent='cqw asm: read instances and occurrence transforms')
        return b['rootAssembly']
    def _part_id(self, eid, pid):
        if pid: return pid
        c, ps, _ = self.w.explorer('Part', 'getPartsWMV', params={'elementId': eid}, intent='cqw asm: part id of the pushed Part Studio')
        if not isinstance(ps, list) or not ps: raise RuntimeError(f'no parts in element {eid}')
        return ps[0]['partId']
    def _add(self, key, feat, intent):
        if key in self.st.get('feats', {}): return self.st['feats'][key]
        t0 = time.time(); c, b, _ = self.w.explorer('Assembly', 'addFeature', body={'feature': feat}, intent=intent)
        fid = (b.get('feature') or {}).get('featureId') if isinstance(b, dict) else None
        s = (b.get('featureState') or {}).get('featureStatus') if isinstance(b, dict) else None
        self.log(f'[asm] {key:28s} {time.time() - t0:5.1f}s {s}')
        if not fid: raise RuntimeError(f'{key}: {c} {str(b)[:300]}')
        self.st.setdefault('feats', {})[key] = fid; self.st.setdefault('status', {})[key] = s; self.save(); return fid
    def frame(self, key):
        """Connector frame as Onshape must see it: child-side connectors get Rx(180) (Onshape aligns Z to Z)."""
        from .asm import FLIP
        child = any(tuple(m['b']) == tuple(key) for m in self.A.mates); parent = any(tuple(m['a']) == tuple(key) for m in self.A.mates)
        if child and parent: raise ValueError(f'connector {key} is a child in one mate and a parent in another: give the parts separate connectors')
        return self.A.conns[key]['M'] @ FLIP if child else self.A.conns[key]['M']
    def update_connectors(self):
        """Re-send every mate connector (after a convention or frame change) with updateFeature."""
        out = {}
        for (pname, cname), c in self.A.conns.items():
            key = f'mc:{pname}.{cname}'; fid = self.st['feats'][key]
            f = mate_connector_origin(f'{pname} {cname}', self.st['instances'][pname], self.frame((pname, cname))); f['featureId'] = fid
            t0 = time.time(); c_, b, _ = self.w.explorer('Assembly', 'updateFeature', params={'fid': fid}, body={'feature': f}, intent=f'cqw asm: update connector {cname} on {pname}')
            s = (b.get('featureState') or {}).get('featureStatus') if isinstance(b, dict) else None
            self.log(f'[asm] update {key:22s} {time.time() - t0:5.1f}s {s}'); out[key] = s
        return out
    def push(self, name='CQW assembly'):
        did, wid = self._ids()
        if 'eid' not in self.st:
            c, b, _ = self.w.explorer('Assembly', 'createAssembly', params={'did': did, 'wid': wid}, body={'name': name}, intent=f'cqw asm: create scratch assembly {name}')
            self.st['eid'] = b['id']; self.save(); self.log(f'[asm] created assembly {name} {b["id"]}')
        base = self.w.target.split('/e/')[0]; self.w.target = f'{base}/e/{self.st["eid"]}'; self.w.open(self.w.target)
        inst = self.st.setdefault('instances', {})
        for pname in self.A.parts:
            if pname in inst: continue
            eid, pid = self.sources[pname]; pid = self._part_id(eid, pid)
            before = {i['id'] for i in self.definition()['instances']}
            t0 = time.time()
            self.w.explorer('Assembly', 'createInstance', body={'documentId': did, 'elementId': eid, 'partId': pid, 'isAssembly': False, 'isWholePartStudio': False},
                            intent=f'cqw asm: insert {pname} from Part Studio {eid}')
            new = [i['id'] for i in self.definition()['instances'] if i['id'] not in before]
            if len(new) != 1: raise RuntimeError(f'{pname}: expected one new instance, got {new}')
            inst[pname] = new[0]; self.save(); self.log(f'[asm] instance {pname:20s} {time.time() - t0:5.1f}s {new[0]}')
        for (pname, cname), c in self.A.conns.items():
            self._add(f'mc:{pname}.{cname}', mate_connector_origin(f'{pname} {cname}', inst[pname], self.frame((pname, cname))), f'cqw asm: mate connector {cname} on {pname}')
        for m in self.A.mates:
            a, b = self.st['feats'][f'mc:{m["a"][0]}.{m["a"][1]}'], self.st['feats'][f'mc:{m["b"][0]}.{m["b"][1]}']
            self._add(f'mate:{m["name"]}', fb.mate(m['name'], m['type'], a, b, _limits(m)), f'cqw asm: {m["type"]} mate {m["name"]}')
        bad = {k: s for k, s in self.st.get('status', {}).items() if s not in ('OK', 'INFO')}
        return {'eid': self.st['eid'], 'instances': dict(inst), 'feats': dict(self.st['feats']), 'bad': bad}
    def verify(self, params=None, tol=1e-2):
        """Relative placement child vs parent for every mate, expressed in the PARENT CONNECTOR frame, compared with the cqw
        solver and ignoring each mate's free DOF (REVOLUTE: rotation about Z; SLIDER: translation along Z; CYLINDRICAL: both).
        An unfixed assembly may drift as a whole, which this does not see."""
        P = self.A.solve(params or {m['param']: m['value'] for m in self.A.mates if m['param']})
        r = self.definition(); occ = {}
        for o in r['occurrences']:
            if len(o['path']) == 1:
                t = np.array(o['transform'], float).reshape(4, 4); t[:3, 3] *= 1000; occ[o['path'][0]] = t
        inst = self.st['instances']; rep = {'mates': {}, 'errors': []}
        for m in self.A.mates:
            (pa, ca), pb = m['a'], m['b'][0]; Fa = self.A.conns[(pa, ca)]['M']
            want = np.linalg.inv(P[pa] @ Fa) @ P[pb]; got = np.linalg.inv(occ[inst[pa]] @ Fa) @ occ[inst[pb]]
            dT = want[:3, 3] - got[:3, 3]; R1, R2 = want[:3, :3], got[:3, :3]
            if m['type'] in ('REVOLUTE', 'CYLINDRICAL'): dr = float(np.abs(R1[:, 2] - R2[:, 2]).max())      # only the Z axis is constrained
            else: dr = float(np.abs(R1 - R2).max())
            if m['type'] in ('SLIDER', 'CYLINDRICAL'): dT = dT[:2]                                          # Z translation is free
            dt = float(np.abs(dT).max())
            rep['mates'][m['name']] = {'type': m['type'], 'rot_diff': round(dr, 5), 'trans_diff_mm': round(dt, 4), 'want': np.round(want, 4).tolist(), 'got': np.round(got, 4).tolist()}
            if dr > 1e-3 or dt > tol: rep['errors'].append(f'{m["name"]}: relative placement differs (rot {dr:.4f}, trans {dt:.3f} mm)')
        rep['ok'] = not rep['errors']; return rep
