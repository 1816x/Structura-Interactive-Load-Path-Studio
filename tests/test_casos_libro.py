import math
from pathlib import Path

import pytest

from structura import cargar_modelo, resolver
from tests.equilibrio import equilibrio_de_nudos, equilibrio_global

EJEMPLOS = Path(__file__).parents[1] / "ejemplos"
RTOL = 1e-6
ATOL = 1e-8


def test_armadura_triangular_simple():
    modelo = cargar_modelo(EJEMPLOS / "triangular.json")
    resultado = resolver(modelo)
    raiz = math.sqrt(13)
    esperadas = {
        "AB": 10000 / 3,
        "AC": -10000 * raiz / 6,
        "BC": -10000 * raiz / 6,
    }
    for barra, axial in esperadas.items():
        assert resultado.axiales[barra] == pytest.approx(axial, rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["A"] == pytest.approx((0.0, 0.0), abs=ATOL)
    assert resultado.desplazamientos["B"][0] == pytest.approx(1 / 7500, rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["B"][1] == pytest.approx(0.0, abs=ATOL)
    assert resultado.desplazamientos["C"][0] == pytest.approx(1 / 15000, rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["C"][1] == pytest.approx(-(13 * raiz + 8) / 180000, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["A"] == pytest.approx((0.0, 5000.0), rel=RTOL, abs=ATOL)
    assert resultado.reacciones["B"] == pytest.approx((0.0, 5000.0), rel=RTOL, abs=ATOL)
    equilibrio_global(modelo, resultado)
    equilibrio_de_nudos(modelo, resultado)


def test_pratt_pequena():
    modelo = cargar_modelo(EJEMPLOS / "pratt.json")
    resultado = resolver(modelo)
    esperadas = {
        "AB": 0.0,
        "BC": 0.0,
        "DE": -8000.0,
        "EF": -8000.0,
        "AD": -6000.0,
        "BE": 0.0,
        "CF": -6000.0,
        "DB": 10000.0,
        "FB": 10000.0,
    }
    for barra, axial in esperadas.items():
        assert resultado.axiales[barra] == pytest.approx(axial, rel=RTOL, abs=ATOL)
    ea = 2.0e11 * 1.0e-3
    longitudes = {
        "AB": 4.0,
        "BC": 4.0,
        "DE": 4.0,
        "EF": 4.0,
        "AD": 3.0,
        "BE": 3.0,
        "CF": 3.0,
        "DB": 5.0,
        "FB": 5.0,
    }
    virtual_b = {barra: fuerza / 12000 for barra, fuerza in esperadas.items()}
    flecha_b = sum(esperadas[barra] * virtual_b[barra] * longitudes[barra] for barra in esperadas) / ea
    virtual_dx = {
        "AB": 1.0,
        "BC": 0.0,
        "DE": -0.5,
        "EF": -0.5,
        "AD": 0.375,
        "BE": 0.0,
        "CF": -0.375,
        "DB": -0.625,
        "FB": 0.625,
    }
    virtual_ey = {
        "AB": 0.0,
        "BC": 0.0,
        "DE": -2 / 3,
        "EF": -2 / 3,
        "AD": -0.5,
        "BE": -1.0,
        "CF": -0.5,
        "DB": 5 / 6,
        "FB": 5 / 6,
    }
    ux_d = sum(esperadas[barra] * virtual_dx[barra] * longitudes[barra] for barra in esperadas) / ea
    uy_e = -sum(esperadas[barra] * virtual_ey[barra] * longitudes[barra] for barra in esperadas) / ea
    assert resultado.desplazamientos["B"][1] == pytest.approx(-flecha_b, rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["D"][0] == pytest.approx(ux_d, rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["D"][1] == pytest.approx(-18000 / ea, rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["E"][1] == pytest.approx(uy_e, rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["B"][0] == pytest.approx(0.0, abs=ATOL)
    assert resultado.desplazamientos["E"][0] == pytest.approx(0.0, abs=ATOL)
    assert resultado.desplazamientos["C"][0] == pytest.approx(0.0, abs=ATOL)
    assert resultado.desplazamientos["D"][0] == pytest.approx(-resultado.desplazamientos["F"][0], abs=ATOL)
    assert resultado.desplazamientos["D"][1] == pytest.approx(resultado.desplazamientos["F"][1], rel=RTOL, abs=ATOL)
    assert resultado.reacciones["A"] == pytest.approx((0.0, 6000.0), rel=RTOL, abs=ATOL)
    assert resultado.reacciones["C"] == pytest.approx((0.0, 6000.0), rel=RTOL, abs=ATOL)
    equilibrio_global(modelo, resultado)
    equilibrio_de_nudos(modelo, resultado)


def test_celosia_hiperestatica_de_tres_barras():
    modelo = cargar_modelo(EJEMPLOS / "hiperestatica.json")
    resultado = resolver(modelo)
    ea = 2.0e11 * 5.0e-4
    longitud = math.sqrt(13)
    seno = 3 / longitud
    coseno = 2 / longitud
    k = 2 * (ea / longitud) * seno * seno + ea / 3
    uy = -10000 / k
    n_diag = (ea / longitud) * seno * uy
    n_vert = (ea / 3) * uy
    assert resultado.axiales["AD"] == pytest.approx(n_diag, rel=RTOL, abs=ATOL)
    assert resultado.axiales["BD"] == pytest.approx(n_diag, rel=RTOL, abs=ATOL)
    assert resultado.axiales["CD"] == pytest.approx(n_vert, rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["D"] == pytest.approx((0.0, uy), rel=RTOL, abs=ATOL)
    assert resultado.reacciones["A"] == pytest.approx((-n_diag * coseno, -n_diag * seno), rel=RTOL, abs=ATOL)
    assert resultado.reacciones["B"] == pytest.approx((n_diag * coseno, -n_diag * seno), rel=RTOL, abs=ATOL)
    assert resultado.reacciones["C"] == pytest.approx((0.0, -n_vert), rel=RTOL, abs=ATOL)
    vinculos = 6
    assert len(modelo.barras) + vinculos == 2 * len(modelo.nodos) + 1
    equilibrio_global(modelo, resultado)
    equilibrio_de_nudos(modelo, resultado)


def test_el_mismo_modelo_dos_veces_da_el_mismo_resultado():
    modelo = cargar_modelo(EJEMPLOS / "hiperestatica.json")
    primero = resolver(modelo)
    segundo = resolver(modelo)
    assert primero == segundo


def test_rodillo_x_anula_el_desplazamiento_que_nombra():
    modelo = cargar_modelo(
        {
            "nodes": [
                {"id": "A", "x": 0, "y": 0},
                {"id": "B", "x": 0, "y": 2},
            ],
            "bars": [{"id": "AB", "i": "A", "j": "B", "E": 2.0e11, "A": 1.0e-3}],
            "supports": [
                {"node": "A", "type": "fijo"},
                {"node": "B", "type": "rodillo_x"},
            ],
            "loads": [{"node": "B", "fy": -1000}],
        }
    )
    resultado = resolver(modelo)
    assert resultado.desplazamientos["B"][0] == pytest.approx(0.0, abs=ATOL)
    assert resultado.desplazamientos["B"][1] == pytest.approx(-1000 * 2 / (2.0e11 * 1.0e-3), rel=RTOL, abs=ATOL)
    assert resultado.axiales["AB"] == pytest.approx(-1000.0, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["B"] == pytest.approx((0.0, 0.0), abs=ATOL)
    assert resultado.reacciones["A"][1] == pytest.approx(1000.0, rel=RTOL, abs=ATOL)


def test_barra_axial_y_sentido_del_rodillo():
    modelo = cargar_modelo(
        {
            "nodes": [
                {"id": "A", "x": 0, "y": 0},
                {"id": "B", "x": 2, "y": 0},
            ],
            "bars": [{"id": "AB", "i": "A", "j": "B", "E": 2.0e11, "A": 1.0e-3}],
            "supports": [
                {"node": "A", "type": "fijo"},
                {"node": "B", "type": "rodillo_y"},
            ],
            "loads": [{"node": "B", "fx": 1000, "fy": 0}],
        }
    )
    resultado = resolver(modelo)
    assert resultado.axiales["AB"] == pytest.approx(1000.0, rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["B"][0] == pytest.approx(1000 * 2 / (2.0e11 * 1.0e-3), rel=RTOL, abs=ATOL)
    assert resultado.desplazamientos["B"][1] == pytest.approx(0.0, abs=ATOL)
    assert resultado.reacciones["A"][0] == pytest.approx(-1000.0, rel=RTOL, abs=ATOL)
    assert resultado.reacciones["B"][1] == pytest.approx(0.0, abs=ATOL)
