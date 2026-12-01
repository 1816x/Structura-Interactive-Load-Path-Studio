from pathlib import Path

from structura import cargar_modelo, resolver
from tests.equilibrio import equilibrio_de_nudos, equilibrio_global

EJEMPLOS = Path(__file__).parents[1] / "ejemplos"


def test_la_suma_de_reacciones_equilibra_las_cargas():
    for nombre in ("triangular.json", "pratt.json", "hiperestatica.json"):
        modelo = cargar_modelo(EJEMPLOS / nombre)
        resultado = resolver(modelo)
        equilibrio_global(modelo, resultado)
        equilibrio_de_nudos(modelo, resultado)
