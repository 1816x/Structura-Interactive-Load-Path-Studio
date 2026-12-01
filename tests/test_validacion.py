import json
import subprocess
import sys
from pathlib import Path

import pytest

from structura import ErrorDeModelo, cargar_modelo
from structura.cli import main

EJEMPLOS = Path(__file__).parents[1] / "ejemplos"


def _base():
    return json.loads((EJEMPLOS / "triangular.json").read_text(encoding="utf-8"))


def test_nodo_inexistente_en_una_barra():
    datos = _base()
    datos["bars"][0]["j"] = "Z"
    with pytest.raises(ErrorDeModelo, match="no existe"):
        cargar_modelo(datos)


def test_barra_de_longitud_cero():
    datos = _base()
    datos["nodes"][1]["x"] = 0
    datos["nodes"][1]["y"] = 0
    with pytest.raises(ErrorDeModelo, match="longitud cero"):
        cargar_modelo(datos)


def test_json_invalido_tiene_mensaje_claro(tmp_path):
    ruta = tmp_path / "roto.json"
    ruta.write_text("{esto no es json", encoding="utf-8")
    with pytest.raises(ErrorDeModelo, match="no es JSON válido"):
        cargar_modelo(ruta)


def test_sin_cargas_no_hay_movimiento_ni_axial():
    datos = _base()
    datos["loads"] = []
    resultado_modelo = cargar_modelo(datos)
    from structura import resolver

    resultado = resolver(resultado_modelo)
    for ux, uy in resultado.desplazamientos.values():
        assert ux == pytest.approx(0.0, abs=1e-12)
        assert uy == pytest.approx(0.0, abs=1e-12)
    for axial in resultado.axiales.values():
        assert axial == pytest.approx(0.0, abs=1e-8)


def test_archivo_inexistente():
    with pytest.raises(ErrorDeModelo, match="No existe"):
        cargar_modelo(EJEMPLOS / "no-esta.json")


def test_cli_tabla_del_caso_triangular(capsys):
    codigo = main(["solve", str(EJEMPLOS / "triangular.json")])
    capturado = capsys.readouterr()
    assert codigo == 0
    assert capturado.err == ""
    assert "Desplazamientos nodales" in capturado.out
    assert "Reacciones de apoyo" in capturado.out
    assert "Fuerzas axiales (tensión +, compresión −)" in capturado.out
    assert "5.000000e+03" in capturado.out
    assert "3.333333e+03" in capturado.out


def test_la_tabla_oculta_el_ruido_numerico(capsys):
    codigo = main(["solve", str(EJEMPLOS / "pratt.json")])
    salida = capsys.readouterr().out
    assert codigo == 0
    fila_ab = next(linea for linea in salida.splitlines() if linea.strip().startswith("AB"))
    assert "0.000000e+00" in fila_ab
    assert "e-13" not in salida
    assert "e-12" not in salida


def test_python_menos_m_structura():
    proceso = subprocess.run(
        [sys.executable, "-m", "structura", "solve", str(EJEMPLOS / "triangular.json")],
        check=False,
        capture_output=True,
        text=True,
    )
    assert proceso.returncode == 0
    assert "Fuerzas axiales" in proceso.stdout
    assert proceso.stderr == ""
