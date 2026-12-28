import os
import threading
import time

import matplotlib
import numpy as np
import pytest

matplotlib.use("Agg")

from lector import senal
from lector.__main__ import main
from lector.fuentes import ErrorDeLectura, FuenteSerie, FuenteSimulada, SenalSimulada
from lector.grabacion import Grabador, abrir
from lector.protocolo import (
    Configuracion, Contador, Muestra, control, leer_configuracion, leer_muestra,
)

CONF = Configuracion(250, 10, 5000, "simulado")
CABECERA = "#lector=1;hz=250;bits=10;vref_mv=5000;sensor=ad8232"


def linea(n, valor=338, suelto=0):
    cuerpo = f"{n},{valor},{suelto}"
    return f"${cuerpo}*{control(cuerpo):02X}"


def test_muestra_valida_y_danadas():
    assert leer_muestra(linea(7, 512, 1)) == (7, 512, True)
    buena = linea(1234, 512)
    # Perder o cambiar cualquier carácter invalida la línea.
    for i in range(len(buena)):
        assert leer_muestra(buena[:i] + buena[i + 1:]) is None
        assert leer_muestra(buena[:i] + "x" + buena[i + 1:]) is None
    assert leer_muestra("") is None


def test_configuracion():
    conf = leer_configuracion(CABECERA)
    assert conf == Configuracion(250, 10, 5000, "ad8232")
    assert conf.convertir(1) == pytest.approx(4.4389, abs=1e-3)  # µV por paso
    assert leer_configuracion("#lector=1;hz=250") is None
    assert leer_configuracion("$1,2,0*00") is None


def test_contador_vuelta_perdidas_y_reinicio():
    c = Contador()
    assert [c.posicion(x) for x in (65534, 65535, 0, 3)] == [0, 1, 2, 5]
    assert c.perdidas == 2
    c.reiniciar()
    assert c.posicion(0) == 6
    assert c.perdidas == 2


@pytest.mark.parametrize("hz", [6, 10, 22])
def test_encuentra_la_onda_simulada(hz):
    x = CONF.convertir(SenalSimulada(CONF, onda_hz=hz, semilla=1).valores(0, 250 * 30))
    encontrada, veces = senal.onda_dominante(*senal.espectro(x, 250))
    assert encontrada == pytest.approx(hz, abs=0.25)
    assert veces >= senal.PICO_MINIMO


@pytest.mark.parametrize("duracion", [10, 30, 120])
def test_no_inventa_ondas_en_el_ruido(duracion):
    falsas = 0
    for semilla in range(100):
        x = CONF.convertir(
            SenalSimulada(CONF, onda_uv=0, semilla=semilla).valores(0, 250 * duracion)
        )
        falsas += senal.onda_dominante(*senal.espectro(x, 250))[1] >= senal.PICO_MINIMO
    assert falsas <= 5


def test_filtro_por_tramos_igual_que_entero_y_quita_la_red():
    t = np.arange(5000) / 250
    x = 1000 + np.sin(2 * np.pi * 10 * t) + np.sin(2 * np.pi * 50 * t)
    entero = senal.FiltroEnVivo(250).aplicar(x)
    por_tramos = senal.FiltroEnVivo(250)
    y = np.concatenate([por_tramos.aplicar(x[i:i + 37]) for i in range(0, 5000, 37)])
    assert np.allclose(entero, y)
    f, p = senal.espectro(y[2500:], 250)
    assert p[f == 50][0] < p[f == 10][0] / 1000


def test_completar_conserva_el_tiempo():
    assert list(senal.completar([2, 3, 6], [0, 10, 40])) == [0, 10, 20, 30, 40]


def test_grabar_y_abrir(tmp_path):
    ruta = tmp_path / "g.csv"
    g = Grabador(CONF, ruta)
    g.agregar([Muestra(0, 300, False), Muestra(1, 301, True), Muestra(3, 302, False)])
    g.cerrar()
    r = abrir(ruta)
    assert r.configuracion == CONF
    assert list(r.n) == [0, 1, 3] and list(r.suelto) == [False, True, False]
    assert r.porcentaje_perdido == pytest.approx(25)
    with pytest.raises(FileExistsError):
        Grabador(CONF, ruta)


def test_grabacion_cortada_a_mitad_de_linea(tmp_path):
    ruta = tmp_path / "g.csv"
    g = Grabador(CONF, ruta)
    g.agregar([Muestra(0, 300, False), Muestra(1, 301, False)])
    g.cerrar()
    with open(ruta, "a") as f:
        f.write("2,30")
    assert list(abrir(ruta).n) == [0, 1]


def test_archivo_ajeno(tmp_path, capsys):
    ruta = tmp_path / "x.csv"
    ruta.write_text("hola\n1,2\n")
    assert main(["analizar", str(ruta)]) == 1
    assert "no es una grabación" in capsys.readouterr().err


def test_orden_completa_simulada(tmp_path, capsys):
    ruta = str(tmp_path / "g.csv")
    assert main(["grabar", "--simular", "--segundos", "11", "--salida", ruta]) == 0
    assert len(abrir(ruta).n) == 11 * 250
    capsys.readouterr()
    assert main(["analizar", ruta]) == 0
    assert "Onda clara en 10,00 Hz" in capsys.readouterr().out


def test_visor_dibuja_con_huecos_y_electrodo_suelto():
    from lector.visor import Visor

    fuente = FuenteSimulada()
    v = Visor(fuente)
    valores = SenalSimulada(CONF, semilla=1).valores(0, 2500)
    v.recibir([Muestra(i, int(x), i > 2400) for i, x in enumerate(valores) if not 900 < i < 950])
    v.dibujar()
    v.figura.canvas.draw()
    assert "ELECTRODO SUELTO" in v.estado.get_text()
    assert len(v.y) == 2500 and not np.isnan(v.y).any()


# Arduino falso en un puerto serie virtual. Solo existe en Linux y macOS.
@pytest.fixture
def arduino():
    pty = pytest.importorskip("pty")
    import tty

    maestro, esclavo = pty.openpty()
    tty.setraw(maestro)
    tty.setraw(esclavo)
    yield maestro, os.ttyname(esclavo)
    for fd in (maestro, esclavo):
        try:
            os.close(fd)
        except OSError:
            pass


def enviar_luego(fd, *lineas, espera=0.3):
    def trabajo():
        time.sleep(espera)
        os.write(fd, ("\r\n".join(lineas) + "\r\n").encode())

    threading.Thread(target=trabajo, daemon=True).start()


def juntar(fuente, cantidad):
    muestras, limite = [], time.monotonic() + 3
    while len(muestras) < cantidad and time.monotonic() < limite:
        muestras += fuente.leer()
        time.sleep(0.02)
    return muestras


def test_puerto_serie_con_perdidas_danos_y_reinicio(arduino):
    fd, nombre = arduino
    danada = linea(3).replace("338", "339")
    # Empieza con media línea, como al conectarse a mitad de un envío.
    enviar_luego(fd, "38,0*1F", CABECERA, linea(0), linea(1), danada, linea(4), CABECERA, linea(0))
    fuente = FuenteSerie(nombre)
    muestras = juntar(fuente, 4)
    fuente.cerrar()
    assert [m.n for m in muestras] == [0, 1, 4, 5]
    assert (fuente.contador.perdidas, fuente.danadas, fuente.reinicios) == (2, 1, 1)


def test_pide_la_configuracion_si_no_llega(arduino):
    fd, nombre = arduino

    def responder():
        if os.read(fd, 1) == b"i":
            os.write(fd, (CABECERA + "\r\n" + linea(0) + "\r\n").encode())

    threading.Thread(target=responder, daemon=True).start()
    fuente = FuenteSerie(nombre)
    assert len(juntar(fuente, 1)) == 1
    fuente.cerrar()


def test_avisa_si_deja_de_enviar(arduino):
    fd, nombre = arduino
    enviar_luego(fd, CABECERA, linea(0))
    fuente = FuenteSerie(nombre)
    juntar(fuente, 1)
    with pytest.raises(ErrorDeLectura, match="dejó de enviar"):
        limite = time.monotonic() + 5
        while time.monotonic() < limite:
            fuente.leer()
            time.sleep(0.05)
    fuente.cerrar()


def test_puerto_inexistente(capsys):
    assert main(["grabar", "--puerto", "/dev/no-existe"]) == 1
    assert "No pude abrir" in capsys.readouterr().err
