"""Filtros y medidas de la señal."""

import numpy as np
from scipy import signal

RED_HZ = 50  # frecuencia de la red eléctrica en Argentina
BANDAS = {"delta": (1, 4), "theta": (4, 8), "alfa": (8, 12), "beta": (13, 30)}

VENTANA_S = 4
MINIMO_S = 10
PICO_MINIMO = 6  # cuántas veces debe superar a sus vecinas para llamarla onda clara


def disenar_filtro(hz):
    """Deja pasar de 1 a 40 Hz y quita el zumbido de la red."""
    paso = signal.butter(2, (1, 40), "bandpass", fs=hz, output="sos")
    b, a = signal.iirnotch(RED_HZ, 30, fs=hz)
    return np.vstack([paso, signal.tf2sos(b, a)])


class FiltroEnVivo:
    """Filtra por tramos, recordando el estado entre uno y otro."""

    def __init__(self, hz):
        self._sos = disenar_filtro(hz)
        self._estado = None

    def aplicar(self, x):
        x = np.asarray(x, float)
        if not len(x):
            return x
        if self._estado is None:
            self._estado = signal.sosfilt_zi(self._sos) * x[0]
        y, self._estado = signal.sosfilt(self._sos, x, zi=self._estado)
        return y


def completar(n, valores):
    """Rellena las muestras perdidas en línea recta, para que el tiempo no se corra."""
    n = np.asarray(n)
    return np.interp(np.arange(n[0], n[-1] + 1), n, valores)


def espectro(x, hz):
    """Potencia por frecuencia, en unidades al cuadrado por Hz."""
    return signal.welch(x, hz, nperseg=min(len(x), VENTANA_S * hz), detrend="linear")


def potencias(f, p):
    """Potencia total de cada banda."""
    paso = f[1] - f[0]
    return {
        nombre: float(p[(f >= bajo) & (f < alto)].sum() * paso)
        for nombre, (bajo, alto) in BANDAS.items()
    }


def onda_dominante(f, p):
    """Busca entre 4 y 40 Hz la frecuencia que más sobresale de sus vecinas.

    Devuelve (frecuencia, cuántas veces supera a la mediana de las vecinas).
    """
    mejor = (0.0, 0.0)
    for i in np.flatnonzero((f >= 4) & (f <= 40)):
        lejos = np.abs(f - f[i])
        vecinas = p[(lejos >= 1) & (lejos <= 3)]
        fondo = np.median(vecinas)
        veces = p[i] / fondo if fondo > 0 else 0.0
        if veces > mejor[1]:
            mejor = (float(f[i]), float(veces))
    return mejor
