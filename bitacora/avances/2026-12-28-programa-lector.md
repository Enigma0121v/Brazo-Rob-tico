# Programa lector en Python

- **Fecha:** 2026-12-28
- **Área:** programa

## Qué se hizo

Se escribió el [programa lector](../../programa/) de la etapa 0: muestra la señal en vivo, la graba y mide sus frecuencias. Incluye el código del Arduino Uno Mini y una señal simulada para probar sin hardware.

## Por qué

Luis aprobó el [plan](../../PLAN.md) y pidió el programa en Python. Tener el programa antes del AD8232 permite saber después si una falla viene del sensor.

- El Arduino numera cada muestra y agrega un control, para contar las pérdidas y descartar datos dañados.
- Se toman 250 muestras por segundo, suficientes para señales de hasta 40 Hz.
- El filtro quita 50 Hz, la frecuencia de la red eléctrica en Argentina.

## Qué sigue

- Cargar el código en el Uno Mini y grabar 10 minutos con un sensor común. Con eso se cierra la etapa 0.
- Comprar el AD8232 y pasar a la etapa 1.
