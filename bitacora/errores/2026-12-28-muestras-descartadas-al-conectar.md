# Muestras descartadas al conectar

- **Fecha:** 2026-12-28
- **Área:** programa
- **Estado:** resuelto

## Qué falló

Si las primeras muestras llegaban junto con la configuración del Arduino, el programa las descartaba sin avisar. Fallaron 2 de las 20 pruebas automáticas.

## Cómo reproducirlo

Enviar la configuración y varias muestras en un solo bloque. Lo hace `test_puerto_serie_con_perdidas_danos_y_reinicio`.

## Causa

Al encontrar la configuración, `_esperar_configuracion` ignoraba el resto de las líneas ya leídas.

## Solución

Esas líneas ahora pasan a la cola de muestras, en `programa/lector/fuentes.py`. Las dos pruebas pasan.

## Intentos que no funcionaron

Ninguno.
