"""Genera el documento PDF con el proceso de diseño completo de los dos contadores.

Uso (desde la carpeta herramientas/):
    python3 asm.py && python3 mapas.py && python3 esquemas.py && python3 tiempos.py
    python3 generar_pdf.py
"""
import os
import re
import datetime
import matplotlib
from reportlab.lib.pagesizes import A4, A3, landscape
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, NextPageTemplate, KeepTogether, CondPageBreak)
from svglib.svglib import svg2rlg

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, '..', 'figuras')
OUTPDF = os.path.join(HERE, '..', 'Diseno_contadores_FSM.pdf')

fd = os.path.join(os.path.dirname(matplotlib.__file__), 'mpl-data', 'fonts', 'ttf')
pdfmetrics.registerFont(TTFont('DV', os.path.join(fd, 'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('DVB', os.path.join(fd, 'DejaVuSans-Bold.ttf')))
pdfmetrics.registerFont(TTFont('DVI', os.path.join(fd, 'DejaVuSans-Oblique.ttf')))
pdfmetrics.registerFont(TTFont('DVM', os.path.join(fd, 'DejaVuSansMono.ttf')))
pdfmetrics.registerFontFamily('DV', normal='DV', bold='DVB', italic='DVI', boldItalic='DVB')

BLUE = colors.HexColor('#1f4fbf')
GREEN = colors.HexColor('#2e7d32')
LIGHT = colors.HexColor('#eef3fb')

sty = {
    'title': ParagraphStyle('title', fontName='DVB', fontSize=20, leading=26, alignment=TA_CENTER,
                            textColor=BLUE, spaceAfter=10),
    'sub': ParagraphStyle('sub', fontName='DV', fontSize=11, leading=15, alignment=TA_CENTER),
    'h1': ParagraphStyle('h1', fontName='DVB', fontSize=15, leading=19, textColor=BLUE, spaceBefore=6,
                         spaceAfter=8),
    'h2': ParagraphStyle('h2', fontName='DVB', fontSize=11.5, leading=15, textColor=BLUE, spaceBefore=10,
                         spaceAfter=5),
    'p': ParagraphStyle('p', fontName='DV', fontSize=9.2, leading=13, alignment=TA_JUSTIFY, spaceAfter=5),
    'li': ParagraphStyle('li', fontName='DV', fontSize=9.2, leading=13, leftIndent=14, bulletIndent=4,
                         spaceAfter=2),
    'eq': ParagraphStyle('eq', fontName='DV', fontSize=9.8, leading=15, leftIndent=24, spaceAfter=2),
    'cap': ParagraphStyle('cap', fontName='DVI', fontSize=8, leading=10, alignment=TA_CENTER,
                          textColor=colors.HexColor('#444444'), spaceBefore=3, spaceAfter=8),
    'cell': ParagraphStyle('cell', fontName='DV', fontSize=7.6, leading=9.5),
    'cellh': ParagraphStyle('cellh', fontName='DVB', fontSize=7.6, leading=9.5, textColor=colors.white),
}


def neg(s):
    """'~X0' -> X0 con barra encima (combinando U+0304 en cada carácter)."""
    return re.sub(r'~([A-Za-z]+\d*)', lambda m: ''.join(c + '\u0304' for c in m.group(1)), s)


def P(t, st='p'):
    return Paragraph(neg(t), sty[st])


def LI(items):
    return [Paragraph(neg(t), sty['li'], bulletText='•') for t in items]


def EQ(lines):
    return [Paragraph(neg(l), sty['eq']) for l in lines]


def TBL(rows, widths=None, header=1, hl_rows=(), small=False, align_center=True):
    st = sty['cell']
    data = []
    for i, r in enumerate(rows):
        data.append([Paragraph(neg(str(c)), sty['cellh'] if i < header else st) for c in r])
    t = Table(data, colWidths=widths, repeatRows=header)
    style = [('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#999999')),
             ('BACKGROUND', (0, 0), (-1, header - 1), BLUE),
             ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
             ('TOPPADDING', (0, 0), (-1, -1), 1.5), ('BOTTOMPADDING', (0, 0), (-1, -1), 1.5),
             ('LEFTPADDING', (0, 0), (-1, -1), 3), ('RIGHTPADDING', (0, 0), (-1, -1), 3)]
    for r in hl_rows:
        style.append(('BACKGROUND', (0, r), (-1, r), colors.HexColor('#fff3c4')))
    t.setStyle(TableStyle(style))
    return t


def FIGURE(name, maxw, maxh, caption=None):
    d = svg2rlg(os.path.join(FIG, name + '.svg'))
    s = min(maxw / d.width, maxh / d.height)
    d.width, d.height = d.width * s, d.height * s
    d.scale(s, s)
    d.hAlign = 'CENTER'
    out = [d]
    if caption:
        out.append(P(caption, 'cap'))
    return out


# ------------------------------------------------------------------ páginas
FOOTER = ['Diseño de contadores como FSM · método del cap. 7 de "Introduction to Digital Systems Design" '
          '(Donzellini et al.)']


def on_page(c, doc):
    c.saveState()
    c.setFont('DV', 7.5)
    c.setFillColor(colors.HexColor('#777777'))
    w, h = doc.pagesize if hasattr(doc, 'pagesize') else A4
    pw, ph = c._pagesize
    c.drawString(1.5 * cm, 1.0 * cm, FOOTER[0])
    c.drawRightString(pw - 1.5 * cm, 1.0 * cm, f'{doc.page}')
    c.restoreState()


def templates():
    tps = []
    for name, size in (('A4', A4), ('A3L', landscape(A3)), ('A3P', A3), ('A4L', landscape(A4))):
        w, h = size
        fr = Frame(1.6 * cm, 1.6 * cm, w - 3.2 * cm, h - 3.0 * cm, id=name)
        tps.append(PageTemplate(id=name, frames=[fr], pagesize=size, onPage=on_page))
    return tps


def big_page(tpl, back='A4'):
    return [NextPageTemplate(tpl), PageBreak()], [NextPageTemplate(back), PageBreak()]


A4W = A4[0] - 3.2 * cm
A3LW, A3LH = landscape(A3)[0] - 3.2 * cm, landscape(A3)[1] - 3.0 * cm
A3PW, A3PH = A3[0] - 3.2 * cm, A3[1] - 3.0 * cm


A4LW, A4LH = landscape(A4)[0] - 3.2 * cm, landscape(A4)[1] - 3.0 * cm


def full_page_figure(story, tpl, name, title, caption, notes=(), extra=(), maxh=None, after=(), before=()):
    """Inserta una figura grande en una página propia (A3 o A4 apaisado)."""
    pre, post = big_page(tpl)
    story += pre
    W, H = {'A3L': (A3LW, A3LH), 'A3P': (A3PW, A3PH), 'A4L': (A4LW, A4LH)}[tpl]
    story.append(P(title, 'h2'))
    for n in notes:
        story.append(P(n))
    story += list(before)
    story += FIGURE(name, W, maxh or (H - 3.2 * cm - 0.6 * cm * len(notes)), caption)
    for (n2, h2, c2) in extra:
        story += FIGURE(n2, W, h2, c2)
    story += after
    story += post


# =====================================================================
# Tablas de estados (generadas a partir de la especificación)
# =====================================================================
C1_CODE = {'P1': '000', 'E1': '001', 'S2': '010', 'S3': '011', 'S4': '100', 'P7': '101', 'S6': '110',
           'E7': '111'}
C1_Q = {'P1': '001', 'E1': '001', 'S2': '010', 'S3': '011', 'S4': '100', 'P7': '111', 'S6': '110',
        'E7': '111'}
C1_UP = {'P1': 'S3', 'E1': 'S3', 'S3': 'S2', 'S2': 'S6', 'S6': 'S4', 'S4': 'E7', 'E7': 'P7', 'P7': 'P7'}
C1_DN = {'P1': 'P1', 'E1': 'P1', 'S3': 'E1', 'S2': 'S3', 'S6': 'S2', 'S4': 'S6', 'E7': 'S4', 'P7': 'S4'}


def tabla_c1():
    sp = lambda s: ' '.join(s)
    rows = [['Estado', 'X2 X1 X0', 'EN', 'DIR', 'Q2 Q1 Q0', 'TC', 'Estado sig.', 'iX2 iX1 iX0']]
    hl = []
    for s in ['P1', 'E1', 'S2', 'S3', 'S4', 'P7', 'S6', 'E7']:
        for en, d in (('0', '-'), ('1', '0'), ('1', '1')):
            n = s if en == '0' else (C1_UP[s] if d == '1' else C1_DN[s])
            tc = '1' if (s == 'E7' and en == '1' and d == '1') or (s == 'E1' and en == '1' and d == '0') else '0'
            if tc == '1':
                hl.append(len(rows))
            rows.append([s, sp(C1_CODE[s]), en, d, sp(C1_Q[s]), tc, n, sp(C1_CODE[n])])
    return TBL(rows, [2.0 * cm, 2.2 * cm, 1.1 * cm, 1.1 * cm, 2.2 * cm, 1.1 * cm, 2.2 * cm, 2.4 * cm], hl_rows=hl)


def tabla_c2():
    rows = [['Estado', 'X4', 'X3 X2 X1 X0', 'LV', 'DIR', 'Q3..Q0', 'TC', 'Sig.', 'iX4', 'iX3 iX2 iX1 iX0']]
    order = ['S0T', 'S0'] + ['S%d' % k for k in range(1, 9)] + ['S9', 'S9T']
    val = lambda s: int(re.findall(r'\d', s)[0])
    b = lambda v: ' '.join(format(v, '04b'))
    hl = []
    for s in order:
        t = 1 if s.endswith('T') else 0
        v = val(s)
        for d in (0, 1):
            n = (v + 1) % 10 if d else (v - 1) % 10
            nt = int((d == 1 and n == 9) or (d == 0 and n == 0))
            nn = 'S%d%s' % (n, 'T' if nt and n in (0, 9) else '')
            if nt:
                hl.append(len(rows))
            rows.append([s, t, b(v), 0, d, b(v), t, nn, nt, b(n)])
        rows.append([s, t, b(v), 1, '-', b(v), t, 'T0/T8', 'tabla A', 'D3 D2 D1 D0'])
    return TBL(rows, [1.4 * cm, 0.8 * cm, 2.2 * cm, 0.8 * cm, 0.9 * cm, 2.0 * cm, 0.8 * cm, 1.2 * cm, 1.4 * cm,
                      2.6 * cm], hl_rows=hl)


# =====================================================================
def build():
    story = []
    # ---------------- portada
    story += [Spacer(1, 4 * cm), P('Diseño de contadores como<br/>máquinas de estado finito', 'title'),
              Spacer(1, 0.4 * cm),
              P('Proceso de diseño completo según el método de síntesis de FSM síncronas del capítulo 7 de '
                '<i>Introduction to Digital Systems Design</i> (G. Donzellini, L. Oneto, D. Ponta, D. Anguita)',
                'sub'), Spacer(1, 1.2 * cm)]
    story.append(TBL([['Problema', 'Contador', 'Modelo'],
                      ['1', 'Binario bidireccional no cíclico de 3 bits (1 → 3 → 2 → 6 → 4 → 7), flanco '
                            'descendente, RSTN asíncrono, EN, DIR', 'Mealy (TC de un solo ciclo)'],
                      ['2', 'BCD bidireccional de 4 bits, flanco ascendente, RST, DIR, carga paralela síncrona '
                            'LOAD con validación BCD', 'Moore (TC), flip-flops D']],
                     [2.0 * cm, 10.5 * cm, 4.5 * cm]))
    story += [Spacer(1, 1.2 * cm), P('<b>Pasos de diseño aplicados a cada contador</b>')]
    story += LI(['Diagrama ASM (bloques de estado, decisión y salida condicional).',
                 'Codificación de estados y diseño del registro de estados.',
                 'Tabla de estados.',
                 'Red combinacional de entrada (ICN) y de salida (OCN), con mapas de Karnaugh.',
                 'Esquemático del circuito para Deeds-DcS y simulación esperada.'])
    story += [Spacer(1, 1.5 * cm), P('Diciembre de 2026', 'sub')]
    story.append(PageBreak())

    # ---------------- método
    story.append(P('Método de diseño (resumen del libro)', 'h1'))
    story.append(P('El libro modela toda red secuencial síncrona como una máquina de estado finito con tres '
                   'bloques (sección 7.1): la <b>red combinacional del estado siguiente (ICN)</b>, que calcula iX a '
                   'partir de las entradas I y del estado X; el <b>registro de estados</b>, formado por flip-flops que '
                   'cargan iX en cada flanco activo del reloj; y la <b>red combinacional de salida (OCN)</b>. En una '
                   'máquina de <b>Moore</b> las salidas dependen solo del estado, U(n) = g(X(n)); en una de '
                   '<b>Mealy</b> dependen también de las entradas, U(n) = g(X(n), I(n)) (7.1.4).'))
    story.append(P('La síntesis sigue estos pasos (secciones 7.2 a 7.4):'))
    story += LI(['<b>ASM</b>: el algoritmo se describe con bloques de estado (rectángulos, solo con las salidas '
                 'activas), bloques de decisión (rombos, cuyo argumento es una entrada o una función booleana de '
                 'entradas) y bloques de salida condicional (rectángulos redondeados, solo en Mealy). El estado de '
                 'reset se marca con un pequeño rombo; Reset y Clock no se dibujan (7.2.1 a 7.2.3).',
                 '<b>Asignación de estados</b>: se elige el número de variables de estado y un código para cada '
                 'estado. Conviene alinear las variables de estado con las salidas para simplificar la OCN (7.4.1).',
                 '<b>Tabla de estados</b>: una fila por cada camino del ASM, con estado actual, entradas, salidas y '
                 'estado siguiente (7.4.2).',
                 '<b>Síntesis</b>: de la tabla salen las tablas de verdad de la ICN y la OCN, que se minimizan con mapas '
                 'de Karnaugh, también con variables introducidas (7.4.3 y 2.7).',
                 '<b>Inicialización</b>: el reset actúa de forma asíncrona sobre las entradas Clear o Preset de los '
                 'flip-flops, según el código del estado de reset (5.3.1).'])
    story.append(P('Notación usada en este documento: <b>~X</b> se escribe como X con barra (negación). '
                   'En los diagramas ASM, el código de estado aparece en azul sobre la esquina superior derecha de '
                   'cada estado y el nombre del estado en la etiqueta redondeada de la derecha.'))

    # =================================================================
    # CONTADOR 1
    # =================================================================
    story.append(PageBreak())
    story.append(P('Contador 1: binario bidireccional no cíclico de 3 bits', 'h1'))
    story.append(P('1.1 Especificación e interfaz', 'h2'))
    story.append(TBL([['Señal', 'Tipo', 'Función'],
                      ['CLK', 'entrada', 'Reloj; el contador cambia en el <b>flanco descendente</b>.'],
                      ['RSTN', 'entrada', 'Reset <b>asíncrono activo en bajo</b>: lleva el contador a 3 (011) con TC = 0.'],
                      ['EN', 'entrada síncrona', '1 = cuenta; 0 = conserva el estado (DIR no importa).'],
                      ['DIR', 'entrada síncrona', '1 = avance (hacia 7); 0 = retroceso (hacia 1).'],
                      ['Q2 Q1 Q0', 'salidas', 'Valor del contador dentro de la secuencia 1-3-2-6-4-7.'],
                      ['TC', 'salida Mealy', 'Fin de cuenta: 1 solo en el ciclo en que EN = 1 y el contador está en 7 '
                                             'con DIR = 1, o en 1 con DIR = 0. En los ciclos siguientes vuelve a 0.']],
                     [2.2 * cm, 2.8 * cm, 12.0 * cm]))
    story.append(P('Secuencia ordenada, no cíclica: 1 → 3 → 2 → 6 → 4 → 7 (001 → 011 → 010 → 110 → 100 → 111). '
                   'Con EN = 1 y DIR = 1 avanza hacia 7 y se detiene allí; con EN = 1 y DIR = 0 retrocede hacia 1 y '
                   'se detiene allí.'))
    story.append(P('1.2 Análisis: número de estados', 'h2'))
    story.append(P('Si el contador está en 7 con EN = 1 y DIR = 1, TC vale 1 durante ese ciclo. En el ciclo '
                   'siguiente el contador sigue en 7 con las mismas entradas, pero TC debe valer 0. Como las salidas '
                   'de una FSM dependen solo del estado y de las entradas actuales, <b>"7 recién alcanzado" y '
                   '"7 ya señalizado" deben ser estados distintos</b>, aunque los dos generen Q = 111. Con el valor 1 '
                   'ocurre lo mismo. Se necesitan, por tanto, 8 estados:'))
    story.append(TBL([['Estado', 'Valor Q', 'Significado'],
                      ['E1', '1 (001)', 'Extremo inferior alcanzado; TC aún no generado'],
                      ['P1', '1 (001)', 'Parado en 1; TC ya generado'],
                      ['S3', '3 (011)', '<b>Estado de reset</b>'],
                      ['S2, S6, S4', '2, 6, 4', 'Estados intermedios de la secuencia'],
                      ['E7', '7 (111)', 'Extremo superior alcanzado; TC aún no generado'],
                      ['P7', '7 (111)', 'Parado en 7; TC ya generado']],
                     [2.5 * cm, 2.5 * cm, 9 * cm]))
    story.append(P('TC es una salida <b>condicional (Mealy)</b>: en E7 se activa en el camino EN = 1, DIR = 1, y en '
                   'E1 en el camino EN = 1, DIR = 0. En esos mismos caminos el estado siguiente es P7 o P1, donde TC '
                   'ya no se genera aunque EN siga a 1. Si EN = 0 en E7 o E1, el contador espera allí sin activar TC.'))

    full_page_figure(story, 'A3L', 'c1_asm', '1.3 Diagrama ASM del contador 1',
                     'Diagrama ASM del contador 1 (modelo de Mealy). En cada estado: decisión EN (0: permanece) y '
                     'decisión DIR (1: avance por la derecha, 0: retroceso por la izquierda). Los bloques redondeados '
                     'TC son la salida condicional. ◆ marca el estado de reset S3.',
                     notes=['Para dibujarlo en Deeds-FsM: modelo Mealy; entradas EN, DIR; salidas Q2, Q1, Q0, TC. '
                            'Debajo de cada estado, un bloque de decisión EN (rama 0 al mismo estado) y luego un bloque '
                            'DIR. Inserta el bloque de salida condicional TC en la rama DIR = 1 de E7 y en la rama '
                            'DIR = 0 de E1. Marca S3 como estado de reset y escribe los códigos de estado de 1.4.'])

    story.append(P('1.4 Codificación de estados y registro de estados', 'h2'))
    story.append(P('Con 8 estados, el número mínimo de variables es q = 3 (2³ = 8), así que el registro de estados '
                   'tiene <b>3 flip-flops D-NET</b> (activos en el flanco descendente): X2, X1, X0. Las entradas son '
                   'síncronas y la asignación es libre (7.4.1). Igual que en los ejemplos del libro, se alinean las '
                   'variables de estado con las salidas: los 6 estados de la secuencia usan su propio valor como código. '
                   'Los 2 estados de parada usan las combinaciones libres: P7 = 101 (difiere de 111 solo en X1) y '
                   'P1 = 000 (difiere de 001 solo en X0). Así la OCN queda muy simple.'))
    story.append(KeepTogether([
        Table([[TBL([['Estado', 'X2 X1 X0', 'Q2 Q1 Q0']] +
                    [[s, ' '.join(C1_CODE[s]), ' '.join(C1_Q[s])] for s in
                     ['P1', 'E1', 'S2', 'S3', 'S4', 'P7', 'S6', 'E7']], [1.6 * cm, 2.0 * cm, 2.0 * cm]),
                TBL([['X2 \\ X1X0', '00', '01', '11', '10'], ['0', 'P1', 'E1', 'S3', 'S2'],
                     ['1', 'S4', 'P7', 'E7', 'S6']], [2.0 * cm] + [1.2 * cm] * 4)]],
              colWidths=[7.5 * cm, 7.5 * cm])]))
    story.append(P('<b>Registro de estados e inicialización.</b> Se usan 3 × "Flip-flop D (Net)" de Deeds: D = iXk, '
                   'Q = Xk, /Q = ~Xk (la salida negada evita inversores). El estado de reset S3 = 011 se fuerza de forma '
                   'asíncrona con las entradas de inicialización, activas en bajo como RSTN, que se conecta directamente:'))
    story += LI(['FF2 (X2): RSTN → <b>CL</b> (fuerza 0); PR = 1.',
                 'FF1 (X1): RSTN → <b>PR</b> (fuerza 1); CL = 1.',
                 'FF0 (X0): RSTN → <b>PR</b> (fuerza 1); CL = 1.',
                 'En S3, TC = 0 para cualquier entrada, así que tras el reset el contador vale 3 con TC = 0.'])

    story.append(CondPageBreak(14 * cm))
    story.append(P('1.5 Tabla de estados', 'h2'))
    story.append(P('Una fila por cada camino del ASM (como en el ejemplo 2 de 7.4.4); "-" es indiferente. Las filas '
                   'resaltadas son las que activan TC.'))
    story.append(tabla_c1())

    story.append(PageBreak())
    story.append(P('1.6 Red combinacional de entrada (ICN)', 'h2'))
    story.append(P('La ICN tiene 5 entradas (X2, X1, X0, EN, DIR) y 3 salidas (iX2, iX1, iX0). Primero se escriben '
                   'los <b>mapas de variables introducidas</b> (como en 7.4.3): las variables de estado son las '
                   'coordenadas y EN y DIR quedan dentro de las celdas. El contenido de cada celda se obtiene de las '
                   'tres filas del estado: ~EN·(valor con EN = 0) + EN·~DIR·(valor con DIR = 0) + EN·DIR·(valor con '
                   'DIR = 1).'))
    story += FIGURE('c1_kmaps_vei', A4W, 5 * cm, 'Mapas de variables introducidas de la ICN (EN y DIR dentro de las celdas).')
    story.append(P('Para minimizar se desarrollan como mapas de 5 variables (dos mapas de 4 × 4, X2 = 0 y X2 = 1). '
                   'Los recuadros de colores son los implicantes primos elegidos; cada color corresponde a un término '
                   'de la expresión de la derecha.'))
    story += FIGURE('c1_kmaps_icn', A4W, 15 * cm, 'Mapas de Karnaugh de iX2, iX1 e iX0 con los agrupamientos.')
    story.append(KeepTogether([P('<b>Ecuaciones de la ICN</b>')] + EQ([
        'iX2 = X2·X0 + X2·~EN + X2·~X1 + EN·DIR·X1·~X0',
        'iX1 = X1·~EN + EN·DIR·~X2 + X1·~DIR·~X0 + EN·X2·~X1·~X0',
        'iX0 = X0·~EN + DIR·X2·X0 + EN·DIR·~X1 + EN·~DIR·X1·~X2'])))

    story.append(P('1.7 Red combinacional de salida (OCN)', 'h2'))
    story.append(P('Las salidas de valor dependen solo del estado y se obtienen del mapa de asignación:'))
    story += FIGURE('c1_kmaps_ocn', A4W, 5 * cm, 'Mapas de Q2, Q1 y Q0 en función del estado.')
    story += EQ(['Q2 = X2', 'Q1 = X1 + X2·X0', 'Q0 = X0 + ~X2·~X1'])
    story.append(P('La salida condicional TC se lee directamente en el ASM: está en el camino EN = 1, DIR = 1 de E7 '
                   '(111) y en el camino EN = 1, DIR = 0 de E1 (001):'))
    story += EQ(['TC = EN·DIR·X2·X1·X0 + EN·~DIR·~X2·~X1·X0'])
    story.append(P('En los estados de parada P7 (101) y P1 (000) ningún término se cumple, así que TC vuelve a 0 en '
                   'los ciclos siguientes. Al ser de Mealy, TC sigue los cambios de EN y DIR sin esperar al reloj '
                   '(7.5.6).'))

    full_page_figure(story, 'A3P', 'c1_esquema', '1.8 Esquemático del circuito (Deeds-DcS)',
                     'Esquemático del contador 1. Izquierda: buses de entrada y de estado. Centro: ICN y OCN en forma '
                     'AND-OR. Derecha: registro de estados con 3 flip-flops D (Net), reset asíncrono RSTN y '
                     'realimentación del estado. Un punto indica conexión; los cruces sin punto no están conectados.',
                     notes=['Componentes: 3 × Flip-flop D (Net), 2 × NOT, 16 × AND (7 de 2 entradas, 4 de 3, 3 de 4 y '
                            '2 de 5), 3 × OR de 4 entradas y 3 × OR de 2 entradas; entradas EN, DIR, CLK y RSTN; '
                            'salidas Q2, Q1, Q0 y TC. Los identificadores en morado (A1 … A16, OR1 … OR6, NOT1, NOT2) '
                            'son los de la lista de conexiones de <i>Guia_montaje_Deeds.pdf</i>.'])

    sim1 = [P('El diagrama de tiempos siguiente es la respuesta esperada del circuito a la secuencia de prueba. '
                   'Se calculó simulando las ecuaciones de puertas (script <i>verificacion/verificar.py</i>), que '
                   'coinciden con la especificación en todos los estados y combinaciones de entradas. En Deeds, '
                   'reproduce la misma secuencia de EN y DIR en el diagrama de tiempos y compara.')]
    sim1b = LI(['Tras el reset el contador vale 3 (S3) con TC = 0.',
                 'Avance 3 → 2 → 6 → 4 → 7. En el ciclo de E7 con EN = 1 y DIR = 1, TC = 1 durante un único ciclo; '
                 'después el contador queda en P7 (sigue mostrando 7) con TC = 0.',
                 'Con EN = 0 el estado se conserva. Al volver EN = 1 con DIR = 1 no se repite TC.',
                 'Retroceso 7 → 4 → 6 → 2 → 3 → 1. TC = 1 un ciclo en E1 y después queda en P1 con TC = 0.'])
    full_page_figure(story, 'A4L', 'c1_tiempos', '1.9 Simulación', 'Simulación esperada del contador 1.',
                     maxh=9.5 * cm, before=sim1, after=sim1b)

    # =================================================================
    # CONTADOR 2
    # =================================================================
    story.append(PageBreak())
    story.append(P('Contador 2: BCD bidireccional con carga paralela y TC de Moore', 'h1'))
    story.append(P('2.1 Especificación e interfaz', 'h2'))
    story.append(TBL([['Señal', 'Tipo', 'Función'],
                      ['CLK', 'entrada', 'Reloj; cuenta en el <b>flanco ascendente</b> (D-PET).'],
                      ['RST', 'entrada', 'Reset <b>activo en alto</b>: el contador arranca en 3 (0011).'],
                      ['DIR', 'entrada síncrona', '1 = ascendente (0 → … → 9 → 0); 0 = descendente (9 → … → 0 → 9).'],
                      ['LOAD', 'entrada síncrona', 'Carga paralela síncrona de D3..D0, con prioridad sobre el conteo.'],
                      ['D3..D0', 'entradas síncronas', 'Dato de carga. Si no es BCD (10 a 15) la carga se ignora y se cuenta.'],
                      ['Q3..Q0', 'salidas', 'Dígito BCD 0 a 9.'],
                      ['TC', 'salida Moore', '1 en 9 contando hacia arriba o en 0 contando hacia abajo.']],
                     [2.2 * cm, 2.8 * cm, 12.0 * cm]))
    story.append(P('2.2 Análisis: la lógica de TC en un modelo de Moore', 'h2'))
    story.append(P('En una máquina de Moore las salidas dependen <b>solo del estado</b> (7.1.4). TC no puede leer DIR '
                   'directamente, porque sería una salida condicional (Mealy). Por tanto, el estado debe recordar si el '
                   '9 o el 0 se alcanzaron en el sentido que activa TC. Se define así la lógica de TC:'))
    story += LI(['<b>TC = 1 en el estado S9T</b>: 9 alcanzado con DIR = 1 (desde 8 contando hacia arriba, o al cargar '
                 'D = 9 con DIR = 1).',
                 '<b>TC = 1 en el estado S0T</b>: 0 alcanzado con DIR = 0 (desde 1 contando hacia abajo, o al cargar '
                 'D = 0 con DIR = 0).',
                 'En el resto de casos de 9 y 0 (estados S9 y S0) TC = 0. Por ejemplo, 9 alcanzado desde 0 hacia '
                 'abajo, o 0 alcanzado desde 9 hacia arriba.'])
    story.append(P('El resultado son <b>12 estados</b>: S0T, S0, S1 … S8, S9, S9T. TC dura el ciclo que el contador '
                   'permanece en S9T o S0T y cambia solo después del flanco de reloj, sin pulsos espurios por cambios '
                   'de DIR, como corresponde a una salida de Moore (7.5.5).'))
    story.append(P('2.3 Diagrama ASM', 'h2'))
    story.append(P('Los bloques de decisión de Deeds-FsM evalúan <b>una sola entrada</b>, así que el ASM se dibuja '
                   'solo con decisiones simples. Cada estado tiene la misma estructura:'))
    story += LI(['<b>LOAD</b>: con LOAD = 0 se va directamente a la decisión DIR del conteo normal.',
                 'Con LOAD = 1, las decisiones <b>D3, D2 y D1</b> comprueban que el dato es BCD. Un dato 1010 a 1111 '
                 'tiene D3 = 1 y además D2 = 1 o D1 = 1. Esos caminos se unen con LOAD = 0 en la decisión DIR, porque '
                 'la carga se ignora y se cuenta.',
                 'Con D3 = 0 el dato es 0 a 7 y el camino sigue en el subárbol común <b>T0</b>. Con D3 = 1, D2 = 0 y '
                 'D1 = 0 el dato es 8 o 9 y sigue en el subárbol común <b>T8</b>. Los dos eligen el estado cuyo valor es '
                 'D3..D0; para 0 y 9, DIR decide si se entra en el estado con TC (S0T, S9T).',
                 '<b>DIR</b>: 1 lleva al estado siguiente (cuenta arriba) y 0 al anterior (cuenta abajo).'])
    story.append(P('Estas decisiones equivalen a la condición de dato válido VAL = ~D3 + ~D2·~D1, que es la que se '
                   'usa después en la ICN (2.6). Que caminos de estados distintos confluyan en los mismos subárboles '
                   'T0 y T8 no altera el comportamiento: los bloques de decisión son funciones combinacionales sin '
                   'tiempo (7.2.2), y el siguiente estado sigue determinado por el estado actual y el camino recorrido '
                   'en ese ciclo.'))

    full_page_figure(story, 'A3L', 'c2_asm', 'Diagrama ASM del contador 2',
                     'Diagrama ASM del contador 2 (modelo de Moore). TC está dentro de los estados S0T y S9T. '
                     'Los conectores T0 y T8 continúan en los subárboles de carga (figura inferior). ◆ marca el '
                     'estado de reset S3.',
                     notes=['Para dibujarlo en Deeds-FsM: modelo Moore; entradas LOAD, DIR, D3, D2, D1, D0; salidas '
                            'Q3..Q0 y TC. Dibuja T0 y T8 una vez y une a ellos las ramas de cada estado. Si Deeds marca '
                            '"Error On Logic path" al unir varias flechas en el mismo bloque, copia los subárboles '
                            'debajo de cada estado; el comportamiento es el mismo. El paso a paso está en '
                            '<i>Guia_montaje_Deeds.pdf</i>.'],
                     maxh=12 * cm,
                     extra=[('g2_subarboles', 9.5 * cm, 'Subárboles de carga T0 (dato 0 a 7) y T8 (dato 8 o 9): '
                             'seleccionan el estado destino según D3..D0 y, para 0 y 9, según DIR.')])

    story.append(P('2.4 Codificación de estados y registro de estados', 'h2'))
    story.append(P('El mínimo para 12 estados es q = 4, pero entonces S0T y S9T tendrían que usar códigos 1010 a '
                   '1111. Eso obligaría a una OCN que los traduzca a 0000 y 1001 y complicaría la carga paralela. Se '
                   'elige <b>q = 5</b> y se alinean las variables de estado con las salidas (como en los ejemplos 1 y '
                   '2 de 7.4.4): X3 X2 X1 X0 = Q3 Q2 Q1 Q0 y <b>X4 = TC</b>. El coste es un flip-flop más; a cambio, '
                   'la OCN son solo conexiones y la carga paralela es directa.'))
    story.append(TBL([['Estado', 'X4', 'X3 X2 X1 X0', 'Comentario'],
                      ['S0T', '1', '0 0 0 0', '0 alcanzado contando hacia abajo (TC = 1)'],
                      ['S0', '0', '0 0 0 0', ''],
                      ['S1 … S8', '0', '0 0 0 1 … 1 0 0 0', 'valor BCD'],
                      ['S9', '0', '1 0 0 1', ''],
                      ['S9T', '1', '1 0 0 1', '9 alcanzado contando hacia arriba (TC = 1)'],
                      ['no usados', '-', '1010 … 1111; X4 = 1 con 1 … 8', 'indiferentes en la síntesis']],
                     [2.0 * cm, 1.0 * cm, 4.2 * cm, 7.5 * cm]))
    story.append(P('<b>Registro de estados.</b> 5 × "Flip-flop D (Pet)" de Deeds. Reset a S3 = 0 0011: como RST es '
                   'activo en alto y Clear y Preset son activas en bajo, se usa ~RST = NOT RST:'))
    story += LI(['FF4, FF3, FF2: ~RST → <b>CL</b> (fuerzan 0); PR = 1.',
                 'FF1, FF0: ~RST → <b>PR</b> (fuerzan 1); CL = 1.',
                 'El enunciado no dice si el reset es síncrono o asíncrono; se sigue la convención del libro '
                 '(asíncrono). Para hacerlo síncrono, añade RST como entrada de máxima prioridad en la ICN '
                 '(iX = 0 0011 si RST = 1) y deja CL = PR = 1.'])

    story.append(PageBreak())
    story.append(P('2.5 Tabla de estados', 'h2'))
    story.append(P('LV = LOAD·VAL es la condición de carga válida (en el ASM, LOAD = 1 y un dato que pasa las decisiones D3, D2, D1 hacia T0 o T8). Si LV = 0 (LOAD = 0, o LOAD = 1 con dato no BCD) '
                   'se cuenta según DIR. Las filas resaltadas son las que llevan a un estado con TC.'))
    story.append(tabla_c2())
    story.append(Spacer(1, 0.3 * cm))
    story.append(P('<b>Tabla A</b> (camino de carga, LV = 1: subárboles T0 y T8). El estado siguiente no depende del estado actual:'))
    story.append(TBL([['D3 D2 D1 D0', 'DIR', 'Estado sig.', 'iX4', 'iX3 iX2 iX1 iX0'],
                      ['0 0 0 0', '0', 'S0T', '1', '0 0 0 0'], ['0 0 0 0', '1', 'S0', '0', '0 0 0 0'],
                      ['0 0 0 1 … 1 0 0 0', '-', 'S1 … S8', '0', 'D3 D2 D1 D0'],
                      ['1 0 0 1', '0', 'S9', '0', '1 0 0 1'], ['1 0 0 1', '1', 'S9T', '1', '1 0 0 1'],
                      ['1 0 1 x, 1 1 x x', '-', '(dato no BCD: se cuenta)', '', '']],
                     [3.4 * cm, 1.2 * cm, 3.2 * cm, 1.2 * cm, 3.2 * cm], hl_rows=(1, 5)))
    story.append(P('Observaciones que simplifican la síntesis: las filas de S0T y S0 (y las de S9T y S9) solo difieren '
                   'en X4 y tienen el mismo estado siguiente, así que <b>iX3..iX0 no dependen de X4</b>. Además, iX4 = 1 '
                   'exactamente cuando el valor siguiente es 9 con DIR = 1 o 0 con DIR = 0, tanto al contar como al '
                   'cargar.'))

    story.append(P('2.6 Red combinacional de entrada (ICN)', 'h2'))
    story.append(P('<b>Descomposición.</b> Se expande cada iXk respecto a la variable LV (teorema de expansión, 1.9 y '
                   '2.7.2). Equivale a un multiplexor 2 → 1 por bit, con LV como selector (2.6.6):'))
    story += EQ(['VAL = ~D3 + ~D2·~D1 = NOT( D3·(D2 + D1) )', 'LV = LOAD · VAL',
                 'iXk = LV·Dk + ~LV·Ck(X3, X2, X1, X0, DIR)        k = 0 … 3'])
    story.append(P('Ck es la red de conteo BCD hacia arriba o hacia abajo. Sus mapas de variables introducidas (DIR '
                   'dentro de las celdas; los códigos 1010 a 1111 nunca se alcanzan y son indiferentes) son:'))
    story += FIGURE('c2_kmaps_vei', A4W, 5.5 * cm, 'Mapas de variables introducidas de la red de conteo Ck.')
    story += FIGURE('c2_kmaps_cont', A4W, 19 * cm, 'Mapas de Karnaugh de C3..C0 (DIR = 0 y DIR = 1) con los '
                                                   'agrupamientos; se usan las indiferencias.')
    story.append(KeepTogether([P('<b>Ecuaciones de la red de conteo</b>')] + EQ([
        'C3 = DIR·X3·~X0 + ~DIR·X3·X0 + DIR·X2·X1·X0 + ~DIR·~X3·~X2·~X1·~X0',
        'C2 = DIR·X2·~X1 + ~DIR·X2·X0 + X2·X1·~X0 + ~DIR·X3·~X0 + DIR·~X2·X1·X0',
        'C1 = DIR·X1·~X0 + ~DIR·X1·X0 + ~DIR·X3·~X0 + DIR·~X3·~X1·X0 + ~DIR·X2·~X1·~X0',
        'C0 = ~X0'])))
    story.append(P('<b>Bit de TC.</b> iX4 = 1 si el valor siguiente es 9 con DIR = 1 o 0 con DIR = 0. El valor '
                   'siguiente iX3..iX0 siempre es BCD, así que 9 se detecta con iX3·iX0 (1011, 1101 y 1111 son '
                   'indiferentes):'))
    story += EQ(['iX4 = DIR·iX3·iX0 + ~DIR·NOR(iX3, iX2, iX1, iX0)'])

    story.append(P('2.7 Red combinacional de salida (OCN)', 'h2'))
    story.append(P('Con la asignación elegida (Moore, salidas alineadas con el estado), la OCN son conexiones:'))
    story += EQ(['Q3 = X3,   Q2 = X2,   Q1 = X1,   Q0 = X0', 'TC = X4   (TC = 1 ⇔ estado ∈ {S0T, S9T})'])

    full_page_figure(story, 'A3P', 'c2_esquema', '2.8 Esquemático del circuito (Deeds-DcS)',
                     'Esquemático del contador 2: red de conteo Ck (AND-OR), validación BCD y señal LV, selección '
                     'carga/conteo por bit, bit de TC (iX4) y registro de estados con 5 flip-flops D (Pet). '
                     'Un punto indica conexión; los cruces sin punto no están conectados.',
                     notes=['Componentes: 5 × Flip-flop D (Pet); 3 × NOT (DIR, RST, LV); 24 × AND (10 de 2 entradas, 9 de 3, '
                            '4 de 4 y 1 de 5); 1 × NAND de 2; 1 × NOR de 4; OR: 6 de 2, 1 de 4 y 2 de 5 entradas. '
                            'Los identificadores en morado (A1 … A24, OR1 … OR9, NAND1, NOR1, NOT1 … NOT3) son los '
                            'de la lista de conexiones de <i>Guia_montaje_Deeds.pdf</i>. La puerta A8 (~DIR·X3·~X0) '
                            'es común a C2 y C1: su salida va a OR2 y a OR3. Las selecciones A15 a OR8 también '
                            'pueden hacerse con 4 × "Multiplexer 2->1" con selector LV.'])

    sim2 = [P('Respuesta esperada a la secuencia de prueba, calculada con el mismo modelo de puertas '
                   '(<i>verificacion/verificar.py</i>), que coincide con la especificación en los 12 estados y en '
                   'todas las combinaciones de LOAD, DIR y D3..D0:')]
    sim2b = LI(['Tras el reset vale 3. Cuenta 4 … 9; al llegar a 9 subiendo, TC = 1 (S9T). Después 9 → 0 sin TC (S0).',
                 'Con DIR = 0: 0 → 9 sin TC (S9), luego 8 y 7.',
                 'LOAD con D = 7: carga 7. LOAD con D = 12 (no BCD): se ignora y cuenta 7 → 8.',
                 'Carga de 9 con DIR = 0: 9 sin TC. Carga de 9 con DIR = 1: 9 con TC.',
                 'LOAD con D = 15 y DIR = 0: se ignora y cuenta 0 → 9 hacia abajo.'])
    full_page_figure(story, 'A4L', 'c2_tiempos', '2.9 Simulación', 'Simulación esperada del contador 2.',
                     maxh=8 * cm, before=sim2, after=sim2b)

    # ---------------- verificación
    story.append(P('Verificación', 'h1'))
    story.append(P('El script <i>verificacion/verificar.py</i> del repositorio implementa dos modelos de cada contador: '
                   'la especificación del enunciado escrita directamente y la red de puertas de este documento '
                   '(registro + ICN + OCN). Los simula con 4000 secuencias aleatorias de 60 ciclos, con resets '
                   'intercalados, y con todas las combinaciones de estado y entradas, y comprueba que las salidas '
                   'coinciden ciclo a ciclo. Las figuras de simulación se generaron con ese mismo modelo. Esto no '
                   'sustituye la simulación en Deeds, pero garantiza que las ecuaciones y el esquemático cumplen el '
                   'enunciado.'))

    # quitar saltos dobles entre páginas grandes consecutivas
    clean = []
    for f in story:
        clean.append(f)
        if (len(clean) >= 4 and isinstance(clean[-1], PageBreak) and isinstance(clean[-2], NextPageTemplate)
                and isinstance(clean[-3], PageBreak) and isinstance(clean[-4], NextPageTemplate)):
            del clean[-4:-2]
        elif (len(clean) >= 3 and isinstance(clean[-1], PageBreak) and isinstance(clean[-2], PageBreak)
              and isinstance(clean[-3], NextPageTemplate)):
            clean.pop()
    story = clean

    doc = BaseDocTemplate(OUTPDF, pagesize=A4, title='Diseño de contadores como FSM',
                          author='Bookwork', leftMargin=1.6 * cm, rightMargin=1.6 * cm)
    doc.addPageTemplates(templates())
    doc.build(story)
    print('PDF generado:', os.path.abspath(OUTPDF))


if __name__ == '__main__':
    build()
