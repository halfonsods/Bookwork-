"""
Verificación de las redes ICN/OCN de los dos contadores.

Este script NO sustituye la simulación en Deeds: comprueba que las ecuaciones
obtenidas con los mapas de Karnaugh (las mismas que se cablean en el
esquemático) se comportan igual que la especificación textual del enunciado.

1. Modelo de comportamiento: la especificación escrita de forma directa (sin FSM).
2. Modelo de compuertas: registro de estados + ICN + OCN con las ecuaciones
   del documento.
Ambos se simulan con las mismas secuencias de entrada (exhaustivas por estado y
aleatorias largas) y se comparan ciclo a ciclo.

Uso:  python3 verificar.py
"""
import random

N = lambda a: 1 - a  # NOT


# =====================================================================
# CONTADOR 1: binario bidireccional no cíclico 1-3-2-6-4-7, TC Mealy
# =====================================================================
SEQ = [1, 3, 2, 6, 4, 7]


class Spec1:
    """Especificación del enunciado, escrita directamente."""

    def reset(self):
        self.idx = SEQ.index(3)
        self.fired = False  # ya se generó TC en el extremo actual

    def outputs(self, en, dr):
        tc = int(en == 1 and not self.fired and
                 ((dr == 1 and self.idx == 5) or (dr == 0 and self.idx == 0)))
        return SEQ[self.idx], tc

    def clock(self, en, dr):  # flanco descendente
        _, tc = self.outputs(en, dr)
        if en:
            if tc:
                self.fired = True  # se queda en el extremo, TC no se repite
            elif dr == 1 and self.idx < 5:
                self.idx += 1
                self.fired = False
            elif dr == 0 and self.idx > 0:
                self.idx -= 1
                self.fired = False


class Gates1:
    """Registro de estados (3 D-NET) + ICN + OCN del documento."""

    def reset(self):  # RSTN = 0: PR en FF1, FF0; CL en FF2  -> 011
        self.X2, self.X1, self.X0 = 0, 1, 1

    def ocn(self, en, dr):
        X2, X1, X0 = self.X2, self.X1, self.X0
        Q2 = X2
        Q1 = X1 | (X2 & X0)
        Q0 = X0 | (N(X2) & N(X1))
        TC = en & X0 & ((dr & X2 & X1) | (N(dr) & N(X2) & N(X1)))
        return Q2 * 4 + Q1 * 2 + Q0, TC

    def icn(self, en, dr):
        X2, X1, X0 = self.X2, self.X1, self.X0
        iX2 = (X2 & X0) | (X2 & N(en)) | (X2 & N(X1)) | (en & dr & X1 & N(X0))
        iX1 = (X1 & N(en)) | (en & dr & N(X2)) | (X1 & N(dr) & N(X0)) | (en & X2 & N(X1) & N(X0))
        iX0 = (X0 & N(en)) | (dr & X2 & X0) | (en & dr & N(X1)) | (en & N(dr) & X1 & N(X2))
        return iX2, iX1, iX0

    def outputs(self, en, dr):
        return self.ocn(en, dr)

    def clock(self, en, dr):
        self.X2, self.X1, self.X0 = self.icn(en, dr)


# =====================================================================
# CONTADOR 2: BCD bidireccional, carga paralela síncrona, TC Moore
# =====================================================================
class Spec2:
    def reset(self):
        self.v, self.tc = 3, 0

    def outputs(self):
        return self.v, self.tc

    def clock(self, load, dr, d):  # flanco ascendente
        if load and d <= 9:
            self.v = d
        else:
            self.v = (self.v + 1) % 10 if dr else (self.v - 1) % 10
        self.tc = int((dr == 1 and self.v == 9) or (dr == 0 and self.v == 0))


class Gates2:
    def reset(self):  # RST = 1 -> /RST = 0: CL en X4,X3,X2; PR en X1,X0 -> 0 0011
        self.X = [1, 1, 0, 0, 0]  # X0..X4

    def outputs(self):
        X0, X1, X2, X3, X4 = self.X
        return X3 * 8 + X2 * 4 + X1 * 2 + X0, X4  # OCN: conexiones directas

    def icn(self, load, dr, d):
        X0, X1, X2, X3, X4 = self.X
        D3, D2, D1, D0 = (d >> 3) & 1, (d >> 2) & 1, (d >> 1) & 1, d & 1
        nd = N(dr)
        # red de conteo C (BCD up/down)
        C3 = (dr & X3 & N(X0)) | (nd & X3 & X0) | (dr & X2 & X1 & X0) | \
             (nd & N(X3) & N(X2) & N(X1) & N(X0))
        C2 = (dr & X2 & N(X1)) | (nd & X2 & X0) | (X2 & X1 & N(X0)) | \
             (nd & X3 & N(X0)) | (dr & N(X2) & X1 & X0)
        C1 = (dr & X1 & N(X0)) | (nd & X1 & X0) | (nd & X3 & N(X0)) | \
             (dr & N(X3) & N(X1) & X0) | (nd & X2 & N(X1) & N(X0))
        C0 = N(X0)
        # validación BCD y selección carga/conteo
        VAL = N(D3 & (D2 | D1))
        LV = load & VAL
        iX3 = (LV & D3) | (N(LV) & C3)
        iX2 = (LV & D2) | (N(LV) & C2)
        iX1 = (LV & D1) | (N(LV) & C1)
        iX0 = (LV & D0) | (N(LV) & C0)
        iX4 = (dr & iX3 & iX0) | (nd & N(iX3 | iX2 | iX1 | iX0))
        return [iX0, iX1, iX2, iX3, iX4]

    def clock(self, load, dr, d):
        self.X = self.icn(load, dr, d)


def check1():
    a, b = Spec1(), Gates1()
    # (a) exhaustivo: cada valor/condición alcanzable x cada entrada, desde reset
    rnd = random.Random(1)
    for run in range(4000):
        a.reset(); b.reset()
        for t in range(60):
            en, dr = rnd.randint(0, 1), rnd.randint(0, 1)
            if rnd.random() < 0.02:  # reset asíncrono en medio
                a.reset(); b.reset()
            assert a.outputs(en, dr) == b.outputs(en, dr), (run, t, en, dr)
            a.clock(en, dr); b.clock(en, dr)
    # (b) casos dirigidos del enunciado
    b.reset()
    trace = []
    for en, dr in [(1, 1)] * 6 + [(0, 1)] * 2 + [(1, 1)] + [(1, 0)] * 6 + [(1, 0)] * 2:
        q, tc = b.outputs(en, dr)
        trace.append((en, dr, q, tc))
        b.clock(en, dr)
    return trace


def check2():
    a, b = Spec2(), Gates2()
    rnd = random.Random(2)
    for run in range(4000):
        a.reset(); b.reset()
        for t in range(60):
            load, dr, d = int(rnd.random() < 0.3), rnd.randint(0, 1), rnd.randint(0, 15)
            if rnd.random() < 0.02:
                a.reset(); b.reset()
            assert a.outputs() == b.outputs(), (run, t)
            a.clock(load, dr, d); b.clock(load, dr, d)
            assert a.outputs() == b.outputs(), (run, t, load, dr, d)
    # exhaustivo: cada estado alcanzable x cada combinación de entradas
    reach = set()
    for v in range(10):
        for tc in (0, 1):
            for load in (0, 1):
                for dr in (0, 1):
                    for d in range(16):
                        a.v, a.tc = v, tc
                        b.X = [v & 1, (v >> 1) & 1, (v >> 2) & 1, (v >> 3) & 1, tc]
                        a.clock(load, dr, d); b.clock(load, dr, d)
                        assert a.outputs() == b.outputs(), (v, tc, load, dr, d)
                        reach.add(a.outputs())
    return sorted(reach)


if __name__ == '__main__':
    t = check1()
    print('Contador 1: OK (ecuaciones == especificación)')
    print('  EN DIR | Q  TC   (antes de cada flanco descendente, desde reset)')
    for en, dr, q, tc in t:
        print(f'   {en}  {dr}  | {q}  {tc}')
    r = check2()
    print('Contador 2: OK (ecuaciones == especificación)')
    print('  estados (valor, TC) alcanzables:', r)
