# Contador 1: binario bidireccional no cíclico de 3 bits (1-3-2-6-4-7)

Diseño según el método de síntesis de FSM síncronas del libro *Introduction to Digital Systems Design* (Donzellini, Oneto, Ponta, Anguita):

* modelo estándar de FSM: ICN, registro de estados y OCN (sección 7.1);
* diagrama ASM con bloques de estado, bloques de decisión y salidas condicionales de Mealy (secciones 7.2 y 7.2.3);
* asignación de estados (7.4.1), tabla de estados (7.4.2) y síntesis de la tabla con mapas de variables introducidas (7.4.3 y 2.7);
* inicialización asíncrona con Clear y Preset (5.3.1).

---

## 0. Especificación e interfaz

| Señal | Tipo | Función |
|---|---|---|
| CLK | entrada | Reloj. Activo en **flanco descendente** (flip-flop D-NET). |
| RSTN | entrada | Reset **asíncrono, activo en bajo**. Lleva el contador a 3 (011) con TC = 0. |
| EN | entrada síncrona | 1 = cuenta, 0 = conserva el estado (DIR no importa). |
| DIR | entrada síncrona | 1 = avance (hacia 7), 0 = retroceso (hacia 1). |
| Q2 Q1 Q0 | salidas | Valor del contador. |
| TC | salida **Mealy** | Fin de cuenta, activa un único ciclo. |

Secuencia ordenada (no cíclica): `1 → 3 → 2 → 6 → 4 → 7` (001 → 011 → 010 → 110 → 100 → 111).

### Análisis previo: ¿por qué hacen falta 8 estados si solo hay 6 valores?

Si el contador está en 7 con EN = 1 y DIR = 1, TC = 1 durante ese ciclo. En los ciclos siguientes el contador sigue en 7 con las mismas entradas, pero TC debe valer 0. Las salidas de una FSM dependen solo del estado y de las entradas actuales (sección 7.1.4: U(n) = g(X(n), I(n))). Por tanto, "7 recién alcanzado" y "7 ya señalizado" deben ser **estados distintos** aunque generen el mismo valor Q = 111. Con el valor 1 ocurre lo mismo.

| Estado | Valor Q | Significado |
|---|---|---|
| E1 | 1 (001) | Extremo inferior alcanzado; TC todavía no se ha generado |
| P1 | 1 (001) | Parado en 1; TC ya se generó |
| S3 | 3 (011) | **Estado de reset** |
| S2 | 2 (010) | |
| S6 | 6 (110) | |
| S4 | 4 (100) | |
| E7 | 7 (111) | Extremo superior alcanzado; TC todavía no se ha generado |
| P7 | 7 (111) | Parado en 7; TC ya se generó |

---

## 1. Diagrama ASM

Convenciones del libro (7.2.1 a 7.2.3):

* En el rectángulo de estado solo se escriben las salidas **activas**.
* El rombo ◆ marca el estado de reset.
* El rectángulo redondeado es la **salida condicional** (Mealy). TC solo depende del camino recorrido en las decisiones del mismo ciclo y **no** cambia la transición de estado.
* RSTN y CLK no se dibujan en el ASM.

```mermaid
flowchart TB
    S3["◆ S3 (011)<br/>Q1 Q0"] --> e3{EN}
    e3 -->|0| S3
    e3 -->|1| d3{DIR}
    d3 -->|1| S2
    d3 -->|0| E1

    S2["S2 (010)<br/>Q1"] --> e2{EN}
    e2 -->|0| S2
    e2 -->|1| d2{DIR}
    d2 -->|1| S6
    d2 -->|0| S3

    S6["S6 (110)<br/>Q2 Q1"] --> e6{EN}
    e6 -->|0| S6
    e6 -->|1| d6{DIR}
    d6 -->|1| S4
    d6 -->|0| S2

    S4["S4 (100)<br/>Q2"] --> e4{EN}
    e4 -->|0| S4
    e4 -->|1| d4{DIR}
    d4 -->|1| E7
    d4 -->|0| S6

    E7["E7 (111)<br/>Q2 Q1 Q0"] --> e7{EN}
    e7 -->|0| E7
    e7 -->|1| d7{DIR}
    d7 -->|1| c7("TC")
    c7 --> P7
    d7 -->|0| S4

    P7["P7 (101)<br/>Q2 Q1 Q0"] --> ep7{EN}
    ep7 -->|0| P7
    ep7 -->|1| dp7{DIR}
    dp7 -->|1| P7
    dp7 -->|0| S4

    E1["E1 (001)<br/>Q0"] --> e1{EN}
    e1 -->|0| E1
    e1 -->|1| d1{DIR}
    d1 -->|0| c1("TC")
    c1 --> P1
    d1 -->|1| S3

    P1["P1 (000)<br/>Q0"] --> ep1{EN}
    ep1 -->|0| P1
    ep1 -->|1| dp1{DIR}
    dp1 -->|0| P1
    dp1 -->|1| S3
```

El código entre paréntesis es la asignación X2 X1 X0 del apartado 2. Las salidas escritas dentro de cada estado son las salidas Q activas, no el código.

**Cómo dibujarlo en Deeds-FsM:**

1. Declara un modelo **Mealy** (hay una salida condicional). Declara las entradas EN y DIR y las salidas Q2, Q1, Q0 y TC.
2. Dibuja los 8 bloques de estado con su nombre. En cada uno marca las salidas Q activas de la tabla anterior.
3. Debajo de cada estado coloca un bloque de decisión `EN`. La rama 0 vuelve al mismo estado y la rama 1 va a un bloque de decisión `DIR`.
4. En E7, en la rama DIR = 1, inserta un bloque de salida condicional `TC` antes de la flecha hacia P7. En E1, insértalo en la rama DIR = 0 antes de la flecha hacia P1.
5. Marca S3 como estado de reset.
6. Escribe los códigos de estado del apartado 2. Deeds-FsM permite asignarlos a mano; si no, deja que los asigne y comprueba que coinciden.
7. Simula con el diagrama de tiempos de Deeds-FsM usando la secuencia del apartado 7.

---

## 2. Codificación de estados y registro de estados

### Número de variables

Hay 8 estados. El mínimo número de variables de estado (7.4.1) es q = 3, porque 2³ = 8. El registro de estados tiene **3 flip-flops D-NET** (sincronizados por flanco descendente), con variables X2, X1 y X0.

### Criterio de asignación

Las entradas son síncronas, así que la asignación es libre (7.4.1). Igual que en los ejemplos del libro, se **alinean las variables de estado con las salidas** para reducir la OCN a conexiones directas en la medida de lo posible:

* Los 6 estados "normales" toman como código su propio valor: S3 = 011, S2 = 010, S6 = 110, S4 = 100, E7 = 111, E1 = 001.
* Los 2 estados de parada usan las 2 combinaciones libres (000 y 101). Para P7 se elige 101, que difiere de 111 solo en X1. Para P1 se elige 000, que difiere de 001 solo en X0. Con esta elección la OCN queda muy simple.

| Estado | X2 | X1 | X0 | Q2 Q1 Q0 |
|---|---|---|---|---|
| P1 | 0 | 0 | 0 | 001 |
| E1 | 0 | 0 | 1 | 001 |
| S2 | 0 | 1 | 0 | 010 |
| S3 | 0 | 1 | 1 | 011 |
| S4 | 1 | 0 | 0 | 100 |
| P7 | 1 | 0 | 1 | 111 |
| S6 | 1 | 1 | 0 | 110 |
| E7 | 1 | 1 | 1 | 111 |

Mapa de asignación (filas X2, columnas X1 X0 en orden Gray):

| X2 \ X1X0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 0 | P1 | E1 | S3 | S2 |
| 1 | S4 | P7 | E7 | S6 |

### Registro de estados e inicialización

* 3 × "Flip-flop D (Net)" de Deeds. CLK va a la entrada de reloj de los tres. D = iXk, Q = Xk y /Q = X̄k (la salida negada ahorra inversores).
* Reset a S3 = 011 de forma asíncrona (5.3.1). Clear y Preset son activas en bajo, así que RSTN se conecta directamente:
  * FF X2: RSTN → **CL** (fuerza 0); PR = 1 (constante).
  * FF X1: RSTN → **PR** (fuerza 1); CL = 1.
  * FF X0: RSTN → **PR** (fuerza 1); CL = 1.
* En S3, TC = 0 para cualquier entrada (ver la ecuación de TC), así que se cumple "inicia en 3 con TC = 0".

---

## 3. Tabla de estados

Una fila por cada camino del ASM, como en el ejemplo 2 de la sección 7.4.4. "-" significa indiferente.

| Estado | X2 X1 X0 | EN | DIR | Q2 Q1 Q0 | TC | Sig. | iX2 iX1 iX0 |
|---|---|---|---|---|---|---|---|
| P1 | 0 0 0 | 0 | - | 0 0 1 | 0 | P1 | 0 0 0 |
| P1 | 0 0 0 | 1 | 0 | 0 0 1 | 0 | P1 | 0 0 0 |
| P1 | 0 0 0 | 1 | 1 | 0 0 1 | 0 | S3 | 0 1 1 |
| E1 | 0 0 1 | 0 | - | 0 0 1 | 0 | E1 | 0 0 1 |
| E1 | 0 0 1 | 1 | 0 | 0 0 1 | **1** | P1 | 0 0 0 |
| E1 | 0 0 1 | 1 | 1 | 0 0 1 | 0 | S3 | 0 1 1 |
| S2 | 0 1 0 | 0 | - | 0 1 0 | 0 | S2 | 0 1 0 |
| S2 | 0 1 0 | 1 | 0 | 0 1 0 | 0 | S3 | 0 1 1 |
| S2 | 0 1 0 | 1 | 1 | 0 1 0 | 0 | S6 | 1 1 0 |
| S3 | 0 1 1 | 0 | - | 0 1 1 | 0 | S3 | 0 1 1 |
| S3 | 0 1 1 | 1 | 0 | 0 1 1 | 0 | E1 | 0 0 1 |
| S3 | 0 1 1 | 1 | 1 | 0 1 1 | 0 | S2 | 0 1 0 |
| S4 | 1 0 0 | 0 | - | 1 0 0 | 0 | S4 | 1 0 0 |
| S4 | 1 0 0 | 1 | 0 | 1 0 0 | 0 | S6 | 1 1 0 |
| S4 | 1 0 0 | 1 | 1 | 1 0 0 | 0 | E7 | 1 1 1 |
| P7 | 1 0 1 | 0 | - | 1 1 1 | 0 | P7 | 1 0 1 |
| P7 | 1 0 1 | 1 | 0 | 1 1 1 | 0 | S4 | 1 0 0 |
| P7 | 1 0 1 | 1 | 1 | 1 1 1 | 0 | P7 | 1 0 1 |
| S6 | 1 1 0 | 0 | - | 1 1 0 | 0 | S6 | 1 1 0 |
| S6 | 1 1 0 | 1 | 0 | 1 1 0 | 0 | S2 | 0 1 0 |
| S6 | 1 1 0 | 1 | 1 | 1 1 0 | 0 | S4 | 1 0 0 |
| E7 | 1 1 1 | 0 | - | 1 1 1 | 0 | E7 | 1 1 1 |
| E7 | 1 1 1 | 1 | 0 | 1 1 1 | 0 | S4 | 1 0 0 |
| E7 | 1 1 1 | 1 | 1 | 1 1 1 | **1** | P7 | 1 0 1 |

---

## 4. Red combinacional de entrada (ICN, siguiente estado)

Hay 5 variables (X2, X1, X0, EN y DIR). Se usan **mapas de variables introducidas** (sección 2.7, como en 7.4.3): las variables de estado son las coordenadas y EN y DIR se escriben dentro de las celdas. Cada celda se obtiene de las 3 filas del estado:

entrada de la celda = EN̄·(valor con EN = 0) + EN·DIR̄·(valor con DIR = 0) + EN·DIR·(valor con DIR = 1)

**iX2**

| X2 \ X1X0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | EN·DIR |
| 1 | 1 | 1 | 1 | EN̄ + DIR |

**iX1**

| X2 \ X1X0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 0 | EN·DIR | EN·DIR | EN̄ + DIR | 1 |
| 1 | EN | 0 | EN̄ | EN̄ + DIR̄ |

**iX0**

| X2 \ X1X0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 0 | EN·DIR | EN̄ + DIR | EN̄ + DIR̄ | EN·DIR̄ |
| 1 | EN·DIR | EN̄ + DIR | EN̄ + DIR | 0 |

Agrupando (las celdas con "1" se usan como "1 para cualquier entrada" y cubren también los términos de las variables introducidas), se obtienen las expresiones mínimas en forma AND-OR:

```
iX2 = X2·X0  +  X2·EN̄  +  X2·X̄1  +  EN·DIR·X1·X̄0

iX1 = X1·EN̄  +  EN·DIR·X̄2  +  X1·DIR̄·X̄0  +  EN·X2·X̄1·X̄0

iX0 = X0·EN̄  +  DIR·X2·X0  +  EN·DIR·X̄1  +  EN·DIR̄·X1·X̄2
```

Lectura de algunos términos:

* `X2·X0`: en las columnas 01 y 11 de la fila X2 = 1 el valor es 1 en todos los casos.
* `X2·X̄1`: columnas 00 y 01 de la fila X2 = 1.
* `X2·EN̄`: completa la celda S6 (110) cuando EN = 0.
* `EN·DIR·X1·X̄0`: celda S2 (EN·DIR) y la parte DIR de la celda S6.

---

## 5. Red combinacional de salida (OCN)

**Salidas de valor (dependen solo del estado).** Se obtienen del mapa de asignación.

**Q2**

| X2 \ X1X0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |
| 1 | 1 | 1 | 1 | 1 |

**Q1**

| X2 \ X1X0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 0 | 0 | 0 | 1 | 1 |
| 1 | 0 | 1 | 1 | 1 |

**Q0**

| X2 \ X1X0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 0 | 1 | 1 | 1 | 0 |
| 1 | 0 | 1 | 1 | 0 |

```
Q2 = X2
Q1 = X1 + X2·X0
Q0 = X0 + X̄2·X̄1
```

**Salida condicional TC (Mealy).** Se lee directamente en el ASM. TC está en el camino EN = 1, DIR = 1 del estado E7 (111) y en el camino EN = 1, DIR = 0 del estado E1 (001):

```
TC = EN·DIR·X2·X1·X0  +  EN·DIR̄·X̄2·X̄1·X0
   = EN·X0·( DIR·X2·X1 + DIR̄·X̄2·X̄1 )
```

En los estados de parada P7 (101) y P1 (000) el término no se cumple, así que TC vuelve a 0 en los ciclos siguientes aunque EN siga a 1. Al ser una salida de Mealy, TC cambia en cuanto cambian EN o DIR, sin esperar al reloj (7.5.6).

---

## 6. Esquemático del circuito (Deeds-DcS)

Modelo de Mealy síncrono (7.1.2 c), con los tres bloques del modelo estándar.

```mermaid
flowchart LR
    IN["EN, DIR"] --> ICN["ICN<br/>(siguiente estado)"]
    ICN -->|"iX2 iX1 iX0"| REG["Registro de estados<br/>3 × Flip-flop D (Net)<br/>Ck = CLK, CL/PR = RSTN"]
    REG -->|"X2 X1 X0"| OCN["OCN"]
    REG -->|"realimentación X2 X1 X0"| ICN
    IN -->|"EN, DIR (Mealy)"| OCN
    OCN --> OUT["Q2 Q1 Q0, TC"]
```

### Lista de componentes y conexiones

La misma lista, con los mismos identificadores, está en [`Guia_montaje_Deeds.pdf`](../Guia_montaje_Deeds.pdf) y aparece en morado en el esquemático de [`Diseno_contadores_FSM.pdf`](../Diseno_contadores_FSM.pdf). En esta tabla `nX` significa X negada.

Señales auxiliares: `nEN = NOT EN`, `nDIR = NOT DIR`. Las negadas `nX2`, `nX1` y `nX0` se toman de las salidas /Q de los flip-flops.

Registro: 3 × Flip-flop D (Net). FF2: D = iX2, CL = RSTN, PR = 1. FF1: D = iX1, PR = RSTN, CL = 1. FF0: D = iX0, PR = RSTN, CL = 1. Ck = CLK en los tres. Q2 = X2 (conexión directa).

| Id | Componente Deeds | Entradas (en orden) | Salida | Va a |
|---|---|---|---|---|
| NOT1 | NOT | EN | nEN | buses |
| NOT2 | NOT | DIR | nDIR | buses |
| A1 | AND (2 Inputs) | X2, X0 | A1 | OR1 entrada 1 |
| A2 | AND (2 Inputs) | X2, nEN | A2 | OR1 entrada 2 |
| A3 | AND (2 Inputs) | X2, nX1 | A3 | OR1 entrada 3 |
| A4 | AND (4 Inputs) | EN, DIR, X1, nX0 | A4 | OR1 entrada 4 |
| OR1 | OR (4 Inputs) | A1, A2, A3, A4 | iX2 | FF2 entrada D |
| A5 | AND (2 Inputs) | X1, nEN | A5 | OR2 entrada 1 |
| A6 | AND (3 Inputs) | EN, DIR, nX2 | A6 | OR2 entrada 2 |
| A7 | AND (3 Inputs) | X1, nDIR, nX0 | A7 | OR2 entrada 3 |
| A8 | AND (4 Inputs) | EN, X2, nX1, nX0 | A8 | OR2 entrada 4 |
| OR2 | OR (4 Inputs) | A5, A6, A7, A8 | iX1 | FF1 entrada D |
| A9 | AND (2 Inputs) | X0, nEN | A9 | OR3 entrada 1 |
| A10 | AND (3 Inputs) | DIR, X2, X0 | A10 | OR3 entrada 2 |
| A11 | AND (3 Inputs) | EN, DIR, nX1 | A11 | OR3 entrada 3 |
| A12 | AND (4 Inputs) | EN, nDIR, X1, nX2 | A12 | OR3 entrada 4 |
| OR3 | OR (4 Inputs) | A9, A10, A11, A12 | iX0 | FF0 entrada D |
| A13 | AND (2 Inputs) | X2, X0 | A13 | OR4 entrada 2 |
| OR4 | OR (2 Inputs) | X1, A13 | Q1 | salida Q1 |
| A14 | AND (2 Inputs) | nX2, nX1 | A14 | OR5 entrada 2 |
| OR5 | OR (2 Inputs) | X0, A14 | Q0 | salida Q0 |
| A15 | AND (5 Inputs) | EN, DIR, X2, X1, X0 | A15 | OR6 entrada 1 |
| A16 | AND (5 Inputs) | EN, nDIR, nX2, nX1, X0 | A16 | OR6 entrada 2 |
| OR6 | OR (2 Inputs) | A15, A16 | TC | salida TC |

Total: 3 flip-flops, 2 inversores, 16 puertas AND (7 de 2 entradas, 4 de 3, 3 de 4 y 2 de 5) y 6 puertas OR (3 de 4 entradas y 3 de 2).

---

## 7. Simulación (diagrama de tiempos en Deeds)

Secuencia de prueba recomendada. Activa RSTN = 0 un instante y luego ponlo a 1. Los valores son los que hay **antes** de cada flanco descendente de CLK:

| Ciclo | EN | DIR | Q (decimal) | TC | Qué se comprueba |
|---|---|---|---|---|---|
| reset | - | - | 3 | 0 | Arranque en 3 |
| 1 | 1 | 1 | 3 | 0 | Avance |
| 2 | 1 | 1 | 2 | 0 | |
| 3 | 1 | 1 | 6 | 0 | |
| 4 | 1 | 1 | 4 | 0 | |
| 5 | 1 | 1 | 7 | **1** | TC un único ciclo al llegar a 7 |
| 6 | 1 | 1 | 7 | 0 | Detenido en 7, TC = 0 |
| 7–8 | 0 | 1 | 7 | 0 | EN = 0 conserva el estado |
| 9 | 1 | 1 | 7 | 0 | Sigue sin repetir TC |
| 10 | 1 | 0 | 7 | 0 | Retroceso |
| 11 | 1 | 0 | 4 | 0 | |
| 12 | 1 | 0 | 6 | 0 | |
| 13 | 1 | 0 | 2 | 0 | |
| 14 | 1 | 0 | 3 | 0 | |
| 15 | 1 | 0 | 1 | **1** | TC un único ciclo al llegar a 1 |
| 16–17 | 1 | 0 | 1 | 0 | Detenido en 1 |

Prueba además que, estando en 7 con EN = 1, al poner DIR = 0 entre dos flancos TC baja de inmediato (comportamiento Mealy). La tabla se generó con `verificacion/verificar.py`, que simula estas ecuaciones de puertas contra la especificación del enunciado.
