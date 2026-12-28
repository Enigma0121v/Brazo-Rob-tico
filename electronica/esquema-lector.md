# Esquema del lector: Arduino Uno Mini y AD8232

**Estado:** diseño teórico, 2026-12-28. No se armó ni se midió nada todavía.

## Esquema teórico

![Esquema teórico del hardware](imagenes/esquema-teorico.png)

## Conexiones

![Conexiones entre el Arduino Uno Mini y el AD8232](imagenes/conexiones-uno-mini-ad8232.png)

| AD8232 | Arduino Uno Mini | Para qué |
| --- | --- | --- |
| GND | GND | Tierra común |
| 3.3V | 3.3V | Alimentación. **Nunca a 5V:** el máximo absoluto del chip es 3,6 V [1] |
| OUTPUT | A0 | Señal ya amplificada |
| LO+ | 10 | Aviso de electrodo suelto (LA) |
| LO- | 11 | Aviso de electrodo suelto (RA) |
| SDN | sin conectar | Apaga el chip si se lleva a GND |

El pin AREF del Arduino también queda sin conectar. El dibujo no está a escala: hay que guiarse por el nombre impreso junto a cada pin, porque el orden puede variar entre módulos.

## Componentes

### Para armar el lector ahora

| Cantidad | Componente | Para qué | Estado |
| --- | --- | --- | --- |
| 1 | Arduino Uno Mini | Medir y enviar los datos | Disponible |
| 1 | Módulo AD8232 | Amplificar y filtrar | Previsto, sin comprar |
| 1 | Cable de 3 electrodos con ficha de 3,5 mm | Unir el cuerpo con el módulo | Suele venir con el módulo |
| 50 aprox. | Electrodos adhesivos con gel, de broche | Contacto con la piel | Sin comprar |
| 5 | Cables con punta macho de 1,27 mm y hembra de 2,54 mm | Unir el Arduino con el módulo | Sin comprar |
| 1 | Cable USB-C de datos | Conectar la computadora; los que solo cargan no sirven | Sin confirmar |
| 1 | Computadora portátil con batería | Programa y alimentación segura | Sin confirmar |
| 1 | Multímetro | Revisar tensiones y cables antes de usar | Sin confirmar |
| 1 | Tira de 6 pines macho de 2,54 mm y soldador | Solo si el módulo llega con los pines sin soldar | Según el módulo |

### Para más adelante

Las etapas son las del [plan](../PLAN.md). Ningún modelo está elegido.

| Etapa | Componente | Para qué |
| --- | --- | --- |
| 3 | 3 electrodos de copa, pasta conductora y su adaptador | Medir sobre el pelo |
| 5 | LED con resistencia de 220 Ω | Primera salida, antes del motor |
| 5 | Aislador entre el lector y los motores | Proteger a la persona |
| 5 | Placa de control, servomotor pequeño y batería propia | Primer movimiento |
| 5 | Botón de parada | Detener el movimiento |
| 6 | Lector de varios canales, por ejemplo con el chip ADS1299 | Reconocer la intención de mover la mano |

## Cuidado con los pines del Uno Mini

El Arduino UNO Mini Limited Edition tiene los pines a 1,27 mm entre sí, la mitad que un Arduino Uno común [2]. Los cables comunes no están hechos para ese espacio. Una persona que los forzó dañó un conector [3]. Algunas páginas dicen que los cables comunes sirven, pero aquí se sigue la documentación de Arduino.

Si no se consiguen los cables ya hechos, se pueden soldar 5 cables a una tira de pines macho de 1,27 mm y cubrir cada unión con tubo termocontraíble.

Si los cables comunes entran con holgura normal, la placa es otro modelo. Las conexiones por nombre de pin siguen valiendo, pero conviene confirmar el modelo.

## Electrodos

| Punta | Corazón (etapa 1) | Frente (etapa 2, propuesta) |
| --- | --- | --- |
| RA | Debajo de la clavícula derecha | Detrás de la oreja izquierda |
| LA | Debajo de la clavícula izquierda | Frente |
| RL | Parte baja del abdomen, lado derecho | Detrás de la oreja derecha |

Los colores del cable no son fiables: SparkFun usa negro para RA, azul para LA y rojo para RL [4], mientras que otra guía indica rojo, amarillo y verde [5]. Se comprueba así, con el módulo sin alimentación y sin nadie conectado: enchufar el cable, poner el multímetro en continuidad y buscar qué broche suena con cada punto RA, LA y RL del módulo.

## Orden de armado

Todos estos pasos se hacen **sin electrodos sobre una persona**.

1. Con todo desconectado, unir GND, 3.3V, OUTPUT, LO+ y LO- según la tabla.
2. Comprobar con el multímetro que no haya continuidad entre 3.3V y GND, ni entre 3.3V y 5V.
3. Medir la resistencia entre cada broche del cable y la pata del chip, o revisar el diseño del módulo. El de SparkFun trae 180 kΩ en RA y LA, y 360 kΩ en RL [6]. Si no hay resistencias en serie, no se usa sobre una persona.
4. Conectar el USB y medir la alimentación del módulo: debe dar cerca de 3,3 V. Si da cerca de 5 V, desconectar enseguida.
5. Cargar el código y comprobar que LO+ o LO- avisen que los electrodos están sueltos.

Después se sigue con la etapa 1 del plan, cumpliendo sus [reglas de seguridad](../PLAN.md#seguridad): computadora con batería, sin cargador ni nada enchufado a la pared.

**Valor esperado (calculado):** el módulo centra la señal en la mitad de su alimentación, unos 1,65 V. Con el Arduino a 5 V, eso equivale a una lectura cercana a 338 sobre 1023 cuando los electrodos están bien puestos y no hay señal.

## Fuentes

1. [Analog Devices, hoja de datos del AD8232](https://www.analog.com/media/en/knowledge-bundles/ad8232.md)
2. [Arduino, UNO Mini Limited Edition](https://docs.arduino.cc/hardware/uno-mini-le/)
3. [Hackster, robot con Arduino Uno Mini](https://www.hackster.io/alien-energy-3/what-do-i-build-next-an-arduino-uno-mini-robot-2b2d1a)
4. [SparkFun, guía de conexión del AD8232](https://learn.sparkfun.com/tutorials/ad8232-heart-rate-monitor-hookup-guide/all)
5. [Components101, módulo AD8232](https://components101.com/modules/ad8232-ecg-module)
6. [SparkFun, circuito del módulo AD8232](https://github.com/sparkfun/AD8232_Heart_Rate_Monitor/blob/master/Hardware/AD8232_Heart_Rate_Monitor.sch)

Los dibujos se pueden editar en sus versiones SVG, en [`imagenes/`](imagenes/).
