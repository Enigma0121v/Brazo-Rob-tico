# Brazo-Rob-tico

Prótesis electromecánica de brazo controlada por un programa que lee las ondas cerebrales, aprende de ellas y responde a la voluntad del portador.

## Estado

Etapa inicial. Hay un [plan de trabajo](PLAN.md) aprobado para el lector de ondas cerebrales, que empieza con un Arduino Uno Mini y un AD8232 todavía sin comprar. El [programa lector](programa/) ya funciona con señales simuladas. Falta probarlo con el Arduino real.

## Dónde está cada cosa

| Carpeta | Contenido |
| --- | --- |
| [`bitacora/`](bitacora/) | Registro de avances, pruebas y errores |
| [`mecanica/`](mecanica/) | Diseño del brazo: piezas, planos y modelos 3D |
| [`electronica/`](electronica/) | Sensores, motores, placas, conexiones y alimentación |
| [`programa/`](programa/) | Lectura de las ondas cerebrales, aprendizaje y control del brazo |
| `datos/` | Grabaciones de ondas cerebrales. Se quedan en la computadora y no se suben a GitHub |

## Cómo se trabaja

Cada cambio llega con su nota en la [bitácora](bitacora/), dentro del mismo pull request.
