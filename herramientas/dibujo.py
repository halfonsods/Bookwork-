"""Primitivas de dibujo (matplotlib) con el estilo de los diagramas del libro / Deeds."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Rectangle, Circle, Ellipse, Arc, PathPatch
from matplotlib.path import Path
import numpy as np

WIRE = '#2e7d32'      # verde de las líneas de Deeds-FsM
CODE = '#1f4fbf'      # azul de los códigos de estado
BLACK = '#111111'
FILL = '#fffbe6'      # relleno amarillento de los componentes de Deeds-DcS
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['mathtext.fontset'] = 'dejavusans'
plt.rcParams['svg.fonttype'] = 'path'


def new_fig(w_units, h_units, scale=0.42):
    fig = plt.figure(figsize=(w_units * scale, h_units * scale))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_aspect('equal')
    ax.axis('off')
    return fig, ax


def finish(fig, ax, xmin, xmax, ymin, ymax, path_base):
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    fig.savefig(path_base + '.svg')
    fig.savefig(path_base + '.png', dpi=170)
    plt.close(fig)


# ------------------------------------------------------------------ cables
def wire(ax, pts, color=WIRE, arrow=False, lw=1.1, z=2):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=color, lw=lw, solid_capstyle='butt', zorder=z)
    if arrow:
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        d = np.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / d, (y1 - y0) / d
        L, W = 0.22, 0.09
        bx, by = x1 - ux * L, y1 - uy * L
        tri = [(x1, y1), (bx - uy * W, by + ux * W), (bx + uy * W, by - ux * W)]
        ax.add_patch(Polygon(tri, closed=True, color=color, zorder=z + 1, lw=0))


def dot(ax, x, y, color=WIRE, r=0.07):
    ax.add_patch(Circle((x, y), r, color=color, zorder=5))


import re
_NEG = [(re.compile(r'DIR\u0304'), 'DIR'), (re.compile(r'EN\u0304'), 'EN'), (re.compile(r'L\u0304V'), 'LV'),
        (re.compile(r'([XDQ])\u0304(\d)'), None)]


def bar(s):
    """Convierte la notación 'X̄0', 'DIR̄', 'EN̄' en una barra de negación completa (mathtext)."""
    if '\u0304' not in s:
        return s
    for rx, word in _NEG:
        if word:
            s = rx.sub(r'$\\overline{\\mathrm{%s}}$' % word, s)
        else:
            s = rx.sub(lambda m: r'$\overline{\mathrm{%s%s}}$' % (m.group(1), m.group(2)), s)
    return s.replace('$$', '')


def label(ax, x, y, s, size=7, color=BLACK, ha='center', va='center', **kw):
    s = bar(s)
    if '$' in s:
        kw.pop('family', None)
    ax.text(x, y, s, fontsize=size, color=color, ha=ha, va=va, zorder=6, **kw)


# ------------------------------------------------------------------ ASM
def state_box(ax, cx, ytop, name, outputs='', code='', reset=False, w=2.0, h=0.9, size=7):
    """Rectángulo de estado: salidas activas dentro, nombre en la etiqueta a la derecha,
    código encima a la derecha y rombo de reset arriba a la izquierda (como en el libro)."""
    x0 = cx - w / 2
    ax.add_patch(Rectangle((x0, ytop - h), w, h, fill=True, fc='white', ec=BLACK, lw=1.2, zorder=4))
    tag_w = 0.62
    ax.add_patch(FancyBboxPatch((x0 + w - tag_w - 0.06, ytop - h + 0.12), tag_w, h - 0.24,
                                boxstyle='round,pad=0,rounding_size=0.12', fc='white', ec=CODE,
                                lw=0.9, zorder=5))
    label(ax, x0 + w - tag_w / 2 - 0.06, ytop - h / 2, name, size=size - 0.5, color=CODE)
    if outputs:
        label(ax, x0 + 0.1, ytop - 0.2, outputs, size=size - 0.5, ha='left', va='top')
    if code:
        label(ax, x0 + w, ytop + 0.05, code, size=size - 1, color=CODE, ha='right', va='bottom',
              family='DejaVu Sans Mono')
    if reset:
        d = 0.13
        ax.add_patch(Polygon([(x0 + 0.08, ytop + 0.12 + d), (x0 + 0.08 + d, ytop + 0.12),
                              (x0 + 0.08, ytop + 0.12 - d), (x0 + 0.08 - d, ytop + 0.12)],
                             closed=True, color=BLACK, zorder=6))
    return (cx, ytop), (cx, ytop - h)


def decision(ax, cx, cy, text, hw=0.8, hh=0.5, size=6.5):
    """Bloque de decisión (rombo). Devuelve vértices: top, bottom, left, right."""
    ax.add_patch(Polygon([(cx, cy + hh), (cx + hw, cy), (cx, cy - hh), (cx - hw, cy)], closed=True,
                         fc='white', ec=BLACK, lw=1.1, zorder=4))
    label(ax, cx, cy, text, size=size)
    return dict(top=(cx, cy + hh), bottom=(cx, cy - hh), left=(cx - hw, cy), right=(cx + hw, cy))


def exit_label(ax, pt, s, side):
    x, y = pt
    off = {'bottom': (0.13, -0.17), 'left': (-0.12, 0.14), 'right': (0.12, 0.14)}[side]
    label(ax, x + off[0], y + off[1], s, size=6, color=BLACK)


def cond_box(ax, cx, cy, text, w=1.0, h=0.42, size=6.5):
    """Salida condicional (Mealy): rectángulo de esquinas redondeadas."""
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                                boxstyle='round,pad=0,rounding_size=0.2', fc='white', ec=BLACK,
                                lw=1.1, zorder=4))
    label(ax, cx, cy, text, size=size)


def connector(ax, cx, cy, text, r=0.24, size=6.5):
    ax.add_patch(Circle((cx, cy), r, fc='white', ec=BLACK, lw=1.1, zorder=4))
    label(ax, cx, cy, text, size=size)


# ------------------------------------------------------------------ puertas lógicas
def _bubble(ax, x, y, r=0.07):
    ax.add_patch(Circle((x + r, y), r, fc='white', ec=BLACK, lw=1.0, zorder=5))
    return x + 2 * r


def gate(ax, kind, x, yc, n, pitch=0.3, size=5.5):
    """Dibuja una puerta con n entradas. x = borde izquierdo. Devuelve (pines_entrada, pin_salida)."""
    h = max(0.6, (n - 1) * pitch + 0.3)
    y0, y1 = yc - h / 2, yc + h / 2
    pins = [(x, y1 - 0.15 - i * pitch) for i in range(n)]
    if n == 1:
        pins = [(x, yc)]
    neg = kind in ('NAND', 'NOR')
    base = kind.replace('N', '', 1) if neg else kind
    if base == 'AND':
        L = 0.45
        verts = [(x, y0), (x + L, y0)]
        t = np.linspace(-np.pi / 2, np.pi / 2, 30)
        verts += [(x + L + (h / 2) * np.cos(a), yc + (h / 2) * np.sin(a)) for a in t]
        verts += [(x, y1)]
        ax.add_patch(Polygon(verts, closed=True, fc=FILL, ec=BLACK, lw=1.0, zorder=4))
        xo = x + L + h / 2
    elif base == 'OR':
        L = 0.35 + h * 0.45
        t = np.linspace(0, 1, 30)
        back = [(x + 0.18 * np.sin(np.pi * s), y1 - s * h) for s in t]
        lower = [(x + s * L, y0 + 0 * s + (s ** 2) * (h / 2) * 0.0) for s in t]
        # curvas superior e inferior hacia la punta
        tip = (x + L + 0.25, yc)
        top = [((1 - s) ** 2 * x + 2 * (1 - s) * s * (x + L * 0.8) + s ** 2 * tip[0],
                (1 - s) ** 2 * y1 + 2 * (1 - s) * s * y1 + s ** 2 * tip[1]) for s in t]
        bot = [((1 - s) ** 2 * tip[0] + 2 * (1 - s) * s * (x + L * 0.8) + s ** 2 * x,
                (1 - s) ** 2 * tip[1] + 2 * (1 - s) * s * y0 + s ** 2 * y0) for s in t]
        verts = top + bot + [(p[0], p[1]) for p in reversed(back)][1:]
        ax.add_patch(Polygon(verts, closed=True, fc=FILL, ec=BLACK, lw=1.0, zorder=4))
        xo = tip[0]
        # las entradas llegan hasta la curva trasera
        pins_draw = []
        for (px, py) in pins:
            s = (y1 - py) / h
            pins_draw.append((px, py, x + 0.18 * np.sin(np.pi * s)))
        for px, py, xb in pins_draw:
            ax.plot([px, xb], [py, py], color=BLACK, lw=1.0, zorder=3)
    elif base == 'NOT':
        h = 0.5
        ax.add_patch(Polygon([(x, yc + h / 2), (x, yc - h / 2), (x + 0.5, yc)], closed=True,
                             fc=FILL, ec=BLACK, lw=1.0, zorder=4))
        xo = x + 0.5
        neg = True
        pins = [(x, yc)]
    if neg:
        xo = _bubble(ax, xo, yc)
    return pins, (xo, yc)


def terminal_in(ax, x, y, name, size=6.5):
    """Terminal de entrada (como el componente Input de Deeds). (x,y) = punto de conexión."""
    w, h = 0.42, 0.26
    ax.add_patch(Polygon([(x - w, y + h / 2), (x - 0.12, y + h / 2), (x, y), (x - 0.12, y - h / 2),
                          (x - w, y - h / 2)], closed=True, fc='white', ec=BLACK, lw=0.9, zorder=4))
    label(ax, x - w - 0.08, y, name, size=size, ha='right')


def terminal_out(ax, x, y, name, size=6.5):
    w, h = 0.42, 0.26
    ax.add_patch(Polygon([(x, y + h / 2), (x + w - 0.12, y + h / 2), (x + w, y), (x + w - 0.12, y - h / 2),
                          (x, y - h / 2)], closed=True, fc='white', ec=BLACK, lw=0.9, zorder=4))
    label(ax, x + w + 0.08, y, name, size=size, ha='left')


def const_one(ax, x, y, side='up'):
    """Constante '1' conectada a un pin PR/CL no usado."""
    if side == 'up':
        wire(ax, [(x, y), (x, y + 0.35)], color=BLACK, lw=0.9)
        label(ax, x, y + 0.5, "'1'", size=5.5)
    else:
        wire(ax, [(x, y), (x, y - 0.35)], color=BLACK, lw=0.9)
        label(ax, x, y - 0.5, "'1'", size=5.5)


def flipflop(ax, x, ytop, name, edge='pet', size=6):
    """Flip-flop D de Deeds (D, Ck, PR y CL activos en bajo, Q, /Q). x,ytop: esquina superior izquierda.
    Devuelve dict de pines."""
    w, h = 1.6, 1.7
    ax.add_patch(Rectangle((x, ytop - h), w, h, fc=FILL, ec=BLACK, lw=1.1, zorder=4))
    yD, yCk = ytop - 0.45, ytop - 1.0
    label(ax, x + 0.12, yD, 'D', size=size, ha='left')
    # entrada de reloj con triángulo (y burbuja si es por flanco descendente)
    ax.plot([x, x + 0.18, x], [yCk + 0.13, yCk, yCk - 0.13], color=BLACK, lw=0.9, zorder=5)
    label(ax, x + 0.24, yCk, 'Ck', size=size, ha='left')
    xck = x
    if edge == 'net':
        ax.add_patch(Circle((x - 0.08, yCk), 0.08, fc='white', ec=BLACK, lw=0.9, zorder=5))
        xck = x - 0.16
    label(ax, x + w - 0.12, yD, 'Q', size=size, ha='right')
    label(ax, x + w - 0.12, ytop - h + 0.45, r'$\overline{\mathrm{Q}}$', size=size, ha='right')
    xm = x + w / 2
    label(ax, xm, ytop - 0.17, 'PR', size=size - 1)
    label(ax, xm, ytop - h + 0.17, 'CL', size=size - 1)
    ax.add_patch(Circle((xm, ytop + 0.08), 0.08, fc='white', ec=BLACK, lw=0.9, zorder=5))
    ax.add_patch(Circle((xm, ytop - h - 0.08), 0.08, fc='white', ec=BLACK, lw=0.9, zorder=5))
    ax.add_patch(Circle((x + w + 0.08, ytop - h + 0.45), 0.08, fc='white', ec=BLACK, lw=0.9, zorder=5))
    label(ax, xm, ytop - h / 2 - 0.05, name, size=size - 0.5, color=CODE)
    return dict(D=(x, yD), Ck=(xck, yCk), PR=(xm, ytop + 0.16), CL=(xm, ytop - h - 0.16),
                Q=(x + w, yD), nQ=(x + w + 0.16, ytop - h + 0.45), w=w, h=h)
