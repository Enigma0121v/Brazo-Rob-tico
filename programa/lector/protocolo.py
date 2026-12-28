"""Interpreta las líneas que envía el Arduino y cuenta las muestras perdidas."""

from dataclasses import dataclass

VUELTA = 65536  # el contador del Arduino vuelve a 0 después de 65535
GANANCIA_AD8232 = 1100  # ganancia del módulo común, según sus componentes


@dataclass(frozen=True)
class Configuracion:
    hz: int
    bits: int
    vref_mv: float
    sensor: str  # "ad8232", "otro" o "simulado"

    @property
    def ganancia(self):
        return 1 if self.sensor == "otro" else GANANCIA_AD8232

    @property
    def unidad(self):
        return "mV" if self.sensor == "otro" else "µV"

    def convertir(self, valor):
        """Pasa de lecturas del conversor a la unidad de la señal de entrada."""
        mv = valor * self.vref_mv / 2**self.bits / self.ganancia
        return mv if self.sensor == "otro" else mv * 1000


@dataclass(frozen=True)
class Muestra:
    n: int  # posición desde el comienzo; los saltos son muestras perdidas
    valor: int
    suelto: bool


def control(texto):
    resultado = 0
    for byte in texto.encode("ascii"):
        resultado ^= byte
    return resultado


def leer_configuracion(linea):
    """Devuelve la configuración, o None si la línea no lo es."""
    if not linea.startswith("#lector=1;"):
        return None
    try:
        campos = dict(parte.split("=", 1) for parte in linea[1:].split(";"))
        conf = Configuracion(
            int(campos["hz"]), int(campos["bits"]), float(campos["vref_mv"]), campos["sensor"]
        )
    except (KeyError, ValueError):
        return None
    return conf if conf.hz > 0 and conf.sensor in ("ad8232", "otro") else None


def leer_muestra(linea):
    """Devuelve (contador, valor, suelto), o None si la línea llegó dañada."""
    if not linea.startswith("$") or linea[-3:-2] != "*":
        return None
    cuerpo = linea[1:-3]
    try:
        if int(linea[-2:], 16) != control(cuerpo):
            return None
        contador, valor, suelto = (int(campo) for campo in cuerpo.split(","))
    except ValueError:
        return None
    return contador, valor, bool(suelto)


class Contador:
    """Convierte el contador del Arduino en una posición que no se reinicia."""

    def __init__(self):
        self.anterior = None
        self.n = -1
        self.recibidas = 0

    def reiniciar(self):
        """El Arduino volvió a arrancar: se sigue contando desde la última."""
        self.anterior = None

    def posicion(self, contador):
        salto = 1 if self.anterior is None else (contador - self.anterior) % VUELTA
        self.anterior = contador
        self.n += salto
        self.recibidas += 1
        return self.n

    @property
    def perdidas(self):
        return self.n + 1 - self.recibidas
