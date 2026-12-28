"""Ventana que muestra la señal en vivo."""

import matplotlib.pyplot as plt
import numpy as np

from .senal import FiltroEnVivo, espectro, potencias

SEGUNDOS = 10
AZUL, ROJO, GRIS = "#1f5fa8", "#b3261e", "#5f6368"


class Visor:
    def __init__(self, fuente, grabador=None):
        self.fuente = fuente
        self.grabador = grabador
        self.error = None
        self.conf = fuente.configuracion
        self.filtro = FiltroEnVivo(self.conf.hz)
        self.y = np.full(SEGUNDOS * self.conf.hz, np.nan)
        self.t = np.arange(-len(self.y) + 1, 1) / self.conf.hz
        self.ultima = None

        self.figura, (self.ejes_senal, self.ejes_espectro) = plt.subplots(
            2, 1, figsize=(10, 7), height_ratios=(3, 2), layout="constrained"
        )
        if ventana := self.figura.canvas.manager:
            ventana.set_window_title("Lector de ondas")
        unidad = self.conf.unidad
        (self.linea,) = self.ejes_senal.plot(self.t, self.y, color=AZUL, lw=1)
        self.ejes_senal.set(xlim=(-SEGUNDOS, 0), xlabel="Segundos", ylabel=f"Señal ({unidad})")
        (self.barras,) = self.ejes_espectro.plot([], [], color=AZUL, lw=1.5)
        self.ejes_espectro.axvspan(8, 12, color=AZUL, alpha=0.12, lw=0)
        self.ejes_espectro.text(
            12.3, 0.95, "alfa", ha="left", va="top", color=AZUL,
            transform=self.ejes_espectro.get_xaxis_transform(),
        )
        self.ejes_espectro.set(
            xlim=(1, 40), xlabel="Frecuencia (Hz)", ylabel=f"Potencia ({unidad}²/Hz)"
        )
        for ejes in (self.ejes_senal, self.ejes_espectro):
            ejes.spines[["top", "right"]].set_visible(False)
            ejes.grid(alpha=0.25)
        self.estado = self.ejes_senal.set_title("Esperando datos", loc="left", color=GRIS)

    def recibir(self, muestras):
        if not muestras:
            return
        # Las perdidas repiten el valor anterior, para no correr el tiempo.
        crudo = []
        for m in muestras:
            anterior = self.ultima or m
            faltan = min(m.n - anterior.n - 1, len(self.y))
            crudo.extend([anterior.valor] * max(0, faltan))
            crudo.append(m.valor)
            self.ultima = m
        nuevo = self.filtro.aplicar(self.conf.convertir(np.array(crudo, float)))
        self.y = np.concatenate([self.y, nuevo])[-len(self.y):]

    def dibujar(self):
        if self.ultima is None:
            return
        self.linea.set_ydata(self.y)
        validos = self.y[~np.isnan(self.y)]
        alto = max(1e-6, np.abs(validos).max()) * 1.1
        self.ejes_senal.set_ylim(-alto, alto)

        partes = []
        if self.ultima.suelto:
            partes.append("ELECTRODO SUELTO")
        if len(validos) >= 4 * self.conf.hz:
            f, p = espectro(validos, self.conf.hz)
            visibles = (f >= 1) & (f <= 40)
            self.barras.set_data(f[visibles], p[visibles])
            self.ejes_espectro.set_ylim(0, max(1e-9, p[visibles].max()) * 1.1)
            alfa = f"{potencias(f, p)['alfa']:.1f}".replace(".", ",")
            partes.append(f"Alfa: {alfa} {self.conf.unidad}²")
        contador = self.fuente.contador
        partes.append(f"{contador.recibidas} muestras, {contador.perdidas} perdidas")
        if self.conf.sensor == "simulado":
            partes.append("SEÑAL SIMULADA")
        if self.grabador:
            partes.append("grabando")
        self.estado.set_text("  |  ".join(partes))
        self.estado.set_color(ROJO if self.ultima.suelto else GRIS)

    def _cuadro(self):
        try:
            muestras = self.fuente.leer()
        except Exception as e:  # se cierra la ventana y se informa después
            self.error = e
            self._reloj.stop()
            plt.close(self.figura)
            return
        if self.grabador:
            self.grabador.agregar(muestras)
        self.recibir(muestras)
        self.dibujar()
        self.figura.canvas.draw_idle()

    def mostrar(self):
        self._reloj = self.figura.canvas.new_timer(interval=100)
        self._reloj.add_callback(self._cuadro)
        self._reloj.start()
        plt.show()
        if self.error:
            raise self.error
