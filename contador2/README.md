# Contador 2: BCD bidireccional de 4 bits con carga paralela síncrona y TC de Moore

Diseño según el método de síntesis de FSM síncronas del libro *Introduction to Digital Systems Design* (capítulo 7):

* modelo de Moore (7.1.2 a);
* diagrama ASM (7.2);
* asignación de estados alineada con las salidas (7.4.1);
* tabla de estados (7.4.2) y síntesis con mapas de variables introducidas (7.4.3 y 2.7);
* descomposición de la ICN mediante el teorema de expansión de Shannon (1.9 y 2.7.2);
* registro de estados con flip-flops **D-PET** e inicialización asíncrona con Clear y Preset (5.3.1).

---

## 0. Especificación e interfaz

| Señal | Tipo | Función |
|---|---|---|
| CLK | entrada | Reloj. Cuenta en el **flanco ascendente** (D-PET). |
| RST | entrada | Reset **activo en alto**. Lleva el contador a 3 (0011). |
| DIR | entrada síncrona | 1 = ascendente, 0 = descendente. |
| LOAD | entrada síncrona | 1 = carga paralela de D3..D0 en el siguiente flanco, con prioridad sobre el conteo. |
| D3..D0 | entradas síncronas | Dato de carga. |
| Q3..Q0 | salidas | Dígito BCD (0 a 9). |
| TC | salida **Moore** | 1 en 9 contando hacia arriba o en 0 contando hacia abajo. |

Comportamiento en cada flanco ascendente:

1. Si LOAD = 1 y D3..D0 ≤ 9, se carga Q ← D.
2. Si LOAD = 1 y D3..D0 ≥ 10, **se ignora la carga** y se cuenta normalmente (paso 3).
3. Si LOAD = 0 (o la carga es inválida), con DIR = 1 se cuenta 0 → 1 → … → 9 → 0 y con DIR = 0 se cuenta 9 → 8 → … → 0 → 9.

### Análisis previo: la lógica de TC en un modelo de Moore

En una máquina de Moore las salidas dependen **solo del estado** (7.1.4: U(n) = g(X(n))). TC no puede leer DIR directamente, porque eso la convertiría en salida condicional (Mealy). Por tanto, el estado debe recordar si el 9 o el 0 se alcanzó en el sentido que activa TC:

* **TC = 1 en el estado "9 alcanzado con DIR = 1"**: se llega desde 8 contando hacia arriba, o al cargar D = 9 con DIR = 1.
* **TC = 1 en el estado "0 alcanzado con DIR = 0"**: se llega desde 1 contando hacia abajo, o al cargar D = 0 con DIR = 0.
* En los demás casos de 9 o de 0 (9 alcanzado desde 0 hacia abajo, 0 alcanzado desde 9 hacia arriba, cargas con el otro sentido), TC = 0.

Así, el valor 9 y el valor 0 necesitan dos estados cada uno, y los valores 1 a 8 necesitan uno. En total son **12 estados**:

| Estado | Valor Q | TC |
|---|---|---|
| S0T | 0 | **1** (0 alcanzado en cuenta descendente) |
| S0 | 0 | 0 |
| S1 … S8 | 1 … 8 | 0 |
| S9 | 9 | 0 |
| S9T | 9 | **1** (9 alcanzado en cuenta ascendente) |

TC dura lo que el contador permanece en S9T o en S0T, es decir, un ciclo de reloj (en el siguiente flanco siempre se cambia de estado, salvo con una carga repetida del mismo valor). Cambia solo tras el flanco de reloj, sin pulsos espurios por cambios de DIR, como corresponde a una salida de Moore (7.5.5).

---

## 1. Diagrama ASM

Cada estado tiene la misma estructura de decisiones. Primero se mira LOAD. Si LOAD = 1, se comprueba que el dato sea BCD válido con el bloque de decisión `VAL`. Su argumento es una función booleana de las entradas, algo que el libro permite (7.2.2):

```
VAL = D̄3 + D̄2·D̄1        (VAL = 0 exactamente para D = 1010 … 1111)
```

Si la carga es válida, el camino va al conector **A** (árbol de carga). Si no, se va a la decisión DIR como en el conteo normal.

**Plantilla del bloque ASM de un estado Sk** (en S0T y S9T se escribe además `TC` dentro del rectángulo):

```mermaid
flowchart TB
    Sk["Sk<br/>(salidas Q activas)"] --> L{LOAD}
    L -->|1| V{VAL}
    L -->|0| R{DIR}
    V -->|0| R
    V -->|1| A(("A"))
    R -->|1| UP["estado siguiente hacia arriba"]
    R -->|0| DN["estado siguiente hacia abajo"]
```

**ASM completo** (en cada rectángulo están el código X4 X3 X2 X1 X0 y las salidas activas):

```mermaid
flowchart TB
    S0T["S0T (1 0000)<br/>TC"] --> l0t{LOAD}
    l0t -->|1| v0t{VAL}
    l0t -->|0| r0t{DIR}
    v0t -->|0| r0t
    v0t -->|1| a0t(("A"))
    r0t -->|1| S1
    r0t -->|0| S9

    S0["S0 (0 0000)<br/>—"] --> l0{LOAD}
    l0 -->|1| v0{VAL}
    l0 -->|0| r0{DIR}
    v0 -->|0| r0
    v0 -->|1| a0(("A"))
    r0 -->|1| S1
    r0 -->|0| S9

    S1["S1 (0 0001)<br/>Q0"] --> l1{LOAD}
    l1 -->|1| v1{VAL}
    l1 -->|0| r1{DIR}
    v1 -->|0| r1
    v1 -->|1| a1(("A"))
    r1 -->|1| S2
    r1 -->|0| S0T

    S2["S2 (0 0010)<br/>Q1"] --> l2{LOAD}
    l2 -->|1| v2{VAL}
    l2 -->|0| r2{DIR}
    v2 -->|0| r2
    v2 -->|1| a2(("A"))
    r2 -->|1| S3
    r2 -->|0| S1

    S3["◆ S3 (0 0011)<br/>Q1 Q0"] --> l3{LOAD}
    l3 -->|1| v3{VAL}
    l3 -->|0| r3{DIR}
    v3 -->|0| r3
    v3 -->|1| a3(("A"))
    r3 -->|1| S4
    r3 -->|0| S2

    S4["S4 (0 0100)<br/>Q2"] --> l4{LOAD}
    l4 -->|1| v4{VAL}
    l4 -->|0| r4{DIR}
    v4 -->|0| r4
    v4 -->|1| a4(("A"))
    r4 -->|1| S5
    r4 -->|0| S3

    S5["S5 (0 0101)<br/>Q2 Q0"] --> l5{LOAD}
    l5 -->|1| v5{VAL}
    l5 -->|0| r5{DIR}
    v5 -->|0| r5
    v5 -->|1| a5(("A"))
    r5 -->|1| S6
    r5 -->|0| S4

    S6["S6 (0 0110)<br/>Q2 Q1"] --> l6{LOAD}
    l6 -->|1| v6{VAL}
    l6 -->|0| r6{DIR}
    v6 -->|0| r6
    v6 -->|1| a6(("A"))
    r6 -->|1| S7
    r6 -->|0| S5

    S7["S7 (0 0111)<br/>Q2 Q1 Q0"] --> l7{LOAD}
    l7 -->|1| v7{VAL}
    l7 -->|0| r7{DIR}
    v7 -->|0| r7
    v7 -->|1| a7(("A"))
    r7 -->|1| S8
    r7 -->|0| S6

    S8["S8 (0 1000)<br/>Q3"] --> l8{LOAD}
    l8 -->|1| v8{VAL}
    l8 -->|0| r8{DIR}
    v8 -->|0| r8
    v8 -->|1| a8(("A"))
    r8 -->|1| S9T
    r8 -->|0| S7

    S9["S9 (0 1001)<br/>Q3 Q0"] --> l9{LOAD}
    l9 -->|1| v9{VAL}
    l9 -->|0| r9{DIR}
    v9 -->|0| r9
    v9 -->|1| a9(("A"))
    r9 -->|1| S0
    r9 -->|0| S8

    S9T["S9T (1 1001)<br/>Q3 Q0 TC"] --> l9t{LOAD}
    l9t -->|1| v9t{VAL}
    l9t -->|0| r9t{DIR}
    v9t -->|0| r9t
    v9t -->|1| a9t(("A"))
    r9t -->|1| S0
    r9t -->|0| S8
```

**Árbol de carga (conector A)**, común a todos los estados. Selecciona el estado cuyo valor es D3..D0. Con D = 0 o D = 9, DIR decide si se entra en el estado con TC. Como VAL = 1, si D3 = 1 entonces D2 = D1 = 0 y basta con mirar D0.

```mermaid
flowchart TB
    A(("A")) --> t3{D3}
    t3 -->|1| t0a{D0}
    t0a -->|0| L8["S8"]
    t0a -->|1| tda{DIR}
    tda -->|1| L9T["S9T"]
    tda -->|0| L9["S9"]
    t3 -->|0| t2{D2}
    t2 -->|0| t1a{D1}
    t2 -->|1| t1b{D1}
    t1a -->|0| t0b{D0}
    t1a -->|1| t0c{D0}
    t1b -->|0| t0d{D0}
    t1b -->|1| t0e{D0}
    t0b -->|1| L1["S1"]
    t0b -->|0| tdb{DIR}
    tdb -->|0| L0T["S0T"]
    tdb -->|1| L0["S0"]
    t0c -->|0| L2["S2"]
    t0c -->|1| L3["S3"]
    t0d -->|0| L4["S4"]
    t0d -->|1| L5["S5"]
    t0e -->|0| L6["S6"]
    t0e -->|1| L7["S7"]
```

Que caminos de estados distintos confluyan en el mismo árbol de decisiones no altera el comportamiento. Los bloques de decisión son funciones combinacionales sin tiempo (7.2.2): el siguiente estado sigue determinado por el estado actual y el camino recorrido en ese ciclo.

**Cómo dibujarlo en Deeds-FsM:**

1. Declara un modelo **Moore** (sin salidas condicionales). Declara las entradas LOAD, DIR, D3, D2, D1 y D0 y las salidas Q3, Q2, Q1, Q0 y TC.
2. Dibuja los 12 estados y marca dentro de cada uno sus salidas activas. Escribe TC solo en S0T y S9T. Marca S3 como estado de reset.
3. Debajo de cada estado coloca LOAD → VAL → DIR, según la plantilla.
4. Dibuja el árbol de carga una sola vez y une a él las ramas VAL = 1. Si tu versión de Deeds-FsM no deja unir flechas de varios estados en un bloque de decisión, o no acepta una expresión como argumento, sustituye `VAL` por las decisiones simples `D3` → `D2` → `D1` (la carga es inválida si D3 = 1 y además D2 = 1 o D1 = 1) y repite el árbol bajo cada estado. El comportamiento es el mismo.
5. Escribe los códigos de estado del apartado 2.

---

## 2. Codificación de estados y registro de estados

### Número de variables

Hay 12 estados. El mínimo es q = 4 (2⁴ = 16 ≥ 12), pero con 4 variables los estados duplicados S0T y S9T tendrían que usar códigos 1010 a 1111. Eso obliga a una OCN que traduzca esos códigos a 0000 y 1001, y complica la carga paralela.

Se elige **q = 5** y se alinean las variables de estado con las salidas, igual que en los ejemplos 1 y 2 de 7.4.4:

```
X3 X2 X1 X0 = Q3 Q2 Q1 Q0      (el valor BCD)
X4          = TC               (bit que distingue S0T/S0 y S9T/S9)
```

| Estado | X4 | X3 X2 X1 X0 |
|---|---|---|
| S0T | 1 | 0000 |
| S0 | 0 | 0000 |
| S1 … S8 | 0 | 0001 … 1000 |
| S9 | 0 | 1001 |
| S9T | 1 | 1001 |
| no usados | - | 1010 … 1111, y X4 = 1 con 0001 … 1000 |

Con esta asignación la **OCN son solo conexiones**. El coste es un flip-flop más que el mínimo, a cambio de una OCN nula y una carga paralela directa (iX3..iX0 = D3..D0).

### Registro de estados

* 5 × "Flip-flop D (Pet)" de Deeds. CLK va a la entrada de reloj de los cinco. D = iXk, Q = Xk y /Q = X̄k.
* Reset a S3 = 0 0011. Clear y Preset son activas en bajo y RST es activo en alto, así que se usa `nRST = NOT RST`:
  * FF X4, X3, X2: nRST → **CL** (fuerza 0); PR = 1.
  * FF X1, X0: nRST → **PR** (fuerza 1); CL = 1.
* El enunciado no dice si el reset es síncrono o asíncrono. Se sigue la convención del libro (Reset asíncrono sobre Clear y Preset, 5.3 y 7.4.3). Si te lo piden síncrono, añade RST como entrada de máxima prioridad en la ICN (iX = 0 0011 cuando RST = 1) y deja CL = PR = 1.

---

## 3. Tabla de estados

LV = LOAD·VAL es la condición de carga válida. Cuando LV = 0 (LOAD = 0, o LOAD = 1 con dato inválido) se cuenta según DIR. Una fila por camino del ASM:

| Estado | X4 | X3 X2 X1 X0 | LV | DIR | Q3 Q2 Q1 Q0 | TC | Sig. | iX4 | iX3 iX2 iX1 iX0 |
|---|---|---|---|---|---|---|---|---|---|
| S0T | 1 | 0 0 0 0 | 0 | 0 | 0 0 0 0 | 1 | S9 | 0 | 1 0 0 1 |
| S0T | 1 | 0 0 0 0 | 0 | 1 | 0 0 0 0 | 1 | S1 | 0 | 0 0 0 1 |
| S0T | 1 | 0 0 0 0 | 1 | - | 0 0 0 0 | 1 | A | tabla A | D3 D2 D1 D0 |
| S0 | 0 | 0 0 0 0 | 0 | 0 | 0 0 0 0 | 0 | S9 | 0 | 1 0 0 1 |
| S0 | 0 | 0 0 0 0 | 0 | 1 | 0 0 0 0 | 0 | S1 | 0 | 0 0 0 1 |
| S0 | 0 | 0 0 0 0 | 1 | - | 0 0 0 0 | 0 | A | tabla A | D3 D2 D1 D0 |
| S1 | 0 | 0 0 0 1 | 0 | 0 | 0 0 0 1 | 0 | S0T | 1 | 0 0 0 0 |
| S1 | 0 | 0 0 0 1 | 0 | 1 | 0 0 0 1 | 0 | S2 | 0 | 0 0 1 0 |
| S1 | 0 | 0 0 0 1 | 1 | - | 0 0 0 1 | 0 | A | tabla A | D3 D2 D1 D0 |
| S2 | 0 | 0 0 1 0 | 0 | 0 | 0 0 1 0 | 0 | S1 | 0 | 0 0 0 1 |
| S2 | 0 | 0 0 1 0 | 0 | 1 | 0 0 1 0 | 0 | S3 | 0 | 0 0 1 1 |
| S2 | 0 | 0 0 1 0 | 1 | - | 0 0 1 0 | 0 | A | tabla A | D3 D2 D1 D0 |
| S3 | 0 | 0 0 1 1 | 0 | 0 | 0 0 1 1 | 0 | S2 | 0 | 0 0 1 0 |
| S3 | 0 | 0 0 1 1 | 0 | 1 | 0 0 1 1 | 0 | S4 | 0 | 0 1 0 0 |
| S3 | 0 | 0 0 1 1 | 1 | - | 0 0 1 1 | 0 | A | tabla A | D3 D2 D1 D0 |
| S4 | 0 | 0 1 0 0 | 0 | 0 | 0 1 0 0 | 0 | S3 | 0 | 0 0 1 1 |
| S4 | 0 | 0 1 0 0 | 0 | 1 | 0 1 0 0 | 0 | S5 | 0 | 0 1 0 1 |
| S4 | 0 | 0 1 0 0 | 1 | - | 0 1 0 0 | 0 | A | tabla A | D3 D2 D1 D0 |
| S5 | 0 | 0 1 0 1 | 0 | 0 | 0 1 0 1 | 0 | S4 | 0 | 0 1 0 0 |
| S5 | 0 | 0 1 0 1 | 0 | 1 | 0 1 0 1 | 0 | S6 | 0 | 0 1 1 0 |
| S5 | 0 | 0 1 0 1 | 1 | - | 0 1 0 1 | 0 | A | tabla A | D3 D2 D1 D0 |
| S6 | 0 | 0 1 1 0 | 0 | 0 | 0 1 1 0 | 0 | S5 | 0 | 0 1 0 1 |
| S6 | 0 | 0 1 1 0 | 0 | 1 | 0 1 1 0 | 0 | S7 | 0 | 0 1 1 1 |
| S6 | 0 | 0 1 1 0 | 1 | - | 0 1 1 0 | 0 | A | tabla A | D3 D2 D1 D0 |
| S7 | 0 | 0 1 1 1 | 0 | 0 | 0 1 1 1 | 0 | S6 | 0 | 0 1 1 0 |
| S7 | 0 | 0 1 1 1 | 0 | 1 | 0 1 1 1 | 0 | S8 | 0 | 1 0 0 0 |
| S7 | 0 | 0 1 1 1 | 1 | - | 0 1 1 1 | 0 | A | tabla A | D3 D2 D1 D0 |
| S8 | 0 | 1 0 0 0 | 0 | 0 | 1 0 0 0 | 0 | S7 | 0 | 0 1 1 1 |
| S8 | 0 | 1 0 0 0 | 0 | 1 | 1 0 0 0 | 0 | S9T | 1 | 1 0 0 1 |
| S8 | 0 | 1 0 0 0 | 1 | - | 1 0 0 0 | 0 | A | tabla A | D3 D2 D1 D0 |
| S9 | 0 | 1 0 0 1 | 0 | 0 | 1 0 0 1 | 0 | S8 | 0 | 1 0 0 0 |
| S9 | 0 | 1 0 0 1 | 0 | 1 | 1 0 0 1 | 0 | S0 | 0 | 0 0 0 0 |
| S9 | 0 | 1 0 0 1 | 1 | - | 1 0 0 1 | 0 | A | tabla A | D3 D2 D1 D0 |
| S9T | 1 | 1 0 0 1 | 0 | 0 | 1 0 0 1 | 1 | S8 | 0 | 1 0 0 0 |
| S9T | 1 | 1 0 0 1 | 0 | 1 | 1 0 0 1 | 1 | S0 | 0 | 0 0 0 0 |
| S9T | 1 | 1 0 0 1 | 1 | - | 1 0 0 1 | 1 | A | tabla A | D3 D2 D1 D0 |

**Tabla A (camino de carga, LV = 1).** El siguiente estado no depende del estado actual:

| D3 D2 D1 D0 | DIR | Sig. | iX4 | iX3 iX2 iX1 iX0 |
|---|---|---|---|---|
| 0 0 0 0 | 0 | S0T | 1 | 0 0 0 0 |
| 0 0 0 0 | 1 | S0 | 0 | 0 0 0 0 |
| 0 0 0 1 … 1 0 0 0 | - | S1 … S8 | 0 | D3 D2 D1 D0 |
| 1 0 0 1 | 0 | S9 | 0 | 1 0 0 1 |
| 1 0 0 1 | 1 | S9T | 1 | 1 0 0 1 |
| 1 0 1 x, 1 1 x x | - | (LV = 0: se cuenta) | | |

Observaciones que simplifican la síntesis:

* Las filas de S0T y S0 (y las de S9T y S9) solo difieren en X4 y tienen el mismo siguiente estado. **iX3..iX0 no dependen de X4.**
* iX4 es 1 exactamente cuando el siguiente valor es 9 con DIR = 1 o 0 con DIR = 0, tanto en el conteo como en la carga.

---

## 4. Red combinacional de entrada (ICN, siguiente estado)

### 4.1 Descomposición (teorema de expansión, 1.9)

Se expande cada iXk (k = 0..3) respecto a la variable LV:

```
VAL = D̄3 + D̄2·D̄1 = NOT( D3·(D2 + D1) )
LV  = LOAD · VAL

iXk = LV·Dk + L̄V·Ck(X3,X2,X1,X0,DIR)        k = 0..3
```

Ck es la red de conteo BCD arriba/abajo. Equivale a un multiplexor 2→1 por bit con selector LV (2.6.6).

### 4.2 Red de conteo Ck: mapas de variables introducidas

Coordenadas X3X2 (filas) y X1X0 (columnas), en orden Gray. DIR va introducida en las celdas. Los códigos 1010 a 1111 no se alcanzan nunca y son indiferentes (-).

**C3**

| X3X2 \ X1X0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 00 | DIR̄ | 0 | 0 | 0 |
| 01 | 0 | 0 | DIR | 0 |
| 11 | - | - | - | - |
| 10 | DIR | DIR̄ | - | - |

**C2**

| X3X2 \ X1X0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 00 | 0 | 0 | DIR | 0 |
| 01 | DIR | 1 | DIR̄ | 1 |
| 11 | - | - | - | - |
| 10 | DIR̄ | 0 | - | - |

**C1**

| X3X2 \ X1X0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 00 | 0 | DIR | DIR̄ | DIR |
| 01 | DIR̄ | DIR | DIR̄ | DIR |
| 11 | - | - | - | - |
| 10 | DIR̄ | 0 | - | - |

**C0**

| X3X2 \ X1X0 | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| 00 | 1 | 0 | 0 | 1 |
| 01 | 1 | 0 | 0 | 1 |
| 11 | - | - | - | - |
| 10 | 1 | 0 | - | - |

Expresiones mínimas AND-OR, usando las indiferencias:

```
C3 = DIR·X3·X̄0 + DIR̄·X3·X0 + DIR·X2·X1·X0 + DIR̄·X̄3·X̄2·X̄1·X̄0

C2 = DIR·X2·X̄1 + DIR̄·X2·X0 + X2·X1·X̄0 + DIR̄·X3·X̄0 + DIR·X̄2·X1·X0

C1 = DIR·X1·X̄0 + DIR̄·X1·X0 + DIR̄·X3·X̄0 + DIR·X̄3·X̄1·X0 + DIR̄·X2·X̄1·X̄0

C0 = X̄0
```

El término `DIR̄·X3·X̄0` (paso 8 → 7) es común a C2 y C1 y se implementa una sola vez.

### 4.3 Siguiente valor del bit de TC (iX4)

De la tabla de estados, iX4 = 1 si el siguiente valor es 9 con DIR = 1 o 0 con DIR = 0. El siguiente valor iX3..iX0 es siempre BCD, así que 9 se detecta con iX3·iX0 (los códigos 1011, 1101 y 1111 son indiferentes):

```
iX4 = DIR·iX3·iX0  +  DIR̄·NOR(iX3, iX2, iX1, iX0)
```

---

## 5. Red combinacional de salida (OCN)

Por la asignación elegida (Moore, salidas alineadas con el estado):

```
Q3 = X3    Q2 = X2    Q1 = X1    Q0 = X0
TC = X4
```

Desarrollada sobre el estado, la lógica de TC es TC = 1 ⇔ estado ∈ {S0T, S9T}. S9T es "9 alcanzado contando hacia arriba (DIR = 1)" y S0T es "0 alcanzado contando hacia abajo (DIR = 0)".

---

## 6. Esquemático del circuito (Deeds-DcS)

```mermaid
flowchart LR
    IN["LOAD, DIR,<br/>D3..D0"] --> ICN["ICN<br/>VAL, LV, Ck,<br/>selectores, iX4"]
    ICN -->|"iX4..iX0"| REG["Registro de estados<br/>5 × Flip-flop D (Pet)<br/>Ck = CLK, CL/PR = NOT RST"]
    REG -->|"X4..X0"| OCN["OCN<br/>(conexiones)"]
    REG -->|"realimentación X3..X0"| ICN
    OCN --> OUT["Q3..Q0, TC"]
```

### Lista de componentes y conexiones

Señales auxiliares: `nRST = NOT RST`, `nDIR = NOT DIR`, `nLV = NOT LV`. Las negadas `nXk` se toman de las salidas /Q.

| Bloque | Componente Deeds | Conexiones |
|---|---|---|
| Entradas | Input ×8, Clock ×1 | RST, LOAD, DIR, D3, D2, D1, D0, (CLK) |
| Inversores | NOT ×3 | RST → nRST; DIR → nDIR; LV → nLV |
| **Registro** | Flip-flop D (Pet) ×5 | FF4, FF3, FF2: CL = nRST, PR = 1. FF1, FF0: PR = nRST, CL = 1. D = iXk y Ck = CLK en los cinco. |
| Validación | OR2, NAND2, AND2 | O1 = D2 + D1; VAL = NAND(D3, O1); LV = LOAD·VAL |
| C3 | AND3 ×2, AND4, AND5, OR4 | DIR·X3·nX0; nDIR·X3·X0; DIR·X2·X1·X0; nDIR·nX3·nX2·nX1·nX0 → C3 |
| C2 | AND3 ×4, AND4, OR5 | DIR·X2·nX1; nDIR·X2·X0; X2·X1·nX0; **K = nDIR·X3·nX0**; DIR·nX2·X1·X0 → C2 |
| C1 | AND3 ×2, AND4 ×2, OR5 | DIR·X1·nX0; nDIR·X1·X0; K (compartida); DIR·nX3·nX1·X0; nDIR·X2·nX1·nX0 → C1 |
| C0 | conexión | C0 = nX0 (salida /Q del FF0) |
| Selectores | AND2 ×8, OR2 ×4 (o 4 × Multiplexer 2→1, selector LV) | iXk = LV·Dk + nLV·Ck, k = 0..3 |
| iX4 | AND3, NOR4, AND2, OR2 | iX4 = DIR·iX3·iX0 + nDIR·NOR(iX3, iX2, iX1, iX0) |
| OCN | conexiones | Q3..Q0 = X3..X0, TC = X4 |
| Salidas | Output (LED) ×5 | Q3, Q2, Q1, Q0, TC (se puede añadir un display de 7 segmentos BCD a Q3..Q0) |

Total: 5 flip-flops, 3 inversores, 24 AND, 9 OR, 1 NAND y 1 NOR. Si tu biblioteca no tiene puertas de 5 entradas, encadena una de 4 entradas con una de 2.

---

## 7. Simulación (diagrama de tiempos en Deeds)

Pon RST = 1 un instante y luego RST = 0. Los valores se leen **después** de cada flanco ascendente:

| Ciclo | LOAD | DIR | D | Q | TC | Qué se comprueba |
|---|---|---|---|---|---|---|
| reset | - | - | - | 3 | 0 | Arranque en 3 |
| 1–5 | 0 | 1 | - | 4, 5, 6, 7, 8 | 0 | Cuenta ascendente |
| 6 | 0 | 1 | - | 9 | **1** | 9 alcanzado subiendo (S9T) |
| 7 | 0 | 1 | - | 0 | 0 | Ciclo 9 → 0 (S0, sin TC) |
| 8 | 0 | 0 | - | 9 | 0 | Ciclo 0 → 9 bajando (S9, sin TC) |
| 9–10 | 0 | 0 | - | 8, 7 | 0 | Cuenta descendente |
| 11 | 1 | 1 | 7 | 7 | 0 | Carga válida |
| 12 | 1 | 1 | 12 | 8 | 0 | Carga **no BCD ignorada**: cuenta (7 → 8) |
| 13 | 0 | 1 | - | 9 | **1** | |
| 14 | 1 | 0 | 9 | 9 | 0 | Carga de 9 con DIR = 0, sin TC |
| 15 | 1 | 1 | 9 | 9 | **1** | Carga de 9 con DIR = 1, con TC |
| 16 | 0 | 1 | - | 0 | 0 | |
| 17 | 1 | 0 | 15 | 9 | 0 | Carga no BCD ignorada: cuenta hacia abajo (0 → 9) |
| 18 | 0 | 0 | - | 8 | 0 | |

Para ver TC en 0 bajando: desde 2 con DIR = 0, el paso 2 → 1 da TC = 0 y el paso 1 → 0 da TC = 1 (S0T). La tabla se generó con `verificacion/verificar.py`, que simula estas ecuaciones de puertas contra la especificación del enunciado.
