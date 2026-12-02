import json
import math
from pathlib import Path

import numpy as np
import pytest

from structura import ErrorDeModelo, EstructuraInestable, cargar_modelo, resolver
from structura.cli import main

EJEMPLOS = Path(__file__).parents[1] / "ejemplos"
RTOL = 1e-6
ATOL = 1e-8
E = 2.0e11


def _eq(modelo, resultado) -> None:
    nodos = {nodo.id: nodo for nodo in modelo.nodos}
    fx = fy = momento = 0.0
    escala = 1.0
    for carga in modelo.cargas:
        nodo = nodos[carga.nodo]
        fx += carga.fx
        fy += carga.fy
        momento += nodo.x * carga.fy - nodo.y * carga.fx + carga.mz
        escala = max(escala, math.hypot(carga.fx, carga.fy), abs(carga.mz))
    for identificador, reaccion in resultado.reacciones.items():
        nodo = nodos[identificador]
        rx, ry, mz = reaccion
        fx += rx
        fy += ry
        momento += nodo.x * ry - nodo.y * rx + mz
        escala = max(escala, math.hypot(rx, ry), abs(mz))
    for repartida in modelo.repartidas:
        barra = next(pieza for pieza in modelo.barras if pieza.id == repartida.barra)
        origen = nodos[barra.i]
        destino = nodos[barra.j]
        dx = destino.x - origen.x
        dy = destino.y - origen.y
        longitud = math.hypot(dx, dy)
        coseno = dx / longitud
        seno = dy / longitud
        gx = repartida.qx * coseno - repartida.qy * seno
        gy = repartida.qx * seno + repartida.qy * coseno
        fx += gx * longitud
        fy += gy * longitud
        momento += ((origen.x + destino.x) / 2) * gy * longitud - ((origen.y + destino.y) / 2) * gx * longitud
        escala = max(escala, math.hypot(gx, gy) * longitud)
    alcance = max((math.hypot(nodo.x, nodo.y) for nodo in modelo.nodos), default=1.0)
    assert fx == pytest.approx(0.0, abs=1e-6 * escala)
    assert fy == pytest.approx(0.0, abs=1e-6 * escala)
    assert momento == pytest.approx(0.0, abs=1e-6 * escala * max(alcance, 1.0))
    for barra in modelo.barras:
        esfuerzo = resultado.esfuerzos[barra.id]
        origen = nodos[barra.i]
        destino = nodos[barra.j]
        longitud = math.hypot(destino.x - origen.x, destino.y - origen.y)
        qx = sum(repartida.qx for repartida in modelo.repartidas if repartida.barra == barra.id)
        qy = sum(repartida.qy for repartida in modelo.repartidas if repartida.barra == barra.id)
        fuerza = max(escala, 1.0)
        assert -esfuerzo.n_i + esfuerzo.n_j + qx * longitud == pytest.approx(0.0, abs=1e-6 * fuerza)
        assert esfuerzo.v_i + esfuerzo.v_j + qy * longitud == pytest.approx(0.0, abs=1e-6 * fuerza)
        assert esfuerzo.m_i + esfuerzo.m_j + esfuerzo.v_j * longitud + qy * longitud**2 / 2 == pytest.approx(
            0.0, abs=1e-6 * fuerza * max(longitud, 1.0)
        )
    _equilibrio_de_nudos(modelo, resultado)


def _equilibrio_de_nudos(modelo, resultado) -> None:
    nodos = {nodo.id: nodo for nodo in modelo.nodos}
    fx = {nodo.id: 0.0 for nodo in modelo.nodos}
    fy = {nodo.id: 0.0 for nodo in modelo.nodos}
    momento = {nodo.id: 0.0 for nodo in modelo.nodos}
    for carga in modelo.cargas:
        fx[carga.nodo] += carga.fx
        fy[carga.nodo] += carga.fy
        momento[carga.nodo] += carga.mz
    for identificador, reaccion in resultado.reacciones.items():
        rx, ry, mz = reaccion
        fx[identificador] += rx
        fy[identificador] += ry
        momento[identificador] += mz
    for barra in modelo.barras:
        esfuerzo = resultado.esfuerzos[barra.id]
        origen = nodos[barra.i]
        destino = nodos[barra.j]
        dx = destino.x - origen.x
        dy = destino.y - origen.y
        longitud = math.hypot(dx, dy)
        coseno = dx / longitud
        seno = dy / longitud
        for nodo_id, local in (
            (barra.i, (-esfuerzo.n_i, esfuerzo.v_i, esfuerzo.m_i)),
            (barra.j, (esfuerzo.n_j, esfuerzo.v_j, esfuerzo.m_j)),
        ):
            gx = coseno * local[0] - seno * local[1]
            gy = seno * local[0] + coseno * local[1]
            fx[nodo_id] -= gx
            fy[nodo_id] -= gy
            momento[nodo_id] -= local[2]
    escala = 1.0
    for carga in modelo.cargas:
        escala = max(escala, math.hypot(carga.fx, carga.fy), abs(carga.mz))
    for reaccion in resultado.reacciones.values():
        escala = max(escala, math.hypot(reaccion[0], reaccion[1]), abs(reaccion[2]))
    for nodo in modelo.nodos:
        assert fx[nodo.id] == pytest.approx(0.0, abs=1e-6 * escala)
        assert fy[nodo.id] == pytest.approx(0.0, abs=1e-6 * escala)
        assert momento[nodo.id] == pytest.approx(0.0, abs=1e-6 * escala * max(math.hypot(nodo.x, nodo.y), 1.0))


def test_viga_empotrada_con_carga_en_el_extremo():
    modelo = cargar_modelo(EJEMPLOS / "viga-empotrada.json")
    resultado = resolver(modelo)
    longitud = 3.0
    carga = 1000.0
    rigidez = E * 1.0e-5
    assert resultado.desplazamientos["A"] == pytest.approx((0.0, 0.0, 0.0), abs=ATOL)
    assert resultado.desplazamientos["B"][0] == pytest.approx(0.0, abs=ATOL)
    assert resultado.desplazamientos["B"][1] == pytest.approx(-carga * longitud**3 / (3 * rigidez), rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["B"][2] == pytest.approx(-carga * longitud**2 / (2 * rigidez), rel=RTOL, abs=ATOL)
    assert resultado.reacciones["A"] == pytest.approx((0.0, carga, carga * longitud), rel=RTOL, abs=ATOL)
    esfuerzo = resultado.esfuerzos["AB"]
    assert esfuerzo.n_i == pytest.approx(0.0, abs=ATOL)
    assert esfuerzo.n_j == pytest.approx(0.0, abs=ATOL)
    assert esfuerzo.v_i == pytest.approx(carga, rel=RTOL, abs=ATOL)
    assert esfuerzo.v_j == pytest.approx(-carga, rel=RTOL, abs=ATOL)
    assert esfuerzo.m_i == pytest.approx(carga * longitud, rel=RTOL, abs=ATOL)
    assert esfuerzo.m_j == pytest.approx(0.0, abs=ATOL)
    _eq(modelo, resultado)


def test_columna_empotrada_con_carga_horizontal():
    altura = 3.0
    carga = 1000.0
    inercia = 1.0e-5
    modelo = cargar_modelo(
        {
            "nodes": [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": 0, "y": altura}],
            "bars": [{"id": "AB", "i": "A", "j": "B", "E": E, "A": 0.02, "I": inercia}],
            "supports": [{"node": "A", "type": "empotrado"}],
            "loads": [{"node": "B", "fx": carga, "fy": 0}],
        }
    )
    resultado = resolver(modelo)
    rigidez = E * inercia
    assert resultado.desplazamientos["B"][0] == pytest.approx(carga * altura**3 / (3 * rigidez), rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["B"][1] == pytest.approx(0.0, abs=ATOL)
    assert resultado.desplazamientos["B"][2] == pytest.approx(-carga * altura**2 / (2 * rigidez), rel=RTOL, abs=ATOL)
    assert resultado.reacciones["A"] == pytest.approx((-carga, 0.0, carga * altura), rel=RTOL, abs=ATOL)
    _eq(modelo, resultado)


def test_columna_con_carga_horizontal_repartida():
    altura = 4.0
    carga = 500.0
    inercia = 2.0e-5
    rigidez = E * inercia
    modelo = cargar_modelo(
        {
            "nodes": [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": 0, "y": altura}],
            "bars": [{"id": "AB", "i": "A", "j": "B", "E": E, "A": 0.02, "I": inercia}],
            "supports": [{"node": "A", "type": "empotrado"}],
            "distributed_loads": [{"bar": "AB", "qy": -carga}],
        }
    )
    resultado = resolver(modelo)
    assert resultado.desplazamientos["B"][0] == pytest.approx(carga * altura**4 / (8 * rigidez), rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["B"][1] == pytest.approx(0.0, abs=ATOL)
    assert resultado.reacciones["A"][0] == pytest.approx(-carga * altura, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["A"][2] == pytest.approx(carga * altura**2 / 2, rel=RTOL, abs=ATOL)
    _eq(modelo, resultado)


def test_voladizo_con_el_eje_local_invertido():
    modelo = cargar_modelo(
        {
            "nodes": [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": 3, "y": 0}],
            "bars": [{"id": "BA", "i": "B", "j": "A", "E": E, "A": 0.02, "I": 1.0e-5}],
            "supports": [{"node": "A", "type": "empotrado"}],
            "loads": [{"node": "B", "fy": -1000}],
        }
    )
    resultado = resolver(modelo)
    rigidez = E * 1.0e-5
    assert resultado.desplazamientos["B"][1] == pytest.approx(-1000 * 27 / (3 * rigidez), rel=RTOL, abs=ATOL)
    assert resultado.reacciones["A"][1] == pytest.approx(1000.0, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["A"][2] == pytest.approx(3000.0, rel=RTOL, abs=ATOL)
    _eq(modelo, resultado)


def test_voladizo_con_momento_en_el_extremo():
    longitud = 3.0
    momento = 1500.0
    rigidez = E * 1.0e-5
    modelo = cargar_modelo(
        {
            "nodes": [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": longitud, "y": 0}],
            "bars": [{"id": "AB", "i": "A", "j": "B", "E": E, "A": 0.02, "I": 1.0e-5}],
            "supports": [{"node": "A", "type": "empotrado"}],
            "loads": [{"node": "B", "mz": momento}],
        }
    )
    resultado = resolver(modelo)
    assert resultado.desplazamientos["B"][1] == pytest.approx(momento * longitud**2 / (2 * rigidez), rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["B"][2] == pytest.approx(momento * longitud / rigidez, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["A"][2] == pytest.approx(-momento, rel=RTOL, abs=ATOL)
    assert resultado.esfuerzos["AB"].m_j == pytest.approx(momento, rel=RTOL, abs=ATOL)
    _eq(modelo, resultado)


def test_viga_simple_con_carga_uniforme():
    modelo = cargar_modelo(EJEMPLOS / "viga-simple.json")
    resultado = resolver(modelo)
    luz = 4.0
    carga = 1000.0
    rigidez = E * 2.0e-5
    flecha = 5 * carga * luz**4 / (384 * rigidez)
    giro = carga * luz**3 / (24 * rigidez)
    assert resultado.desplazamientos["A"][0] == pytest.approx(0.0, abs=ATOL)
    assert resultado.desplazamientos["A"][1] == pytest.approx(0.0, abs=ATOL)
    assert resultado.desplazamientos["B"][1] == pytest.approx(0.0, abs=ATOL)
    assert resultado.desplazamientos["A"][2] == pytest.approx(-giro, rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["B"][2] == pytest.approx(giro, rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["C"][1] == pytest.approx(-flecha, rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["C"][2] == pytest.approx(0.0, abs=ATOL)
    reaccion = carga * luz / 2
    assert resultado.reacciones["A"][1] == pytest.approx(reaccion, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["B"][1] == pytest.approx(reaccion, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["A"][2] == pytest.approx(0.0, abs=ATOL)
    assert resultado.reacciones["B"][2] == pytest.approx(0.0, abs=ATOL)
    momento = carga * luz**2 / 8
    assert resultado.esfuerzos["AC"].m_i == pytest.approx(0.0, abs=ATOL)
    assert resultado.esfuerzos["AC"].m_j == pytest.approx(momento, rel=RTOL, abs=ATOL)
    assert resultado.esfuerzos["CB"].m_i == pytest.approx(-momento, rel=RTOL, abs=ATOL)
    assert resultado.esfuerzos["CB"].m_j == pytest.approx(0.0, abs=ATOL)
    assert resultado.esfuerzos["AC"].v_i == pytest.approx(reaccion, rel=RTOL, abs=ATOL)
    _eq(modelo, resultado)


def test_viga_biempotrada_con_carga_uniforme():
    luz = 6.0
    carga = 800.0
    modelo = cargar_modelo(
        {
            "nodes": [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": luz, "y": 0}],
            "bars": [{"id": "AB", "i": "A", "j": "B", "E": E, "A": 0.02, "I": 1.0e-4}],
            "supports": [{"node": "A", "type": "empotrado"}, {"node": "B", "type": "empotrado"}],
            "distributed_loads": [{"bar": "AB", "qy": -carga}],
        }
    )
    resultado = resolver(modelo)
    assert resultado.desplazamientos["A"] == pytest.approx((0.0, 0.0, 0.0), abs=ATOL)
    assert resultado.desplazamientos["B"] == pytest.approx((0.0, 0.0, 0.0), abs=ATOL)
    assert resultado.reacciones["A"][1] == pytest.approx(carga * luz / 2, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["B"][1] == pytest.approx(carga * luz / 2, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["A"][2] == pytest.approx(carga * luz**2 / 12, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["B"][2] == pytest.approx(-carga * luz**2 / 12, rel=RTOL, abs=ATOL)
    _eq(modelo, resultado)


def test_portico_empotrado():
    modelo = cargar_modelo(EJEMPLOS / "portico.json")
    resultado = resolver(modelo)
    altura = luz = 4.0
    total = 10000.0
    inercia = 1.0e-4
    area = 0.01
    flexion = E * inercia
    axial = E * area
    sistema = np.array(
        [
            [12 * flexion / altura**3, 6 * flexion / altura**2, 0.0],
            [0.0, 12 * flexion / luz**2, axial / altura + 24 * flexion / luz**3],
            [6 * flexion / altura**2, 4 * flexion / altura + 6 * flexion / luz, 12 * flexion / luz**2],
        ]
    )
    corrimiento, giro, ascenso = np.linalg.solve(sistema, np.array([total / 2, 0.0, 0.0]))
    assert resultado.desplazamientos["B"][0] == pytest.approx(float(corrimiento), rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["C"][0] == pytest.approx(float(corrimiento), rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["B"][2] == pytest.approx(float(giro), rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["C"][2] == pytest.approx(float(giro), rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["B"][1] == pytest.approx(float(ascenso), rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["C"][1] == pytest.approx(-float(ascenso), rel=RTOL, abs=ATOL)
    assert resultado.reacciones["A"][0] == pytest.approx(-total / 2, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["D"][0] == pytest.approx(-total / 2, rel=RTOL, abs=ATOL)
    momento_base = 6 * flexion / altura**2 * corrimiento + 2 * flexion / altura * giro
    assert resultado.reacciones["A"][2] == pytest.approx(float(momento_base), rel=RTOL, abs=ATOL)
    assert resultado.reacciones["D"][2] == pytest.approx(float(momento_base), rel=RTOL, abs=ATOL)
    vertical = -axial / altura * ascenso
    assert resultado.reacciones["A"][1] == pytest.approx(float(vertical), rel=RTOL, abs=ATOL)
    assert resultado.reacciones["D"][1] == pytest.approx(-float(vertical), rel=RTOL, abs=ATOL)
    _eq(modelo, resultado)


def test_articulacion_en_el_extremo_de_una_viga_biempotrada():
    luz = 5.0
    carga = 1200.0
    modelo = cargar_modelo(
        {
            "nodes": [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": luz, "y": 0}],
            "bars": [{"id": "AB", "i": "A", "j": "B", "E": E, "A": 0.02, "I": 8.0e-5, "releases": ["j"]}],
            "supports": [{"node": "A", "type": "empotrado"}, {"node": "B", "type": "empotrado"}],
            "distributed_loads": [{"bar": "AB", "qy": -carga}],
        }
    )
    resultado = resolver(modelo)
    assert resultado.desplazamientos["B"][2] == pytest.approx(0.0, abs=ATOL)
    assert resultado.reacciones["A"][1] == pytest.approx(5 * carga * luz / 8, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["B"][1] == pytest.approx(3 * carga * luz / 8, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["A"][2] == pytest.approx(carga * luz**2 / 8, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["B"][2] == pytest.approx(0.0, abs=ATOL)
    assert resultado.esfuerzos["AB"].m_j == pytest.approx(0.0, abs=ATOL)
    _eq(modelo, resultado)


def test_articulacion_junto_a_un_apoyo_que_no_traba_el_giro():
    luz = 5.0
    carga = 1200.0
    modelo = cargar_modelo(
        {
            "nodes": [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": luz, "y": 0}],
            "bars": [{"id": "AB", "i": "A", "j": "B", "E": E, "A": 0.02, "I": 8.0e-5, "releases": ["j"]}],
            "supports": [{"node": "A", "type": "empotrado"}, {"node": "B", "type": "rodillo_y"}],
            "distributed_loads": [{"bar": "AB", "qy": -carga}],
        }
    )
    resultado = resolver(modelo)
    assert resultado.reacciones["A"][1] == pytest.approx(5 * carga * luz / 8, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["B"][1] == pytest.approx(3 * carga * luz / 8, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["A"][2] == pytest.approx(carga * luz**2 / 8, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["B"][2] == pytest.approx(0.0, abs=ATOL)
    assert resultado.esfuerzos["AB"].m_j == pytest.approx(0.0, abs=ATOL)
    _eq(modelo, resultado)


def test_momento_sobre_un_giro_liberado_es_singular():
    modelo = cargar_modelo(
        {
            "nodes": [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": 4, "y": 0}],
            "bars": [{"id": "AB", "i": "A", "j": "B", "E": E, "A": 0.02, "I": 1e-5, "releases": ["j"]}],
            "supports": [{"node": "A", "type": "empotrado"}],
            "loads": [{"node": "B", "mz": 10}],
        }
    )
    with pytest.raises(EstructuraInestable, match="singular"):
        resolver(modelo)


def test_voladizo_en_l_da_las_reacciones_de_la_estatica():
    modelo = cargar_modelo(
        {
            "nodes": [
                {"id": "A", "x": 0, "y": 0},
                {"id": "B", "x": 0, "y": 3},
                {"id": "C", "x": 4, "y": 3},
            ],
            "bars": [
                {"id": "AB", "i": "A", "j": "B", "E": E, "A": 0.02, "I": 1e-5},
                {"id": "BC", "i": "B", "j": "C", "E": E, "A": 0.02, "I": 1e-5},
            ],
            "supports": [{"node": "A", "type": "empotrado"}],
            "loads": [{"node": "C", "fy": -1000}],
        }
    )
    resultado = resolver(modelo)
    assert resultado.reacciones["A"] == pytest.approx((0.0, 1000.0, 4000.0), rel=RTOL, abs=ATOL)
    _eq(modelo, resultado)


def test_voladizo_inclinado_a_45_grados():
    longitud = 3.0
    carga = 1000.0
    raiz = math.sqrt(2.0)
    rigidez = E * 1.0e-5
    modelo = cargar_modelo(
        {
            "nodes": [
                {"id": "A", "x": 0, "y": 0},
                {"id": "B", "x": longitud / raiz, "y": longitud / raiz},
            ],
            "bars": [{"id": "AB", "i": "A", "j": "B", "E": E, "A": 0.02, "I": 1.0e-5}],
            "supports": [{"node": "A", "type": "empotrado"}],
            "loads": [{"node": "B", "fx": carga / raiz, "fy": -carga / raiz}],
        }
    )
    resultado = resolver(modelo)
    flecha = carga * longitud**3 / (3 * rigidez)
    assert resultado.desplazamientos["B"][0] == pytest.approx(flecha / raiz, rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["B"][1] == pytest.approx(-flecha / raiz, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["A"] == pytest.approx((-carga / raiz, carga / raiz, carga * longitud), rel=RTOL, abs=ATOL)
    _eq(modelo, resultado)


def test_carga_axial_repartida_en_un_voladizo():
    longitud = 2.0
    qx = 100.0
    area = 0.01
    modelo = cargar_modelo(
        {
            "nodes": [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": longitud, "y": 0}],
            "bars": [{"id": "AB", "i": "A", "j": "B", "E": E, "A": area, "I": 1.0e-5}],
            "supports": [{"node": "A", "type": "empotrado"}],
            "distributed_loads": [{"bar": "AB", "qx": qx}],
        }
    )
    resultado = resolver(modelo)
    assert resultado.desplazamientos["B"][0] == pytest.approx(qx * longitud**2 / (2 * E * area), rel=RTOL, abs=ATOL)
    assert resultado.reacciones["A"][0] == pytest.approx(-qx * longitud, rel=RTOL, abs=ATOL)
    assert resultado.esfuerzos["AB"].n_i == pytest.approx(qx * longitud, rel=RTOL, abs=ATOL)
    assert resultado.esfuerzos["AB"].n_j == pytest.approx(0.0, abs=ATOL)
    _eq(modelo, resultado)


def test_resolver_dos_veces_da_el_mismo_marco():
    modelo = cargar_modelo(EJEMPLOS / "portico.json")
    primero = resolver(modelo)
    segundo = resolver(modelo)
    assert primero.desplazamientos == segundo.desplazamientos
    assert primero.reacciones == segundo.reacciones
    assert primero.esfuerzos == segundo.esfuerzos


def test_marco_sin_cargas_no_se_mueve():
    modelo = cargar_modelo(
        {
            "nodes": [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": 4, "y": 0}],
            "bars": [{"id": "AB", "i": "A", "j": "B", "E": E, "A": 0.01, "I": 1e-5}],
            "supports": [{"node": "A", "type": "empotrado"}, {"node": "B", "type": "empotrado"}],
        }
    )
    resultado = resolver(modelo)
    for desplazamiento in resultado.desplazamientos.values():
        assert desplazamiento == pytest.approx((0.0, 0.0, 0.0), abs=ATOL)
    for esfuerzo in resultado.esfuerzos.values():
        assert esfuerzo.n_i == pytest.approx(0.0, abs=ATOL)
        assert esfuerzo.m_i == pytest.approx(0.0, abs=ATOL)
        assert esfuerzo.v_i == pytest.approx(0.0, abs=ATOL)


def test_marco_con_menos_de_tres_coacciones():
    modelo = cargar_modelo(
        {
            "nodes": [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": 4, "y": 0}],
            "bars": [{"id": "AB", "i": "A", "j": "B", "E": E, "A": 0.01, "I": 1e-5}],
            "supports": [{"node": "A", "type": "rodillo_y"}, {"node": "B", "type": "rodillo_y"}],
        }
    )
    with pytest.raises(EstructuraInestable, match="3 coacciones") as exc:
        resolver(modelo)
    assert "inestable" in str(exc.value)


def test_marco_con_tres_rodillos_es_singular():
    modelo = cargar_modelo(
        {
            "nodes": [
                {"id": "A", "x": 0, "y": 0},
                {"id": "B", "x": 2, "y": 0},
                {"id": "C", "x": 4, "y": 0},
            ],
            "bars": [
                {"id": "AB", "i": "A", "j": "B", "E": E, "A": 0.01, "I": 1e-5},
                {"id": "BC", "i": "B", "j": "C", "E": E, "A": 0.01, "I": 1e-5},
            ],
            "supports": [
                {"node": "A", "type": "rodillo_y"},
                {"node": "B", "type": "rodillo_y"},
                {"node": "C", "type": "rodillo_y"},
            ],
        }
    )
    with pytest.raises(EstructuraInestable, match="singular"):
        resolver(modelo)


def test_una_liberacion_mal_escrita_no_devuelve_resultado():
    datos = {
        "nodes": [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": 4, "y": 0}],
        "bars": [{"id": "AB", "i": "A", "j": "B", "E": E, "A": 0.01, "I": 1e-5, "releases": ["x"]}],
        "supports": [{"node": "A", "type": "empotrado"}],
    }
    with pytest.raises(ErrorDeModelo, match="Solo se libera el giro"):
        cargar_modelo(datos)


def test_la_armadura_no_acepta_inercia_a_medias_ni_empotrado():
    base = {
        "nodes": [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": 4, "y": 0}, {"id": "C", "x": 2, "y": 3}],
        "bars": [
            {"id": "AB", "i": "A", "j": "B", "E": E, "A": 1e-3, "I": 1e-5},
            {"id": "AC", "i": "A", "j": "C", "E": E, "A": 1e-3},
            {"id": "BC", "i": "B", "j": "C", "E": E, "A": 1e-3, "I": 1e-5},
        ],
        "supports": [{"node": "A", "type": "fijo"}, {"node": "B", "type": "rodillo_y"}],
    }
    with pytest.raises(ErrorDeModelo, match="todas las barras"):
        cargar_modelo(base)
    armadura = cargar_modelo(EJEMPLOS / "triangular.json")
    datos = {
        "nodes": [{"id": nodo.id, "x": nodo.x, "y": nodo.y} for nodo in armadura.nodos],
        "bars": [
            {"id": barra.id, "i": barra.i, "j": barra.j, "E": barra.E, "A": barra.A} for barra in armadura.barras
        ],
        "supports": [{"node": "A", "type": "empotrado"}, {"node": "B", "type": "rodillo_y"}],
        "loads": [{"node": "C", "fy": -10000}],
    }
    with pytest.raises(ErrorDeModelo, match="empotrado"):
        cargar_modelo(datos)


def test_la_armadura_sigue_igual_si_el_json_trae_listas_vacias_de_marco():
    datos = {
        "nodes": [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": 0, "y": 2}],
        "bars": [{"id": "AB", "i": "A", "j": "B", "E": E, "A": 1e-3}],
        "supports": [{"node": "A", "type": "fijo"}, {"node": "B", "type": "rodillo_x"}],
        "loads": [{"node": "B", "fy": -1000, "mz": 0}],
        "distributed_loads": [],
    }
    resultado = resolver(cargar_modelo(datos))
    assert resultado.esfuerzos is None
    assert resultado.desplazamientos["B"] == pytest.approx((0.0, -1000 * 2 / (E * 1e-3)), rel=RTOL, abs=ATOL)
    assert resultado.axiales["AB"] == pytest.approx(-1000.0, rel=RTOL, abs=ATOL)


def test_cli_de_la_viga_empotrada(capsys):
    codigo = main(["solve", str(EJEMPLOS / "viga-empotrada.json")])
    capturado = capsys.readouterr()
    assert codigo == 0
    assert capturado.err == ""
    assert "rz" in capturado.out
    assert "Mz" in capturado.out
    assert "Fuerzas de extremo" in capturado.out
    assert "-4.500000e-03" in capturado.out
    assert "3.000000e+03" in capturado.out


def test_cli_de_un_marco_inestable_no_imprime_tabla(tmp_path, capsys):
    ruta = tmp_path / "suelto.json"
    ruta.write_text(
        json.dumps(
            {
                "nodes": [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": 2, "y": 0}],
                "bars": [{"id": "AB", "i": "A", "j": "B", "E": E, "A": 0.01, "I": 1e-6}],
                "supports": [{"node": "A", "type": "rodillo_y"}],
                "loads": [{"node": "B", "fy": -10}],
            }
        ),
        encoding="utf-8",
    )
    codigo = main(["solve", str(ruta)])
    capturado = capsys.readouterr()
    assert codigo == 1
    assert capturado.out == ""
    assert "inestable" in capturado.err


def test_viga_con_area_grande_e_inercia_pequena_conserva_la_flecha():
    longitud = 3.0
    carga = 1000.0
    inercia = 1.0e-8
    rigidez = E * inercia
    modelo = cargar_modelo(
        {
            "nodes": [{"id": "A", "x": 0, "y": 0}, {"id": "B", "x": longitud, "y": 0}],
            "bars": [{"id": "AB", "i": "A", "j": "B", "E": E, "A": 1.0e6, "I": inercia}],
            "supports": [{"node": "A", "type": "empotrado"}],
            "loads": [{"node": "B", "fy": -carga}],
        }
    )
    resultado = resolver(modelo)
    assert resultado.desplazamientos["B"][1] == pytest.approx(-carga * longitud**3 / (3 * rigidez), rel=RTOL, abs=ATOL)
