"""Guarda y abre grabaciones en archivos CSV."""

import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

import numpy as np

from .protocolo import Configuracion

# Git ignora esta carpeta: las grabaciones son datos personales.
CARPETA = Path(__file__).resolve().parents[2] / "datos"


class Grabador:
    """Primera línea: configuración. Después, una fila por muestra recibida."""

    def __init__(self, configuracion, ruta=None):
        ahora = datetime.now()
        self.ruta = Path(ruta) if ruta else CARPETA / f"{ahora:%Y-%m-%d_%H%M%S}.csv"
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        # "x" falla si ya existe: nunca se pisa una grabación.
        self._archivo = open(self.ruta, "x", encoding="utf-8", newline="\n")
        cabecera = {"inicio": f"{ahora:%Y-%m-%dT%H:%M:%S}", **asdict(configuracion)}
        self._archivo.write(f"#{json.dumps(cabecera)}\nn,valor,suelto\n")

    def agregar(self, muestras):
        self._archivo.writelines(f"{m.n},{m.valor},{int(m.suelto)}\n" for m in muestras)
        self._archivo.flush()

    def cerrar(self):
        self._archivo.close()


@dataclass
class Grabacion:
    configuracion: Configuracion
    inicio: str
    n: np.ndarray
    valor: np.ndarray
    suelto: np.ndarray

    @property
    def segundos(self):
        return (self.n[-1] - self.n[0] + 1) / self.configuracion.hz

    @property
    def porcentaje_perdido(self):
        return 100 * (1 - len(self.n) / (self.n[-1] - self.n[0] + 1))


def abrir(ruta):
    with open(ruta, encoding="utf-8") as archivo:
        try:
            cabecera = json.loads(archivo.readline().removeprefix("#"))
            inicio = cabecera.pop("inicio")
            conf = Configuracion(**cabecera)
            archivo.readline()
            filas = [linea.split(",") for linea in archivo if linea.endswith("\n")]
            datos = np.array(filas, dtype=int).reshape(-1, 3)
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            raise ValueError(f"{ruta} no es una grabación de este programa.") from e
    if not len(datos):
        raise ValueError(f"{ruta} no tiene muestras.")
    return Grabacion(conf, inicio, datos[:, 0], datos[:, 1], datos[:, 2].astype(bool))
