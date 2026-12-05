# Bookwork: diseño de contadores como máquinas de estado finito

Diseño de dos contadores con el método de síntesis de FSM síncronas del libro *Introduction to Digital Systems Design* (PDF incluido en este repositorio, capítulo 7).

**Documento principal: [`Diseno_contadores_FSM.pdf`](Diseno_contadores_FSM.pdf)**, con el proceso de diseño completo y todos los gráficos (diagramas ASM, mapas de Karnaugh, esquemáticos y diagramas de tiempos).

**Guía práctica: [`Guia_montaje_Deeds.pdf`](Guia_montaje_Deeds.pdf)**, paso a paso para dibujar los ASM en Deeds-FsM y montar los circuitos en Deeds-DcS (datos de System Properties, estados, lista de conexiones de cada puerta y secuencias de prueba).

| Carpeta | Contenido |
|---|---|
| [`figuras/`](figuras) | Gráficos del documento en SVG (vectorial) y PNG. |
| [`herramientas/`](herramientas) | Scripts que generan los gráficos y el PDF (`asm.py`, `mapas.py`, `esquemas.py`, `tiempos.py`, `generar_pdf.py`). |
| [`contador1/`](contador1/README.md) | Contador binario bidireccional **no cíclico** de 3 bits (1-3-2-6-4-7), flanco descendente, RSTN asíncrono, EN, DIR, TC **Mealy** de un solo ciclo. |
| [`contador2/`](contador2/README.md) | Contador **BCD** bidireccional de 4 bits, flanco ascendente, RST, DIR, carga paralela síncrona LOAD con validación BCD, TC **Moore**, flip-flops D. |
| [`verificacion/verificar.py`](verificacion/verificar.py) | Simulación de las ecuaciones de puertas frente a la especificación del enunciado (`python3 verificacion/verificar.py`). |

Cada diseño sigue los mismos pasos:

1. Diagrama ASM.
2. Codificación de estados y diseño del registro de estados.
3. Tabla de estados.
4. Red combinacional de entrada (ICN), con mapas de variables introducidas.
5. Red combinacional de salida (OCN).
6. Esquemático del circuito para Deeds-DcS (lista de componentes y conexiones) y secuencia de prueba para el diagrama de tiempos.

Los archivos nativos de Deeds (`.fsm` y `.pdsc`) no están incluidos. Deeds los guarda en un formato binario propio y solo funciona en Windows. Los documentos indican, bloque por bloque, cómo dibujar el ASM en Deeds-FsM y el circuito en Deeds-DcS.
