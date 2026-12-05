"""Esquemáticos de compuertas de los dos contadores (estilo Deeds-DcS)."""
import os
from dibujo import *

OUT = os.path.join(os.path.dirname(__file__), '..', 'figuras')
K = BLACK
LW = 0.9


def w(ax, pts):
    wire(ax, pts, color=K, lw=LW)


def jd(ax, x, y):
    dot(ax, x, y, color=K, r=0.055)


def and_h(n):
    return max(0.6, (n - 1) * 0.3 + 0.3)


class PLA:
    """Matriz de buses verticales + columna de AND + OR por función (síntesis AND-OR a dos niveles)."""

    def __init__(self, ax, x0, buses, pitch=0.42):
        self.ax = ax
        self.xb = {b: x0 + i * pitch for i, b in enumerate(buses)}
        self.low = {b: None for b in buses}
        self.gate_x = x0 + len(buses) * pitch + 0.35

    def tap(self, bus, y, x_to):
        w(self.ax, [(self.xb[bus], y), (x_to, y)])
        jd(self.ax, self.xb[bus], y)
        self.low[bus] = y if self.low[bus] is None else min(self.low[bus], y)

    def group(self, ytop, terms, or_x, gap=0.22, name='', ids=None, or_id=None):
        """terms: lista de listas de buses, o ('REF', id) para reutilizar la salida de una AND ya dibujada.
        ids: identificadores de la guía de montaje para cada AND. Devuelve (salida OR, y siguiente)."""
        ax = self.ax
        y = ytop
        outs = []
        self.outputs = getattr(self, 'outputs', {})
        for k, ins in enumerate(terms):
            if isinstance(ins, tuple) and ins[0] == 'REF':
                yc = y - 0.15
                xo, yo = self.outputs[ins[1]]
                xv = self.gate_x + 1.3
                jd(ax, xv, yo)
                w(ax, [(xv, yo), (xv, yc)])
                label(ax, xv + 0.06, yc + 0.14, ins[1], size=5, color='#7a3fa0', ha='left')
                outs.append((xv, yc))
                y -= 0.3 + gap
                continue
            if len(ins) == 1:
                yc = y - 0.15
                self.tap(ins[0], yc, self.gate_x + 0.9)
                outs.append((self.gate_x + 0.9, yc))
                y -= 0.3 + gap
                continue
            h = and_h(len(ins))
            yc = y - h / 2
            pins, out = gate(ax, 'AND', self.gate_x, yc, len(ins))
            for (px, py), b in zip(pins, ins):
                self.tap(b, py, px)
            outs.append(out)
            if ids and ids[k]:
                label(ax, self.gate_x + 0.3, yc, ids[k], size=4.8, color='#7a3fa0')
                self.outputs[ids[k]] = out
            y -= h + gap
        n = len(outs)
        ymid = (outs[0][1] + outs[-1][1]) / 2
        pins, o = gate(ax, 'OR', or_x, ymid, n)
        if or_id:
            label(ax, or_x + 0.5, ymid, or_id, size=4.8, color='#7a3fa0')
        # canales sin cruces: el término más alejado del centro usa el canal más cercano al OR
        order = sorted(range(n), key=lambda j: -abs(outs[j][1] - ymid))
        for rank, j in enumerate(order):
            xc = or_x - 0.18 - 0.17 * rank
            (xo, yo), (px, py) = outs[j], pins[j]
            w(ax, [(xo, yo), (xc, yo), (xc, py), (px, py)])
        if name:
            label(ax, o[0] + 0.05, o[1] + 0.18, name, size=6, ha='left', color=CODE)
        return o, y

    def draw_buses(self, tops, names_at_top=True):
        for b, x in self.xb.items():
            w(self.ax, [(x, tops[b]), (x, self.low[b])])
            if names_at_top:
                label(self.ax, x, self.low[b] - 0.2, bar(bname(b)), size=5.5, color=CODE)


def tag(ax, x, y, t):
    label(ax, x, y, t, size=4.8, color='#7a3fa0')


def bname(b):
    if not b.startswith('n'):
        return b
    n = b[1:]
    if n[0] in 'XDQ' and n[1:].isdigit():
        return n[0] + '\u0304' + n[1:]
    return n + '\u0304'


def input_pair(ax, pla, name, y, x_term):
    """Entrada con su inversor: bus 'name' y bus 'n'+name."""
    xt, xn = pla.xb[name], pla.xb['n' + name]
    terminal_in(ax, x_term, y, name)
    w(ax, [(x_term, y), (xt, y)])
    xd = x_term + 0.35
    jd(ax, xd, y)
    w(ax, [(xd, y), (xd, y - 0.55), (xd + 0.2, y - 0.55)])
    _, o = gate(ax, 'NOT', xd + 0.2, y - 0.55, 1)
    tag(ax, xd + 0.4, y - 0.97, {'EN': 'NOT1', 'DIR': 'NOT2'}.get(name, ''))
    w(ax, [o, (xn, y - 0.55)])
    return {name: y, 'n' + name: y - 0.55}


def feedback(ax, pla, ff, qname, nqname, x_q, x_nq, h_q, h_nq):
    (xq, yq), (xnq, ynq) = ff['Q'], ff['nQ']
    w(ax, [(xq, yq), (x_q, yq), (x_q, h_q), (pla.xb[qname], h_q)])
    w(ax, [(xnq, ynq), (x_nq, ynq), (x_nq, h_nq), (pla.xb[nqname], h_nq)])
    label(ax, xq + 0.25, yq + 0.15, qname, size=6, color=CODE, ha='left')
    label(ax, xnq + 0.1, ynq - 0.17, bar(bname(nqname)), size=6, color=CODE, ha='left')


# =====================================================================
def esquema_c1():
    fig, ax = new_fig(22, 25, scale=0.5)
    buses = ['nEN', 'EN', 'nDIR', 'DIR', 'nX0', 'X0', 'nX1', 'X1', 'nX2', 'X2']
    pla = PLA(ax, 0.0, buses)
    or_x = pla.gate_x + 2.3
    ff_x = or_x + 3.6
    y0 = 0.0
    groups = [
        ('iX2', [['X2', 'X0'], ['X2', 'nEN'], ['X2', 'nX1'], ['EN', 'DIR', 'X1', 'nX0']]),
        ('iX1', [['X1', 'nEN'], ['EN', 'DIR', 'nX2'], ['X1', 'nDIR', 'nX0'], ['EN', 'X2', 'nX1', 'nX0']]),
        ('iX0', [['X0', 'nEN'], ['DIR', 'X2', 'X0'], ['EN', 'DIR', 'nX1'], ['EN', 'nDIR', 'X1', 'nX2']]),
    ]
    y = y0
    ffs = {}
    c1_ids = [(['A1', 'A2', 'A3', 'A4'], 'OR1'), (['A5', 'A6', 'A7', 'A8'], 'OR2'), (['A9', 'A10', 'A11', 'A12'], 'OR3')]
    for k, (nm, terms) in enumerate(groups):
        o, y_next = pla.group(y, terms, or_x, name=nm, ids=c1_ids[k][0], or_id=c1_ids[k][1])
        bit = 2 - k
        ytop = o[1] + 0.45
        ff = flipflop(ax, ff_x, ytop, f'FF{bit}', edge='net')
        xr = ff_x - 0.55 - 0.18 * k
        w(ax, [o, (ff_x - 1.0, o[1]), (ff_x - 1.0, ff['D'][1]), ff['D']])
        ffs[bit] = ff
        y = y_next - 0.9
    # OCN
    y -= 0.6
    label(ax, pla.gate_x - 0.2, y + 0.35, 'OCN', size=7, weight='bold', ha='left')
    x_out = ff_x + 5.6
    o, y = pla.group(y, [['X1'], ['X2', 'X0']], or_x, name='Q1', ids=[None, 'A13'], or_id='OR4')
    q1 = o
    o, y = pla.group(y - 0.3, [['X0'], ['nX2', 'nX1']], or_x, name='Q0', ids=[None, 'A14'], or_id='OR5')
    q0 = o
    o, y = pla.group(y - 0.3, [['EN', 'DIR', 'X2', 'X1', 'X0'], ['EN', 'nDIR', 'nX2', 'nX1', 'X0']], or_x, name='TC',
                     ids=['A15', 'A16'], or_id='OR6')
    tc = o
    # Q2 = X2 directamente desde el bus
    yq2 = q1[1] + 0.9
    pla.tap('X2', yq2, x_out)
    for (pt, nm) in [((x_out, yq2), 'Q2'), (q1, 'Q1'), (q0, 'Q0'), (tc, 'TC')]:
        if pt[0] < x_out:
            w(ax, [pt, (x_out, pt[1])])
        terminal_out(ax, x_out, pt[1], nm)

    # buses de entrada
    top = 3.2
    tops = {}
    tops.update(input_pair(ax, pla, 'EN', top + 1.4, -1.6))
    tops.update(input_pair(ax, pla, 'DIR', top + 0.2, -1.6))
    # realimentación: FF inferior -> carriles más a la derecha y más altos
    xfb = ff_x + 2.3
    hb = top + 2.4
    order = [(2, 'X2', 'nX2'), (1, 'X1', 'nX1'), (0, 'X0', 'nX0')]
    for i, (bit, q, nq) in enumerate(order):
        xq, xnq = xfb + 0.5 * i, xfb + 0.5 * i + 0.25
        hq, hnq = hb + 0.5 * i, hb + 0.5 * i + 0.25
        feedback(ax, pla, ffs[bit], q, nq, xq, xnq, hq, hnq)
        tops[q], tops[nq] = hq, hnq
    pla.draw_buses(tops)

    # reloj y reset
    ff0 = ffs[0]
    x_ck, x_rs = ff_x - 0.35, ff_x - 0.7
    y_rs = ff0['CL'][1] - 0.75
    y_ck = y_rs - 0.45
    ck_pts = [ffs[b]['Ck'] for b in (2, 1, 0)]
    w(ax, [(x_ck, ck_pts[0][1]), (x_ck, y_ck)])
    for p in ck_pts:
        w(ax, [(x_ck, p[1]), p])
        jd(ax, x_ck, p[1])
    terminal_in(ax, x_ck - 1.3, y_ck, 'CLK')
    w(ax, [(x_ck - 1.3, y_ck), (x_ck, y_ck)])
    # FF2: CL = RSTN, PR = '1' ; FF1, FF0: PR = RSTN, CL = '1'
    taps = []
    p = ffs[2]['CL']; w(ax, [p, (p[0], p[1] - 0.3), (x_rs, p[1] - 0.3)]); taps.append(p[1] - 0.3)
    const_one(ax, *ffs[2]['PR'], 'up')
    for b in (1, 0):
        p = ffs[b]['PR']; w(ax, [p, (p[0], p[1] + 0.3), (x_rs, p[1] + 0.3)]); taps.append(p[1] + 0.3)
        const_one(ax, *ffs[b]['CL'], 'down')
    w(ax, [(x_rs, max(taps)), (x_rs, y_rs)])
    for t in taps[:-0] or taps:
        pass
    for t in sorted(taps)[:-1]:
        jd(ax, x_rs, t)
    terminal_in(ax, x_rs - 1.0, y_rs, 'RSTN')
    w(ax, [(x_rs - 1.0, y_rs), (x_rs, y_rs)])
    label(ax, pla.gate_x - 0.2, 0.5, 'ICN (siguiente estado)', size=7, weight='bold', ha='left')
    label(ax, ff_x - 0.2, ffs[2]['PR'][1] + 1.0, 'Registro de estados\n3 × Flip-flop D (Net)', size=7,
          weight='bold', ha='left')
    finish(fig, ax, -3.4, x_out + 1.4, y - 0.5, hb + 1.8, os.path.join(OUT, 'c1_esquema'))


# =====================================================================
def esquema_c2():
    fig, ax = new_fig(30, 32, scale=0.5)
    buses = ['nDIR', 'DIR', 'nX0', 'X0', 'nX1', 'X1', 'nX2', 'X2', 'nX3', 'X3']
    pla = PLA(ax, 0.0, buses)
    or_x = pla.gate_x + 2.3
    groups = [
        ('C3', [['DIR', 'X3', 'nX0'], ['nDIR', 'X3', 'X0'], ['DIR', 'X2', 'X1', 'X0'],
                ['nDIR', 'nX3', 'nX2', 'nX1', 'nX0']]),
        ('C2', [['DIR', 'X2', 'nX1'], ['nDIR', 'X2', 'X0'], ['X2', 'X1', 'nX0'], ['nDIR', 'X3', 'nX0'],
                ['DIR', 'nX2', 'X1', 'X0']]),
        ('C1', [['DIR', 'X1', 'nX0'], ['nDIR', 'X1', 'X0'], ('REF', 'A8'), ['DIR', 'nX3', 'nX1', 'X0'],
                ['nDIR', 'X2', 'nX1', 'nX0']]),
    ]
    y = 0.0
    C = {}
    c2_ids = {'C3': (['A1', 'A2', 'A3', 'A4'], 'OR1'), 'C2': (['A5', 'A6', 'A7', 'A8', 'A9'], 'OR2'),
              'C1': (['A10', 'A11', None, 'A12', 'A13'], 'OR3')}
    for nm, terms in groups:
        o, y = pla.group(y, terms, or_x, name=nm, ids=c2_ids[nm][0], or_id=c2_ids[nm][1])
        C[int(nm[1])] = o
        y -= 0.8
    # C0 = /X0, directamente del bus
    yc0 = C[1][1] - 3.6
    pla.tap('nX0', yc0, or_x + 1.0)
    label(ax, or_x + 0.6, yc0 + 0.18, 'C0', size=6, color=CODE)
    C[0] = (or_x + 1.0, yc0)
    label(ax, pla.gate_x - 0.2, 0.5, 'ICN: red de conteo Ck (BCD arriba/abajo)', size=7, weight='bold', ha='left')

    # ---------------- columna de selección: iXk = LV·Dk + /LV·Ck
    xs = or_x + 2.4
    vx = {n: xs + 0.38 * i for i, n in enumerate(['D3', 'D2', 'D1', 'D0', 'LV', 'nLV'])}
    sel_x = xs + 0.38 * 6 + 0.4
    sor_x = sel_x + 1.5
    ff_x = sor_x + 8.8
    vtop, vlow = {}, {}
    iX = {}
    for k in (3, 2, 1, 0):
        yk = C[k][1]
        pa, oa = gate(ax, 'AND', sel_x, yk + 0.5, 2)
        pb, ob = gate(ax, 'AND', sel_x, yk - 0.5, 2)
        for (px, py), n in ((pa[0], 'LV'), (pa[1], 'D%d' % k), (pb[0], 'nLV')):
            w(ax, [(vx[n], py), (px, py)]); jd(ax, vx[n], py)
            vtop[n] = max(vtop.get(n, -99), py)
        xc = xs - 0.45
        w(ax, [C[k], (xc, C[k][1]), (xc, pb[1][1]), pb[1]])
        po, oo = gate(ax, 'OR', sor_x, yk, 2)
        tag(ax, sel_x + 0.3, yk + 0.5, 'A%d' % (16 + 2 * k)); tag(ax, sel_x + 0.3, yk - 0.5, 'A%d' % (15 + 2 * k))
        tag(ax, sor_x + 0.42, yk, 'OR%d' % (5 + k))
        w(ax, [oa, (sor_x - 0.25, oa[1]), (sor_x - 0.25, po[0][1]), po[0]])
        w(ax, [ob, (sor_x - 0.25, ob[1]), (sor_x - 0.25, po[1][1]), po[1]])
        label(ax, oo[0] + 0.05, oo[1] + 0.18, 'iX%d' % k, size=6, color=CODE, ha='left')
        iX[k] = oo
    label(ax, sel_x - 0.6, C[3][1] + 1.6, 'Selección carga / conteo', size=7, weight='bold', ha='left')

    # ---------------- iX4 = DIR·iX3·iX0 + /DIR·NOR(iX3..iX0)
    y4 = C[0][1] - 3.4
    tx = {k: sor_x + 1.3 + 0.3 * i for i, k in enumerate((3, 2, 1, 0))}
    g4x = sor_x + 1.3 + 0.3 * 4 + 0.3
    pa, oa = gate(ax, 'AND', g4x, y4 + 0.75, 3)
    pn, on = gate(ax, 'NOR', g4x, y4 - 1.0, 4)
    pb, ob = gate(ax, 'AND', g4x + 1.9, y4 - 1.15, 2)
    po, o4 = gate(ax, 'OR', g4x + 3.5, y4, 2)
    tag(ax, g4x + 0.3, y4 + 0.75, 'A23'); tag(ax, g4x + 0.4, y4 - 1.0, 'NOR1')
    tag(ax, g4x + 2.2, y4 - 1.15, 'A24'); tag(ax, g4x + 3.92, y4, 'OR9')
    # derivaciones verticales desde las líneas iXk
    ylow = {}
    for k in (3, 2, 1, 0):
        dests = [pn[[3, 2, 1, 0].index(k)]]
        if k == 3:
            dests.append(pa[1])
        if k == 0:
            dests.append(pa[2])
        x = tx[k]
        jd(ax, x, iX[k][1])
        for d in dests:
            w(ax, [(x, d[1]), d]); jd(ax, x, d[1])
        w(ax, [(x, iX[k][1]), (x, min(d[1] for d in dests))])
    w(ax, [on, (on[0] + 0.12, on[1]), (on[0] + 0.12, pb[1][1]), pb[1]])
    w(ax, [oa, (g4x + 3.3, oa[1]), (g4x + 3.3, po[0][1]), po[0]])
    w(ax, [ob, (g4x + 3.3, ob[1]), (g4x + 3.3, po[1][1]), po[1]])
    label(ax, o4[0] + 0.05, o4[1] + 0.18, 'iX4', size=6, color=CODE, ha='left')
    label(ax, g4x - 0.3, y4 + 1.8, 'Bit de TC (iX4)', size=7, weight='bold', ha='left')

    # DIR y /DIR hacia el bloque iX4 (por debajo de todo)
    ybot = y4 - 6.6
    pla.tap('DIR', ybot, g4x - 0.35)
    pla.tap('nDIR', ybot - 0.3, g4x + 1.65)
    w(ax, [(g4x - 0.35, ybot), (g4x - 0.35, pa[0][1]), pa[0]])
    w(ax, [(g4x + 1.65, ybot - 0.3), (g4x + 1.65, pb[0][1]), pb[0]])

    # ---------------- entradas de carga y validación BCD
    yb = y4 + 0.2
    xt = xs - 6.4
    rows = {'D3': yb, 'D2': yb - 0.5, 'D1': yb - 1.0, 'D0': yb - 1.5, 'LOAD': yb - 2.0}
    for n, yy in rows.items():
        terminal_in(ax, xt, yy, n)
        if n != 'LOAD':
            w(ax, [(xt, yy), (vx[n], yy), (vx[n], vtop[n])])
    # VAL = NAND(D3, D2 + D1) ; LV = LOAD·VAL
    ytg = yb - 3.2
    po_, oo_ = gate(ax, 'OR', xt + 1.3, ytg, 2)
    pn_, on_ = gate(ax, 'NAND', xt + 2.6, ytg + 0.35, 2)
    pl_, ol_ = gate(ax, 'AND', xt + 3.9, ytg + 0.2, 2)
    tag(ax, xt + 1.72, ytg, 'OR4'); tag(ax, xt + 2.9, ytg + 0.35, 'NAND1'); tag(ax, xt + 4.2, ytg + 0.2, 'A14')
    for (x, n, dst) in ((xt + 0.35, 'D3', pn_[0]), (xt + 0.6, 'D2', po_[0]), (xt + 0.85, 'D1', po_[1])):
        jd(ax, x, rows[n])
        if n == 'D3':
            w(ax, [(x, rows[n]), (x, ytg + 1.0), (dst[0] - 0.12, ytg + 1.0), (dst[0] - 0.12, dst[1]), dst])
        else:
            w(ax, [(x, rows[n]), (x, dst[1]), dst])
    w(ax, [oo_, (oo_[0] + 0.05, oo_[1]), (oo_[0] + 0.05, pn_[1][1]), pn_[1]])
    xl = xt + 1.05
    jd(ax, xl, rows['LOAD'])
    w(ax, [(xt, rows['LOAD']), (xl, rows['LOAD']), (xl, ytg + 1.35), (pl_[0][0] - 0.15, ytg + 1.35),
           (pl_[0][0] - 0.15, pl_[0][1]), pl_[0]])
    w(ax, [on_, (on_[0] + 0.1, on_[1]), (on_[0] + 0.1, pl_[1][1]), pl_[1]])
    label(ax, on_[0] - 0.2, on_[1] + 0.3, 'VAL', size=6, color=CODE)
    ylv = ytg - 1.3
    w(ax, [ol_, (ol_[0] + 0.15, ol_[1]), (ol_[0] + 0.15, ylv), (vx['LV'], ylv), (vx['LV'], vtop['LV'])])
    jd(ax, ol_[0] + 0.15, ylv)
    pi_, oi_ = gate(ax, 'NOT', ol_[0] + 0.5, ylv - 0.6, 1)
    tag(ax, ol_[0] + 0.7, ylv - 1.0, 'NOT3')
    w(ax, [(ol_[0] + 0.15, ylv), (ol_[0] + 0.15, ylv - 0.6), pi_[0]])
    w(ax, [oi_, (vx['nLV'], ylv - 0.6), (vx['nLV'], vtop['nLV'])])
    label(ax, vx['LV'] + 0.05, vtop['LV'] + 0.3, 'LV', size=6, color=CODE)
    label(ax, vx['nLV'] + 0.12, vtop['nLV'] + 0.3, r'$\overline{\mathrm{LV}}$', size=6, color=CODE)
    for n in ('D3', 'D2', 'D1', 'D0'):
        label(ax, vx[n], vtop[n] + 0.3, n, size=5.5, color=CODE)
    label(ax, xt - 0.6, yb + 0.8, 'Carga paralela y validación BCD', size=7, weight='bold', ha='left')

    # ---------------- registro de estados (5 × D-PET)
    ffs = {}
    for k in (3, 2, 1, 0):
        ff = flipflop(ax, ff_x, iX[k][1] + 0.45, f'FF{k}', edge='pet')
        w(ax, [iX[k], ff['D']])
        ffs[k] = ff
    ff = flipflop(ax, ff_x, o4[1] + 0.45, 'FF4', edge='pet')
    w(ax, [o4, ff['D']])
    ffs[4] = ff

    # realimentación en escalera (sin cruces con las salidas)
    hb = 4.0
    tops = {}
    x_out_max = 0
    for i, k in enumerate((3, 2, 1, 0)):
        xq = ff_x + 2.2 + 1.7 * i
        xnq = xq + 0.25
        hq, hnq = hb + 0.5 * i, hb + 0.5 * i + 0.25
        feedback(ax, pla, ffs[k], 'X%d' % k, 'nX%d' % k, xq, xnq, hq, hnq)
        tops['X%d' % k], tops['nX%d' % k] = hq, hnq
        xo = xnq + 0.3
        jd(ax, xq, ffs[k]['Q'][1])
        w(ax, [(xq, ffs[k]['Q'][1]), (xo, ffs[k]['Q'][1])])
        terminal_out(ax, xo, ffs[k]['Q'][1], 'Q%d' % k)
        x_out_max = xo
    q4 = ffs[4]['Q']
    w(ax, [q4, (ff_x + 2.6, q4[1])])
    terminal_out(ax, ff_x + 2.6, q4[1], 'TC')
    label(ax, q4[0] + 0.25, q4[1] + 0.15, 'X4', size=6, color=CODE, ha='left')
    label(ax, ff_x + 2.3, q4[1] - 0.6, 'OCN: Q3..Q0 = X3..X0,  TC = X4', size=6.5, ha='left')
    tops['DIR'], tops['nDIR'] = 0.6, 0.6
    # DIR y /DIR desde su terminal y su inversor
    terminal_in(ax, -1.6, 1.3, 'DIR')
    w(ax, [(-1.6, 1.3), (pla.xb['DIR'], 1.3)])
    jd(ax, -1.25, 1.3)
    w(ax, [(-1.25, 1.3), (-1.25, 0.75), (-1.05, 0.75)])
    _, o = gate(ax, 'NOT', -1.05, 0.75, 1)
    tag(ax, -0.85, 0.33, 'NOT1')
    w(ax, [o, (pla.xb['nDIR'], 0.75)])
    tops['DIR'], tops['nDIR'] = 1.3, 0.75
    pla.draw_buses(tops)

    # reloj y reset: RST activo en alto -> /RST a CL (FF4, FF3, FF2) y PR (FF1, FF0)
    x_ck, x_rs = ff_x - 0.35, ff_x - 0.75
    y_rs = ffs[4]['CL'][1] - 0.8
    y_ck = y_rs - 0.5
    cks = [ffs[k]['Ck'] for k in (3, 2, 1, 0, 4)]
    w(ax, [(x_ck, cks[0][1]), (x_ck, y_ck)])
    for p in cks:
        w(ax, [(x_ck, p[1]), p]); jd(ax, x_ck, p[1])
    terminal_in(ax, x_ck - 2.6, y_ck, 'CLK')
    w(ax, [(x_ck - 2.6, y_ck), (x_ck, y_ck)])
    taps = []
    for k in (3, 2, 4):
        p = ffs[k]['CL']; w(ax, [p, (p[0], p[1] - 0.3), (x_rs, p[1] - 0.3)]); taps.append(p[1] - 0.3)
        const_one(ax, *ffs[k]['PR'], 'up')
    for k in (1, 0):
        p = ffs[k]['PR']; w(ax, [p, (p[0], p[1] + 0.3), (x_rs, p[1] + 0.3)]); taps.append(p[1] + 0.3)
        const_one(ax, *ffs[k]['CL'], 'down')
    w(ax, [(x_rs, max(taps)), (x_rs, y_rs)])
    for t in sorted(taps)[1:] + [min(taps)]:
        if t != max(taps):
            jd(ax, x_rs, t)
    pi, oi = gate(ax, 'NOT', x_rs - 1.0, y_rs, 1)
    tag(ax, x_rs - 0.8, y_rs - 0.42, 'NOT2')
    w(ax, [oi, (x_rs, y_rs)])
    terminal_in(ax, x_rs - 1.6, y_rs, 'RST')
    w(ax, [(x_rs - 1.6, y_rs), pi[0]])
    label(ax, x_rs - 0.2, y_rs + 0.3, r'$\overline{\mathrm{RST}}$', size=6, color=CODE, ha='right')
    label(ax, ff_x - 0.2, ffs[3]['PR'][1] + 1.0, 'Registro de estados\n5 × Flip-flop D (Pet)', size=7,
          weight='bold', ha='left')
    finish(fig, ax, -3.4, x_out_max + 1.4, ybot - 1.2, hb + 2.4, os.path.join(OUT, 'c2_esquema'))


if __name__ == '__main__':
    esquema_c1()
    esquema_c2()
