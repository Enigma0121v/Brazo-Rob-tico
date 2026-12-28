# Programa

Lector de la etapa 0 del [plan de trabajo](../PLAN.md): lee la señal del Arduino, la muestra en vivo, la graba y mide sus frecuencias. También funciona con una señal simulada, sin nada conectado.

Todavía no aprende ni da órdenes: eso es la etapa 4 y necesita grabaciones reales. Hasta ahora solo se probó con señales y placas simuladas.

![Ventana del programa con la señal simulada](visor-simulado.png)

## Instalar

Hace falta Python 3.11 o más nuevo. En Windows, al instalarlo desde [python.org](https://www.python.org/downloads/), marca "Add Python to PATH".

Abre una terminal en esta carpeta (`programa`) y ejecuta:

```
python -m pip install -r requirements.txt
```

En Linux, además hace falta el paquete `python3-tk` para abrir la ventana.

## Probar sin Arduino

```
python -m lector ver --simular
```

Se abre una ventana con una onda de 10 Hz y un parpadeo cada 5 segundos. Para terminar, ciérrala.

## Usar con el Arduino

1. Abre `arduino/lector_ondas/lector_ondas.ino` en el Arduino IDE.
2. Si vas a probar **sin el AD8232**, con otro sensor analógico en A0, cambia `#define USA_AD8232 1` por `0`. La señal del sensor no puede pasar de 5 V.
3. Elige la placa Arduino Uno Mini y su puerto, y carga el código.
4. Cierra el Monitor Serie, porque ocupa el puerto.
5. Ejecuta `python -m lector ver`.

Conexión del AD8232:

| AD8232 | Uno Mini |
| --- | --- |
| GND | GND |
| 3.3V | 3.3V, nunca 5V |
| OUTPUT | A0 |
| LO+ | D10 |
| LO- | D11 |
| SDN | sin conectar |

> **Seguridad:** con electrodos puestos, la computadora va a batería, sin cargador ni nada enchufado a la pared. Las reglas completas están en el [plan](../PLAN.md#seguridad).

## Órdenes

| Orden | Qué hace |
| --- | --- |
| `python -m lector puertos` | Lista los Arduinos conectados |
| `python -m lector ver` | Muestra la señal en vivo |
| `python -m lector ver --grabar` | La muestra y la graba |
| `python -m lector grabar --segundos 60` | Graba sin abrir la ventana |
| `python -m lector analizar ../datos/ARCHIVO.csv` | Mide pérdidas, bandas y onda dominante |

A `ver` y `grabar` se les puede agregar `--simular`, o `--puerto COM3` si hay más de un puerto.

Las grabaciones van a [`datos/`](../datos/), que no se sube a GitHub.

## Cómo leer los resultados

- **Muestras perdidas:** la meta es menos de 0,1 %.
- **Alfa:** potencia entre 8 y 12 Hz. Se compara entre situaciones, como ojos abiertos y cerrados. Un número suelto no dice nada.
- **Onda clara:** una frecuencia que supera 6 veces a sus vecinas. También puede ser una interferencia, así que no prueba que venga del cerebro.
- Los microvoltios suponen una ganancia de 1100, la del módulo AD8232 común. Con otra ganancia, la escala cambia.

## Archivos

| Archivo | Contenido |
| --- | --- |
| `arduino/lector_ondas/` | Código del Arduino |
| `lector/protocolo.py` | Formato de los datos y conteo de pérdidas |
| `lector/fuentes.py` | Lectura por USB y señal simulada |
| `lector/senal.py` | Filtros y medidas |
| `lector/grabacion.py` | Guardar y abrir grabaciones |
| `lector/visor.py` | Ventana en vivo |
| `pruebas/` | Pruebas automáticas: `python -m pip install pytest` y `python -m pytest pruebas` |
