"""Diagramas ASM de los dos contadores, dibujados con la notación del libro (cap. 7.2)."""
import os
from dibujo import *

OUT = os.path.join(os.path.dirname(__file__), '..', 'figuras')
os.makedirs(OUT, exist_ok=True)


class Router:
    """Recoge los caminos hacia los estados y les asigna carriles horizontales por encima de la fila
    de estados. Los caminos cortos van abajo y los largos arriba, de modo que un carril que pasa por
    encima de un estado intermedio nunca cruza su línea de entrada."""

    def __init__(self, base=0.55, step=0.26):
        self.base, self.step, self.routes = base, step, []

    def add(self, src, side_x, tgt_x, cond=None, cond_y=None):
        self.routes.append(dict(src=src, sx=side_x, tx=tgt_x, cond=cond, cy=cond_y))

    def draw(self, ax, ytop=0.0):
        used, stub_h = [], {}
        for r in sorted(self.routes, key=lambda r: abs(r['sx'] - r['tx'])):
            a, b = min(r['sx'], r['tx']) - 0.05, max(r['sx'], r['tx']) + 0.05
            floor = max([h for x, h in ((x, max(hs)) for x, hs in stub_h.items()) if a < x < b and x != r['tx']]
                        + [-1])
            k = 0
            while True:
                h = self.base + k * self.step
                if h > floor and not any(kk == k and not (b < u0 or a > u1) for kk, u0, u1 in used):
                    break
                k += 1
            used.append((k, a, b))
            r['h'] = h
            stub_h.setdefault(r['tx'], []).append(h)
        for r in self.routes:
            (x0, y0), sx, tx, h = r['src'], r['sx'], r['tx'], r['h']
            if r['cond']:
                cy = r['cy']
                wire(ax, [(x0, y0), (sx, y0), (sx, cy - 0.21)])
                cond_box(ax, sx, cy, r['cond'], w=0.75)
                wire(ax, [(sx, cy + 0.21), (sx, h), (tx, h)])
            else:
                wire(ax, [(x0, y0), (sx, y0), (sx, h), (tx, h)])
        for x, hs in stub_h.items():
            top = max(hs)
            wire(ax, [(x, top), (x, ytop)], arrow=True)
            for h in hs:
                if h != top:
                    dot(ax, x, h)
        self.top = max(r['h'] for r in self.routes)


# =====================================================================
def asm_contador1():
    order = ['P1', 'E1', 'S3', 'S2', 'S6', 'S4', 'E7', 'P7']
    info = {'P1': ('000', 'Q0'), 'E1': ('001', 'Q0'), 'S3': ('011', 'Q1 Q0'), 'S2': ('010', 'Q1'),
            'S6': ('110', 'Q2 Q1'), 'S4': ('100', 'Q2'), 'E7': ('111', 'Q2 Q1 Q0'),
            'P7': ('101', 'Q2 Q1 Q0')}
    up = {'P1': 'S3', 'E1': 'S3', 'S3': 'S2', 'S2': 'S6', 'S6': 'S4', 'S4': 'E7', 'E7': 'P7', 'P7': 'P7'}
    dn = {'P1': 'P1', 'E1': 'P1', 'S3': 'E1', 'S2': 'S3', 'S6': 'S2', 'S4': 'S6', 'E7': 'S4', 'P7': 'S4'}
    W = 4.0
    X = {s: i * W for i, s in enumerate(order)}
    fig, ax = new_fig(len(order) * W + 1, 9.5)
    rt = Router()
    for s in order:
        x = X[s]
        code, outs = info[s]
        _, bot = state_box(ax, x, 0, s, outs, code, reset=(s == 'S3'), w=2.1)
        en = decision(ax, x, -1.9, 'EN')
        wire(ax, [bot, en['top']], arrow=True)
        dr = decision(ax, x, -3.5, 'DIR')
        wire(ax, [en['bottom'], dr['top']], arrow=True)
        exit_label(ax, en['bottom'], '1', 'bottom')
        exit_label(ax, en['left'], '0', 'left')
        exit_label(ax, dr['left'], '0', 'left')
        exit_label(ax, dr['right'], '1', 'right')
        # EN = 0: permanece en el estado
        rt.add(en['left'], x - 1.3, x)
        # DIR = 1 (avance) por la derecha, DIR = 0 (retroceso) por la izquierda
        c_up = 'TC' if s == 'E7' else None
        c_dn = 'TC' if s == 'E1' else None
        rt.add(dr['right'], x + 1.55, X[up[s]], cond=c_up, cond_y=-2.6)
        rt.add(dr['left'], x - 1.7, X[dn[s]], cond=c_dn, cond_y=-2.6)
    rt.draw(ax)
    label(ax, -1.9, -5.0, 'Modelo de Mealy · entradas EN, DIR · salidas Q2 Q1 Q0, TC (condicional)  ·  '
          '◆ = estado de reset', size=6.5, ha='left')
    finish(fig, ax, -2.2, X['P7'] + 2.2, -5.4, rt.top + 0.4,
           os.path.join(OUT, 'c1_asm'))


# =====================================================================
def asm_contador2():
    order = ['S0', 'S0T', 'S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9T', 'S9']
    val = {'S0': 0, 'S0T': 0, 'S9': 9, 'S9T': 9}
    for k in range(1, 9):
        val['S%d' % k] = k
    tcb = {s: (1 if s.endswith('T') else 0) for s in order}

    def outs(s):
        v = val[s]
        o = [f'Q{b}' for b in (3, 2, 1, 0) if (v >> b) & 1]
        if tcb[s]:
            o.append('TC')
        return ' '.join(o)

    def nxt(s, d):
        v = val[s]
        n = (v + 1) % 10 if d else (v - 1) % 10
        if n in (0, 9):
            t = (d == 1 and n == 9) or (d == 0 and n == 0)
            return 'S%d%s' % (n, 'T' if t else '')
        return 'S%d' % n

    W = 3.7
    X = {s: i * W for i, s in enumerate(order)}
    fig, ax = new_fig(len(order) * W + 1, 11)
    rt = Router()
    for s in order:
        x = X[s]
        code = f"{tcb[s]} {val[s]:04b}"
        _, bot = state_box(ax, x, 0, s, outs(s), code, reset=(s == 'S3'), w=2.0)
        ld = decision(ax, x, -1.9, 'LOAD', hw=0.78)
        wire(ax, [bot, ld['top']], arrow=True)
        vl = decision(ax, x, -3.35, 'VAL', hw=0.7, hh=0.45)
        wire(ax, [ld['bottom'], vl['top']], arrow=True)
        exit_label(ax, ld['bottom'], '1', 'bottom')
        exit_label(ax, ld['left'], '0', 'left')
        exit_label(ax, vl['bottom'], '0', 'bottom')
        exit_label(ax, vl['right'], '1', 'right')
        connector(ax, x + 1.2, -3.35, 'A', r=0.22)
        wire(ax, [vl['right'], (x + 0.98, -3.35)], arrow=True)
        dr = decision(ax, x, -5.0, 'DIR', hw=0.7, hh=0.45)
        # LOAD = 0 y VAL = 0 confluyen en la decisión DIR
        wire(ax, [ld['left'], (x - 1.05, -1.9), (x - 1.05, -4.2), (x, -4.2)])
        dot(ax, x, -4.2)
        wire(ax, [vl['bottom'], (x, -4.2), dr['top']], arrow=True)
        exit_label(ax, dr['left'], '0', 'left')
        exit_label(ax, dr['right'], '1', 'right')
        rt.add(dr['right'], x + 1.5, X[nxt(s, 1)])
        rt.add(dr['left'], x - 1.5, X[nxt(s, 0)])
    rt.draw(ax)
    label(ax, -1.9, -6.0, 'Modelo de Moore · VAL = D̄3 + D̄2·D̄1 (dato BCD válido) · '
          'A = árbol de carga (figura inferior) · ◆ = estado de reset', size=6.5, ha='left')
    finish(fig, ax, -2.1, X['S9'] + 2.1, -6.4, rt.top + 0.4, os.path.join(OUT, 'c2_asm'))


def arbol_carga():
    """Árbol de decisión del conector A: elige el estado cuyo valor es D3..D0."""
    fig, ax = new_fig(17, 9)

    def st(x, y, s):  # destino: rectángulo de estado reducido
        ax.add_patch(Rectangle((x - 0.45, y - 0.5), 0.9, 0.5, fc='white', ec=CODE, lw=1.0, zorder=4))
        label(ax, x, y - 0.25, s, size=6.5, color=CODE)

    def link(p, q, lab, side):
        if side == 'bottom':
            wire(ax, [p, q], arrow=True)
        else:
            wire(ax, [p, (q[0], p[1]), q], arrow=True)
        exit_label(ax, p, lab, side)

    connector(ax, 9.0, 8.3, 'A')
    d3 = decision(ax, 9.0, 7.2, 'D3')
    wire(ax, [(9.0, 8.06), d3['top']], arrow=True)
    # rama D3 = 1 (solo 8 o 9 válidos)
    d0a = decision(ax, 13.6, 5.8, 'D0')
    link(d3['right'], d0a['top'], '1', 'right')
    link(d0a['left'], (12.2, 4.6), '0', 'left'); st(12.2, 4.6, 'S8')
    dra = decision(ax, 15.2, 4.4, 'DIR')
    link(d0a['right'], dra['top'], '1', 'right')
    link(dra['left'], (14.2, 3.2), '0', 'left'); st(14.2, 3.2, 'S9')
    link(dra['right'], (16.2, 3.2), '1', 'right'); st(16.2, 3.2, 'S9T')
    # rama D3 = 0
    d2 = decision(ax, 5.2, 5.8, 'D2')
    link(d3['left'], d2['top'], '0', 'left')
    d1a = decision(ax, 2.4, 4.4, 'D1')
    d1b = decision(ax, 8.0, 4.4, 'D1')
    link(d2['left'], d1a['top'], '0', 'left')
    link(d2['right'], d1b['top'], '1', 'right')
    leaves = [(d1a, 'left', '0', 1.0, ('S0T/S0', 'S1')), (d1a, 'right', '1', 3.8, ('S2', 'S3')),
              (d1b, 'left', '0', 6.6, ('S4', 'S5')), (d1b, 'right', '1', 9.4, ('S6', 'S7'))]
    for dd, side, lab, xx, (a, b) in leaves:
        z = decision(ax, xx, 3.0, 'D0', hw=0.6, hh=0.4)
        link(dd[side], z['top'], lab, side)
        if a == 'S0T/S0':
            dz = decision(ax, 0.2, 1.3, 'DIR', hw=0.6, hh=0.4)
            link(z['left'], dz['top'], '0', 'left')
            link(dz['left'], (-0.6, 0.3), '0', 'left'); st(-0.6, 0.3, 'S0T')
            link(dz['right'], (1.0, 0.3), '1', 'right'); st(1.0, 0.3, 'S0')
        else:
            link(z['left'], (xx - 0.7, 1.9), '0', 'left'); st(xx - 0.7, 1.9, a)
        link(z['right'], (xx + 0.7, 1.9), '1', 'right'); st(xx + 0.7, 1.9, b)
    label(ax, 11.6, 1.1, 'Con VAL = 1 y D3 = 1 el dato solo puede ser\n1000 (8) o 1001 (9): basta mirar D0.\n'
          'Con D = 0 o D = 9, DIR decide si se entra\nen el estado con TC (S0T, S9T).', size=6.5, ha='left')
    finish(fig, ax, -1.4, 17.2, -0.5, 8.7, os.path.join(OUT, 'c2_arbol_carga'))


if __name__ == '__main__':
    asm_contador1()
    asm_contador2()
    arbol_carga()
