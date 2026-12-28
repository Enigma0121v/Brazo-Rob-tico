# Programa lector con señales simuladas

- **Fecha:** 2026-12-28
- **Área:** programa
- **Resultado:** parcial: pasó todo lo simulado, falta el hardware real
- **Versión probada:** la de este mismo pull request

## Qué se quería comprobar

El criterio de la etapa 0: grabar 10 minutos con menos de 0,1 % de muestras perdidas y encontrar una onda simulada de 10 Hz.

## Cómo se hizo

Todo en una computadora con Linux, **sin Arduino ni sensor reales**:

1. Un programa que imita al Arduino envió 250 muestras por segundo por un puerto serie virtual durante 10 minutos, y `lector grabar` las recibió.
2. El código del Arduino se compiló para el ATmega328P y se ejecutó en el simulador simavr. Su salida se leyó con el mismo código que usa el programa.
3. Se ejecutaron las 20 pruebas automáticas con Python 3.11: `python -m pytest pruebas`.
4. Se abrió la ventana en una pantalla virtual, se cerró durante una grabación y se cortó la fuente de datos.

## Qué se esperaba

Menos de 0,1 % de pérdidas y la onda en 10 Hz.

## Qué pasó

| Prueba | Resultado |
| --- | --- |
| Grabación de 10 minutos | 150.000 muestras, 0 perdidas |
| Onda simulada de 10 Hz | encontrada en 10,00 Hz |
| Código del Arduino en simavr, modo AD8232 | 36.446 muestras, 0 perdidas |
| Código del Arduino en simavr, modo otro sensor | 37.246 muestras, 0 perdidas |
| Memoria del Arduino | 5108 bytes de programa, de 32.256 |
| Pruebas automáticas | 20 de 20 pasaron |

En el camino aparecieron dos errores, ya resueltos: [muestras descartadas al conectar](../errores/2026-12-28-muestras-descartadas-al-conectar.md) y [mensaje de error al cortarse la señal](../errores/2026-12-28-ventana-al-cortarse-la-senal.md).

## Conclusión

El programa funciona con señales simuladas. La etapa 0 sigue abierta hasta repetir la grabación con el Uno Mini. No se probó en Windows ni en macOS.
