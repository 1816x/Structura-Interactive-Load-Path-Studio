from __future__ import annotations

import argparse
import sys
from pathlib import Path

from structura.errores import ErrorDeModelo
from structura.modelo import cargar_modelo
from structura.rigidez import Resultado, resolver


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="structura",
        description="Análisis estático lineal de armaduras planas.",
    )
    subcomandos = parser.add_subparsers(dest="comando", required=True)
    resolver_cmd = subcomandos.add_parser("solve", help="resuelve el modelo JSON y escribe la tabla de resultados")
    resolver_cmd.add_argument("modelo", type=Path, help="archivo JSON con nodos, barras, apoyos y cargas")
    args = parser.parse_args(argv)
    try:
        resultado = resolver(cargar_modelo(args.modelo))
    except ErrorDeModelo as exc:
        print(f"structura: {exc}", file=sys.stderr)
        return 1
    print(formatear(resultado), end="")
    return 0


def formatear(resultado: Resultado) -> str:
    escala_u = _maximo(valor for par in resultado.desplazamientos.values() for valor in par)
    escala_f = _maximo(
        valor
        for grupo in (
            (componente for par in resultado.reacciones.values() for componente in par),
            resultado.axiales.values(),
        )
        for valor in grupo
    )
    bloques = [
        ("Desplazamientos nodales", ["nodo", "ux", "uy"], list(resultado.desplazamientos.items()), escala_u),
        ("Reacciones de apoyo", ["nodo", "Rx", "Ry"], list(resultado.reacciones.items()), escala_f),
        ("Fuerzas axiales (tensión +, compresión −)", ["barra", "N"], list(resultado.axiales.items()), escala_f),
    ]
    partes: list[str] = []
    for titulo, cabecera, filas, escala in bloques:
        partes.append(titulo)
        partes.append(_tabla(cabecera, filas, escala))
        partes.append("")
    return "\n".join(partes)


def _maximo(valores) -> float:
    mayor = 0.0
    for valor in valores:
        mayor = max(mayor, abs(float(valor)))
    return mayor


def _tabla(cabecera: list[str], filas: list[tuple], escala: float) -> str:
    numericas = [_numeros(fila) for fila in filas]
    renderizadas = []
    for fila, numeros in zip(filas, numericas):
        renderizadas.append((str(fila[0]), *(_fmt(valor, escala) for valor in numeros)))
    ancho = [len(columna) for columna in cabecera]
    for fila in renderizadas:
        for indice, celda in enumerate(fila):
            ancho[indice] = max(ancho[indice], len(celda))
    bloque = [_unir(cabecera, ancho), _unir(tuple("-" * n for n in ancho), ancho)]
    bloque.extend(_unir(fila, ancho) for fila in renderizadas)
    return "\n".join(bloque)


def _numeros(fila: tuple) -> tuple[float, ...]:
    if isinstance(fila[1], tuple):
        return tuple(float(valor) for valor in fila[1])
    return (float(fila[1]),)


def _unir(celdas: tuple[str, ...] | list[str], ancho: list[int]) -> str:
    return "  ".join(celda.rjust(ancho[indice]) for indice, celda in enumerate(celdas))


def _fmt(valor: float, escala: float) -> str:
    if escala == 0.0 or abs(valor) <= 1e-9 * escala:
        valor = 0.0
    return f"{valor:.6e}"


if __name__ == "__main__":
    raise SystemExit(main())
