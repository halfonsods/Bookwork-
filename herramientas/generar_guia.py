"""Genera la guía práctica para montar los dos contadores en Deeds (Deeds-FsM y Deeds-DcS)."""
import os
import sys
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (BaseDocTemplate, Paragraph, Spacer, PageBreak, KeepTogether, CondPageBreak,
                                NextPageTemplate, Table, TableStyle)

import generar_pdf
from generar_pdf import (P, LI, EQ, TBL, FIGURE, templates, sty, neg, A4W, tabla_c1, tabla_c2,
                         C1_CODE, C1_Q, C1_UP, C1_DN, BLUE)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'verificacion'))
from verificar import Gates1, Gates2  # noqa: E402

OUTPDF = os.path.join(HERE, '..', 'Guia_montaje_Deeds.pdf')


def H1(t):
    return P(t, 'h1')


def H2(t):
    return P(t, 'h2')


def STEP(n, t):
    return Paragraph(neg(t), sty['li'], bulletText=f'{n}.')


def STEPS(items, start=1):
    return [STEP(i + start, t) for i, t in enumerate(items)]


def CHECK(items):
    return [Paragraph(neg(t), sty['li'], bulletText='[  ]') for t in items]


def NOTE(t):
    tb = Table([[P(t)]], colWidths=[A4W])
    tb.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#fff7dd')),
                            ('BOX', (0, 0), (-1, -1), 0.6, colors.HexColor('#d4a72c')),
                            ('LEFTPADDING', (0, 0), (-1, -1), 6), ('RIGHTPADDING', (0, 0), (-1, -1), 6)]))
    return tb


# =====================================================================
# Listas de conexiones (las mismas ecuaciones del documento de diseño)
# =====================================================================
C1_GATES = [
    # id, componente Deeds, entradas, salida -> destino
    ('NOT1', 'NOT', ['EN'], '~EN', 'buses'),
    ('NOT2', 'NOT', ['DIR'], '~DIR', 'buses'),
    ('A1', 'AND (2 Inputs)', ['X2', 'X0'], 'A1', 'OR1 entrada 1'),
    ('A2', 'AND (2 Inputs)', ['X2', '~EN'], 'A2', 'OR1 entrada 2'),
    ('A3', 'AND (2 Inputs)', ['X2', '~X1'], 'A3', 'OR1 entrada 3'),
    ('A4', 'AND (4 Inputs)', ['EN', 'DIR', 'X1', '~X0'], 'A4', 'OR1 entrada 4'),
    ('OR1', 'OR (4 Inputs)', ['A1', 'A2', 'A3', 'A4'], 'iX2', 'FF2 entrada D'),
    ('A5', 'AND (2 Inputs)', ['X1', '~EN'], 'A5', 'OR2 entrada 1'),
    ('A6', 'AND (3 Inputs)', ['EN', 'DIR', '~X2'], 'A6', 'OR2 entrada 2'),
    ('A7', 'AND (3 Inputs)', ['X1', '~DIR', '~X0'], 'A7', 'OR2 entrada 3'),
    ('A8', 'AND (4 Inputs)', ['EN', 'X2', '~X1', '~X0'], 'A8', 'OR2 entrada 4'),
    ('OR2', 'OR (4 Inputs)', ['A5', 'A6', 'A7', 'A8'], 'iX1', 'FF1 entrada D'),
    ('A9', 'AND (2 Inputs)', ['X0', '~EN'], 'A9', 'OR3 entrada 1'),
    ('A10', 'AND (3 Inputs)', ['DIR', 'X2', 'X0'], 'A10', 'OR3 entrada 2'),
    ('A11', 'AND (3 Inputs)', ['EN', 'DIR', '~X1'], 'A11', 'OR3 entrada 3'),
    ('A12', 'AND (4 Inputs)', ['EN', '~DIR', 'X1', '~X2'], 'A12', 'OR3 entrada 4'),
    ('OR3', 'OR (4 Inputs)', ['A9', 'A10', 'A11', 'A12'], 'iX0', 'FF0 entrada D'),
    ('A13', 'AND (2 Inputs)', ['X2', 'X0'], 'A13', 'OR4 entrada 2'),
    ('OR4', 'OR (2 Inputs)', ['X1', 'A13'], 'Q1', 'salida Q1'),
    ('A14', 'AND (2 Inputs)', ['~X2', '~X1'], 'A14', 'OR5 entrada 2'),
    ('OR5', 'OR (2 Inputs)', ['X0', 'A14'], 'Q0', 'salida Q0'),
    ('A15', 'AND (5 Inputs)', ['EN', 'DIR', 'X2', 'X1', 'X0'], 'A15', 'OR6 entrada 1'),
    ('A16', 'AND (5 Inputs)', ['EN', '~DIR', '~X2', '~X1', 'X0'], 'A16', 'OR6 entrada 2'),
    ('OR6', 'OR (2 Inputs)', ['A15', 'A16'], 'TC', 'salida TC'),
]

C2_GATES = [
    ('NOT1', 'NOT', ['DIR'], '~DIR', 'buses'),
    ('NOT2', 'NOT', ['RST'], '~RST', 'CL de FF4, FF3, FF2 y PR de FF1, FF0'),
    ('A1', 'AND (3 Inputs)', ['DIR', 'X3', '~X0'], 'A1', 'OR1 entrada 1'),
    ('A2', 'AND (3 Inputs)', ['~DIR', 'X3', 'X0'], 'A2', 'OR1 entrada 2'),
    ('A3', 'AND (4 Inputs)', ['DIR', 'X2', 'X1', 'X0'], 'A3', 'OR1 entrada 3'),
    ('A4', 'AND (5 Inputs)', ['~DIR', '~X3', '~X2', '~X1', '~X0'], 'A4', 'OR1 entrada 4'),
    ('OR1', 'OR (4 Inputs)', ['A1', 'A2', 'A3', 'A4'], 'C3', 'A21 entrada 2'),
    ('A5', 'AND (3 Inputs)', ['DIR', 'X2', '~X1'], 'A5', 'OR2 entrada 1'),
    ('A6', 'AND (3 Inputs)', ['~DIR', 'X2', 'X0'], 'A6', 'OR2 entrada 2'),
    ('A7', 'AND (3 Inputs)', ['X2', 'X1', '~X0'], 'A7', 'OR2 entrada 3'),
    ('A8', 'AND (3 Inputs)', ['~DIR', 'X3', '~X0'], 'A8', 'OR2 entrada 4 y OR3 entrada 3'),
    ('A9', 'AND (4 Inputs)', ['DIR', '~X2', 'X1', 'X0'], 'A9', 'OR2 entrada 5'),
    ('OR2', 'OR (5 Inputs)', ['A5', 'A6', 'A7', 'A8', 'A9'], 'C2', 'A19 entrada 2'),
    ('A10', 'AND (3 Inputs)', ['DIR', 'X1', '~X0'], 'A10', 'OR3 entrada 1'),
    ('A11', 'AND (3 Inputs)', ['~DIR', 'X1', 'X0'], 'A11', 'OR3 entrada 2'),
    ('A12', 'AND (4 Inputs)', ['DIR', '~X3', '~X1', 'X0'], 'A12', 'OR3 entrada 4'),
    ('A13', 'AND (4 Inputs)', ['~DIR', 'X2', '~X1', '~X0'], 'A13', 'OR3 entrada 5'),
    ('OR3', 'OR (5 Inputs)', ['A10', 'A11', 'A8', 'A12', 'A13'], 'C1', 'A17 entrada 2'),
    ('—', '(conexión)', ['~X0'], 'C0', 'A15 entrada 2 (C0 = ~X0)'),
    ('OR4', 'OR (2 Inputs)', ['D2', 'D1'], 'D2+D1', 'NAND1 entrada 2'),
    ('NAND1', 'NAND (2 Inputs)', ['D3', 'OR4'], 'VAL', 'A14 entrada 2'),
    ('A14', 'AND (2 Inputs)', ['LOAD', 'VAL'], 'LV', 'NOT3 y entrada 1 de A16, A18, A20, A22'),
    ('NOT3', 'NOT', ['LV'], '~LV', 'entrada 1 de A15, A17, A19, A21'),
    ('A15', 'AND (2 Inputs)', ['~LV', 'C0'], 'A15', 'OR5 entrada 1'),
    ('A16', 'AND (2 Inputs)', ['LV', 'D0'], 'A16', 'OR5 entrada 2'),
    ('OR5', 'OR (2 Inputs)', ['A15', 'A16'], 'iX0', 'FF0 entrada D, NOR1 y A23'),
    ('A17', 'AND (2 Inputs)', ['~LV', 'C1'], 'A17', 'OR6 entrada 1'),
    ('A18', 'AND (2 Inputs)', ['LV', 'D1'], 'A18', 'OR6 entrada 2'),
    ('OR6', 'OR (2 Inputs)', ['A17', 'A18'], 'iX1', 'FF1 entrada D y NOR1'),
    ('A19', 'AND (2 Inputs)', ['~LV', 'C2'], 'A19', 'OR7 entrada 1'),
    ('A20', 'AND (2 Inputs)', ['LV', 'D2'], 'A20', 'OR7 entrada 2'),
    ('OR7', 'OR (2 Inputs)', ['A19', 'A20'], 'iX2', 'FF2 entrada D y NOR1'),
    ('A21', 'AND (2 Inputs)', ['~LV', 'C3'], 'A21', 'OR8 entrada 1'),
    ('A22', 'AND (2 Inputs)', ['LV', 'D3'], 'A22', 'OR8 entrada 2'),
    ('OR8', 'OR (2 Inputs)', ['A21', 'A22'], 'iX3', 'FF3 entrada D, NOR1 y A23'),
    ('A23', 'AND (3 Inputs)', ['DIR', 'iX3', 'iX0'], 'A23', 'OR9 entrada 1'),
    ('NOR1', 'NOR (4 Inputs)', ['iX3', 'iX2', 'iX1', 'iX0'], 'NOR1', 'A24 entrada 2'),
    ('A24', 'AND (2 Inputs)', ['~DIR', 'NOR1'], 'A24', 'OR9 entrada 2'),
    ('OR9', 'OR (2 Inputs)', ['A23', 'A24'], 'iX4', 'FF4 entrada D'),
]


def gates_table(gates):
    rows = [['Id', 'Componente Deeds', 'Entradas (en orden)', 'Salida', 'Va a']]
    for gid, comp, ins, out, dst in gates:
        rows.append([gid, comp, ', '.join(ins), out, dst])
    return TBL(rows, [1.2 * cm, 3.0 * cm, 5.0 * cm, 1.4 * cm, 6.4 * cm])


def check_gate_lists():
    """Comprueba que la lista de conexiones implementa exactamente las ecuaciones verificadas."""
    import itertools

    def evaluate(gates, env):
        v = dict(env)
        ops = {'NOT': lambda a: 1 - a[0], 'AND': lambda a: int(all(a)), 'OR': lambda a: int(any(a)),
               'NAND': lambda a: 1 - int(all(a)), 'NOR': lambda a: 1 - int(any(a))}
        for _ in range(3):
            for gid, comp, ins, out, dst in gates:
                if gid == '—':
                    v[out] = v[ins[0]]
                    continue
                kind = comp.split(' ')[0]
                if all(i in v for i in ins):
                    r = ops[kind]([v[i] for i in ins])
                    v[gid] = r
                    v[out] = r
        return v

    g = Gates1()
    for X2, X1, X0, EN, DIR in itertools.product((0, 1), repeat=5):
        env = {'X2': X2, 'X1': X1, 'X0': X0, '~X2': 1 - X2, '~X1': 1 - X1, '~X0': 1 - X0, 'EN': EN, 'DIR': DIR}
        v = evaluate(C1_GATES, env)
        g.X2, g.X1, g.X0 = X2, X1, X0
        q, tc = g.outputs(EN, DIR)
        assert (v['iX2'], v['iX1'], v['iX0']) == g.icn(EN, DIR)
        assert (X2 * 4 + v['Q1'] * 2 + v['Q0'], v['TC']) == (q, tc)
    g = Gates2()
    for st in range(32):
        for LOAD, DIR in itertools.product((0, 1), repeat=2):
            for D in range(16):
                X = [(st >> k) & 1 for k in range(5)]
                env = {f'X{k}': X[k] for k in range(4)}
                env.update({f'~X{k}': 1 - X[k] for k in range(4)})
                env.update({'DIR': DIR, 'LOAD': LOAD, 'RST': 0, **{f'D{k}': (D >> k) & 1 for k in range(4)}})
                v = evaluate(C2_GATES, env)
                g.X = X
                assert [v['iX0'], v['iX1'], v['iX2'], v['iX3'], v['iX4']] == g.icn(LOAD, DIR, D)
    print('Listas de conexiones verificadas contra las ecuaciones.')


# =====================================================================
def seq_c1():
    vec = [(1, 1)] * 6 + [(0, 1)] * 2 + [(1, 1)] + [(1, 0)] * 6 + [(1, 0)] * 2
    names = {(0, 0, 0): 'P1', (0, 0, 1): 'E1', (0, 1, 0): 'S2', (0, 1, 1): 'S3', (1, 0, 0): 'S4',
             (1, 0, 1): 'P7', (1, 1, 0): 'S6', (1, 1, 1): 'E7'}
    g = Gates1(); g.reset()
    rows = [['Paso', 'EN', 'DIR', 'Estado', 'Q2 Q1 Q0', 'Q (dec.)', 'TC', 'Acción']]
    rows.append(['0', '-', '-', 'S3', '0 1 1', '3', '0', 'RSTN = 0 y luego 1'])
    hl = []
    for i, (e, d) in enumerate(vec, 1):
        q, tc = g.outputs(e, d)
        st = names[(g.X2, g.X1, g.X0)]
        if tc:
            hl.append(len(rows))
        rows.append([str(i), e, d, st, ' '.join(format(q, '03b')), q, tc, 'pon EN/DIR, mira TC, da un flanco ↓'])
        g.clock(e, d)
    return TBL(rows, [1.0 * cm, 0.9 * cm, 0.9 * cm, 1.4 * cm, 2.0 * cm, 1.5 * cm, 0.9 * cm, 6.0 * cm], hl_rows=hl)


def seq_c2():
    vec = [(0, 1, 0)] * 7 + [(0, 0, 0)] * 3 + [(1, 1, 7), (1, 1, 12), (0, 1, 0), (1, 0, 9), (1, 1, 9),
                                               (0, 1, 0), (1, 0, 15), (0, 0, 0), (0, 0, 0), (0, 0, 0)]
    g = Gates2(); g.reset()
    rows = [['Flanco', 'LOAD', 'DIR', 'D3..D0', 'Q tras el flanco', 'TC', 'Qué comprueba']]
    rows.append(['—', '-', '-', '-', '3 (0011)', '0', 'RST = 1 y luego 0'])
    notes = {6: '9 subiendo: TC = 1', 7: '9 → 0 sin TC', 8: '0 → 9 bajando, sin TC', 11: 'carga válida',
             12: 'D = 12 no BCD: cuenta', 13: '', 14: 'carga 9 con DIR = 0', 15: 'carga 9 con DIR = 1',
             17: 'D = 15 no BCD: cuenta', 20: ''}
    hl = []
    for i, (l, d, D) in enumerate(vec, 1):
        g.clock(l, d, D)
        q, tc = g.outputs()
        if tc:
            hl.append(len(rows))
        rows.append([str(i), l, d, f'{D} ({D:04b})' if l else '-', f'{q} ({q:04b})', tc, notes.get(i, '')])
    return TBL(rows, [1.4 * cm, 1.1 * cm, 1.0 * cm, 2.2 * cm, 2.8 * cm, 0.9 * cm, 5.2 * cm], hl_rows=hl)


def trans_c1():
    rows = [['Estado', 'Código X2 X1 X0', 'Salidas a marcar', 'EN = 0 →', 'EN = 1, DIR = 1 →', 'EN = 1, DIR = 0 →',
             'Salida condicional']]
    outs = {'P1': 'Q0', 'E1': 'Q0', 'S3': 'Q1, Q0', 'S2': 'Q1', 'S6': 'Q2, Q1', 'S4': 'Q2', 'E7': 'Q2, Q1, Q0',
            'P7': 'Q2, Q1, Q0'}
    for s in ['S3', 'S2', 'S6', 'S4', 'E7', 'P7', 'E1', 'P1']:
        cond = 'TC en la rama DIR = 1' if s == 'E7' else ('TC en la rama DIR = 0' if s == 'E1' else '—')
        rows.append([s + (' ◆' if s == 'S3' else ''), ' '.join(C1_CODE[s]), outs[s], s, C1_UP[s], C1_DN[s], cond])
    return TBL(rows, [1.5 * cm, 2.2 * cm, 2.5 * cm, 1.6 * cm, 2.6 * cm, 2.6 * cm, 3.8 * cm])


def trans_c2():
    rows = [['Estado', 'Código X4 X3 X2 X1 X0', 'Salidas a marcar', 'DIR = 1 →', 'DIR = 0 →']]
    order = ['S0T', 'S0'] + ['S%d' % k for k in range(1, 9)] + ['S9', 'S9T']
    for s in order:
        v = int(''.join(c for c in s if c.isdigit()))
        t = 1 if s.endswith('T') else 0
        o = [f'Q{b}' for b in (3, 2, 1, 0) if (v >> b) & 1] + (['TC'] if t else [])
        up, dn = (v + 1) % 10, (v - 1) % 10
        nu = 'S9T' if up == 9 else ('S0' if up == 0 else f'S{up}')
        nd = 'S0T' if dn == 0 else ('S9' if dn == 9 else f'S{dn}')
        rows.append([s + (' ◆' if s == 'S3' else ''), f'{t} ' + ' '.join(format(v, '04b')), ', '.join(o) or '(ninguna)',
                     nu, nd])
    return TBL(rows, [1.6 * cm, 3.6 * cm, 3.6 * cm, 2.4 * cm, 2.4 * cm])


# =====================================================================
def build():
    generar_pdf.FOOTER[0] = 'Guía de montaje en Deeds · contadores 1 y 2'
    check_gate_lists()
    S = []
    S += [Spacer(1, 3.5 * cm), P('Guía de montaje en Deeds', 'title'),
          P('Paso a paso para dibujar los dos contadores en <b>Deeds-FsM</b> (diagrama ASM) y montarlos en '
            '<b>Deeds-DcS</b> (esquemático), y comprobar que funcionan', 'sub'), Spacer(1, 1 * cm)]
    S.append(TBL([['Archivo que vas a crear', 'Programa', 'Contenido'],
                  ['contador1.fsm', 'Deeds-FsM', 'ASM del contador 1 (Mealy, 8 estados)'],
                  ['contador1.pdsc', 'Deeds-DcS', 'Circuito del contador 1 (3 flip-flops D (Net) y puertas)'],
                  ['contador2.fsm', 'Deeds-FsM', 'ASM del contador 2 (Moore, 12 estados)'],
                  ['contador2.pdsc', 'Deeds-DcS', 'Circuito del contador 2 (5 flip-flops D (Pet) y puertas)']],
                 [4.5 * cm, 3.0 * cm, 9.5 * cm]))
    S += [Spacer(1, 0.8 * cm),
          P('Esta guía acompaña al documento <i>Diseno_contadores_FSM.pdf</i>, que explica el porqué de cada decisión. '
            'Aquí solo están los datos que tienes que introducir y el orden en que conviene hacerlo. Los nombres de '
            'componentes y botones son los de Deeds 3.30. Si en tu versión alguno se llama un poco distinto, '
            'busca el equivalente.'),
          P('<b>Consejo general:</b> guarda a menudo y monta cada contador por partes, comprobando cada una antes de '
            'seguir: primero el ASM en Deeds-FsM con su tabla de estados, luego el registro de estados en Deeds-DcS, '
            'luego la ICN y por último la OCN.')]
    S.append(PageBreak())

    # ================= PARTE 1: contador 1 en Deeds-FsM
    S.append(H1('Parte 1 · Contador 1 en Deeds-FsM (diagrama ASM)'))
    S.append(H2('1.1 Ventana "System Properties"'))
    S.append(P('Al crear un archivo nuevo, Deeds-FsM abre la ventana <b>System Properties</b> (la de tu captura). '
               'Escribe cada nombre en la casilla <b>New:</b> de su columna y pulsa <b>ADD</b>. Usa las flechas '
               'roja arriba/abajo para dejar el orden de la tabla.'))
    S.append(TBL([['Columna', 'Nombres a añadir (en este orden)'],
                  ['Inputs', 'EN, DIR'],
                  ['Outputs', 'Q2, Q1, Q0, TC'],
                  ['State Variables', 'X2, X1, X0'],
                  ['Synchronous Finite State Machine Model', 'pulsa <b>Mealy</b> (TC es una salida condicional)']],
                 [6.0 * cm, 11.0 * cm]))
    S += STEPS(['Borra los nombres de ejemplo (IN, OUT, X) con el botón de la papelera de cada columna.',
                'Añade las entradas, las salidas y las variables de estado de la tabla.',
                'Selecciona <b>Mealy</b>. Con Moore, Deeds no te dejará poner el bloque de salida condicional TC.',
                'Pulsa <b>New</b>.'])
    S.append(NOTE('El símbolo del componente FSM tiene <b>Ck</b> y <b>/Res</b> (reset activo en bajo). El ASM no '
                  'depende del flanco de reloj: el flanco descendente se implementa en Deeds-DcS (parte 2). /Res '
                  'activo en bajo coincide con RSTN.'))

    S.append(H2('1.2 Datos de cada estado'))
    S.append(P('Inserta 8 bloques de estado (<b>State Block</b>). En las propiedades de cada uno escribe el '
               'nombre y el código, y marca las salidas activas. ◆ = estado de reset (S3).'))
    S.append(trans_c1())
    S.append(Spacer(1, 0.2 * cm))
    S.append(H2('1.3 Bloques debajo de cada estado'))
    S.append(P('Todos los estados llevan la misma estructura: un <b>Decision Block</b> con la entrada EN y, en su '
               'salida 1, otro con la entrada DIR. Une los bloques con <b>Path Line</b>. Solo E7 y E1 llevan además un '
               '<b>Conditional Output Block</b> con TC:'))
    S += FIGURE('g1_plantillas', A4W, 7.5 * cm, 'Plantillas de bloque. La rama EN = 0 vuelve a la entrada del '
                                                'mismo estado.')
    S += STEPS(['Coloca los 8 estados en fila, en el orden de la secuencia: P1, E1, S3, S2, S6, S4, E7, P7. Así '
                'las flechas de avance van a la derecha y las de retroceso a la izquierda.',
                'Debajo de cada estado añade la decisión EN y, debajo, la decisión DIR.',
                'Conecta las ramas siguiendo la tabla 1.2 (columnas "EN = 0 →", "DIR = 1 →", "DIR = 0 →").',
                'En E7, inserta el bloque de salida condicional y marca en él TC, en la rama DIR = 1, antes de la '
                'flecha que va a P7. En E1, haz lo mismo en la rama DIR = 0, antes de la flecha a P1.',
                'Marca S3 como estado de reset.'])
    S.append(P('El diagrama completo terminado está en la sección 1.3 de <i>Diseno_contadores_FSM.pdf</i>.'))

    S.append(CondPageBreak(10 * cm))
    S.append(H2('1.4 Comprobar con la tabla de estados de Deeds'))
    S.append(P('Pulsa el botón <b>State Table</b> ("Show the Output and Next State Table"). Deeds genera la tabla de '
               'salidas y estado siguiente a partir de tu dibujo. Debe coincidir con esta:'))
    S.append(tabla_c1())
    S.append(H2('1.5 Simular el ASM'))
    S.append(P('Abre el diagrama de tiempos de Deeds-FsM, activa el reset un instante, pon EN y DIR como en la '
               'tabla 2.6 (parte 2) y avanza el reloj ciclo a ciclo. El estado y las salidas deben coincidir con esa '
               'tabla. En Deeds-FsM el reloj cuenta en el flanco de subida, pero la secuencia de estados es la misma.'))
    S += CHECK(['Tras el reset: S3, Q = 011, TC = 0.',
                'TC = 1 solo en E7 con EN = 1, DIR = 1, y solo durante un ciclo.',
                'Con EN = 0 el estado no cambia.'])

    # ================= PARTE 2: contador 1 en Deeds-DcS
    S.append(PageBreak())
    S.append(H1('Parte 2 · Contador 1 en Deeds-DcS (esquemático)'))
    S.append(H2('2.1 Componentes'))
    S.append(TBL([['Cantidad', 'Componente Deeds', 'Uso'],
                  ['4', 'Input Switch', 'EN, DIR, RSTN (y CLK si quieres dar flancos a mano)'],
                  ['1', 'Clock Generator (o Input Push-Button)', 'CLK. Con el pulsador avanzas flanco a flanco.'],
                  ['3', 'Flip-flop D (Net)', 'Registro de estados FF2, FF1, FF0 (flanco descendente)'],
                  ['2', 'NOT', '~EN, ~DIR'],
                  ['7 / 4 / 3 / 2', 'AND (2 / 3 / 4 / 5 Inputs)', 'Términos producto de la ICN y la OCN'],
                  ['3 / 3', 'OR (4 Inputs) / OR (2 Inputs)', 'Sumas de iX2, iX1, iX0 / Q1, Q0, TC'],
                  ['4', 'Output (1-bit) o LED', 'Q2, Q1, Q0, TC']],
                 [2.4 * cm, 6.0 * cm, 8.6 * cm]))
    S.append(H2('2.2 Montaje del registro de estados (hazlo primero)'))
    S += STEPS(['Coloca los 3 × Flip-flop D (Net) uno debajo de otro y etiquétalos FF2 (arriba), FF1 y FF0.',
                'Une las entradas de reloj (Ck) de los tres al CLK.',
                'Reset al estado S3 = 011: RSTN va a la entrada <b>CL</b> de FF2 y a la entrada <b>PR</b> de FF1 y '
                'FF0. Las dos son activas en bajo, así que RSTN se conecta directamente.',
                'Pon a 1 lógico las entradas de inicialización que sobran: <b>PR de FF2</b>, <b>CL de FF1</b> y '
                '<b>CL de FF0</b>. No las dejes al aire.',
                'Pon una etiqueta (Label) a cada salida: Q de FFk = <b>Xk</b> y /Q de FFk = <b>~Xk</b>. Así no '
                'necesitas inversores para las variables de estado.',
                'Prueba rápida: con RSTN = 0 tienes que leer X2 X1 X0 = 011.'])
    S.append(H2('2.3 Entradas negadas'))
    S += STEPS(['EN → NOT1 → <b>~EN</b>;  DIR → NOT2 → <b>~DIR</b>.'])
    S.append(H2('2.4 Puertas de la ICN y la OCN (lista de conexiones)'))
    S.append(P('Monta las puertas en el orden de la tabla. "Entradas" dice qué señal va a cada pin. "Va a" dice '
               'dónde conectar la salida. Los identificadores (A1, OR1…) son los mismos que aparecen en morado en el '
               'esquemático de <i>Diseno_contadores_FSM.pdf</i>. La lista está comprobada automáticamente contra las ecuaciones del diseño.'))
    S.append(gates_table(C1_GATES))
    S.append(Spacer(1, 0.2 * cm))
    S.append(P('Q2 no lleva puerta: une la salida Q2 directamente a X2 (salida Q de FF2). El esquemático completo '
               'está en la sección 1.8 de <i>Diseno_contadores_FSM.pdf</i>.'))
    S += CHECK(['Ninguna entrada de puerta queda sin conectar.',
                'Has usado flip-flops <b>(Net)</b>, no (Pet).',
                'Las PR/CL que no usa el reset están a 1.'])

    # ================= PARTE 3: simulación contador 1
    S.append(H2('2.5 Simulación en Deeds-DcS'))
    S.append(P('Abre el diagrama de tiempos (Timing Diagram), añade las señales RSTN, CLK, EN, DIR, Q2, Q1, Q0 y TC, '
               'y reproduce esta secuencia. En cada paso, cambia EN y DIR cuando CLK está en alto, comprueba TC (es '
               'Mealy y reacciona en el momento) y da un flanco de bajada.'))
    S.append(P('2.6 Secuencia de prueba del contador 1 (valores antes de cada flanco descendente)', 'h2'))
    S.append(seq_c1())
    S += FIGURE('c1_tiempos', A4W, 6 * cm, 'Forma de onda esperada (la misma secuencia).')

    # ================= PARTE 4: contador 2 en Deeds-FsM
    S.append(PageBreak())
    S.append(H1('Parte 3 · Contador 2 en Deeds-FsM (diagrama ASM)'))
    S.append(H2('3.1 Ventana "System Properties"'))
    S.append(TBL([['Columna', 'Nombres a añadir (en este orden)'],
                  ['Inputs', 'LOAD, DIR, D3, D2, D1, D0'],
                  ['Outputs', 'Q3, Q2, Q1, Q0, TC'],
                  ['State Variables', 'X4, X3, X2, X1, X0'],
                  ['Synchronous Finite State Machine Model', 'pulsa <b>Moore</b>']],
                 [6.0 * cm, 11.0 * cm]))
    S.append(NOTE('El componente FSM de Deeds tiene /Res activo en bajo. El contador 2 tiene RST activo en alto, así '
                  'que, si usas el .fsm como componente en Deeds-DcS, pon un NOT entre RST y /Res.'))
    S.append(H2('3.2 Datos de cada estado'))
    S.append(P('12 bloques de estado. TC se marca <b>dentro</b> de los estados S0T y S9T (Moore). ◆ = estado de reset.'))
    S.append(trans_c2())
    S.append(H2('3.3 Bloques debajo de cada estado'))
    S.append(P('Los bloques de decisión de Deeds-FsM evalúan <b>una sola entrada</b>, así que la condición de dato '
               'BCD válido (VAL = ~D3 + ~D2·~D1) se dibuja con tres decisiones simples, D3, D2 y D1. Cada estado lleva '
               'este bloque:'))
    S += FIGURE('g2_plantilla', A4W, 10.5 * cm, 'Bloque de un estado del contador 2. "anterior" y "siguiente" son '
                                                'los estados de las columnas DIR = 0 y DIR = 1 de la tabla 3.2.')
    S.append(P('Los caminos de carga válida terminan en dos subárboles comunes, <b>T0</b> (D3 = 0) y <b>T8</b> '
               '(D3 = 1, D2 = 0, D1 = 0), que eligen el estado cuyo valor es D3..D0:'))
    S += FIGURE('g2_subarboles', A4W, 7.5 * cm, 'Subárboles de carga T0 y T8.')
    S += STEPS(['Dibuja los 12 estados en fila: S0, S0T, S1 … S8, S9T, S9.',
                'Debajo de cada estado copia la plantilla (Copy/Paste ahorra mucho trabajo) y conecta su DIR con la '
                'tabla 3.2.',
                'Dibuja los subárboles T0 y T8 <b>una sola vez</b> y lleva a ellos, con Path Line, las ramas "T0" y '
                '"T8" de cada estado.',
                'Si Deeds marca un error de camino al unir varias flechas en el mismo bloque de decisión ("Error On '
                'Logic path"), copia los subárboles debajo de cada estado. El comportamiento es el mismo, solo cambia '
                'el tamaño del dibujo.',
                'Marca S3 como estado de reset.'])
    S.append(H2('3.4 Comprobar con la tabla de estados de Deeds'))
    S.append(P('Pulsa <b>State Table</b>. Deeds desarrolla las decisiones sobre D3..D0 en muchas filas. Compara '
               'el estado siguiente con la tabla 2.5 de <i>Diseno_contadores_FSM.pdf</i>: con LOAD = 0, o con dato '
               '10 a 15, se cuenta según DIR; con dato 0 a 9 se va al estado de ese valor (S0T o S9T cuando DIR '
               'coincide con el sentido de TC).'))

    # ================= PARTE 5: contador 2 en Deeds-DcS
    S.append(PageBreak())
    S.append(H1('Parte 4 · Contador 2 en Deeds-DcS (esquemático)'))
    S.append(H2('4.1 Componentes'))
    S.append(TBL([['Cantidad', 'Componente Deeds', 'Uso'],
                  ['7', 'Input Switch (o Input 4 Dip-Sw para D3..D0)', 'RST, LOAD, DIR, D3, D2, D1, D0'],
                  ['1', 'Clock Generator (o Input Push-Button)', 'CLK'],
                  ['5', 'Flip-flop D (Pet)', 'Registro de estados FF4 … FF0 (flanco ascendente)'],
                  ['3', 'NOT', '~DIR, ~RST, ~LV'],
                  ['10 / 9 / 4 / 1', 'AND (2 / 3 / 4 / 5 Inputs)', 'Red de conteo, selección, LV e iX4'],
                  ['6 / 1 / 2', 'OR (2 / 4 / 5 Inputs)', 'Sumas'],
                  ['1 / 1', 'NAND (2 Inputs) / NOR (4 Inputs)', 'VAL / detección de 0 en iX4'],
                  ['5 (+1)', 'Output (1-bit) o LED (+ Hex Display opcional)', 'Q3..Q0, TC (y el dígito en hexadecimal)']],
                 [2.4 * cm, 6.4 * cm, 8.2 * cm]))
    S.append(H2('4.2 Registro de estados (hazlo primero)'))
    S += STEPS(['Coloca 5 × Flip-flop D (Pet): FF3, FF2, FF1, FF0 y FF4 (el bit de TC). Une todos los Ck a CLK.',
                'RST → NOT2 → <b>~RST</b>. ~RST va a <b>CL</b> de FF4, FF3, FF2 y a <b>PR</b> de FF1, FF0 '
                '(reset a 0 0011 = 3).',
                'Pon a 1 lógico: PR de FF4, FF3, FF2 y CL de FF1, FF0.',
                'Etiquetas: Q de FFk = <b>Xk</b>, /Q de FFk = <b>~Xk</b> (k = 0..3). Q de FF4 = X4 = <b>TC</b>.',
                'OCN: une Q3..Q0 a X3..X0 y TC a X4. No hay puertas.',
                'Prueba rápida: con RST = 1 tienes que leer Q = 0011 y TC = 0.'])
    S.append(H2('4.3 Puertas (lista de conexiones)'))
    S.append(P('Orden recomendado: red de conteo (A1 a OR3), validación y LV (OR4, NAND1, A14, NOT3), selección '
               'por bit (A15 a OR8) y bit de TC (A23 a OR9). Los identificadores son los mismos que aparecen en morado '
               'en el esquemático de <i>Diseno_contadores_FSM.pdf</i>. La lista está comprobada automáticamente contra '
               'las ecuaciones del diseño.'))
    S.append(gates_table(C2_GATES))
    S.append(Spacer(1, 0.2 * cm))
    S.append(P('A8 (~DIR·X3·~X0) se comparte entre C2 y C1, igual que en el esquemático. Las selecciones A15 a OR8 también pueden hacerse con 4 × <b>Multiplexer 2->1</b> '
               '(selector LV, entrada 0 = Ck, entrada 1 = Dk). El esquemático completo está en la sección 2.8 de '
               '<i>Diseno_contadores_FSM.pdf</i>.'))
    S += CHECK(['Has usado flip-flops <b>(Pet)</b>.',
                'FF4 recibe iX4 (salida de OR9), no TC.',
                'Las PR/CL que no usa el reset están a 1.'])
    S.append(H2('4.4 Simulación en Deeds-DcS'))
    S.append(P('Añade al diagrama de tiempos RST, CLK, LOAD, DIR, D3..D0, Q3..Q0 y TC. Cambia las entradas con CLK en '
               'bajo y lee las salidas después de cada flanco de subida:'))
    S.append(seq_c2())
    S += FIGURE('c2_tiempos', A4W, 5 * cm, 'Forma de onda esperada (la misma secuencia).')

    # ================= PARTE 6: problemas frecuentes
    S.append(CondPageBreak(9 * cm))
    S.append(H1('Problemas frecuentes'))
    S.append(TBL([['Síntoma', 'Causa probable', 'Solución'],
                  ['Las salidas salen en gris o indefinidas', 'No se ha activado el reset, o hay PR/CL al aire',
                   'Activa RSTN = 0 (o RST = 1) al principio; pon a 1 las PR/CL no usadas'],
                  ['Tras el reset no sale 3', 'Reset en la entrada equivocada', 'Contador 1: CL en FF2, PR en FF1 y '
                   'FF0. Contador 2: CL en FF4, FF3, FF2, PR en FF1 y FF0'],
                  ['El contador 1 cambia en el flanco de subida', 'Flip-flops (Pet)', 'Cámbialos por Flip-flop D (Net)'],
                  ['El contador 1 salta de 7 a otro valor con DIR = 1', 'Error en iX0 o iX1', 'Revisa A9 a OR3 y A5 a '
                   'OR2 con la lista; P7 debe ser 101'],
                  ['TC dura más de un ciclo (contador 1)', 'Falta el estado P7/P1 o A15/A16 mal conectadas',
                   'Comprueba que E7 (111) pasa a P7 (101)'],
                  ['El contador 2 carga valores 10 a 15', 'VAL mal conectada', 'NAND1 = NOT(D3·(D2+D1)); A14 = LOAD·VAL'],
                  ['TC del contador 2 sale en 9 al bajar', 'iX4 usa DIR al revés', 'A23 usa DIR y A24 usa ~DIR'],
                  ['Deeds-FsM no deja poner TC condicional', 'Modelo Moore elegido', 'System Properties → Mealy '
                   '(solo contador 1)']],
                 [5.0 * cm, 5.0 * cm, 7.0 * cm]))
    S.append(Spacer(1, 0.3 * cm))
    S.append(P('<b>Comprobación cruzada opcional:</b> Deeds-DcS permite insertar un archivo .fsm como componente '
               '("FSM Component (*.fsm)"). Si colocas tu contador1.fsm junto al circuito de puertas, con las mismas '
               'entradas, las salidas de los dos deben coincidir. El componente FSM usa reloj por flanco de subida y '
               '/Res activo en bajo: para el contador 1, dale el reloj a través de un NOT; para el contador 2, pon un '
               'NOT entre RST y /Res.'))

    doc = BaseDocTemplate(OUTPDF, title='Guía de montaje en Deeds', author='Bookwork')
    doc.addPageTemplates(templates())
    doc.build(S)
    print('PDF generado:', os.path.abspath(OUTPDF))


if __name__ == '__main__':
    build()
