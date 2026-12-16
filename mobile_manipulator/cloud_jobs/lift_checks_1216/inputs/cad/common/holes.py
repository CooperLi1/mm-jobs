"""Shared hole sizes for every module (user / coordinator rules 2026-11-29). Import: sys.path has cad/; `from common import holes as H`.

1. CLEARANCE holes: ISO 273 MEDIUM + a deburr / edge-break note on every clearance hole (DESIGN_NOTES 2026-11-29, coordinator option (a), user confirmed).
2. TAPPED holes are modelled and drawn at their PRE-TAP size, never at nominal or clearance size (DESIGN_NOTES 2026-11-29 14:20 "Tapped-hole rule"):
   - 'scs'    : SendCutSend tapping service, sheet metal & plastic "Hole Size" (sendcutsend.com/services/tapping, read 2026-11-29; page reviewed
                Nov 9-11 2026; SCS re-sizes laser holes to its drill). Billet (CNC) parts at SCS: model the NOMINAL size instead (their billet table).
   - 'iso'    : ISO tap drill, for holes tapped by us or by another vendor.
   - printed parts: the insert maker's datasheet hole (per insert; not tabulated here).
"""
ISO273 = {  # fine, medium, coarse (ISO 273)
    'M2': (2.2, 2.4, 2.6), 'M2.5': (2.7, 2.9, 3.1), 'M3': (3.2, 3.4, 3.6), 'M4': (4.3, 4.5, 4.8), 'M5': (5.3, 5.5, 5.8), 'M6': (6.4, 6.6, 7.0),
    'M8': (8.4, 9.0, 10.0), 'M10': (10.5, 11.0, 12.0), 'M12': (13.0, 13.5, 14.5)}
CLEAR = {k: v[1] for k, v in ISO273.items()}                       # project clearance = ISO 273 medium
TAP_SCS = {'M2': 1.66, 'M2.5': 2.11, 'M3': 2.60, 'M4': 3.41, 'M5': 4.32, 'M6': 5.16, 'M8': 6.96, 'M10': 8.74}
TAP_SCS_BILLET = {'M2': 2.0, 'M2.5': 2.5, 'M3': 3.0, 'M4': 4.0, 'M5': 5.0, 'M6': 6.0, 'M8': 8.0, 'M10': 10.0}
TAP_ISO = {'M2': 1.6, 'M2.5': 2.05, 'M3': 2.5, 'M4': 3.3, 'M5': 4.2, 'M6': 5.0, 'M8': 6.8, 'M10': 8.5, 'M12': 10.2}
PRE_TAP_TOL = 0.05                                                 # a modelled tapped hole must equal its source's pre-tap size within this


def clear(size):
    """ISO 273 medium clearance for 'M8' or 8"""
    return CLEAR[size if isinstance(size, str) else f'M{size:g}']


def tap(size, src='scs'):
    """pre-tap hole to MODEL / DRAW for a thread: src 'scs' (SendCutSend sheet / plate), 'scs_billet', 'iso' (tapped by us / another vendor)"""
    k = size if isinstance(size, str) else f'M{size:g}'
    return {'scs': TAP_SCS, 'scs_billet': TAP_SCS_BILLET, 'iso': TAP_ISO}[src][k]
