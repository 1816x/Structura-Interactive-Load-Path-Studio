import math

import pytest

from structura.modelo import Modelo
from structura.rigidez import Resultado


def equilibrio_global(modelo: Modelo, resultado: Resultado) -> None:
    nodos = {nodo.id: nodo for nodo in modelo.nodos}
    fx = fy = momento = 0.0
    escala = 0.0
    for carga in modelo.cargas:
        nodo = nodos[carga.nodo]
        fx += carga.fx
        fy += carga.fy
        momento += nodo.x * carga.fy - nodo.y * carga.fx
        escala = max(escala, math.hypot(carga.fx, carga.fy))
    for identificador, (rx, ry) in resultado.reacciones.items():
        nodo = nodos[identificador]
        fx += rx
        fy += ry
        momento += nodo.x * ry - nodo.y * rx
        escala = max(escala, math.hypot(rx, ry))
    alcance = max((math.hypot(nodo.x, nodo.y) for nodo in modelo.nodos), default=1.0)
    assert fx == pytest.approx(0.0, abs=1e-6 * max(escala, 1.0))
    assert fy == pytest.approx(0.0, abs=1e-6 * max(escala, 1.0))
    assert momento == pytest.approx(0.0, abs=1e-6 * max(escala, 1.0) * max(alcance, 1.0))


def equilibrio_de_nudos(modelo: Modelo, resultado: Resultado) -> None:
    nodos = {nodo.id: nodo for nodo in modelo.nodos}
    fx = {nodo.id: 0.0 for nodo in modelo.nodos}
    fy = {nodo.id: 0.0 for nodo in modelo.nodos}
    for carga in modelo.cargas:
        fx[carga.nodo] += carga.fx
        fy[carga.nodo] += carga.fy
    for identificador, (rx, ry) in resultado.reacciones.items():
        fx[identificador] += rx
        fy[identificador] += ry
    escala = 0.0
    for barra in modelo.barras:
        origen = nodos[barra.i]
        destino = nodos[barra.j]
        longitud = math.hypot(destino.x - origen.x, destino.y - origen.y)
        coseno = (destino.x - origen.x) / longitud
        seno = (destino.y - origen.y) / longitud
        axial = resultado.axiales[barra.id]
        fx[barra.i] += axial * coseno
        fy[barra.i] += axial * seno
        fx[barra.j] -= axial * coseno
        fy[barra.j] -= axial * seno
        escala = max(escala, abs(axial))
    for nodo in modelo.nodos:
        assert fx[nodo.id] == pytest.approx(0.0, abs=1e-6 * max(escala, 1.0))
        assert fy[nodo.id] == pytest.approx(0.0, abs=1e-6 * max(escala, 1.0))
