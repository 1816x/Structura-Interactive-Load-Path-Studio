# Structura

Análisis estático lineal de armaduras y marcos planos por el método de la rigidez directa.

El programa lee nodos, barras, apoyos y cargas, ensambla la matriz de rigidez global y escribe desplazamientos y reacciones. En una armadura, la fuerza axial de cada barra: tracción positiva, compresión negativa. En un marco, los esfuerzos de extremo N, V y M. Una barra sin inercia `I` es articulada. Si ninguna barra trae `I`, el modelo es una armadura. Si alguna la trae, es un marco, y las barras sin `I` siguen articuladas dentro de ese marco.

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

Otros modelos de armadura en `ejemplos/`: `pratt.json`, `hiperestatica.json`, `inestable-faltan-barras.json`, `inestable-colineal.json`.

## Un marco

La viga empotrada de `ejemplos/viga-empotrada.json` mide 3 m, con E = 2×10¹¹ Pa, A = 0,02 m² e I = 10⁻⁵ m⁴. La carga es 1000 N hacia abajo en el extremo libre. La flecha de la resistencia de materiales es PL³/3EI = 4,5×10⁻³ m.

```bash
.venv/bin/structura solve ejemplos/viga-empotrada.json
```

```
Desplazamientos nodales
nodo            ux             uy             rz
----  ------------  -------------  -------------
   A  0.000000e+00   0.000000e+00   0.000000e+00
   B  0.000000e+00  -4.500000e-03  -2.250000e-03

Reacciones de apoyo
nodo            Rx            Ry            Mz
----  ------------  ------------  ------------
   A  0.000000e+00  1.000000e+03  3.000000e+03

Fuerzas de extremo (N tensión +; V local; M antihorario +)
barra            Ni            Vi            Mi            Nj             Vj            Mj
-----  ------------  ------------  ------------  ------------  -------------  ------------
   AB  0.000000e+00  1.000000e+03  3.000000e+03  0.000000e+00  -1.000000e+03  0.000000e+00
```

`ejemplos/viga-simple.json` es la viga apoyada con carga uniforme. Lleva un nudo en el centro: la flecha 5wL⁴/384EI y el momento wL²/8 están en el vano, y una barra sola entre los apoyos no los escribe. `ejemplos/portico.json` es un marco de un vano con las dos bases empotradas y carga horizontal en el dintel.

Si el modelo no se puede calcular, el programa no imprime tabla. Escribe el motivo en la salida de error y termina con código 1. Por ejemplo, `inestable-faltan-barras.json` responde:

```
structura: La estructura es inestable: hay 6 grados de libertad y 5 vínculos (2 barras + 3 reacciones). Falta al menos 1.
```

### Liberar el cortante en un extremo

En [esta viga de 3 m](ejemplos/viga-cortante-liberado.json), la barra AB lleva `"shear_releases": ["j"]`. Así se libera el cortante en B y se mantiene la conexión de giro.

```bash
.venv/bin/structura solve ejemplos/viga-cortante-liberado.json
```

En **Fuerzas de extremo**, busca la fila `AB`. La columna `Vj` debe mostrar `0.000000e+00`. El apoyo A equilibra la carga uniforme de 1000 N/m con una reacción de 3000 N hacia arriba (`Vi = 3000 N`). B todavía transmite un momento de 1500 N·m (`Mj`).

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
| `bars` | `i`, `j`, `E`, `A`. `id` es opcional; si falta, se usa `i-j`. `E` y `A` tienen que ser mayores que cero. `I`, si está, es la inercia y tiene que ser mayor que cero. Con una sola `I`, el modelo es un marco; una barra que no la trae es articulada y solo aporta axil. `releases` es opcional y solo vale en una barra con `I`: una lista con `i`, `j` o los dos. Corta el giro de ese extremo. La lista opcional `axial_releases` libera el axil en los extremos indicados de una barra con `I`. La lista opcional `shear_releases` libera el cortante local en barras con `I`. |
| `supports` | Un apoyo por nodo. |
| `loads` | `fx`, `fy` y, en un marco, `mz`. Si falta la lista, no hay cargas nodales. Varias cargas en el mismo nodo se suman. |
| `distributed_loads` | Solo en un marco. `bar`, `qx`, `qy`: fuerza por unidad de longitud en ejes locales de la barra. En una barra sin `I` solo cabe `qx`. Si falta la lista, no hay carga repartida. |

Con `"axial_releases": ["j"]`, la tabla muestra `Nj = 0`. Se puede indicar `["i"]` o `["i", "j"]` y combinar la lista con `releases` para liberar también un giro. Si queda un extremo conectado, este equilibra la resultante `qx·L`, donde `L` es la longitud de la barra. Con ambos extremos libres en axil, la suma de las `qx` de esa barra debe ser cero para que haya equilibrio.

Con `shear_releases` puedes liberar el cortante en el inicio (`["i"]`), en el final (`["j"]`) o en ambos extremos (`["i", "j"]`). En este último caso, la suma de las cargas `qy` de la barra debe ser cero. Si liberas el cortante en al menos un extremo y el giro en los dos, la barra forma un mecanismo.

Apoyos:

| `type` | Qué anula |
|---|---|
| `fijo` | `ux` y `uy`. En un marco el giro queda libre. |
| `empotrado` | `ux`, `uy` y el giro. Solo en un marco. |
| `rodillo_x` | `ux`. `uy` queda libre. En un marco, el giro también queda libre. |
| `rodillo_y` | `uy`. `ux` queda libre. Es el apoyo móvil de un puente. En un marco, el giro queda libre. |
| `rodillo` con `"direction": "x"` o `"y"` | Lo mismo que `rodillo_x` o `rodillo_y`. |

La dirección que lleva el nombre es el desplazamiento que se anula, y por tanto el eje de la reacción. Un valor por debajo de 10⁻⁹ veces el mayor de su familia se imprime como cero: es residuo de redondeo, no un resultado. En una armadura las familias son los desplazamientos y las fuerzas. En un marco son las traslaciones, los giros, las fuerzas y los momentos.

La reacción que se imprime es la fuerza o el momento que el apoyo ejerce sobre el nodo.

En un marco el eje local x de cada barra va de i a j, y el eje local y se obtiene girándolo 90° en sentido antihorario. N positivo es tracción. V y M son lo que el nudo ejerce sobre la barra. El momento positivo es antihorario. `qy` positivo empuja hacia el eje local y.

## Pruebas

```bash
.venv/bin/python -m pytest -q
```

La suite compara las armaduras y los marcos de libro con su solución cerrada, con tolerancia relativa 10⁻⁶.

Armaduras:

- armadura triangular de tres barras, isostática, con carga vertical en el vértice;
- Pratt de dos paneles (paneles de 4 m y canto de 3 m, diagonales 3-4-5), resuelta por nudos y comprobada por trabajo virtual;
- celosía hiperestática de tres barras que concurren en un nudo libre (dos oblicuas y una vertical), de grado 1.

También se comprueba que la suma de reacciones equilibra las cargas (fuerzas y momento), que cada nudo de la armadura está en equilibrio, y que una estructura inestable —por faltarle vínculos o por ser singular la matriz— termina con un error que lo dice.

Marcos, en `tests/test_marcos.py`:

- viga empotrada con carga en la punta, y la misma pieza en vertical;
- viga simplemente apoyada con carga uniforme, con la flecha en el centro;
- marco de un vano con bases empotradas;
- viga biempotrada con una liberación de giro en un extremo;
- voladizo con tirante vertical articulado, columna con tirante diagonal y nudo al que solo llegan barras articuladas.

## Fuera de alcance

Interfaz, gráficos, estructuras en 3D y cualquier análisis no lineal.
