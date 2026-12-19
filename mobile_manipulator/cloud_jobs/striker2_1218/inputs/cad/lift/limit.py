"""Limit-switch kinematics, rev 5 (user 2026-11-26): Omron V-156-1C25 hinge roller lever pressed ALONG the travel direction by a flat striker.
Each switch lies across the travel behind the +Y upright (body along Y, thickness along X); the lower one has its lever up, the upper one down.
The striker (printed block on the carriage's chain tab) has a flat bottom face (lower switch) and a flat top face (upper switch).
Pure geometry (no CAD). Used by bought.switch / switch_lever, fab.switch_mount, checks.py and calcs.py.
Switch frame: b = along the body from the roller-end mounting hole toward the hinge, d = out of the lever side."""
import math
import params_lift as P

R = P.SW_ROLLER_D / 2
PIV_B = P.SW_HOLE_PITCH - P.SW_PIVOT_B                    # fulcrum, switch frame
PIV_D = (P.SW_H - P.SW_HOLE_EDGE) + P.SW_PIVOT_ABOVE
_dOP = (P.SW_OP - R) - PIV_D                              # roller centre above the fulcrum at OP
RHO = math.hypot(PIV_B - P.SW_ROLLER_B, _dOP)             # fulcrum -> roller centre
TH_OP = math.asin(_dOP / RHO)
TH_FREE = math.asin((_dOP + P.SW_PT_MAX) / RHO)           # free position drawn at PT max
TH_LIMIT = math.asin((_dOP - P.SW_OT_MIN) / RHO)          # end of the GUARANTEED overtravel
TH_RESET = math.asin((_dOP + P.SW_MD_MAX) / RHO)
BODY_TOP = P.SW_H - P.SW_HOLE_EDGE                        # lever-side face of the body above the roller-end hole line (13.1)

# sd: operating direction sign in world z (lower switch: lever points UP = +1). z_hole: roller-end hole height. face: striker face (carriage dz) that hits it.
_PAD = 0.0 if (getattr(P, 'TOP_STOP', None) or {}).get('solid') else P.BUMPER_T   # rev 5.3c: no pads, the stop is solid (hard = first contact)
SWITCHES = dict(lo=dict(sd=+1, z_hole=P.Z_SW_LO, z_stop=P.ZC_STOP_LO, z_end=P.Z_MIN, face=P.STRIKER_DZ[0], z_hard=P.ZC_STOP_LO - _PAD),
                hi=dict(sd=-1, z_hole=P.Z_SW_HI, z_stop=P.ZC_STOP_HI, z_end=P.Z_MAX, face=P.STRIKER_DZ[1], z_hard=P.ZC_STOP_HI + _PAD))


def to_world(name, b, d):
    """switch frame -> world (y, z)."""
    s = SWITCHES[name]
    return (P.SW_HOLE_Y + b, s['z_hole'] + s['sd'] * d)


def body_mid_z(name):
    s = SWITCHES[name]
    return s['z_hole'] + s['sd'] * (P.SW_H / 2 - P.SW_HOLE_EDGE)


def roller_centre(name, th):
    return to_world(name, PIV_B - RHO * math.cos(th), PIV_D + RHO * math.sin(th))


def roller_depth(th):
    """roller TOP above the hole line (operating direction)."""
    return PIV_D + RHO * math.sin(th) + R


def face_depth(name, zc):
    """striker face above the roller-end hole line (in the operating direction) with the carriage (bar top) at zc."""
    s = SWITCHES[name]
    return s['sd'] * (zc + s['face'] - s['z_hole'])


def lever_angle(name, zc):
    """lever angle with the carriage at zc: free unless the striker pushes it. Returns (theta, in_contact)."""
    d = face_depth(name, zc)
    if d >= roller_depth(TH_FREE):
        return TH_FREE, False
    v = (d - R - PIV_D) / RHO
    return math.asin(max(-1.0, min(1.0, v))), True


def zc_at_depth(name, depth):
    s = SWITCHES[name]
    return s['z_hole'] + s['sd'] * depth - s['face']


def report(name, op_err=0.0, dz_mount=0.0):
    """op_err: this unit's OP minus nominal (datasheet +-1.2). dz_mount: mount set this far along the operating direction (slot adjustment)."""
    s = SWITCHES[name]; sgn = s['sd']                      # carriage moves toward -sgn when approaching this switch
    op = P.SW_OP + op_err
    zc_contact = zc_at_depth(name, op + P.SW_PT_MAX) + sgn * dz_mount
    zc_trip = zc_at_depth(name, op) + sgn * dz_mount
    zc_reset = zc_at_depth(name, op + P.SW_MD_MAX) + sgn * dz_mount
    zc_ot_end = zc_at_depth(name, op - P.SW_OT_MIN) + sgn * dz_mount          # guaranteed overtravel used up
    zc_solid = zc_at_depth(name, BODY_TOP + P.SW_ROLLER_D + P.SW_LEVER_T) + sgn * dz_mount   # roller flat on the body: the switch is being crushed
    trip_before_stop = sgn * (zc_trip - s['z_stop'])
    ot_at_stop = trip_before_stop
    ot_at_hard = sgn * (zc_trip - s['z_hard'])
    return dict(switch=name, zc_contact=zc_contact, zc_trip=zc_trip, zc_stop=s['z_stop'], zc_hard=s['z_hard'], zc_end=s['z_end'], zc_reset=zc_reset,
                trip_beyond_end=sgn * (s['z_end'] - zc_trip), contact_beyond_end=sgn * (s['z_end'] - zc_contact),
                trip_before_stop=trip_before_stop, ot_at_bumper_contact=ot_at_stop, ot_min=P.SW_OT_MIN, ot_ok=bool(0 < ot_at_stop <= P.SW_OT_MIN + 1e-9),
                ot_if_bumper_fully_crushed=ot_at_hard, solid_margin_at_bumper_contact=sgn * (s['z_stop'] - zc_solid),
                solid_margin_bumper_crushed=sgn * (s['z_hard'] - zc_solid),
                lever_deg=dict(free=math.degrees(TH_FREE), trip=math.degrees(TH_OP), stop=math.degrees(lever_angle(name, s['z_stop'])[0])),
                roller_side_margin=(P.STRIKER_X[1] - P.STRIKER_X[0] - P.SW_ROLLER_W) / 2, roller_y_margin=P.STRIKER_W / 2 - R,
                roller_x_edge_margin=min(P.STRIKER_X[1] - (P.SW_X_MID + P.SW_ROLLER_W / 2), (P.SW_X_MID - P.SW_ROLLER_W / 2) - P.STRIKER_X[0]))   # 2026-12-18: TRUE distance from the roller's side to the nearer striker edge (roller_side_margin assumed a centred roller)


if __name__ == '__main__':
    import json
    for n in ('lo', 'hi'):
        print(json.dumps(report(n), indent=1, default=float))
