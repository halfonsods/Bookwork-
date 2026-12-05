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

Los bloques de decisión de Deeds-FsM evalúan **una sola entrada**, así que el ASM usa solo decisiones simples. Cada estado tiene la misma estructura:

* **LOAD**: con LOAD = 0 se va directamente a la decisión DIR del conteo normal.
* Con LOAD = 1, las decisiones **D3, D2 y D1** comprueban que el dato es BCD. Un dato 1010 a 1111 tiene D3 = 1 y además D2 = 1 o D1 = 1. Esos caminos se unen con LOAD = 0 en la decisión DIR, porque la carga se ignora y se cuenta.
* Con D3 = 0 el dato es 0 a 7 y el camino sigue en el subárbol común **T0**. Con D3 = 1, D2 = 0 y D1 = 0 el dato es 8 o 9 y sigue en el subárbol común **T8**.
* **DIR**: 1 lleva al estado siguiente (cuenta arriba) y 0 al anterior (cuenta abajo).

Estas decisiones equivalen a la condición de dato válido `VAL = D̄3 + D̄2·D̄1`, que es la que se usa en la ICN (apartado 4).

**ASM completo** (en cada rectángulo están el código X4 X3 X2 X1 X0 y las salidas activas; TC va dentro de S0T y S9T):

```mermaid
flowchart TB
    S0T["S0T (1 0000)<br/>TC"] --> ls0t{LOAD}
    ls0t -->|0| rs0t{DIR}
    ls0t -->|1| as0t{D3}
    as0t -->|0| t0s0t(("T0"))
    as0t -->|1| bs0t{D2}
    bs0t -->|1| rs0t
    bs0t -->|0| cs0t{D1}
    cs0t -->|1| rs0t
    cs0t -->|0| t8s0t(("T8"))
    rs0t -->|1| S1
    rs0t -->|0| S9

    S0["S0 (0 0000)<br/>—"] --> ls0{LOAD}
    ls0 -->|0| rs0{DIR}
    ls0 -->|1| as0{D3}
    as0 -->|0| t0s0(("T0"))
    as0 -->|1| bs0{D2}
    bs0 -->|1| rs0
    bs0 -->|0| cs0{D1}
    cs0 -->|1| rs0
    cs0 -->|0| t8s0(("T8"))
    rs0 -->|1| S1
    rs0 -->|0| S9

    S1["S1 (0 0001)<br/>Q0"] --> ls1{LOAD}
    ls1 -->|0| rs1{DIR}
    ls1 -->|1| as1{D3}
    as1 -->|0| t0s1(("T0"))
    as1 -->|1| bs1{D2}
    bs1 -->|1| rs1
    bs1 -->|0| cs1{D1}
    cs1 -->|1| rs1
    cs1 -->|0| t8s1(("T8"))
    rs1 -->|1| S2
    rs1 -->|0| S0T

    S2["S2 (0 0010)<br/>Q1"] --> ls2{LOAD}
    ls2 -->|0| rs2{DIR}
    ls2 -->|1| as2{D3}
    as2 -->|0| t0s2(("T0"))
    as2 -->|1| bs2{D2}
    bs2 -->|1| rs2
    bs2 -->|0| cs2{D1}
    cs2 -->|1| rs2
    cs2 -->|0| t8s2(("T8"))
    rs2 -->|1| S3
    rs2 -->|0| S1

    S3["◆ S3 (0 0011)<br/>Q1 Q0"] --> ls3{LOAD}
    ls3 -->|0| rs3{DIR}
    ls3 -->|1| as3{D3}
    as3 -->|0| t0s3(("T0"))
    as3 -->|1| bs3{D2}
    bs3 -->|1| rs3
    bs3 -->|0| cs3{D1}
    cs3 -->|1| rs3
    cs3 -->|0| t8s3(("T8"))
    rs3 -->|1| S4
    rs3 -->|0| S2

    S4["S4 (0 0100)<br/>Q2"] --> ls4{LOAD}
    ls4 -->|0| rs4{DIR}
    ls4 -->|1| as4{D3}
    as4 -->|0| t0s4(("T0"))
    as4 -->|1| bs4{D2}
    bs4 -->|1| rs4
    bs4 -->|0| cs4{D1}
    cs4 -->|1| rs4
    cs4 -->|0| t8s4(("T8"))
    rs4 -->|1| S5
    rs4 -->|0| S3

    S5["S5 (0 0101)<br/>Q2 Q0"] --> ls5{LOAD}
    ls5 -->|0| rs5{DIR}
    ls5 -->|1| as5{D3}
    as5 -->|0| t0s5(("T0"))
    as5 -->|1| bs5{D2}
    bs5 -->|1| rs5
    bs5 -->|0| cs5{D1}
    cs5 -->|1| rs5
    cs5 -->|0| t8s5(("T8"))
    rs5 -->|1| S6
    rs5 -->|0| S4

    S6["S6 (0 0110)<br/>Q2 Q1"] --> ls6{LOAD}
    ls6 -->|0| rs6{DIR}
    ls6 -->|1| as6{D3}
    as6 -->|0| t0s6(("T0"))
    as6 -->|1| bs6{D2}
    bs6 -->|1| rs6
    bs6 -->|0| cs6{D1}
    cs6 -->|1| rs6
    cs6 -->|0| t8s6(("T8"))
    rs6 -->|1| S7
    rs6 -->|0| S5

    S7["S7 (0 0111)<br/>Q2 Q1 Q0"] --> ls7{LOAD}
    ls7 -->|0| rs7{DIR}
    ls7 -->|1| as7{D3}
    as7 -->|0| t0s7(("T0"))
    as7 -->|1| bs7{D2}
    bs7 -->|1| rs7
    bs7 -->|0| cs7{D1}
    cs7 -->|1| rs7
    cs7 -->|0| t8s7(("T8"))
    rs7 -->|1| S8
    rs7 -->|0| S6

    S8["S8 (0 1000)<br/>Q3"] --> ls8{LOAD}
    ls8 -->|0| rs8{DIR}
    ls8 -->|1| as8{D3}
    as8 -->|0| t0s8(("T0"))
    as8 -->|1| bs8{D2}
    bs8 -->|1| rs8
    bs8 -->|0| cs8{D1}
    cs8 -->|1| rs8
    cs8 -->|0| t8s8(("T8"))
    rs8 -->|1| S9T
    rs8 -->|0| S7

    S9["S9 (0 1001)<br/>Q3 Q0"] --> ls9{LOAD}
    ls9 -->|0| rs9{DIR}
    ls9 -->|1| as9{D3}
    as9 -->|0| t0s9(("T0"))
    as9 -->|1| bs9{D2}
    bs9 -->|1| rs9
    bs9 -->|0| cs9{D1}
    cs9 -->|1| rs9
    cs9 -->|0| t8s9(("T8"))
    rs9 -->|1| S0
    rs9 -->|0| S8

    S9T["S9T (1 1001)<br/>Q3 Q0 TC"] --> ls9t{LOAD}
    ls9t -->|0| rs9t{DIR}
    ls9t -->|1| as9t{D3}
    as9t -->|0| t0s9t(("T0"))
    as9t -->|1| bs9t{D2}
    bs9t -->|1| rs9t
    bs9t -->|0| cs9t{D1}
    cs9t -->|1| rs9t
    cs9t -->|0| t8s9t(("T8"))
    rs9t -->|1| S0
    rs9t -->|0| S8
```

**Subárboles de carga T0 y T8**, comunes a todos los estados. Eligen el estado cuyo valor es D3..D0. Con D = 0 o D = 9, DIR decide si se entra en el estado con TC.

```mermaid
flowchart TB
    T0(("T0")) --> t2{D2}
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
    T8(("T8")) --> t0a{D0}
    t0a -->|0| L8["S8"]
    t0a -->|1| tda{DIR}
    tda -->|1| L9T["S9T"]
    tda -->|0| L9["S9"]
```

Que caminos de estados distintos confluyan en los mismos subárboles no altera el comportamiento. Los bloques de decisión son funciones combinacionales sin tiempo (7.2.2): el siguiente estado sigue determinado por el estado actual y el camino recorrido en ese ciclo.

**Cómo dibujarlo en Deeds-FsM:** el paso a paso completo está en [`Guia_montaje_Deeds.pdf`](../Guia_montaje_Deeds.pdf). Si Deeds marca "Error On Logic path" al unir varias flechas en el mismo bloque de decisión, copia los subárboles T0 y T8 debajo de cada estado; el comportamiento es el mismo.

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
| S0T | 1 | 0 0 0 0 | 1 | - | 0 0 0 0 | 1 | T0/T8 | tabla A | D3 D2 D1 D0 |
| S0 | 0 | 0 0 0 0 | 0 | 0 | 0 0 0 0 | 0 | S9 | 0 | 1 0 0 1 |
| S0 | 0 | 0 0 0 0 | 0 | 1 | 0 0 0 0 | 0 | S1 | 0 | 0 0 0 1 |
| S0 | 0 | 0 0 0 0 | 1 | - | 0 0 0 0 | 0 | T0/T8 | tabla A | D3 D2 D1 D0 |
| S1 | 0 | 0 0 0 1 | 0 | 0 | 0 0 0 1 | 0 | S0T | 1 | 0 0 0 0 |
| S1 | 0 | 0 0 0 1 | 0 | 1 | 0 0 0 1 | 0 | S2 | 0 | 0 0 1 0 |
| S1 | 0 | 0 0 0 1 | 1 | - | 0 0 0 1 | 0 | T0/T8 | tabla A | D3 D2 D1 D0 |
| S2 | 0 | 0 0 1 0 | 0 | 0 | 0 0 1 0 | 0 | S1 | 0 | 0 0 0 1 |
| S2 | 0 | 0 0 1 0 | 0 | 1 | 0 0 1 0 | 0 | S3 | 0 | 0 0 1 1 |
| S2 | 0 | 0 0 1 0 | 1 | - | 0 0 1 0 | 0 | T0/T8 | tabla A | D3 D2 D1 D0 |
| S3 | 0 | 0 0 1 1 | 0 | 0 | 0 0 1 1 | 0 | S2 | 0 | 0 0 1 0 |
| S3 | 0 | 0 0 1 1 | 0 | 1 | 0 0 1 1 | 0 | S4 | 0 | 0 1 0 0 |
| S3 | 0 | 0 0 1 1 | 1 | - | 0 0 1 1 | 0 | T0/T8 | tabla A | D3 D2 D1 D0 |
| S4 | 0 | 0 1 0 0 | 0 | 0 | 0 1 0 0 | 0 | S3 | 0 | 0 0 1 1 |
| S4 | 0 | 0 1 0 0 | 0 | 1 | 0 1 0 0 | 0 | S5 | 0 | 0 1 0 1 |
| S4 | 0 | 0 1 0 0 | 1 | - | 0 1 0 0 | 0 | T0/T8 | tabla A | D3 D2 D1 D0 |
| S5 | 0 | 0 1 0 1 | 0 | 0 | 0 1 0 1 | 0 | S4 | 0 | 0 1 0 0 |
| S5 | 0 | 0 1 0 1 | 0 | 1 | 0 1 0 1 | 0 | S6 | 0 | 0 1 1 0 |
| S5 | 0 | 0 1 0 1 | 1 | - | 0 1 0 1 | 0 | T0/T8 | tabla A | D3 D2 D1 D0 |
| S6 | 0 | 0 1 1 0 | 0 | 0 | 0 1 1 0 | 0 | S5 | 0 | 0 1 0 1 |
| S6 | 0 | 0 1 1 0 | 0 | 1 | 0 1 1 0 | 0 | S7 | 0 | 0 1 1 1 |
| S6 | 0 | 0 1 1 0 | 1 | - | 0 1 1 0 | 0 | T0/T8 | tabla A | D3 D2 D1 D0 |
| S7 | 0 | 0 1 1 1 | 0 | 0 | 0 1 1 1 | 0 | S6 | 0 | 0 1 1 0 |
| S7 | 0 | 0 1 1 1 | 0 | 1 | 0 1 1 1 | 0 | S8 | 0 | 1 0 0 0 |
| S7 | 0 | 0 1 1 1 | 1 | - | 0 1 1 1 | 0 | T0/T8 | tabla A | D3 D2 D1 D0 |
| S8 | 0 | 1 0 0 0 | 0 | 0 | 1 0 0 0 | 0 | S7 | 0 | 0 1 1 1 |
| S8 | 0 | 1 0 0 0 | 0 | 1 | 1 0 0 0 | 0 | S9T | 1 | 1 0 0 1 |
| S8 | 0 | 1 0 0 0 | 1 | - | 1 0 0 0 | 0 | T0/T8 | tabla A | D3 D2 D1 D0 |
| S9 | 0 | 1 0 0 1 | 0 | 0 | 1 0 0 1 | 0 | S8 | 0 | 1 0 0 0 |
| S9 | 0 | 1 0 0 1 | 0 | 1 | 1 0 0 1 | 0 | S0 | 0 | 0 0 0 0 |
| S9 | 0 | 1 0 0 1 | 1 | - | 1 0 0 1 | 0 | T0/T8 | tabla A | D3 D2 D1 D0 |
| S9T | 1 | 1 0 0 1 | 0 | 0 | 1 0 0 1 | 1 | S8 | 0 | 1 0 0 0 |
| S9T | 1 | 1 0 0 1 | 0 | 1 | 1 0 0 1 | 1 | S0 | 0 | 0 0 0 0 |
| S9T | 1 | 1 0 0 1 | 1 | - | 1 0 0 1 | 1 | T0/T8 | tabla A | D3 D2 D1 D0 |

**Tabla A (camino de carga, LV = 1: subárboles T0 y T8).** El siguiente estado no depende del estado actual:

| D3 D2 D1 D0 | DIR | Sig. | iX4 | iX3 iX2 iX1 iX0 |
|---|---|---|---|---|
| 0 0 0 0 | 0 | S0T | 1 | 0 0 0 0 |
| 0 0 0 0 | 1 | S0 | 0 | 0 0 0 0 |
| 0 0 0 1 … 1 0 0 0 | - | S1 … S8 | 0 | D3 D2 D1 D0 |
| 1 0 0 1 | 0 | S9 | 0 | 1 0 0 1 |
| 1 0 0 1 | 1 | S9T | 1 | 1 0 0 1 |
| 1 0 1 x, 1 1 x x | - | (dato no BCD: se cuenta) | | |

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

La misma lista, con los mismos identificadores, está en [`Guia_montaje_Deeds.pdf`](../Guia_montaje_Deeds.pdf) y aparece en morado en el esquemático de [`Diseno_contadores_FSM.pdf`](../Diseno_contadores_FSM.pdf). En esta tabla `nX` significa X negada.

Señales auxiliares: `nRST = NOT RST`, `nDIR = NOT DIR`, `nLV = NOT LV`. Las negadas `nXk` se toman de las salidas /Q.

Registro: 5 × Flip-flop D (Pet). FF4, FF3, FF2: CL = nRST, PR = 1. FF1, FF0: PR = nRST, CL = 1. D = iXk y Ck = CLK en los cinco. OCN: Q3..Q0 = X3..X0, TC = X4.

| Id | Componente Deeds | Entradas (en orden) | Salida | Va a |
|---|---|---|---|---|
| NOT1 | NOT | DIR | nDIR | buses |
| NOT2 | NOT | RST | nRST | CL de FF4, FF3, FF2 y PR de FF1, FF0 |
| A1 | AND (3 Inputs) | DIR, X3, nX0 | A1 | OR1 entrada 1 |
| A2 | AND (3 Inputs) | nDIR, X3, X0 | A2 | OR1 entrada 2 |
| A3 | AND (4 Inputs) | DIR, X2, X1, X0 | A3 | OR1 entrada 3 |
| A4 | AND (5 Inputs) | nDIR, nX3, nX2, nX1, nX0 | A4 | OR1 entrada 4 |
| OR1 | OR (4 Inputs) | A1, A2, A3, A4 | C3 | A21 entrada 2 |
| A5 | AND (3 Inputs) | DIR, X2, nX1 | A5 | OR2 entrada 1 |
| A6 | AND (3 Inputs) | nDIR, X2, X0 | A6 | OR2 entrada 2 |
| A7 | AND (3 Inputs) | X2, X1, nX0 | A7 | OR2 entrada 3 |
| A8 | AND (3 Inputs) | nDIR, X3, nX0 | A8 | OR2 entrada 4 y OR3 entrada 3 |
| A9 | AND (4 Inputs) | DIR, nX2, X1, X0 | A9 | OR2 entrada 5 |
| OR2 | OR (5 Inputs) | A5, A6, A7, A8, A9 | C2 | A19 entrada 2 |
| A10 | AND (3 Inputs) | DIR, X1, nX0 | A10 | OR3 entrada 1 |
| A11 | AND (3 Inputs) | nDIR, X1, X0 | A11 | OR3 entrada 2 |
| A12 | AND (4 Inputs) | DIR, nX3, nX1, X0 | A12 | OR3 entrada 4 |
| A13 | AND (4 Inputs) | nDIR, X2, nX1, nX0 | A13 | OR3 entrada 5 |
| OR3 | OR (5 Inputs) | A10, A11, A8, A12, A13 | C1 | A17 entrada 2 |
| — | (conexión) | nX0 | C0 | A15 entrada 2 (C0 = nX0) |
| OR4 | OR (2 Inputs) | D2, D1 | D2+D1 | NAND1 entrada 2 |
| NAND1 | NAND (2 Inputs) | D3, OR4 | VAL | A14 entrada 2 |
| A14 | AND (2 Inputs) | LOAD, VAL | LV | NOT3 y entrada 1 de A16, A18, A20, A22 |
| NOT3 | NOT | LV | nLV | entrada 1 de A15, A17, A19, A21 |
| A15 | AND (2 Inputs) | nLV, C0 | A15 | OR5 entrada 1 |
| A16 | AND (2 Inputs) | LV, D0 | A16 | OR5 entrada 2 |
| OR5 | OR (2 Inputs) | A15, A16 | iX0 | FF0 entrada D, NOR1 y A23 |
| A17 | AND (2 Inputs) | nLV, C1 | A17 | OR6 entrada 1 |
| A18 | AND (2 Inputs) | LV, D1 | A18 | OR6 entrada 2 |
| OR6 | OR (2 Inputs) | A17, A18 | iX1 | FF1 entrada D y NOR1 |
| A19 | AND (2 Inputs) | nLV, C2 | A19 | OR7 entrada 1 |
| A20 | AND (2 Inputs) | LV, D2 | A20 | OR7 entrada 2 |
| OR7 | OR (2 Inputs) | A19, A20 | iX2 | FF2 entrada D y NOR1 |
| A21 | AND (2 Inputs) | nLV, C3 | A21 | OR8 entrada 1 |
| A22 | AND (2 Inputs) | LV, D3 | A22 | OR8 entrada 2 |
| OR8 | OR (2 Inputs) | A21, A22 | iX3 | FF3 entrada D, NOR1 y A23 |
| A23 | AND (3 Inputs) | DIR, iX3, iX0 | A23 | OR9 entrada 1 |
| NOR1 | NOR (4 Inputs) | iX3, iX2, iX1, iX0 | NOR1 | A24 entrada 2 |
| A24 | AND (2 Inputs) | nDIR, NOR1 | A24 | OR9 entrada 2 |
| OR9 | OR (2 Inputs) | A23, A24 | iX4 | FF4 entrada D |

Total: 5 flip-flops, 3 inversores, 24 AND (10 de 2 entradas, 9 de 3, 4 de 4 y 1 de 5), 9 OR (6 de 2 entradas, 1 de 4 y 2 de 5), 1 NAND y 1 NOR. La puerta A8 es común a C2 y C1.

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
