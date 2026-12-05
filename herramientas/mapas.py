"""Mapas de Karnaugh (normales y de variables introducidas) con los agrupamientos usados."""
import os
from dibujo import *
from matplotlib.patches import FancyBboxPatch

OUT = os.path.join(os.path.dirname(__file__), '..', 'figuras')
GRAY = ['00', '01', '11', '10']
COLORS = ['#d62728', '#1f77b4', '#2ca02c', '#9467bd', '#ff7f0e', '#8c564b', '#e377c2']


def _segments(idx):
    """Índices (en orden Gray 0..3) ocupados -> lista de tramos contiguos (con posible vuelta)."""
    idx = sorted(set(idx))
    if idx == [0, 1, 2, 3]:
        return [(0, 3)]
    if 0 in idx and 3 in idx and len(idx) < 4:
        # tramo que da la vuelta: partir en dos
        left = [i for i in idx if i <= 1 and all(j in idx for j in range(0, i + 1))]
        right = [i for i in idx if i >= 2 and all(j in idx for j in range(i, 4))]
        return [(min(left), max(left)), (min(right), max(right))]
    return [(idx[0], idx[-1])]


def kmap(ax, x0, y0, title, rowvars, colvars, cells, groups=(), cs=0.62, size=6.5, sub='', rows=None):
    """cells[(r,c)] = texto; r,c en orden Gray. groups = lista de (lista de (r,c), color)."""
    n = 4
    rows = rows or (4 if len(rowvars) == 2 else 2)
    rg = GRAY if rows == 4 else ['0', '1']
    for i in range(rows):
        for j in range(n):
            ax.add_patch(Rectangle((x0 + j * cs, y0 - (i + 1) * cs), cs, cs, fc='white', ec=BLACK, lw=0.8, zorder=2))
            t = cells.get((i, j), '0')
            label(ax, x0 + (j + .5) * cs, y0 - (i + .5) * cs, t, size=size if len(t) < 4 else size - 1.2)
    for j in range(n):
        label(ax, x0 + (j + .5) * cs, y0 + 0.17, GRAY[j], size=size - 0.5, family='DejaVu Sans Mono')
    for i in range(rows):
        label(ax, x0 - 0.2, y0 - (i + .5) * cs, rg[i], size=size - 0.5, family='DejaVu Sans Mono')
    ax.plot([x0 - 0.45, x0], [y0 + 0.45, y0], color=BLACK, lw=0.8)
    label(ax, x0 - 0.05, y0 + 0.52, colvars, size=size - 1, ha='left')
    label(ax, x0 - 0.35, y0 + 0.08, rowvars, size=size - 1, ha='right')
    label(ax, x0 + n * cs / 2, y0 + 0.95, title, size=size + 1, weight='bold')
    if sub:
        label(ax, x0 + n * cs / 2, y0 - rows * cs - 0.3, sub, size=size - 0.5)
    for k, (cl, col) in enumerate(groups):
        rr = [r for r, c in cl]
        cc = [c for r, c in cl]
        pad = 0.05 + 0.035 * (k % 4)
        for (r0, r1) in _segments(rr) if rows == 4 else [(min(rr), max(rr))]:
            for (c0, c1) in _segments(cc):
                ax.add_patch(FancyBboxPatch((x0 + c0 * cs + pad, y0 - (r1 + 1) * cs + pad),
                                            (c1 - c0 + 1) * cs - 2 * pad, (r1 - r0 + 1) * cs - 2 * pad,
                                            boxstyle='round,pad=0,rounding_size=0.15', fill=False,
                                            ec=col, lw=1.4, zorder=3))


# ------------------------------------------------------------------ utilidades
def gidx(bits):
    return GRAY.index(bits)


def term_cells(term, var_row, var_col):
    """term: dict var->0/1 (las ausentes valen '-'). Devuelve celdas (r,c) de un mapa 4x4."""
    out = []
    for r in range(4):
        for c in range(4):
            rb, cb = GRAY[r], GRAY[c]
            env = {var_row[0]: int(rb[0]), var_row[1]: int(rb[1]), var_col[0]: int(cb[0]), var_col[1]: int(cb[1])}
            if all(env.get(v, val) == val for v, val in term.items() if v in env):
                out.append((r, c))
    return out


def five_var(ax, x0, y0, name, func, terms, split, row, col, legend, dc=lambda e: False):
    """Mapa de 5 variables como dos mapas 4x4 (split = 0 y split = 1)."""
    for s in (0, 1):
        cells, groups = {}, []
        for r in range(4):
            for c in range(4):
                env = {row[0]: int(GRAY[r][0]), row[1]: int(GRAY[r][1]),
                       col[0]: int(GRAY[c][0]), col[1]: int(GRAY[c][1]), split: s}
                cells[(r, c)] = '-' if dc(env) else str(func(env))
        for k, t in enumerate(terms):
            if t.get(split, s) != s:
                continue
            cl = term_cells(t, row, col)
            if cl:
                groups.append((cl, COLORS[k % len(COLORS)]))
        kmap(ax, x0 + s * 3.4, y0, f'{name}   ({split} = {s})', ' '.join(row), ' '.join(col), cells, groups, rows=4)
    for k, t in enumerate(legend):
        label(ax, x0 + 7.0, y0 - 0.2 - k * 0.38, t, size=6.5,
              color=BLACK if k == 0 else COLORS[(k - 1) % len(COLORS)], ha='left')


def save(fig, ax, w, h, name):
    finish(fig, ax, -0.8, w, -h, 1.4, os.path.join(OUT, name))


# =====================================================================
# Contador 1
# =====================================================================
def c1():
    code = {'P1': 0, 'E1': 1, 'S2': 2, 'S3': 3, 'S4': 4, 'P7': 5, 'S6': 6, 'E7': 7}
    name = {v: k for k, v in code.items()}
    up = {'P1': 'S3', 'E1': 'S3', 'S3': 'S2', 'S2': 'S6', 'S6': 'S4', 'S4': 'E7', 'E7': 'P7', 'P7': 'P7'}
    dn = {'P1': 'P1', 'E1': 'P1', 'S3': 'E1', 'S2': 'S3', 'S6': 'S2', 'S4': 'S6', 'E7': 'S4', 'P7': 'S4'}

    def nxt(e):
        c = e['X2'] * 4 + e['X1'] * 2 + e['X0']
        s = name[c]
        if not e['EN']:
            return c
        return code[up[s]] if e['DIR'] else code[dn[s]]

    row, col = ('EN', 'DIR'), ('X1', 'X0')
    specs = [
        ('iX2', 2, [{'X2': 1, 'X0': 1}, {'X2': 1, 'EN': 0}, {'X2': 1, 'X1': 0},
                    {'EN': 1, 'DIR': 1, 'X1': 1, 'X0': 0}],
         ['X2·X0', 'X2·EN̄', 'X2·X̄1', 'EN·DIR·X1·X̄0']),
        ('iX1', 1, [{'X1': 1, 'EN': 0}, {'EN': 1, 'DIR': 1, 'X2': 0}, {'X1': 1, 'DIR': 0, 'X0': 0},
                    {'EN': 1, 'X2': 1, 'X1': 0, 'X0': 0}],
         ['X1·EN̄', 'EN·DIR·X̄2', 'X1·DIR̄·X̄0', 'EN·X2·X̄1·X̄0']),
        ('iX0', 0, [{'X0': 1, 'EN': 0}, {'DIR': 1, 'X2': 1, 'X0': 1}, {'EN': 1, 'DIR': 1, 'X1': 0},
                    {'EN': 1, 'DIR': 0, 'X1': 1, 'X2': 0}],
         ['X0·EN̄', 'DIR·X2·X0', 'EN·DIR·X̄1', 'EN·DIR̄·X1·X̄2']),
    ]
    fig, ax = new_fig(12, 12.5)
    for i, (nm, b, terms, leg) in enumerate(specs):
        five_var(ax, 0.6, -i * 4.2, nm, lambda e, b=b: (nxt(e) >> b) & 1, terms, 'X2', row, col,
                 [f'{nm} =', *[('  ' if k == 0 else '+ ') + t for k, t in enumerate(leg)]])
    save(fig, ax, 11.8, 11.6, 'c1_kmaps_icn')

    # --- variables introducidas (como en 7.4.3)
    fig, ax = new_fig(15.4, 3.8)
    ent = {
        'iX2': {(0, 0): '0', (0, 1): '0', (0, 2): '0', (0, 3): 'EN·DIR', (1, 0): '1', (1, 1): '1', (1, 2): '1', (1, 3): 'EN̄+DIR'},
        'iX1': {(0, 0): 'EN·DIR', (0, 1): 'EN·DIR', (0, 2): 'EN̄+DIR', (0, 3): '1', (1, 0): 'EN', (1, 1): '0', (1, 2): 'EN̄', (1, 3): 'EN̄+DIR̄'},
        'iX0': {(0, 0): 'EN·DIR', (0, 1): 'EN̄+DIR', (0, 2): 'EN̄+DIR̄', (0, 3): 'EN·DIR̄', (1, 0): 'EN·DIR', (1, 1): 'EN̄+DIR', (1, 2): 'EN̄+DIR', (1, 3): '0'},
    }
    for i, (nm, cells) in enumerate(ent.items()):
        kmap(ax, 0.6 + i * 4.8, 0, nm, 'X2', 'X1 X0', cells, cs=1.0, size=6.5, rows=2)
    save(fig, ax, 14.6, 2.4, 'c1_kmaps_vei')

    # --- OCN
    Q = {'P1': 1, 'E1': 1, 'S2': 2, 'S3': 3, 'S4': 4, 'P7': 7, 'S6': 6, 'E7': 7}
    fig, ax = new_fig(12, 4)
    ocn = [('Q2', 2, [[(1, 0), (1, 1), (1, 2), (1, 3)]], 'Q2 = X2'),
           ('Q1', 1, [[(0, 2), (0, 3), (1, 2), (1, 3)], [(1, 1), (1, 2)]], 'Q1 = X1 + X2·X0'),
           ('Q0', 0, [[(0, 1), (0, 2), (1, 1), (1, 2)], [(0, 0), (0, 1)]], 'Q0 = X0 + X̄2·X̄1')]
    for i, (nm, b, gr, eq) in enumerate(ocn):
        cells = {}
        for r in range(2):
            for c in range(4):
                v = r * 4 + int(GRAY[c], 2)
                cells[(r, c)] = str((Q[name[v]] >> b) & 1)
        kmap(ax, 0.6 + i * 4.0, 0, nm, 'X2', 'X1 X0', cells, [(g, COLORS[k]) for k, g in enumerate(gr)],
             cs=0.7, sub=eq, rows=2)
    save(fig, ax, 12.2, 2.4, 'c1_kmaps_ocn')


# =====================================================================
# Contador 2: red de conteo Ck
# =====================================================================
def c2():
    row, col = ('X3', 'X2'), ('X1', 'X0')

    def q(e):
        return e['X3'] * 8 + e['X2'] * 4 + e['X1'] * 2 + e['X0']

    dc = lambda e: q(e) > 9

    def nxt(e, b):
        v = q(e)
        n = (v + 1) % 10 if e['DIR'] else (v - 1) % 10
        return (n >> b) & 1

    specs = [
        ('C3', 3, [{'DIR': 1, 'X3': 1, 'X0': 0}, {'DIR': 0, 'X3': 1, 'X0': 1}, {'DIR': 1, 'X2': 1, 'X1': 1, 'X0': 1},
                   {'DIR': 0, 'X3': 0, 'X2': 0, 'X1': 0, 'X0': 0}],
         ['DIR·X3·X̄0', 'DIR̄·X3·X0', 'DIR·X2·X1·X0', 'DIR̄·X̄3·X̄2·X̄1·X̄0']),
        ('C2', 2, [{'DIR': 1, 'X2': 1, 'X1': 0}, {'DIR': 0, 'X2': 1, 'X0': 1}, {'X2': 1, 'X1': 1, 'X0': 0},
                   {'DIR': 0, 'X3': 1, 'X0': 0}, {'DIR': 1, 'X2': 0, 'X1': 1, 'X0': 1}],
         ['DIR·X2·X̄1', 'DIR̄·X2·X0', 'X2·X1·X̄0', 'DIR̄·X3·X̄0', 'DIR·X̄2·X1·X0']),
        ('C1', 1, [{'DIR': 1, 'X1': 1, 'X0': 0}, {'DIR': 0, 'X1': 1, 'X0': 1}, {'DIR': 0, 'X3': 1, 'X0': 0},
                   {'DIR': 1, 'X3': 0, 'X1': 0, 'X0': 1}, {'DIR': 0, 'X2': 1, 'X1': 0, 'X0': 0}],
         ['DIR·X1·X̄0', 'DIR̄·X1·X0', 'DIR̄·X3·X̄0', 'DIR·X̄3·X̄1·X0', 'DIR̄·X2·X̄1·X̄0']),
        ('C0', 0, [{'X0': 0}], ['X̄0']),
    ]
    fig, ax = new_fig(12, 17)
    for i, (nm, b, terms, leg) in enumerate(specs):
        five_var(ax, 0.6, -i * 4.2, nm, lambda e, b=b: nxt(e, b), terms, 'DIR', row, col,
                 [f'{nm} =', *[('  ' if k == 0 else '+ ') + t for k, t in enumerate(leg)]], dc=dc)
    save(fig, ax, 11.8, 15.8, 'c2_kmaps_cont')

    # variables introducidas (DIR dentro)
    fig, ax = new_fig(17, 4.4)
    for i, (nm, b, _, _) in enumerate(specs):
        cells = {}
        for r in range(4):
            for c in range(4):
                v = int(GRAY[r] + GRAY[c], 2)
                if v > 9:
                    cells[(r, c)] = '-'
                    continue
                u, d = (((v + 1) % 10) >> b) & 1, (((v - 1) % 10) >> b) & 1
                cells[(r, c)] = str(u) if u == d else ('DIR' if u else 'DIR̄')
        kmap(ax, 0.6 + i * 4.0, 0, nm, 'X3 X2', 'X1 X0', cells, cs=0.72, rows=4)
    save(fig, ax, 16.2, 3.2, 'c2_kmaps_vei')


if __name__ == '__main__':
    c1()
    c2()
