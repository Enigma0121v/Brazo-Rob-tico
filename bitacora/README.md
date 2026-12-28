# Bitácora

Aquí queda anotado todo lo que pasa en el proyecto, también lo que no funciona.

| Carpeta | Qué se anota | Plantilla |
| --- | --- | --- |
| [`avances/`](avances/) | Algo que se terminó o se decidió | [Avance](avances/PLANTILLA.md) |
| [`pruebas/`](pruebas/) | Algo que se probó, con el resultado, haya salido bien o mal | [Prueba](pruebas/PLANTILLA.md) |
| [`errores/`](errores/) | Algo que falló, su causa y su solución | [Error](errores/PLANTILLA.md) |

## Cómo agregar una nota

1. Copia la plantilla en la misma carpeta con el nombre `AAAA-MM-DD-tema-corto.md`, por ejemplo `2027-01-15-lectura-del-sensor.md`.
2. Completa los campos. Si no sabes un dato, escribe "sin determinar".
3. Súbela junto con el cambio que describe.

Se usa un archivo por nota, así el nombre las ordena por fecha.

## Reglas

- Una prueba fallida se anota igual que una exitosa. Si revela un problema, se abre también una nota en `errores/` y se enlazan entre sí.
- Los resultados llevan los valores medidos, con sus unidades.
- Una nota de error no se borra al resolverse: se cambia su estado a "resuelto" y se completa la solución.
- No se escriben nombres ni datos de salud de las personas que prueban la prótesis.
