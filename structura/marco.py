from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from structura.errores import EstructuraInestable
from structura.modelo import Modelo, cargas_por_barra
from structura.rigidez import Esfuerzo, Resultado, _RELACION_SINGULAR


@dataclass(frozen=True)
class _Pieza:
    id: str
    dofs: tuple[int, int, int, int, int, int]
    coseno: float
    seno: float
    longitud: float
    rigidez_axial: float
    rigidez_flexion: float
    qx: float
    qy: float
    libera_i: bool
    libera_j: bool
    libera_axil_i: bool
    libera_axil_j: bool
    libera_cortante_i: bool
    libera_cortante_j: bool


def resolver_marco(modelo: Modelo) -> Resultado:
    indice = {nodo.id: posicion for posicion, nodo in enumerate(modelo.nodos)}
    grados = 3 * len(modelo.nodos)
    rigidez = np.zeros((grados, grados))
    fuerzas = np.zeros(grados)
    piezas: list[_Pieza] = []
    repartidas = cargas_por_barra(modelo)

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
        qx, qy = repartidas[barra.id]
        pieza = _Pieza(
            id=barra.id,
            dofs=(3 * i, 3 * i + 1, 3 * i + 2, 3 * j, 3 * j + 1, 3 * j + 2),
            coseno=coseno,
            seno=seno,
            longitud=longitud,
            rigidez_axial=barra.E * barra.A / longitud,
            rigidez_flexion=0.0 if barra.I is None else barra.E * barra.I,
            qx=qx,
            qy=qy,
            libera_i=barra.libera_giro_i,
            libera_j=barra.libera_giro_j,
            libera_axil_i=barra.libera_axil_i,
            libera_axil_j=barra.libera_axil_j,
            libera_cortante_i=barra.libera_cortante_i,
            libera_cortante_j=barra.libera_cortante_j,
        )
        local, empotramiento = _local(pieza)
        conectados, condensada, empotramiento_conectado = _condensar(local, empotramiento, _liberados(pieza))
        transformacion = _transformacion(coseno, seno)
        reducida = transformacion[np.ix_(conectados, range(6))]
        global_barra = reducida.T @ condensada @ reducida
        equivalente = reducida.T @ (-empotramiento_conectado)
        for a in range(6):
            for b in range(6):
                rigidez[pieza.dofs[a], pieza.dofs[b]] += global_barra[a, b]
        for a in range(6):
            fuerzas[pieza.dofs[a]] += equivalente[a]
        piezas.append(pieza)

    for carga in modelo.cargas:
        i = indice[carga.nodo]
        fuerzas[3 * i] += carga.fx
        fuerzas[3 * i + 1] += carga.fy
        fuerzas[3 * i + 2] += carga.mz

    retenido = np.zeros(grados, dtype=bool)
    for apoyo in modelo.apoyos:
        i = indice[apoyo.nodo]
        if apoyo.retiene_x:
            retenido[3 * i] = True
        if apoyo.retiene_y:
            retenido[3 * i + 1] = True
        if apoyo.retiene_giro:
            retenido[3 * i + 2] = True

    coacciones = int(retenido.sum())
    if coacciones < 3:
        faltan = 3 - coacciones
        cuantos = "Falta al menos 1." if faltan == 1 else f"Faltan al menos {faltan}."
        raise EstructuraInestable(
            "La estructura es inestable: un marco plano necesita al menos 3 coacciones "
            f"y hay {coacciones}. {cuantos}"
        )

    desplazamiento = np.zeros(grados)
    libres = np.flatnonzero(~retenido)
    if libres.size:
        desplazamiento[libres] = _resolver_equilibrada(
            rigidez[np.ix_(libres, libres)],
            fuerzas[libres],
            (libres % 3) == 2,
        )

    reacciones_vector = rigidez @ desplazamiento - fuerzas
    desplazamientos: dict[str, tuple[float, float, float]] = {}
    for posicion, nodo in enumerate(modelo.nodos):
        base = 3 * posicion
        desplazamientos[nodo.id] = (
            float(desplazamiento[base]),
            float(desplazamiento[base + 1]),
            float(desplazamiento[base + 2]),
        )
    reacciones: dict[str, tuple[float, float, float]] = {}
    for apoyo in modelo.apoyos:
        i = indice[apoyo.nodo]
        base = 3 * i
        reacciones[apoyo.nodo] = (
            float(reacciones_vector[base]) if apoyo.retiene_x else 0.0,
            float(reacciones_vector[base + 1]) if apoyo.retiene_y else 0.0,
            float(reacciones_vector[base + 2]) if apoyo.retiene_giro else 0.0,
        )
    esfuerzos: dict[str, Esfuerzo] = {}
    axiales: dict[str, float] = {}
    for pieza in piezas:
        esfuerzo = _esfuerzo(pieza, desplazamiento)
        esfuerzos[pieza.id] = esfuerzo
        axiales[pieza.id] = esfuerzo.n_i
    return Resultado(
        desplazamientos=desplazamientos,
        reacciones=reacciones,
        axiales=axiales,
        esfuerzos=esfuerzos,
    )


def _liberados(pieza: _Pieza) -> tuple[int, ...]:
    indices = []
    if pieza.libera_i:
        indices.append(2)
    if pieza.libera_j:
        indices.append(5)
    return tuple(indices)


def _local(pieza: _Pieza) -> tuple[np.ndarray, np.ndarray]:
    longitud = pieza.longitud
    carga_axil = -pieza.qx * longitud
    carga_i = carga_j = carga_axil / 2
    axial = pieza.rigidez_axial
    if pieza.libera_axil_i or pieza.libera_axil_j:
        axial = 0.0
        carga_i = 0.0 if pieza.libera_axil_i else carga_axil
        carga_j = 0.0 if pieza.libera_axil_j else carga_axil
    flexion = pieza.rigidez_flexion
    rigidez = np.zeros((6, 6))
    rigidez[0, 0] = rigidez[3, 3] = axial
    rigidez[0, 3] = rigidez[3, 0] = -axial
    if pieza.libera_cortante_i or pieza.libera_cortante_j:
        if pieza.libera_i and pieza.libera_j:
            raise EstructuraInestable(
                f"La barra {pieza.id} forma un mecanismo al liberar ambos giros y el cortante. "
                "Conecta al menos un giro o recupera ambos cortantes."
            )
        rigidez[2, 2] = rigidez[5, 5] = flexion / longitud
        rigidez[2, 5] = rigidez[5, 2] = -flexion / longitud
        carga = -pieza.qy * longitud
        v_i = 0.0 if pieza.libera_cortante_i else carga
        v_j = 0.0 if pieza.libera_cortante_j else carga
        m_i = (2 * v_i - v_j) * longitud / 6
        m_j = (v_i - 2 * v_j) * longitud / 6
        return rigidez, np.array([carga_i, v_i, m_i, carga_j, v_j, m_j])
    rigidez[1, 1] = rigidez[4, 4] = 12 * flexion / longitud**3
    rigidez[1, 4] = rigidez[4, 1] = -12 * flexion / longitud**3
    rigidez[1, 2] = rigidez[2, 1] = 6 * flexion / longitud**2
    rigidez[1, 5] = rigidez[5, 1] = 6 * flexion / longitud**2
    rigidez[2, 4] = rigidez[4, 2] = -6 * flexion / longitud**2
    rigidez[4, 5] = rigidez[5, 4] = -6 * flexion / longitud**2
    rigidez[2, 2] = rigidez[5, 5] = 4 * flexion / longitud
    rigidez[2, 5] = rigidez[5, 2] = 2 * flexion / longitud
    empotramiento = np.array(
        [
            carga_i,
            -pieza.qy * longitud / 2,
            -pieza.qy * longitud**2 / 12,
            carga_j,
            -pieza.qy * longitud / 2,
            pieza.qy * longitud**2 / 12,
        ]
    )
    return rigidez, empotramiento


def _condensar(
    rigidez: np.ndarray, empotramiento: np.ndarray, liberados: tuple[int, ...]
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if not liberados:
        return np.arange(6), rigidez, empotramiento
    mask = np.ones(6, dtype=bool)
    mask[list(liberados)] = False
    conectados = np.flatnonzero(mask)
    sueltos = np.flatnonzero(~mask)
    bloque = rigidez[np.ix_(sueltos, sueltos)]
    acople = rigidez[np.ix_(sueltos, conectados)]
    condensada = rigidez[np.ix_(conectados, conectados)] - rigidez[np.ix_(conectados, sueltos)] @ np.linalg.solve(
        bloque, acople
    )
    reducido = empotramiento[conectados] - rigidez[np.ix_(conectados, sueltos)] @ np.linalg.solve(
        bloque, empotramiento[sueltos]
    )
    return conectados, condensada, reducido


def _transformacion(coseno: float, seno: float) -> np.ndarray:
    giro = np.array(
        [
            [coseno, seno, 0.0],
            [-seno, coseno, 0.0],
            [0.0, 0.0, 1.0],
        ]
    )
    transformacion = np.zeros((6, 6))
    transformacion[0:3, 0:3] = giro
    transformacion[3:6, 3:6] = giro
    return transformacion


def _resolver_equilibrada(matriz: np.ndarray, lado: np.ndarray, giro: np.ndarray) -> np.ndarray:
    diagonal = np.diag(matriz).astype(float)
    nulo = diagonal <= 0.0
    if np.any(nulo & ~giro):
        _singular()
    suelto = nulo & giro
    techo = float(np.max(np.abs(lado))) if lado.size else 0.0
    if np.any(np.abs(lado[suelto]) > 1e-8 * techo):
        _singular()
    activo = ~nulo
    coeficientes = np.zeros(lado.shape)
    if not np.any(activo):
        return coeficientes
    bloque = matriz[np.ix_(activo, activo)]
    escala = np.sqrt(diagonal[activo])
    equilibrada = bloque / escala[:, None] / escala[None, :]
    _rechazar_si_singular(equilibrada)
    coeficientes[activo] = np.linalg.solve(equilibrada, lado[activo] / escala) / escala
    return coeficientes


def _rechazar_si_singular(matriz: np.ndarray) -> None:
    singulares = np.linalg.svd(matriz, compute_uv=False)
    mayor = float(singulares[0])
    menor = float(singulares[-1])
    if mayor == 0.0 or menor <= _RELACION_SINGULAR * mayor:
        _singular()


def _singular() -> None:
    raise EstructuraInestable(
        "La estructura es inestable: la matriz de rigidez es singular. "
        "Hay un mecanismo: la geometría, las liberaciones o los apoyos no atan todo el movimiento."
    )


def _esfuerzo(pieza: _Pieza, desplazamiento: np.ndarray) -> Esfuerzo:
    rigidez, empotramiento = _local(pieza)
    estado = np.array([desplazamiento[grado] for grado in pieza.dofs])
    local = _transformacion(pieza.coseno, pieza.seno) @ estado
    liberados = _liberados(pieza)
    if liberados:
        mask = np.ones(6, dtype=bool)
        mask[list(liberados)] = False
        conectados = np.flatnonzero(mask)
        sueltos = np.flatnonzero(~mask)
        local[sueltos] = -np.linalg.solve(
            rigidez[np.ix_(sueltos, sueltos)],
            rigidez[np.ix_(sueltos, conectados)] @ local[conectados] + empotramiento[sueltos],
        )
    extremo = rigidez @ local + empotramiento
    return Esfuerzo(
        n_i=float(-extremo[0]),
        v_i=float(extremo[1]),
        m_i=float(extremo[2]),
        n_j=float(extremo[3]),
        v_j=float(extremo[4]),
        m_j=float(extremo[5]),
    )
