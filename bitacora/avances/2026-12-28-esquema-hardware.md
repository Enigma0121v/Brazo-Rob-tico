# Esquema del hardware del lector

- **Fecha:** 2026-12-28
- **Área:** electrónica

## Qué se hizo

Se definió el [esquema del lector](../../electronica/esquema-lector.md): dibujo teórico, imagen de conexiones, lista de componentes y orden de armado. Luis confirmó que la placa es un Arduino Uno Mini.

Es un diseño basado en documentación publicada. No se armó ni se midió nada con hardware real.

## Por qué

- Los pines son los mismos que usa el programa: OUTPUT en A0, LO+ en 10 y LO- en 11.
- El Uno Mini tiene los pines a 1,27 mm, así que se agregaron a la lista cables con esa medida. Se descartó forzar cables comunes porque pueden dañar los conectores.
- Los electrodos se identifican por RA, LA y RL y no por color, porque los colores cambian según el fabricante.
- Los motores figuran como etapa futura, con aislamiento y batería separada, y sin modelos elegidos.

## Qué sigue

- Confirmar que los pines de la placa de Luis están a 1,27 mm.
- Comprar el AD8232, los electrodos y los cables.
- Armar el circuito y anotar las mediciones en `bitacora/pruebas/`.
