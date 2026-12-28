# Plan de trabajo: lector de ondas cerebrales

**Objetivo de esta fase:** armar un lector de ondas cerebrales de un canal con Arduino y AD8232, y un programa que lo lea, lo muestre, lo grabe y reconozca al menos una señal voluntaria.

**Estado:** propuesta, 2026-12-28. Falta que Luis la revise. No se construyó ni se midió nada todavía.

## Qué se puede esperar del AD8232

El AD8232 está hecho para el corazón. Sirve para aprender y probar toda la cadena, pero está al límite para ondas cerebrales:

| Dato | Valor | Consecuencia |
| --- | --- | --- |
| Ruido propio, de 0,5 a 40 Hz | 14 µV pico a pico [1] | Las ondas cerebrales son de decenas de µV, así que el ruido ocupa buena parte de la señal |
| Canales | 1 | No permite comparar zonas del cerebro |
| Banda del módulo común | alrededor de 0,5 a 40 Hz [2] | Cubre las ondas alfa (8 a 12 Hz) y buena parte de las beta |
| Ganancia del módulo común | alrededor de 1100 [2] | Un Arduino de 10 bits a 5 V distingue pasos de unos 4,4 µV; con referencia de 3,3 V, unos 2,9 µV (calculado) |

Un estudio de 2023 armó un circuito propio con este chip y registró ondas alfa con los ojos cerrados. Aun así, sus autores concluyeron que podría no ser adecuado para ondas cerebrales, sobre todo por la ganancia limitada [3].

**Lo razonable es esperar** pulso, parpadeos y apretar la mandíbula con claridad, y ondas alfa si los electrodos quedan bien puestos. Eso alcanza para una orden simple, como abrir o cerrar. **No alcanza** para reconocer qué movimiento imagina la persona: esa es la tarea de la etapa 6.

Parpadeos y mandíbula son señales de ojos y músculos, no del cerebro. Se usan para probar el sistema y siempre se anotan como tales.

## Seguridad

Estas reglas valen para toda prueba con electrodos sobre una persona:

1. La computadora funciona **con batería y sin cargador**. Tampoco se conecta a monitor, impresora, red por cable ni nada enchufado a la pared.
2. El Arduino se alimenta solo de esa computadora o de pilas, nunca de un cargador de pared.
3. El AD8232 va a **3,3 V**. Su máximo absoluto es 3,6 V [1], así que 5 V puede dañarlo.
4. Antes de usar el módulo se revisa que tenga resistencias en serie con los electrodos. El fabricante pide limitar la corriente a menos de 10 µA [1].
5. Los motores no se conectan mientras haya electrodos puestos, hasta resolver el aislamiento en la etapa 5.
6. Es un prototipo experimental, no un equipo médico. No se usa para diagnosticar, ni en personas con marcapasos u otro implante electrónico, ni sobre piel lastimada.

## Etapas

Cada etapa termina cuando cumple su criterio. Los criterios numéricos son metas propuestas para este proyecto. Cada prueba se anota en la [bitácora](bitacora/), salga bien o mal.

### Etapa 0. Programa sin sensor (se puede empezar ya)

- Código de Arduino que mide a ritmo fijo, 250 muestras por segundo, y envía los datos por USB.
- Programa en Python que recibe, grafica en vivo, filtra y graba en `datos/`.
- Generador de señal simulada, para probar el programa sin nadie conectado.
- Prueba con uno de los sensores que ya tiene Luis en lugar del AD8232.

**Termina cuando:** se graban 10 minutos seguidos con menos de 0,1 % de muestras perdidas y el programa encuentra una onda simulada de 10 Hz.

### Etapa 1. Comprobar el AD8232 con el corazón

Conexión para una placa tipo Arduino Uno, sujeta a confirmar el modelo [4]:

| AD8232 | Arduino |
| --- | --- |
| GND | GND |
| 3.3V | 3.3V |
| OUTPUT | A0 |
| LO- | 11 |
| LO+ | 10 |
| SDN | sin conectar |

Se empieza por el corazón porque su señal es mucho más fuerte y fácil de reconocer. Si falla aquí, el problema es la conexión y no el cerebro.

**Termina cuando:** se ve el pulso con claridad durante 1 minuto y el ritmo coincide, con hasta 5 latidos por minuto de diferencia, con el contado a mano.

### Etapa 2. Primeras señales en la cabeza

- Electrodos adhesivos en la frente y detrás de las orejas, donde no hay pelo.
- Registrar parpadeos y mandíbula apretada, siguiendo indicaciones en pantalla.

**Termina cuando:** el programa detecta al menos 18 de 20 parpadeos pedidos, con no más de 2 falsas detecciones.

### Etapa 3. Ondas cerebrales: ojos abiertos y cerrados

- Electrodo activo en la parte de atrás de la cabeza (posición O1 u O2), con electrodo de copa y pasta conductora. Los adhesivos no agarran sobre el pelo.
- 10 pares de bloques de 30 segundos, alternando ojos abiertos y cerrados.
- Comparar la potencia entre 8 y 12 Hz, que normalmente sube al cerrar los ojos.
- Control: repetir con los electrodos sin conectar a nadie, para descartar que sea ruido.

**Termina cuando:** la potencia alfa con ojos cerrados es al menos 1,5 veces la de ojos abiertos en 8 de los 10 pares, y el control no muestra ese cambio.

**Si no se cumple** después de revisar electrodos, cables y ruido, se anota el resultado y se pasa a evaluar el sensor de la etapa 6. Es un resultado posible y útil.

### Etapa 4. Programa que aprende

- Separar las grabaciones en ventanas cortas y calcular la potencia de cada banda.
- Entrenar un modelo sencillo por persona, con una calibración corta al empezar.
- Evaluarlo con grabaciones **de otro día**, no con las usadas para entrenar.
- Incluir el estado "sin orden", para que el brazo no se mueva solo.

**Termina cuando:** acierta al menos el 80 % entre dos estados (el azar da 50 %) en una sesión de otro día.

### Etapa 5. Mover algo

- Primero un brazo simulado en pantalla, después un LED y por último un servomotor.
- Motor con alimentación separada y aislamiento entre la parte conectada a la persona y la del motor.
- Botón de parada y posición segura si se pierde la señal.

**Termina cuando:** 20 órdenes seguidas dan al menos 16 aciertos, y desconectar un electrodo detiene el movimiento siempre.

### Etapa 6. Sensor más potente y movimiento imaginado

- Pasar a un equipo de varios canales diseñado para esto, por ejemplo con el chip ADS1299 (8 canales).
- Colocar electrodos sobre la zona motora (C3, Cz y C4) y reconocer la intención de mover la mano.

Usar solo un canal también limita con equipos buenos: un trabajo de 2024 logró en promedio cerca del 67 % de aciertos con un canal en movimiento imaginado [5].

Como referencia de precio, la placa OpenBCI Cyton de 8 canales figuraba a USD 1249 y agotada al consultarla [6]. El modelo se elige al llegar a esta etapa.

## Qué comprar para empezar

| Cuándo | Qué | Para qué |
| --- | --- | --- |
| Etapa 1 | Módulo AD8232 con su cable de 3 electrodos | Lector |
| Etapa 1 | Electrodos adhesivos con gel, de broche, unos 50 | Se gastan rápido; sirven para el pecho y la frente |
| Etapa 3 | 3 electrodos de copa (oro o Ag/AgCl) y pasta conductora | Registrar sobre el pelo |
| Etapa 3 | Adaptador de los electrodos de copa al cable del módulo | Suelen traer otro conector; confirmar antes de comprar |

Conviene comprar lo de la etapa 3 recién cuando la etapa 1 funcione. Los motores y el sensor potente todavía no hacen falta.

## Datos que faltan

- Modelo exacto del Arduino: define voltajes, precisión y memoria.
- Lista de los sensores que hay: uno sirve para la etapa 0.
- Si la computadora es portátil: hace falta una con batería para la regla 1.

## Fuentes

1. [Analog Devices, hoja de datos del AD8232](https://www.analog.com/media/en/knowledge-bundles/ad8232.md)
2. [Theremino, módulo AD8232 y sus componentes](https://www.theremino.com/wp-content/uploads/files/AD8232_for_EMG_ENG.pdf)
3. [AD8232 to Biopotentials Sensors: Open Source Project and Benchmark, Electronics, 2023](https://www.mdpi.com/2079-9292/12/4/833)
4. [SparkFun, guía de conexión del AD8232](https://learn.sparkfun.com/tutorials/ad8232-heart-rate-monitor-hookup-guide/all)
5. [Clasificación de movimiento imaginado con un solo canal, arXiv, 2024](https://arxiv.org/html/2406.14179v1)
6. [OpenBCI, placa Cyton](https://shop.openbci.com/products/cyton-biosensing-board-8-channel)
