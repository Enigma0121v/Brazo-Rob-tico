# Mensaje de error al cortarse la señal

- **Fecha:** 2026-12-28
- **Área:** programa
- **Estado:** resuelto

## Qué falló

Al cortarse la fuente de datos con la ventana abierta, aparecía este error antes del aviso normal:

`AttributeError: 'NoneType' object has no attribute 'interval'`

## Cómo reproducirlo

Abrir el visor y hacer que la fuente falle mientras dibuja.

## Causa

La ventana se cerraba desde adentro de `FuncAnimation`, de matplotlib, que después intentaba seguir usándola.

## Solución

El visor usa ahora un temporizador propio y lo detiene antes de cerrar, en `programa/lector/visor.py`. Se repitió el corte y solo aparece el aviso del programa.

## Intentos que no funcionaron

Ninguno.
