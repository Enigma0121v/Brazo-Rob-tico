"""De dónde salen las muestras: el Arduino por USB o una señal simulada.

Las dos fuentes se usan igual: `configuracion`, `contador`, `leer()` y `cerrar()`.
"""

import queue
import threading
import time

import numpy as np
import serial
from serial.tools import list_ports

from .protocolo import Configuracion, Contador, Muestra, leer_configuracion, leer_muestra

BAUDIOS = 115200
ESPERA_INICIO_S = 10
SIN_DATOS_S = 3


class ErrorDeLectura(Exception):
    """Un problema que se le puede explicar a la persona."""


def puertos_usb():
    return [p for p in list_ports.comports() if p.vid is not None]


def elegir_puerto():
    puertos = puertos_usb()
    if len(puertos) == 1:
        return puertos[0].device
    if not puertos:
        raise ErrorDeLectura(
            "No encuentro ningún Arduino conectado. Revisa el cable USB, que debe ser de datos."
        )
    nombres = ", ".join(p.device for p in puertos)
    raise ErrorDeLectura(f"Hay varios puertos ({nombres}). Elige uno con --puerto.")


class FuenteSerie:
    """Lee el Arduino en un hilo aparte, para no perder datos mientras se dibuja."""

    def __init__(self, puerto=None):
        self.puerto = puerto or elegir_puerto()
        self.contador = Contador()
        self.danadas = 0
        self.reinicios = 0
        self._cola = queue.Queue()
        self._error = None
        self._parar = threading.Event()
        try:
            self._serie = serial.Serial(self.puerto, BAUDIOS, timeout=0.1)
        except (serial.SerialException, OSError) as e:
            raise ErrorDeLectura(
                f"No pude abrir {self.puerto}. Cierra el Monitor Serie del Arduino IDE "
                f"y prueba de nuevo. Detalle: {e}"
            ) from e
        self._resto = b""
        try:
            self.configuracion = self._esperar_configuracion()
        except (serial.SerialException, OSError) as e:
            self._serie.close()
            raise ErrorDeLectura(f"Se cortó la conexión con {self.puerto}: {e}") from e
        except ErrorDeLectura:
            self._serie.close()
            raise
        self._ultimo_dato = time.monotonic()
        self._hilo = threading.Thread(target=self._recibir, daemon=True)
        self._hilo.start()

    def _lineas(self):
        datos = self._resto + self._serie.read(max(1, self._serie.in_waiting))
        *lineas, self._resto = datos.split(b"\n")
        return [linea.strip().decode("ascii", "replace") for linea in lineas]

    def _esperar_configuracion(self):
        # Al abrir el puerto el Uno se reinicia y se presenta solo. Si no lo hace,
        # se le pide; recién a los 3 s, para no molestar a su cargador de arranque.
        inicio = time.monotonic()
        pedir = inicio + 3
        while time.monotonic() - inicio < ESPERA_INICIO_S:
            lineas = self._lineas()
            for i, linea in enumerate(lineas):
                if conf := leer_configuracion(linea):
                    # Lo que llegó junto con la configuración ya son muestras.
                    for siguiente in lineas[i + 1:]:
                        self._cola.put(siguiente)
                    return conf
            if time.monotonic() >= pedir:
                self._serie.write(b"i")
                pedir += 1
        raise ErrorDeLectura(
            f"{self.puerto} no responde como lector. ¿Cargaste lector_ondas.ino en el Arduino?"
        )

    def _recibir(self):
        try:
            while not self._parar.is_set():
                for linea in self._lineas():
                    if linea:
                        self._cola.put(linea)
        except (serial.SerialException, OSError, TypeError) as e:
            if not self._parar.is_set():
                self._error = ErrorDeLectura(f"Se cortó la conexión con {self.puerto}: {e}")

    def leer(self):
        """Devuelve las muestras que llegaron desde la última vez."""
        muestras = []
        while True:
            try:
                linea = self._cola.get_nowait()
            except queue.Empty:
                break
            if leer_configuracion(linea):
                self.reinicios += 1
                self.contador.reiniciar()
            elif datos := leer_muestra(linea):
                contador, valor, suelto = datos
                muestras.append(Muestra(self.contador.posicion(contador), valor, suelto))
            else:
                self.danadas += 1
        ahora = time.monotonic()
        if muestras:
            self._ultimo_dato = ahora
        elif self._error:
            raise self._error
        elif ahora - self._ultimo_dato > SIN_DATOS_S:
            raise ErrorDeLectura(f"El Arduino en {self.puerto} dejó de enviar datos.")
        return muestras

    def cerrar(self):
        self._parar.set()
        self._hilo.join(timeout=1)
        self._serie.close()


class SenalSimulada:
    """Imita lo que entregaría el AD8232, para probar sin nadie conectado.

    Suma una onda de 10 Hz, el ruido del chip, zumbido de la red eléctrica (50 Hz)
    y un parpadeo cada 5 s, y la convierte igual que el Arduino.
    """

    def __init__(self, configuracion, onda_hz=10.0, onda_uv=20.0, semilla=None):
        self.conf = configuracion
        self.onda_hz = onda_hz
        self.onda_uv = onda_uv  # de cero al pico
        self.azar = np.random.default_rng(semilla)

    def valores(self, desde, cantidad):
        t = np.arange(desde, desde + cantidad) / self.conf.hz
        uv = self.onda_uv * np.sin(2 * np.pi * self.onda_hz * t)
        uv += self.azar.normal(0, 14 / 6.6, cantidad)  # 14 µV pico a pico
        uv += 5 * np.sin(2 * np.pi * 50 * t)
        uv += 150 * np.exp(-(((t % 5) - 2.5) ** 2) / (2 * 0.08**2))
        mv = uv / 1000 * self.conf.ganancia + 1650  # el AD8232 centra la salida en 1,65 V
        maximo = 2**self.conf.bits - 1
        return np.clip(mv / self.conf.vref_mv * 2**self.conf.bits, 0, maximo).astype(int)


class FuenteSimulada:
    danadas = 0
    reinicios = 0

    def __init__(self, onda_hz=10.0, onda_uv=20.0, semilla=None):
        self.configuracion = Configuracion(250, 10, 5000, "simulado")
        self.contador = Contador()
        self._senal = SenalSimulada(self.configuracion, onda_hz, onda_uv, semilla)
        self._inicio = time.monotonic()

    def leer(self):
        debidas = int((time.monotonic() - self._inicio) * self.configuracion.hz)
        desde = self.contador.recibidas
        if debidas <= desde:
            return []
        valores = self._senal.valores(desde, debidas - desde)
        return [
            Muestra(self.contador.posicion((desde + i) % 65536), int(v), False)
            for i, v in enumerate(valores)
        ]

    def cerrar(self):
        pass
