"""Diagramas de tiempos esperados (calculados con el modelo de compuertas de verificacion/verificar.py)."""
import os
import sys
from dibujo import *

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'verificacion'))
from verificar import Gates1, Gates2  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), '..', 'figuras')
RISE = 0.05


def digital(ax, y, changes, tend, hi=0.55, color=BLACK):
    """changes: lista (t, v) con v en {0,1}."""
    pts = []
    for i, (t, v) in enumerate(changes):
        yy = y + (hi if v else 0)
        if i == 0:
            pts.append((t, yy))
        else:
            pts.append((t, pts[-1][1]))
            pts.append((t + RISE, yy))
    pts.append((tend, pts[-1][1]))
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=1.0)


def bus(ax, y, changes, tend, hi=0.55, size=6):
    for i, (t, v) in enumerate(changes):
        t1 = changes[i + 1][0] if i + 1 < len(changes) else tend
        m = y + hi / 2
        poly = [(t, m), (t + RISE, y + hi), (t1, y + hi), (t1 + RISE, m), (t1, y), (t + RISE, y)]
        if v is None:
            ax.add_patch(Polygon(poly, closed=True, fc='#dddddd', ec=BLACK, lw=0.8, hatch='////'))
        else:
            ax.add_patch(Polygon(poly, closed=True, fc='white', ec=BLACK, lw=0.8))
            if t1 - t > 0.4:
                label(ax, (t + t1) / 2 + RISE / 2, m, str(v), size=size)


def draw(rows, tend, edges, name, title, edge_word):
    n = len(rows)
    fig, ax = new_fig(tend + 3.5, n * 0.9 + 1.4, scale=0.55)
    for i, (nm, kind, ch) in enumerate(rows):
        y = (n - 1 - i) * 0.9
        label(ax, -0.3, y + 0.27, nm, size=7, ha='right')
        (digital if kind == 'd' else bus)(ax, y, ch, tend)
    for k, t in enumerate(edges):
        ax.plot([t, t], [-0.2, n * 0.9], color='#bbbbbb', lw=0.6, ls=':', zorder=0)
        label(ax, t, n * 0.9 + 0.05, str(k + 1), size=5.5, color='#666666')
    label(ax, -0.3, n * 0.9 + 0.5, title, size=7.5, ha='left', weight='bold')
    label(ax, tend, n * 0.9 + 0.5, f'líneas punteadas = {edge_word} de CLK', size=6, ha='right', color='#666666')
    finish(fig, ax, -2.6, tend + 0.6, -0.5, n * 0.9 + 0.9, os.path.join(OUT, name))


def seq_to_changes(times_vals):
    out = []
    for t, v in times_vals:
        if not out or out[-1][1] != v:
            out.append((t, v))
    return out


# =====================================================================
def tiempos_c1():
    vec = [(1, 1)] * 6 + [(0, 1)] * 2 + [(1, 1)] + [(1, 0)] * 6 + [(1, 0)] * 2
    names = {(0, 0, 0): 'P1', (0, 0, 1): 'E1', (0, 1, 0): 'S2', (0, 1, 1): 'S3', (1, 0, 0): 'S4',
             (1, 0, 1): 'P7', (1, 1, 0): 'S6', (1, 1, 1): 'E7'}
    g = Gates1()
    g.reset()
    T = 1.2
    t0 = 1.0               # RSTN vuelve a 1 en t0
    first = t0 + 1.0       # primer flanco descendente
    edges = [first + k * T for k in range(len(vec))]
    tend = edges[-1] + 1.4
    clk = [(0, 1)]
    t = first
    while t < tend:
        clk += [(t, 0), (t + T / 2, 1)]
        t += T
    clk = [c for c in clk if c[0] < tend]
    en, dr, q, tc, st, q2, q1, q0 = [], [], [], [], [], [], [], []
    # antes del primer flanco: estado de reset, entradas del primer vector
    tcur = 0.0
    for k, (e, d) in enumerate(vec):
        tin = 0.0 if k == 0 else edges[k - 1] + 0.15
        en.append((tin, e)); dr.append((tin, d))
        tq = 0.0 if k == 0 else edges[k - 1] + 0.1
        val, t_c = g.outputs(e, d)
        q.append((tq, val)); st.append((tq, names[(g.X2, g.X1, g.X0)]))
        q2.append((tq, (val >> 2) & 1)); q1.append((tq, (val >> 1) & 1)); q0.append((tq, val & 1))
        # TC (Mealy) se evalúa con el estado nuevo y las entradas nuevas
        tc.append((max(tq, tin), t_c))
        g.clock(e, d)
    rows = [('RSTN', 'd', [(0, 0), (t0, 1)]), ('CLK', 'd', clk),
            ('EN', 'd', seq_to_changes(en)), ('DIR', 'd', seq_to_changes(dr)),
            ('Estado', 'b', seq_to_changes(st)), ('Q (dec.)', 'b', seq_to_changes(q)),
            ('Q2', 'd', seq_to_changes(q2)), ('Q1', 'd', seq_to_changes(q1)), ('Q0', 'd', seq_to_changes(q0)),
            ('TC', 'd', seq_to_changes(tc))]
    draw(rows, tend, edges, 'c1_tiempos', 'Contador 1: simulación esperada (flanco descendente)',
         'flancos descendentes')


def tiempos_c2():
    vec = [(0, 1, 0)] * 7 + [(0, 0, 0)] * 3 + [(1, 1, 7), (1, 1, 12), (0, 1, 0), (1, 0, 9), (1, 1, 9),
                                               (0, 1, 0), (1, 0, 15), (0, 0, 0), (0, 0, 0), (0, 0, 0)]
    g = Gates2()
    g.reset()
    T = 1.2
    t0 = 1.0
    first = t0 + 1.0
    edges = [first + k * T for k in range(len(vec))]
    tend = edges[-1] + 1.4
    clk = [(0, 0)]
    t = first
    while t < tend:
        clk += [(t, 1), (t + T / 2, 0)]
        t += T
    clk = [c for c in clk if c[0] < tend]
    ld, dr, dd, q, tc = [], [], [], [], []
    for k, (l, d, D) in enumerate(vec):
        tin = 0.0 if k == 0 else edges[k - 1] + 0.15
        ld.append((tin, l)); dr.append((tin, d)); dd.append((tin, D if l else '-'))
        tq = 0.0 if k == 0 else edges[k - 1] + 0.1
        v, t_c = g.outputs()
        q.append((tq, v)); tc.append((tq, t_c))
        g.clock(l, d, D)
    v, t_c = g.outputs()
    q.append((edges[-1] + 0.1, v)); tc.append((edges[-1] + 0.1, t_c))
    rows = [('RST', 'd', [(0, 1), (t0, 0)]), ('CLK', 'd', clk), ('LOAD', 'd', seq_to_changes(ld)),
            ('DIR', 'd', seq_to_changes(dr)), ('D3..D0', 'b', seq_to_changes(dd)),
            ('Q3..Q0', 'b', seq_to_changes(q)), ('TC', 'd', seq_to_changes(tc))]
    draw(rows, tend, edges, 'c2_tiempos', 'Contador 2: simulación esperada (flanco ascendente)',
         'flancos ascendentes')


if __name__ == '__main__':
    tiempos_c1()
    tiempos_c2()
