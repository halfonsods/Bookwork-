"""Figuras de la guía de montaje en Deeds: plantillas de bloque ASM por estado."""
import os
from dibujo import *

OUT = os.path.join(os.path.dirname(__file__), '..', 'figuras')


def target(ax, x, y, s, w=1.7):
    ax.add_patch(Rectangle((x - w / 2, y - 0.5), w, 0.5, fc='white', ec=CODE, lw=1.0, zorder=4))
    label(ax, x, y - 0.25, s, size=6.3, color=CODE)


def arrow_to(ax, p, q, lab=None, side=None):
    if side in ('left', 'right'):
        wire(ax, [p, (q[0], p[1]), q], arrow=True)
    else:
        wire(ax, [p, q], arrow=True)
    if lab:
        exit_label(ax, p, lab, side or 'bottom')


def bloque_c1(ax, x, name, outs, code, up, dn, tc_up=False, tc_dn=False):
    _, bot = state_box(ax, x, 0, name, outs, code, w=2.1)
    en = decision(ax, x, -1.6, 'EN')
    wire(ax, [bot, en['top']], arrow=True)
    exit_label(ax, en['left'], '0', 'left')
    wire(ax, [en['left'], (x - 1.4, -1.6), (x - 1.4, 0.45), (x, 0.45), (x, 0)], arrow=True)
    dr = decision(ax, x, -3.1, 'DIR')
    wire(ax, [en['bottom'], dr['top']], arrow=True)
    exit_label(ax, en['bottom'], '1', 'bottom')
    for side, sgn, tgt, tc, lab in (('right', 1, up, tc_up, '1'), ('left', -1, dn, tc_dn, '0')):
        px, py = dr[side]
        xx = x + sgn * 1.25
        exit_label(ax, dr[side], lab, side)
        if tc:
            wire(ax, [(px, py), (xx, py), (xx, -3.75)], arrow=True)
            cond_box(ax, xx, -3.97, 'TC', w=0.8)
            wire(ax, [(xx, -4.19), (xx, -4.65)], arrow=True)
        else:
            wire(ax, [(px, py), (xx, py), (xx, -4.65)], arrow=True)
        target(ax, xx, -4.65, tgt, w=1.15)


def plantillas_c1():
    fig, ax = new_fig(17, 6.6)
    bloque_c1(ax, 0, 'Sx', 'salidas', 'código', 'siguiente', 'anterior')
    bloque_c1(ax, 5.8, 'E7', 'Q2 Q1 Q0', '111', 'P7', 'S4', tc_up=True)
    bloque_c1(ax, 11.6, 'E1', 'Q0', '001', 'S3', 'P1', tc_dn=True)
    for x, t in ((0, 'Bloque genérico (S3, S2, S6, S4, P7, P1)'), (5.8, 'Estado E7: TC en la rama DIR = 1'),
                 (11.6, 'Estado E1: TC en la rama DIR = 0')):
        label(ax, x, 1.2, t, size=7, weight='bold')
    finish(fig, ax, -2.0, 13.6, -5.5, 1.6, os.path.join(OUT, 'g1_plantillas'))


def plantilla_c2():
    """Bloque de un estado del contador 2 con decisiones de UNA sola variable (como exige Deeds-FsM)."""
    fig, ax = new_fig(12, 11)
    x = 3.0
    _, bot = state_box(ax, x, 0, 'Sx', 'salidas', 'código', w=2.1)
    ld = decision(ax, x, -1.5, 'LOAD')
    wire(ax, [bot, ld['top']], arrow=True)
    d3 = decision(ax, x + 2.2, -2.9, 'D3')
    arrow_to(ax, ld['right'], d3['top'], '1', 'right')
    connector(ax, x + 4.2, -2.9, 'T0', r=0.3)
    wire(ax, [d3['right'], (x + 3.9, -2.9)], arrow=True)
    exit_label(ax, d3['right'], '0', 'right')
    d2 = decision(ax, x + 2.2, -4.4, 'D2')
    arrow_to(ax, d3['bottom'], d2['top'], '1', 'bottom')
    d1 = decision(ax, x + 2.2, -5.9, 'D1')
    arrow_to(ax, d2['bottom'], d1['top'], '0', 'bottom')
    connector(ax, x + 2.2, -7.3, 'T8', r=0.3)
    arrow_to(ax, d1['bottom'], (x + 2.2, -7.0), '0', 'bottom')
    # caminos de "carga inválida" (D3 = 1 y (D2 = 1 o D1 = 1)) -> conteo
    yj = -6.9
    wire(ax, [d2['left'], (x + 0.8, -4.4), (x + 0.8, yj)])
    exit_label(ax, d2['left'], '1', 'left')
    wire(ax, [d1['left'], (x + 0.8, -5.9)])
    exit_label(ax, d1['left'], '1', 'left')
    dot(ax, x + 0.8, -5.9)
    wire(ax, [ld['left'], (x - 1.0, -1.5), (x - 1.0, yj), (x + 0.8, yj)])
    exit_label(ax, ld['left'], '0', 'left')
    dot(ax, x, yj)
    dr = decision(ax, x, -8.0, 'DIR')
    wire(ax, [(x, yj), dr['top']], arrow=True)
    exit_label(ax, dr['left'], '0', 'left')
    exit_label(ax, dr['right'], '1', 'right')
    wire(ax, [dr['left'], (x - 1.4, -8.0), (x - 1.4, -8.8)], arrow=True)
    target(ax, x - 1.4, -8.8, 'anterior (bajar)', w=2.0)
    wire(ax, [dr['right'], (x + 1.4, -8.0), (x + 1.4, -8.8)], arrow=True)
    target(ax, x + 1.4, -8.8, 'siguiente (subir)', w=2.0)
    label(ax, 4.6, 1.1, 'Bloque de cada estado del contador 2 (decisiones de una sola entrada)', size=7.5,
          weight='bold')
    label(ax, x + 3.0, -5.3, 'D3 = 1 con D2 = 1 o D1 = 1:\ndato 10..15 (no BCD) →\nse ignora la carga\ny se cuenta',
          size=6.3, ha='left')
    finish(fig, ax, -1.6, 10.8, -9.6, 1.5, os.path.join(OUT, 'g2_plantilla'))


def subarboles_c2():
    fig, ax = new_fig(17, 7.5)

    def link(p, q, lab, side):
        arrow_to(ax, p, q, lab, side)

    # T0: D3 = 0 -> valores 0..7
    connector(ax, 5.0, 6.3, 'T0', r=0.3)
    d2 = decision(ax, 5.0, 5.2, 'D2')
    wire(ax, [(5.0, 6.0), d2['top']], arrow=True)
    d1a = decision(ax, 2.4, 3.9, 'D1')
    d1b = decision(ax, 7.6, 3.9, 'D1')
    link(d2['left'], d1a['top'], '0', 'left')
    link(d2['right'], d1b['top'], '1', 'right')
    leaves = [(d1a, 'left', '0', 1.2, ('*', 'S1')), (d1a, 'right', '1', 3.6, ('S2', 'S3')),
              (d1b, 'left', '0', 6.4, ('S4', 'S5')), (d1b, 'right', '1', 8.8, ('S6', 'S7'))]
    for dd, side, lab, xx, (a, b) in leaves:
        z = decision(ax, xx, 2.6, 'D0', hw=0.6, hh=0.4)
        link(dd[side], z['top'], lab, side)
        if a == '*':
            dz = decision(ax, 0.5, 1.1, 'DIR', hw=0.6, hh=0.4)
            link(z['left'], dz['top'], '0', 'left')
            link(dz['left'], (-0.3, 0.1), '0', 'left'); target(ax, -0.3, 0.1, 'S0T', w=0.8)
            link(dz['right'], (1.3, 0.1), '1', 'right'); target(ax, 1.3, 0.1, 'S0', w=0.8)
        else:
            link(z['left'], (xx - 0.6, 1.5), '0', 'left'); target(ax, xx - 0.6, 1.5, a, w=0.8)
        link(z['right'], (xx + 0.6, 1.5), '1', 'right'); target(ax, xx + 0.6, 1.5, b, w=0.8)
    label(ax, 5.0, 7.1, 'Subárbol T0 (D3 = 0: carga de 0 a 7)', size=7.5, weight='bold')
    # T8: D3 = 1, D2 = 0, D1 = 0 -> 8 o 9
    connector(ax, 13.5, 6.3, 'T8', r=0.3)
    d0 = decision(ax, 13.5, 5.2, 'D0')
    wire(ax, [(13.5, 6.0), d0['top']], arrow=True)
    link(d0['left'], (12.3, 4.0), '0', 'left'); target(ax, 12.3, 4.0, 'S8', w=0.8)
    dr = decision(ax, 14.7, 3.9, 'DIR')
    link(d0['right'], dr['top'], '1', 'right')
    link(dr['left'], (13.8, 2.6), '0', 'left'); target(ax, 13.8, 2.6, 'S9', w=0.8)
    link(dr['right'], (15.6, 2.6), '1', 'right'); target(ax, 15.6, 2.6, 'S9T', w=0.8)
    label(ax, 13.8, 7.1, 'Subárbol T8 (dato 1000 o 1001)', size=7.5, weight='bold')
    finish(fig, ax, -1.0, 16.6, -0.6, 7.5, os.path.join(OUT, 'g2_subarboles'))


if __name__ == '__main__':
    plantillas_c1()
    plantilla_c2()
    subarboles_c2()
