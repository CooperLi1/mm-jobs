"""Involute spur gear profiles for printed gears (external and internal), CadQuery solids.

Printed-gear practice used here [E]:
- backlash: each flank thinned by BL_FLANK (mm along the pitch circle) on external gears,
  internal ring gear spaces widened by the same amount;
- tip clearance c = 0.25 m (root at 1.25 m below pitch);
- root shaped as a circular arc between flanks (radius ~0.3 m) to avoid sharp notches.
"""
import math
import cadquery as cq

BL_FLANK = 0.075   # mm per flank (total ~0.15 mm on the pitch circle per mesh) [E, tune after a test print]
PA = math.radians(20.0)


def _inv(a):
    return math.tan(a) - a


def _involute_pts(rb, r_from, r_to, n=12):
    """Points (r, polar angle from involute start) along an involute from radius r_from to r_to."""
    pts = []
    for k in range(n + 1):
        r = r_from + (r_to - r_from) * k / n
        r = max(r, rb)
        a = math.acos(rb / r)
        pts.append((r, _inv(a)))
    return pts


def tooth_outline(z, m, internal=False, bl=BL_FLANK, n_inv=14, x=0.0, ra_override=None):
    """Closed 2D polyline (list of (x, y)) of one full gear outline (all teeth).
    x = profile shift (internal: the space is treated as a cutter tooth shifted by x, so ring x = planet x keeps
    the standard centre distance). ra_override = tip radius (tip shortening on small shifted pinions)."""
    rp = m * z / 2.0
    rb = rp * math.cos(PA)
    if internal:
        ra = rp - m * (1 - x)        # tip (inner) radius of ring teeth
        rf = rp + m * (1.25 + x)     # root (outer)
    else:
        ra = rp + m * (1 + x)
        rf = max(rp - m * (1.25 - x), 0.5 * m)
    if ra_override:
        ra = ra_override
    # half tooth thickness angle at pitch circle (external tooth = solid; internal: the SPACE is the "tooth" of the mating)
    half_t = (m * (math.pi / 2.0 + 2 * x * math.tan(PA))) / 2.0 / rp
    d_bl = (bl / rp)                                     # thinning angle per flank
    pitch_inv = _inv(PA)
    pts = []
    step = 2 * math.pi / z
    for i in range(z):
        c = i * step
        if not internal:
            half = half_t - d_bl
            # flank angle offset: involute polar angle at r minus at pitch
            lo = max(rb, rf)
            fl = _involute_pts(rb, lo, ra, n_inv)
            right = [(r, c - (half + pitch_inv - th)) for r, th in fl]   # rising flank, right side
            left = [(r, c + (half + pitch_inv - th)) for r, th in reversed(fl)]
            # root before the tooth
            if rf < rb:
                pts.append(_xy(rf, right[0][1]))
            pts.extend(_xy(r, a) for r, a in right)
            pts.extend(_xy(r, a) for r, a in left)
            if rf < rb:
                pts.append(_xy(rf, left[-1][1]))
        else:
            # internal: the ring's tooth is the space of an external gear; make the space wider by bl
            half = half_t + d_bl           # half of the SPACE seen as an external "tooth" of the cutter
            lo = max(rb, ra)               # ring tooth tips at ra (inner)
            fl = _involute_pts(rb, lo, rf if rf > rb else rb, n_inv)
            # space centred at c: flanks bound the space; ring material is outside the space
            right = [(r, c - (half + pitch_inv - th)) for r, th in fl]
            left = [(r, c + (half + pitch_inv - th)) for r, th in reversed(fl)]
            pts.extend(_xy(r, a) for r, a in right)
            pts.extend(_xy(r, a) for r, a in left)
    return pts


def _xy(r, a):
    return (r * math.cos(a), r * math.sin(a))


def spur(z, m, width, bore=None, x=0.0, bl=BL_FLANK, ra=None):
    """External spur gear solid, axis Z, from z=0 to z=width."""
    pts = tooth_outline(z, m, internal=False, bl=bl, x=x, ra_override=ra)
    g = cq.Workplane("XY").polyline(pts).close().extrude(width)
    if bore:
        g = g.cut(cq.Workplane("XY").circle(bore / 2).extrude(width))
    return g


def ring(z, m, width, od, x=0.0, bl=BL_FLANK, ra=None):
    """Internal ring gear solid: disc of diameter od with internal teeth, axis Z. ra = tip (inner) radius override
    (tip shortening to clear internal involute interference, AQ2 review r1 #3)."""
    pts = tooth_outline(z, m, internal=True, bl=bl, x=x, ra_override=ra)
    # build the 'space' polygon (the hole) = outline joining space flanks through the tip circle
    hole = cq.Workplane("XY").polyline(pts).close().extrude(width)
    disc = cq.Workplane("XY").circle(od / 2).extrude(width)
    return disc.cut(hole)


def gear_dims(z, m, internal=False):
    rp = m * z / 2
    return dict(pitch_d=2 * rp, tip_d=2 * (rp - m if internal else rp + m),
                root_d=2 * (rp + 1.25 * m if internal else rp - 1.25 * m))
