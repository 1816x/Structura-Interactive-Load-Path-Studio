# Structura

Análisis estático lineal de armaduras planas por el método de la rigidez directa.

El programa lee nodos, barras articuladas, apoyos y cargas nodales, ensambla la matriz de rigidez global, aplica las condiciones de apoyo y escribe desplazamientos, reacciones y la fuerza axial de cada barra. La tracción es positiva y la compresión, negativa.

## Instalar

Hace falta Python 3.11 o posterior.

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
```

## Resolver un modelo

```bash
.venv/bin/structura solve ejemplos/triangular.json
```

Con el entorno ya activado también vale `python -m structura solve ejemplos/triangular.json`.

La salida de ese ejemplo, con metros, newtons y pascales, es:

```
Desplazamientos nodales
nodo            ux             uy
----  ------------  -------------
   A  0.000000e+00   0.000000e+00
   B  1.333333e-04   0.000000e+00
   C  6.666667e-05  -3.048454e-04

Reacciones de apoyo
nodo            Rx            Ry
----  ------------  ------------
   A  0.000000e+00  5.000000e+03
   B  0.000000e+00  5.000000e+03

Fuerzas axiales (tensión +, compresión −)
barra              N
-----  -------------
   AB   3.333333e+03
   AC  -6.009252e+03
   BC  -6.009252e+03
```

Otros modelos en `ejemplos/`: `pratt.json`, `hiperestatica.json`, `inestable-faltan-barras.json`, `inestable-colineal.json`.

Si el modelo no se puede calcular, el programa no imprime tabla. Escribe el motivo en la salida de error y termina con código 1. Por ejemplo, `inestable-faltan-barras.json` responde:

```
structura: La estructura es inestable: hay 6 grados de libertad y 5 vínculos (2 barras + 3 reacciones). Falta al menos 1.
```

## Formato del JSON

Las claves están en inglés. Las unidades las elige quien escribe el archivo: tienen que ser coherentes entre sí (en los ejemplos, m, N y Pa). El solver no convierte unidades.

```json
{
  "nodes": [{"id": "A", "x": 0, "y": 0}],
  "bars": [{"id": "AB", "i": "A", "j": "B", "E": 2.0e11, "A": 5.0e-4}],
  "supports": [{"node": "A", "type": "fijo"}],
  "loads": [{"node": "B", "fx": 0, "fy": -10000}]
}
```

| Clave | Qué es |
|---|---|
| `nodes` | `id`, `x`, `y`. El id puede ser texto o entero. |
| `bars` | `i`, `j`, `E`, `A`. `id` es opcional; si falta, se usa `i-j`. `E` y `A` tienen que ser mayores que cero. |
| `supports` | Un apoyo por nodo. |
| `loads` | `fx` y `fy`. Si falta la lista, no hay cargas. Varias cargas en el mismo nodo se suman. |

Apoyos:

| `type` | Qué anula |
|---|---|
| `fijo` | `ux` y `uy` |
| `rodillo_x` | `ux`. `uy` queda libre. |
| `rodillo_y` | `uy`. `ux` queda libre. Es el apoyo móvil de un puente. |
| `rodillo` con `"direction": "x"` o `"y"` | Lo mismo que `rodillo_x` o `rodillo_y`. |

La dirección que lleva el nombre es el desplazamiento que se anula, y por tanto el eje de la reacción. Un valor por debajo de 10⁻⁹ veces el mayor de su familia (desplazamientos por un lado, fuerzas por otro) se imprime como cero: es residuo de redondeo, no un resultado.

La reacción que se imprime es la fuerza que el apoyo ejerce sobre el nodo.

## Pruebas

```bash
.venv/bin/python -m pytest -q
```

La suite compara tres configuraciones de libro con su solución cerrada, con tolerancia relativa 10⁻⁶:

- armadura triangular de tres barras, isostática, con carga vertical en el vértice;
- Pratt de dos paneles (paneles de 4 m y canto de 3 m, diagonales 3-4-5), resuelta por nudos y comprobada por trabajo virtual;
- celosía hiperestática de tres barras que concurren en un nudo libre (dos oblicuas y una vertical), de grado 1.

También se comprueba que la suma de reacciones equilibra las cargas (fuerzas y momento), que cada nudo está en equilibrio, y que una estructura inestable —por faltarle vínculos o por ser singular la matriz— termina con un error que lo dice.

## Fuera de alcance

Interfaz, gráficos, armaduras en 3D, vigas, marcos y cualquier análisis no lineal.
