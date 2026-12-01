from pathlib import Path

import pytest

from structura import EstructuraInestable, cargar_modelo, resolver
from structura.cli import main

EJEMPLOS = Path(__file__).parents[1] / "ejemplos"


def test_faltan_vinculos():
    modelo = cargar_modelo(EJEMPLOS / "inestable-faltan-barras.json")
    with pytest.raises(EstructuraInestable, match="inestable") as exc:
        resolver(modelo)
    assert "vínculos" in str(exc.value)


def test_geometria_colineal_singular():
    modelo = cargar_modelo(EJEMPLOS / "inestable-colineal.json")
    with pytest.raises(EstructuraInestable, match="singular"):
        resolver(modelo)


def test_la_cli_informa_la_inestabilidad_sin_tabla(capsys):
    codigo = main(["solve", str(EJEMPLOS / "inestable-colineal.json")])
    capturado = capsys.readouterr()
    assert codigo == 1
    assert capturado.out == ""
    assert "inestable" in capturado.err
    assert "singular" in capturado.err
