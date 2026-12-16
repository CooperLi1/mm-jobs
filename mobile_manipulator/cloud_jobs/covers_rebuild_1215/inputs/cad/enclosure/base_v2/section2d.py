"""True 2D sections through the bumper (mesh slices of the enclosure parts + the real base / lift / arm meshes), dimensioned.
    <cqw venv>/bin/python section2d.py -> renders/section_bumper.png"""
import os, math
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import mesh as M, enc_params as EP
E = EP.E; HERE = os.path.dirname(os.path.abspath(__file__))
COL = dict(band='#6d7278', deck='#b9b9b0', dome='#d9c9a0', alu='#c08a2a', frame='#7a4fa0', steel='#202020', knob='#0a7d32', estop='#c0392b', base='#3b5b8c', wheels='#111111', lift_fixed='#8a8a8a', lift_moving='#c0392b', arms='#555')

def cut(P, T, o, n):
    """segments where the plane (o, n) cuts the triangles; returned in plane coordinates (u along `u`, v = z)."""
    d = (P - o) @ n; dt = d[T]; m = (dt.min(1) < 0) & (dt.max(1) > 0); T = T[m]; dt = dt[m]; segs = []
    for k in range(3):
        a, b = T[:, k], T[:, (k + 1) % 3]; da, db = dt[:, k], dt[:, (k + 1) % 3]; c = (da * db) < 0
        t = np.where(c, da / np.where(c, da - db, 1), 0)[:, None]; segs.append((P[a] + t * (P[b] - P[a]), c))
    pts = []
    for i in range(len(T)):
        q = [s[0][i] for s in segs if s[1][i]]
        if len(q) >= 2: pts.append((q[0], q[1]))
    return np.array(pts) if pts else np.zeros((0, 2, 3))

def panel(ax, Ee, G, o, n, u, lim, title, notes=()):
    o, n, u = (np.asarray(v, float) for v in (o, n, u))
    def draw(P, T, col, lw):
        S = cut(P.astype(float), T, o, n)
        if len(S): ax.add_collection(LineCollection([[((p - o) @ u, p[2]) for p in s] for s in S], colors=col, linewidths=lw))
    for g, (P, T) in G.items(): draw(P, T, COL[g], 0.6)
    for e in Ee: draw(e['P'], e['T'], COL[e['key']], 1.6)
    ax.set_xlim(*lim[0]); ax.set_ylim(*lim[1]); ax.set_aspect('equal'); ax.grid(alpha=0.25); ax.set_title(title, fontsize=11)
    for x0, z0, s in notes: ax.annotate(s, (x0, z0), fontsize=7.5, ha='left', va='center', bbox=dict(fc='w', ec='none', alpha=0.8, pad=0.5))
    ax.axhline(0, color='k', lw=1.2)

COL.update(sleeve='#c0392b', column='#8a8a8a')
def main():
    """v2 sections: side x = 150, front corner y = 200 (beside the dip), rear lintel y = 40, front dip y = 0 -- band roll, top strip, shadow line,
    deck shelf, plate hooks, bead; dimensions of how far the soft band stands past the deck edge and the plate."""
    Ee = M.enc(); G = M.mech(); G = {k: G[k] for k in ('base', 'wheels', 'lift_moving', 'sleeve', 'column') if k in G}
    fig, axs = plt.subplots(1, 4, figsize=(20, 10))
    t = E['t']; deck_e = (EP.A_IN - 31.0, EP.B_IN - 31.0); wall_o = (EP.A_IN + t, EP.B_IN + t); plate = (EP.PL, EP.PW); bead_o = (wall_o[0] + E['bead'], max(E['side_half'], wall_o[1]))
    views = ((axs[0], 1, (60, 0, 0), (1, 0, 0), (0, 1, 0), 'Side, x = 60 (y outward ->)'),
             (axs[1], 0, (0, 200, 0), (0, 1, 0), (1, 0, 0), 'Front, y = 200 (beside the dip)'),
             (axs[2], 0, (0, 40, 0), (0, 1, 0), (-1, 0, 0), 'Rear, y = 40 (lintel over the rear panel)'),
             (axs[3], 0, (0, 0.5, 0), (0, 1, 0), (1, 0, 0), 'Front centre, y = 0 (well mouth / dock)'))
    for ax, k, o, n, u, title in views:
        lo = plate[k] - 75
        panel(ax, Ee, G, o, n, u, ((lo, lo + 100), (-5, 310)), title)
        def dim(x0, x1, z, txt):
            ax.annotate('', (x0, z), (x1, z), arrowprops=dict(arrowstyle='<->', lw=0.9)); ax.text((x0 + x1) / 2, z + 4, txt, ha='center', fontsize=8, bbox=dict(fc='w', ec='none', pad=0.5))
        if ax is not axs[3]:
            dim(deck_e[k], wall_o[k], E['top_z'] + 10, f'{wall_o[k] - deck_e[k]:.0f} past the deck edge')
            ax.text(deck_e[k] - 40, E['top_z'] + 3, 'deck (flush)', fontsize=8)
        dim(plate[k], wall_o[k], 150, f'wall {wall_o[k] - plate[k]:.1f} past the plate')
        dim(plate[k], bead_o[k], sum(E['bead_z']) / 2 + 12, f'bead {bead_o[k] - plate[k]:.1f}')
        ax.text(lo + 2, EP.PT + 6, 'plate', fontsize=8, color='#3b5b8c')
    fig.suptitle(f'Base enclosure v2: rolled top edge R {E["roll_R"]:.0f}, top strip flush with the deck, {E["shadow"]:.0f} mm shadow line over a deck shelf; overall width {2 * max(E["side_half"], wall_o[1]):.0f}', fontsize=12)
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color=COL[k], lw=2, label=l) for k, l in (('band', 'TPU band'), ('deck', 'deck / backer'), ('dome', 'battery dome (PETG)'), ('steel', 'standoffs'), ('knob', 'M8x20'), ('base', 'base STEP'), ('wheels', 'Dualie'), ('column', 'column_v2 (dock)'), ('sleeve', 'carriage sleeve @ stop'))]
    fig.legend(handles=h, loc='lower center', ncol=8, fontsize=9)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95)); p = os.path.join(HERE, 'renders', 'section_v2.png'); fig.savefig(p, dpi=105); print(p)
if __name__ == '__main__': main()
