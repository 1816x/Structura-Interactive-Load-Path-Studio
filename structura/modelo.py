from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

from structura.errores import ErrorDeModelo


@dataclass(frozen=True)
class Nodo:
    id: str
    x: float
    y: float


@dataclass(frozen=True)
class Barra:
    id: str
    i: str
    j: str
    E: float
    A: float
    I: float | None = None
    libera_giro_i: bool = False
    libera_giro_j: bool = False
    libera_axil_i: bool = False
    libera_axil_j: bool = False
    libera_cortante_i: bool = False
    libera_cortante_j: bool = False


@dataclass(frozen=True)
class Apoyo:
    nodo: str
    retiene_x: bool
    retiene_y: bool
    retiene_giro: bool = False


@dataclass(frozen=True)
class Carga:
    nodo: str
    fx: float
    fy: float
    mz: float = 0.0


@dataclass(frozen=True)
class CargaRepartida:
    barra: str
    qx: float
    qy: float


@dataclass(frozen=True)
class Modelo:
    nodos: tuple[Nodo, ...]
    barras: tuple[Barra, ...]
    apoyos: tuple[Apoyo, ...]
    cargas: tuple[Carga, ...]
    repartidas: tuple[CargaRepartida, ...] = ()


def es_marco(modelo: Modelo) -> bool:
    return any(barra.I is not None for barra in modelo.barras)


def cargar_modelo(origen: dict | str | Path) -> Modelo:
    if isinstance(origen, dict):
        datos = origen
    else:
        ruta = Path(origen)
        if not ruta.is_file():
            raise ErrorDeModelo(f"No existe el archivo de modelo: {ruta}")
        try:
            texto = ruta.read_text(encoding="utf-8")
        except OSError as exc:
            raise ErrorDeModelo(f"No se pudo leer {ruta}: {exc.strerror}") from exc
        try:
            datos = json.loads(texto)
        except json.JSONDecodeError as exc:
            raise ErrorDeModelo(
                f"El archivo {ruta} no es JSON válido: {exc.msg} (línea {exc.lineno})."
            ) from exc
    modelo = interpretar(datos)
    validar(modelo)
    return modelo


def interpretar(datos: object) -> Modelo:
    if not isinstance(datos, dict):
        raise ErrorDeModelo("El modelo tiene que ser un objeto JSON con nodos, barras, apoyos y cargas.")
    nodos = tuple(_nodo(item, posicion) for posicion, item in enumerate(_lista(datos, "nodes"), start=1))
    barras = tuple(_barra(item, posicion) for posicion, item in enumerate(_lista(datos, "bars"), start=1))
    apoyos = tuple(_apoyo(item, posicion) for posicion, item in enumerate(_lista(datos, "supports"), start=1))
    cargas = tuple(_carga(item, posicion) for posicion, item in enumerate(_lista(datos, "loads", obligatoria=False), start=1))
    repartidas = tuple(
        _repartida(item, posicion)
        for posicion, item in enumerate(_lista(datos, "distributed_loads", obligatoria=False), start=1)
    )
    return Modelo(nodos=nodos, barras=barras, apoyos=apoyos, cargas=cargas, repartidas=repartidas)


def validar(modelo: Modelo) -> None:
    if not modelo.nodos:
        raise ErrorDeModelo("El modelo no tiene nodos.")
    ids = [nodo.id for nodo in modelo.nodos]
    repetidos = _repetidos(ids)
    if repetidos:
        raise ErrorDeModelo(f"Hay nodos con el mismo id: {', '.join(repetidos)}.")
    conocidos = set(ids)
    if not modelo.barras:
        raise ErrorDeModelo("El modelo no tiene barras.")
    ids_barra = [barra.id for barra in modelo.barras]
    repetidas = _repetidos(ids_barra)
    if repetidas:
        raise ErrorDeModelo(f"Hay barras con el mismo id: {', '.join(repetidas)}.")
    coordenadas = {nodo.id: (nodo.x, nodo.y) for nodo in modelo.nodos}
    for barra in modelo.barras:
        for extremo in (barra.i, barra.j):
            if extremo not in conocidos:
                raise ErrorDeModelo(f"La barra {barra.id} cita el nodo {extremo}, que no existe.")
        if barra.E <= 0 or barra.A <= 0:
            raise ErrorDeModelo(
                f"La barra {barra.id} necesita módulo E y área A mayores que cero "
                f"(llegó E={barra.E}, A={barra.A})."
            )
        if barra.I is not None and barra.I <= 0:
            raise ErrorDeModelo(
                f"La barra {barra.id} necesita inercia I mayor que cero (llegó I={barra.I})."
            )
        xi, yi = coordenadas[barra.i]
        xj, yj = coordenadas[barra.j]
        if math.hypot(xj - xi, yj - yi) == 0.0:
            raise ErrorDeModelo(
                f"La barra {barra.id} tiene longitud cero: los nodos {barra.i} y {barra.j} coinciden."
            )
    marco = es_marco(modelo)
    for barra in modelo.barras:
        if barra.I is None and (barra.libera_axil_i or barra.libera_axil_j):
            raise ErrorDeModelo(
                f"La barra {barra.id} necesita inercia I para liberar el axil. Quita axial_releases o añade I."
            )
        if barra.I is None and (barra.libera_cortante_i or barra.libera_cortante_j):
            raise ErrorDeModelo(
                f"La barra {barra.id} necesita inercia I para liberar el cortante. Quita shear_releases o añade I."
            )
        if not (barra.libera_giro_i or barra.libera_giro_j):
            continue
        if not marco:
            raise ErrorDeModelo(
                f"La barra {barra.id} libera un giro, y una armadura no tiene giro. "
                "Añade I a una barra si el modelo es un marco."
            )
        if barra.I is None:
            raise ErrorDeModelo(
                f"La barra {barra.id} no tiene inercia: ya es articulada. Quita releases."
            )
    if not modelo.apoyos:
        raise ErrorDeModelo("El modelo no tiene apoyos: la estructura no está sujeta.")
    vistos: set[str] = set()
    for apoyo in modelo.apoyos:
        if apoyo.nodo not in conocidos:
            raise ErrorDeModelo(f"El apoyo del nodo {apoyo.nodo} cita un nodo que no existe.")
        if apoyo.nodo in vistos:
            raise ErrorDeModelo(f"El nodo {apoyo.nodo} tiene dos apoyos; deja uno solo.")
        if not apoyo.retiene_x and not apoyo.retiene_y and not apoyo.retiene_giro:
            raise ErrorDeModelo(f"El apoyo del nodo {apoyo.nodo} no retiene ningún desplazamiento.")
        if apoyo.retiene_giro and not marco:
            raise ErrorDeModelo(
                f"El apoyo del nodo {apoyo.nodo} es empotrado, y una armadura no tiene giro. "
                "Quita el empotramiento o añade I a una barra."
            )
        vistos.add(apoyo.nodo)
    for carga in modelo.cargas:
        if carga.nodo not in conocidos:
            raise ErrorDeModelo(f"La carga del nodo {carga.nodo} cita un nodo que no existe.")
        if carga.mz != 0.0 and not marco:
            raise ErrorDeModelo(
                f"La carga del nodo {carga.nodo} trae un momento mz, y una armadura no tiene giro. "
                "Añade I a una barra si el modelo es un marco."
            )
    por_id = {barra.id: barra for barra in modelo.barras}
    for repartida in modelo.repartidas:
        if repartida.barra not in por_id:
            raise ErrorDeModelo(f"La carga repartida cita la barra {repartida.barra}, que no existe.")
        if not marco:
            raise ErrorDeModelo(
                f"La carga repartida de la barra {repartida.barra} no cabe en una armadura. "
                "Añade I a una barra si el modelo es un marco."
            )
    if not modelo.repartidas:
        return
    totales = cargas_por_barra(modelo)
    sin_flexion = [barra.id for barra in modelo.barras if barra.I is None and totales[barra.id][1] != 0.0]
    if sin_flexion:
        raise ErrorDeModelo(
            "Una barra sin inercia no resiste carga transversal qy. "
            f"Llega en: {', '.join(sin_flexion)}. Pásala a los nudos o dale inercia."
        )
    for id_barra, (qx, qy) in totales.items():
        barra = por_id[id_barra]
        if barra.libera_cortante_i and barra.libera_cortante_j and qy != 0.0:
            raise ErrorDeModelo(
                f"La barra {id_barra} tiene el cortante libre en ambos extremos y no puede equilibrar qy. "
                "Conecta el cortante en un extremo o revisa la carga."
            )
        if barra.libera_axil_i and barra.libera_axil_j and qx != 0.0:
            raise ErrorDeModelo(
                f"La barra {id_barra} tiene el axil libre en ambos extremos y no puede equilibrar qx. "
                "Conecta el axil en un extremo o revisa la carga."
            )


def cargas_por_barra(modelo: Modelo) -> dict[str, tuple[float, float]]:
    totales = {barra.id: [0.0, 0.0] for barra in modelo.barras}
    for carga in modelo.repartidas:
        totales[carga.barra][0] += carga.qx
        totales[carga.barra][1] += carga.qy
    return {barra: (par[0], par[1]) for barra, par in totales.items()}


def _lista(datos: dict, clave: str, obligatoria: bool = True) -> list:
    if clave not in datos:
        if obligatoria:
            raise ErrorDeModelo(f"Falta la lista '{clave}' en el modelo.")
        return []
    valor = datos[clave]
    if not isinstance(valor, list):
        raise ErrorDeModelo(f"'{clave}' tiene que ser una lista.")
    return valor


def _objeto(item: object, contexto: str) -> dict:
    if not isinstance(item, dict):
        raise ErrorDeModelo(f"{contexto} tiene que ser un objeto.")
    return item


def _nodo(item: object, posicion: int) -> Nodo:
    datos = _objeto(item, f"El nodo número {posicion}")
    return Nodo(
        id=_identificador(datos.get("id"), f"el id del nodo número {posicion}"),
        x=_numero(datos.get("x"), f"la coordenada x del nodo número {posicion}"),
        y=_numero(datos.get("y"), f"la coordenada y del nodo número {posicion}"),
    )


def _barra(item: object, posicion: int) -> Barra:
    datos = _objeto(item, f"La barra número {posicion}")
    inicio = _identificador(datos.get("i"), f"el nodo i de la barra número {posicion}")
    fin = _identificador(datos.get("j"), f"el nodo j de la barra número {posicion}")
    crudo = datos.get("id")
    if crudo is None:
        identificador = f"{inicio}-{fin}"
    else:
        identificador = _identificador(crudo, f"el id de la barra número {posicion}")
    inercia = datos.get("I", None)
    if inercia is not None:
        inercia = _numero(inercia, f"la inercia I de la barra número {posicion}")
    libera_i, libera_j = _liberaciones(datos, "releases", posicion)
    axil_i, axil_j = _liberaciones(datos, "axial_releases", posicion)
    cortante_i, cortante_j = _liberaciones(datos, "shear_releases", posicion)
    return Barra(
        id=identificador,
        i=inicio,
        j=fin,
        E=_numero(datos.get("E"), f"el módulo E de la barra número {posicion}"),
        A=_numero(datos.get("A"), f"el área A de la barra número {posicion}"),
        I=inercia,
        libera_giro_i=libera_i,
        libera_giro_j=libera_j,
        libera_axil_i=axil_i,
        libera_axil_j=axil_j,
        libera_cortante_i=cortante_i,
        libera_cortante_j=cortante_j,
    )


def _apoyo(item: object, posicion: int) -> Apoyo:
    datos = _objeto(item, f"El apoyo número {posicion}")
    nodo = _identificador(datos.get("node"), f"el nodo del apoyo número {posicion}")
    retiene_x, retiene_y, retiene_giro = _retenciones(datos.get("type"), datos.get("direction"), posicion)
    return Apoyo(nodo=nodo, retiene_x=retiene_x, retiene_y=retiene_y, retiene_giro=retiene_giro)


def _carga(item: object, posicion: int) -> Carga:
    datos = _objeto(item, f"La carga número {posicion}")
    return Carga(
        nodo=_identificador(datos.get("node"), f"el nodo de la carga número {posicion}"),
        fx=_numero(datos.get("fx", 0), f"fx de la carga número {posicion}"),
        fy=_numero(datos.get("fy", 0), f"fy de la carga número {posicion}"),
        mz=_numero(datos.get("mz", 0), f"mz de la carga número {posicion}"),
    )


def _repartida(item: object, posicion: int) -> CargaRepartida:
    datos = _objeto(item, f"La carga repartida número {posicion}")
    return CargaRepartida(
        barra=_identificador(datos.get("bar"), f"la barra de la carga repartida número {posicion}"),
        qx=_numero(datos.get("qx", 0), f"qx de la carga repartida número {posicion}"),
        qy=_numero(datos.get("qy", 0), f"qy de la carga repartida número {posicion}"),
    )


def _liberaciones(datos: dict, clave: str, posicion: int) -> tuple[bool, bool]:
    valor = datos.get(clave)
    if valor is None:
        return False, False
    contexto = f"{clave} de la barra número {posicion}"
    if not isinstance(valor, list):
        raise ErrorDeModelo(f"{contexto} tiene que ser una lista de extremos ('i', 'j').")
    extremos = set()
    for extremo in valor:
        nombre = extremo.strip().lower() if isinstance(extremo, str) else None
        if nombre not in ("i", "j"):
            raise ErrorDeModelo(f"{contexto} contiene {extremo!r}. Usa 'i' o 'j'.")
        if nombre in extremos:
            raise ErrorDeModelo(f"{contexto} repite la liberación del extremo {nombre}.")
        extremos.add(nombre)
    return "i" in extremos, "j" in extremos


def _retenciones(tipo: object, direccion: object, posicion: int) -> tuple[bool, bool, bool]:
    if not isinstance(tipo, str):
        raise ErrorDeModelo(
            f"El apoyo número {posicion} necesita type 'fijo', 'empotrado', 'rodillo_x' o 'rodillo_y'."
        )
    nombre = tipo.strip().lower().replace("-", "_")
    if nombre == "fijo":
        return True, True, False
    if nombre == "empotrado":
        return True, True, True
    if nombre == "rodillo_x":
        return True, False, False
    if nombre == "rodillo_y":
        return False, True, False
    if nombre == "rodillo":
        eje = direccion.strip().lower() if isinstance(direccion, str) else ""
        if eje == "x":
            return True, False, False
        if eje == "y":
            return False, True, False
        raise ErrorDeModelo(
            f"El rodillo número {posicion} necesita direction 'x' o 'y' "
            "(el eje cuyo desplazamiento se anula)."
        )
    raise ErrorDeModelo(
        f"El apoyo número {posicion} tiene type {tipo!r}. "
        "Usa 'fijo', 'empotrado', 'rodillo_x', 'rodillo_y' o 'rodillo' con direction."
    )


def _identificador(valor: object, contexto: str) -> str:
    if isinstance(valor, bool) or not isinstance(valor, (str, int)):
        raise ErrorDeModelo(f"Se esperaba un id en {contexto} y llegó {valor!r}.")
    texto = str(valor).strip()
    if not texto:
        raise ErrorDeModelo(f"El id de {contexto} está vacío.")
    return texto


def _numero(valor: object, contexto: str) -> float:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ErrorDeModelo(f"Se esperaba un número en {contexto} y llegó {valor!r}.")
    numero = float(valor)
    if not math.isfinite(numero):
        raise ErrorDeModelo(f"El valor de {contexto} no es finito ({valor!r}).")
    return numero


def _repetidos(ids: list[str]) -> list[str]:
    vistos: set[str] = set()
    repetidos: list[str] = []
    for identificador in ids:
        if identificador in vistos and identificador not in repetidos:
            repetidos.append(identificador)
        vistos.add(identificador)
    return repetidos
