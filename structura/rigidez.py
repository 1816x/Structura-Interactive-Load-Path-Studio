from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from structura.errores import EstructuraInestable
from structura.modelo import Modelo, es_marco, validar

_RELACION_SINGULAR = 1e-8


@dataclass(frozen=True)
class Esfuerzo:
    n_i: float
    v_i: float
    m_i: float
    n_j: float
    v_j: float
    m_j: float


@dataclass(frozen=True)
class Resultado:
    desplazamientos: dict[str, tuple[float, ...]]
    reacciones: dict[str, tuple[float, ...]]
    axiales: dict[str, float]
    esfuerzos: dict[str, Esfuerzo] | None = None


def resolver(modelo: Modelo) -> Resultado:
    validar(modelo)
    if es_marco(modelo):
        from structura.marco import resolver_marco

        return resolver_marco(modelo)
    indice = {nodo.id: posicion for posicion, nodo in enumerate(modelo.nodos)}
    grados = 2 * len(modelo.nodos)
    rigidez = np.zeros((grados, grados))
    barras = []
    for barra in modelo.barras:
        i = indice[barra.i]
        j = indice[barra.j]
        origen = modelo.nodos[i]
        destino = modelo.nodos[j]
        dx = destino.x - origen.x
        dy = destino.y - origen.y
        longitud = math.hypot(dx, dy)
        coseno = dx / longitud
        seno = dy / longitud
        rigidez_axial = barra.E * barra.A / longitud
        local = _rigidez_global_de_barra(coseno, seno, rigidez_axial)
        dofs = (2 * i, 2 * i + 1, 2 * j, 2 * j + 1)
        for a in range(4):
            for b in range(4):
                rigidez[dofs[a], dofs[b]] += local[a, b]
        barras.append((barra.id, dofs, coseno, seno, rigidez_axial))

    fuerzas = np.zeros(grados)
    for carga in modelo.cargas:
        i = indice[carga.nodo]
        fuerzas[2 * i] += carga.fx
        fuerzas[2 * i + 1] += carga.fy

    retenido = np.zeros(grados, dtype=bool)
    for apoyo in modelo.apoyos:
        i = indice[apoyo.nodo]
        if apoyo.retiene_x:
            retenido[2 * i] = True
        if apoyo.retiene_y:
            retenido[2 * i + 1] = True

    vinculos = int(retenido.sum())
    if len(modelo.barras) + vinculos < grados:
        faltan = grados - (len(modelo.barras) + vinculos)
        cuantos = "Falta al menos 1." if faltan == 1 else f"Faltan al menos {faltan}."
        raise EstructuraInestable(
            "La estructura es inestable: hay "
            f"{grados} grados de libertad y {len(modelo.barras) + vinculos} vínculos "
            f"({len(modelo.barras)} barras + {vinculos} reacciones). "
            f"{cuantos}"
        )

    desplazamiento = np.zeros(grados)
    libres = np.flatnonzero(~retenido)
    if libres.size:
        reducida = rigidez[np.ix_(libres, libres)]
        _rechazar_si_singular(reducida)
        desplazamiento[libres] = np.linalg.solve(reducida, fuerzas[libres])

    reacciones_vector = rigidez @ desplazamiento - fuerzas
    desplazamientos: dict[str, tuple[float, float]] = {}
    for posicion, nodo in enumerate(modelo.nodos):
        desplazamientos[nodo.id] = (
            float(desplazamiento[2 * posicion]),
            float(desplazamiento[2 * posicion + 1]),
        )
    reacciones: dict[str, tuple[float, float]] = {}
    for apoyo in modelo.apoyos:
        i = indice[apoyo.nodo]
        reacciones[apoyo.nodo] = (
            float(reacciones_vector[2 * i]) if apoyo.retiene_x else 0.0,
            float(reacciones_vector[2 * i + 1]) if apoyo.retiene_y else 0.0,
        )
    axiales = {}
    for identificador, dofs, coseno, seno, rigidez_axial in barras:
        ui, vi, uj, vj = (float(desplazamiento[dof]) for dof in dofs)
        alargamiento = -coseno * ui - seno * vi + coseno * uj + seno * vj
        axiales[identificador] = rigidez_axial * alargamiento
    return Resultado(desplazamientos=desplazamientos, reacciones=reacciones, axiales=axiales)


def _rigidez_global_de_barra(coseno: float, seno: float, rigidez_axial: float) -> np.ndarray:
    cc = coseno * coseno
    ss = seno * seno
    cs = coseno * seno
    return rigidez_axial * np.array(
        [
            [cc, cs, -cc, -cs],
            [cs, ss, -cs, -ss],
            [-cc, -cs, cc, cs],
            [-cs, -ss, cs, ss],
        ]
    )


def _rechazar_si_singular(reducida: np.ndarray) -> None:
    singulares = np.linalg.svd(reducida, compute_uv=False)
    mayor = float(singulares[0])
    menor = float(singulares[-1])
    if mayor == 0.0 or menor <= _RELACION_SINGULAR * mayor:
        raise EstructuraInestable(
            "La estructura es inestable: la matriz de rigidez es singular. "
            "Hay un mecanismo: la geometría o los apoyos no atan todo el movimiento, "
            "aunque el conteo de barras y reacciones parezca suficiente."
        )
