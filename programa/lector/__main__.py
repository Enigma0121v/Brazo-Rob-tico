"""Uso: python -m lector {puertos,ver,grabar,analizar}"""

import argparse
import sys
import time

from . import senal
from .fuentes import ErrorDeLectura, FuenteSerie, FuenteSimulada, puertos_usb
from .grabacion import Grabador, abrir

AVISO = (
    "SEGURIDAD: con electrodos puestos, la computadora va a batería, sin cargador\n"
    "ni nada enchufado a la pared. Es un prototipo, no un equipo médico."
)


def numero(valor, decimales=1):
    return f"{valor:.{decimales}f}".replace(".", ",")


def abrir_fuente(args):
    if args.simular:
        return FuenteSimulada()
    print("Conectando con el Arduino...")
    fuente = FuenteSerie(args.puerto)
    print(f"Conectado en {fuente.puerto}.")
    if fuente.configuracion.sensor == "ad8232":
        print(AVISO)
    return fuente


def resumen(fuente):
    c = fuente.contador
    total = c.recibidas + c.perdidas
    porcentaje = 100 * c.perdidas / total if total else 0
    print(f"Muestras: {c.recibidas}. Perdidas: {c.perdidas} ({numero(porcentaje, 3)} %).")
    if fuente.danadas:
        print(f"Líneas dañadas: {fuente.danadas}.")
    if fuente.reinicios:
        print(f"ATENCIÓN: el Arduino se reinició {fuente.reinicios} veces durante la lectura.")


def con_fuente(args, trabajo, grabar):
    fuente = abrir_fuente(args)
    grabador = None
    try:
        if grabar:
            grabador = Grabador(fuente.configuracion, args.salida)
        trabajo(fuente, grabador)
    except KeyboardInterrupt:
        print("\nDetenido.")
    finally:
        fuente.cerrar()
        if grabador:
            grabador.cerrar()
            print(f"Grabación guardada en {grabador.ruta}")
        resumen(fuente)


def ver(args):
    from .visor import Visor

    con_fuente(args, lambda f, g: Visor(f, g).mostrar(), args.grabar or args.salida)


def grabar(args):
    def trabajo(fuente, grabador):
        total = int(args.segundos * fuente.configuracion.hz)
        print(f"Grabando {numero(args.segundos, 0)} segundos. Ctrl+C para terminar antes.")
        while fuente.contador.n + 1 < total:
            muestras = [m for m in fuente.leer() if m.n < total]
            grabador.agregar(muestras)
            if muestras and muestras[-1].suelto:
                print("\rELECTRODO SUELTO    ", end="", flush=True)
            else:
                llevamos = (fuente.contador.n + 1) / fuente.configuracion.hz
                print(f"\r{min(llevamos, args.segundos):6.0f} s          ", end="", flush=True)
            time.sleep(0.05)
        print()

    con_fuente(args, trabajo, True)


def analizar(args):
    g = abrir(args.archivo)
    conf = g.configuracion
    print(f"Inicio: {g.inicio}. Sensor: {conf.sensor}. Duración: {numero(g.segundos)} s.")
    print(f"Muestras perdidas: {numero(g.porcentaje_perdido, 3)} %.")
    print(f"Tiempo con electrodo suelto: {numero(100 * g.suelto.mean())} %.")
    tope = 2**conf.bits - 1
    saturadas = ((g.valor <= 0) | (g.valor >= tope)).mean()
    if saturadas:
        print(f"ATENCIÓN: {numero(100 * saturadas)} % de las muestras está en el tope del conversor.")
    if g.segundos < senal.MINIMO_S:
        print(f"Hacen falta al menos {senal.MINIMO_S} s para analizar las frecuencias.")
        return
    f, p = senal.espectro(conf.convertir(senal.completar(g.n, g.valor)), conf.hz)
    print("Potencia por banda:")
    for nombre, potencia in senal.potencias(f, p).items():
        bajo, alto = senal.BANDAS[nombre]
        print(f"  {nombre:<6} {bajo:>2} a {alto:>2} Hz  {numero(potencia, 2):>12} {conf.unidad}²")
    hz, veces = senal.onda_dominante(f, p)
    if veces >= senal.PICO_MINIMO:
        print(f"Onda clara en {numero(hz, 2)} Hz, {numero(veces, 0)} veces sobre sus vecinas.")
    else:
        print("No hay ninguna onda que sobresalga con claridad.")


def puertos(_):
    encontrados = puertos_usb()
    for p in encontrados:
        print(f"{p.device}: {p.description}")
    if not encontrados:
        print("No hay dispositivos USB con puerto serie conectados.")


def segundos(texto):
    valor = float(texto)
    if not 0 < valor < float("inf"):
        raise argparse.ArgumentTypeError("debe ser mayor que 0")
    return valor


def main(argumentos=None):
    parser = argparse.ArgumentParser(prog="lector", description="Lector de ondas cerebrales")
    ordenes = parser.add_subparsers(dest="orden", required=True)

    ordenes.add_parser("puertos", help="lista los Arduinos conectados").set_defaults(f=puertos)

    origen = argparse.ArgumentParser(add_help=False)
    grupo = origen.add_mutually_exclusive_group()
    grupo.add_argument("--simular", action="store_true", help="usa una señal simulada")
    grupo.add_argument("--puerto", help="por ejemplo COM3 o /dev/ttyACM0")
    origen.add_argument("--salida", help="archivo donde grabar, en lugar de la carpeta datos")

    p = ordenes.add_parser("ver", parents=[origen], help="muestra la señal en vivo")
    p.add_argument("--grabar", action="store_true", help="además guarda la señal")
    p.set_defaults(f=ver)

    p = ordenes.add_parser("grabar", parents=[origen], help="graba sin abrir la ventana")
    p.add_argument("--segundos", type=segundos, default=60)
    p.set_defaults(f=grabar)

    p = ordenes.add_parser("analizar", help="mide una grabación")
    p.add_argument("archivo")
    p.set_defaults(f=analizar)

    args = parser.parse_args(argumentos)
    try:
        args.f(args)
    except (ErrorDeLectura, OSError, ValueError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
