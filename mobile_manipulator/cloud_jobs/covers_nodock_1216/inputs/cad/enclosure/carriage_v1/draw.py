"""Shared drawing helpers: mesh silhouettes (arm STEP parked, lift STEP fixed column), colours."""
import os, numpy as np
from matplotlib.collections import PolyCollection
from matplotlib.patches import Polygon, Rectangle, Circle, FancyBboxPatch
import geom as G
BV1 = os.path.join(G.ENC, 'base_v1', 'cache')
WHITE, GREY, GREY_D, GRAPH, INK = '#F1EDE6', '#A3A4A2', '#8E8F8D', '#3A3D40', '#26282A'
RED, BLUE, GREEN, ORANGE, PURPLE = '#C8372D', '#2E6DB4', '#1E7B3A', '#C77A12', '#7A4FB0'
_cache = {}
def mesh(name):
    if name not in _cache:
        d = np.load(os.path.join(BV1, name + '.npz')); P, T = d['P'].astype(float), d['T']; S = d['S']; B = d['B']
        if name == 'lift': P = P + [0, 0, G.PLATE_TOP - 55.0]
        _cache[name] = (P, T, S, B)
    return _cache[name]

def silhouette(ax, name, view, color, alpha=1.0, z=2, keep=None, dz=0.0, flipy=False, lw=0):
    P, T, S, B = mesh(name)
    if keep is not None:
        m = keep(B)[S]; T = T[m]
    P = P + [0, 0, dz]
    i, j = dict(top=(0, 1), side=(0, 2), front=(1, 2))[view]
    U = P[:, [i, j]].copy()
    if view == 'top': U = U[:, [1, 0]] * [-1, 1] if False else U
    tri = U[T]
    if flipy: tri[..., 0] *= -1
    pc = PolyCollection(tri, facecolors=color, edgecolors=color if lw else 'none', linewidths=lw, alpha=alpha, zorder=z, rasterized=True)
    ax.add_collection(pc)

def lift_fixed(B):
    """Fixed lift solids: drop the carriage (the lift STEP has it at mid stroke, stale crossbar) by its z band."""
    zmid = (B[:, 4] + B[:, 5]) / 2
    moving = (B[:, 4] >= 560) & (B[:, 5] <= 810)
    return ~moving

def rect(ax, x0, x1, y0, y1, **kw):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, **kw))
def poly(ax, pts, **kw):
    ax.add_patch(Polygon(np.array(pts), closed=True, **kw))
def note(ax, txt, xy, xytext, color=INK, fs=7.5, ha='left', **kw):
    ax.annotate(txt, xy=xy, xytext=xytext, fontsize=fs, color=color, ha=ha, va='center',
                arrowprops=dict(arrowstyle='-', color=color, lw=0.7, shrinkA=0, shrinkB=1), **kw)
def dim(ax, p0, p1, txt, color=RED, fs=7.5, off=(0, 0), rot=0):
    ax.annotate('', xy=p1, xytext=p0, arrowprops=dict(arrowstyle='<->', color=color, lw=0.8, shrinkA=0, shrinkB=0))
    m = ((p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1])
    ax.text(*m, txt, fontsize=fs, color=color, ha='center', va='center', rotation=rot,
            bbox=dict(fc='white', ec='none', pad=0.6, alpha=0.85))
def screw(ax, x, y, kind, s=55):
    mk = dict(top=('o', GREEN), bottom=('D', BLUE), once=('s', INK), side=('>', '#B0307A'))[kind]
    ax.scatter([x], [y], marker=mk[0], s=s, c=mk[1], edgecolors='white', linewidths=0.8, zorder=20)
    if kind == 'top': ax.plot([x - 3.5, x + 3.5], [y, y], color='white', lw=1, zorder=21); ax.plot([x, x], [y - 3.5, y + 3.5], color='white', lw=1, zorder=21)

def cap_path(p0, p1, r, n=24):
    p0, p1 = np.array(p0, float), np.array(p1, float); d = p1 - p0; L = np.linalg.norm(d)
    if L < 1e-6: d = np.array([1.0, 0]); L = 1e-6
    u = d / L; nrm = np.array([-u[1], u[0]]); a0 = np.arctan2(nrm[1], nrm[0])
    A = [p1 + r * np.array([np.cos(a), np.sin(a)]) for a in np.linspace(a0 - np.pi, a0, n)]
    Bp = [p0 + r * np.array([np.cos(a), np.sin(a)]) for a in np.linspace(a0, a0 + np.pi, n)]
    return np.array(A + Bp)
def arm_capsules(ax, q, bar, view='side', side=1, color=GRAPH, cover=WHITE, z=6, alpha=1.0):
    pts = G.fk(q, bar, side); i, j = dict(side=(0, 2), front=(1, 2), top=(0, 1))[view]
    p = [np.array([pp[i], pp[j]]) for pp in pts]
    o = np.array([G.J1X, side * G.J1Y, bar]); base = np.array([o[i], o[j]])
    # turret (J1 -> J2)
    poly(ax, cap_path(base + [0, 20] if view != 'top' else base, p[0], 40), fc=color, ec='none', zorder=z, alpha=alpha)
    for a, b, r, c in [(0, 1, 34, cover), (1, 2, 30, color), (2, 3, 34, cover), (3, 4, 30, color), (4, 5, 28, color), (5, 6, 22, color)]:
        poly(ax, cap_path(p[a], p[b], r), fc=c, ec=INK, lw=0.5, zorder=z + 0.1, alpha=alpha)
    for k, r in [(0, 58), (1, 58)]:
        ax.add_patch(Circle(p[k], r * 0.85, fc=color, ec=INK, lw=0.5, zorder=z + 0.2, alpha=alpha))
    return p

def outline(ax, name, view, color, lw=1.0, fill=None, falpha=0.15, keep=None, dz=0.0, res=2.0, z=19, ls='-'):
    """Silhouette as one outline (raster union of the projected triangles)."""
    from PIL import Image, ImageDraw
    P, T, S, B = mesh(name)
    if keep is not None: T = T[keep(B)[S]]
    P = P + [0, 0, dz]; i, j = dict(top=(0, 1), side=(0, 2), front=(1, 2))[view]
    U = P[:, [i, j]]; lo = U[np.unique(T)].min(0) - 10; hi = U[np.unique(T)].max(0) + 10
    n = np.ceil((hi - lo) / res).astype(int) + 1
    img = Image.new('L', (int(n[0]), int(n[1])), 0); dr = ImageDraw.Draw(img)
    for t in ((U[T] - lo) / res):
        dr.polygon([tuple(p) for p in t], fill=255)
    M = np.array(img) > 0
    X = lo[0] + np.arange(n[0]) * res; Y = lo[1] + np.arange(n[1]) * res
    if fill: ax.contourf(X, Y, M.astype(float), [0.5, 1.5], colors=[fill], alpha=falpha, zorder=z - 0.5)
    ax.contour(X, Y, M.astype(float), [0.5], colors=[color], linewidths=lw, linestyles=ls, zorder=z)
