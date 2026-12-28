# Structura · Load Path Studio

[English guide](README.en.md) · [Contrato y verificación](#contrato-del-editor) · [Biblioteca Python](#biblioteca-python)

Explora cómo se reparte una carga en una armadura plana. El editor bilingüe resuelve el modelo en el navegador. La biblioteca Python también resuelve marcos y sirve de referencia para los resultados de la web.

**Uso educativo.** Este simulador no certifica la seguridad de una estructura ni sustituye el cálculo profesional.

## Exportación estática para Vercel

[Evaluación técnica, costes, publicación y fase 2](docs/vercel.md). Usa la raíz del repositorio para que Next.js lea los modelos de `ejemplos/`. El proyecto usa Node 24.x, Rust 1.90.0 y el destino `wasm32-unknown-unknown`. El perfil estático conserva el cálculo en el navegador. No hace falta mantener un equipo encendido después de publicar.

```bash
npm --prefix web ci --include=dev
npm run build:static
STRUCTURA_STATIC=1 npm --prefix web test
```

Playwright necesita Chromium y Python 3 para servir `web/out` en local. Para instalar el navegador, ejecuta `cd web && npx playwright install chromium` en otra terminal desde la raíz. La exportación solo genera archivos. Publicar requiere aprobación expresa. La copia local de cada modelo pertenece al dominio de origen. Exporta el JSON antes de cambiar de dominio.

## Demo local

Desde la raíz del repositorio, con Node 24, npm y rustup en Linux o macOS. En Windows se puede usar WSL. La web no necesita Python durante la ejecución.

```bash
rustup toolchain install 1.90.0 --profile minimal --target wasm32-unknown-unknown
export RUSTUP_TOOLCHAIN=1.90.0
cd web
npm ci
npm run build
npm start
```

Abre [127.0.0.1:3000](http://127.0.0.1:3000). Para desarrollar, usa `npm run dev` en lugar de los dos últimos comandos. Ambos modos compilan Rust al iniciar la construcción. Si cambias Rust, vuelve a ejecutar `npm run wasm` y recarga. El despliegue queda a cargo de Santiago.

1. Elige **Puente Warren** en el menú del título. Cuatro cargas suman 60 kN. En **Reacciones**, A y E reciben 30 kN cada uno.
2. Selecciona G y cambia **Fy** de −20 a −40 kN. Pulsa Intro o sal del campo. A recibe 42,5 kN y E recibe 37,5 kN. El equilibrio de momentos respecto de A da el incremento en E de 20 × 4,5 / 12 = 7,5 kN.
3. Arrastra un nudo para moverlo en pasos de 0,1 m o escribe sus coordenadas. Arrastra el fondo para desplazar la vista. Usa el selector de propiedades para elegir cualquier elemento, incluso si las etiquetas se superponen. El botón de centrar restablece la vista.
4. Compara **Axiales**, **Deformada** y **Utilización**. La línea discontinua muestra la geometría original. El factor × amplifica los desplazamientos en pantalla. Las flechas indican dirección y sentido, su longitud es esquemática y el texto da el módulo en kN.
5. Abre **Triangular** y cambia B a **Libre**. Desaparecen los resultados y aparece el diagnóstico. Deshaz el cambio. **Nuevo** inicia un modelo con un nudo. Agrega nudos, fija sus apoyos y crea barras eligiendo los extremos en Propiedades. Borrar un nudo retira también las barras y cargas asociadas.

## Contrato del editor

[Modelo triangular](ejemplos/triangular.json) · [Esquema ejecutable](web/app/model.ts) · [Motor](web/engine/src/lib.rs)

El editor acepta el subconjunto de armaduras del JSON de Python. Usa identificadores de texto únicos por colección de nudos o barras, de 1 a 32 letras, dígitos o signos `_.-`. Los índices de las respuestas siguen el orden de entrada. No se convierten marcos a armaduras al importar.

| Lista | Valores en el archivo | Presentación |
|---|---|---|
| `nodes` | `id`, `x`, `y` en m, hasta ±100 000 | m, desplazamientos en mm |
| `bars` | `id`, `i`, `j`, `E` en Pa, `A` en m², `allowable` opcional en Pa | GPa, mm² y MPa |
| `supports` | `node` y `type` único por nudo. `fijo` bloquea X e Y, `rodillo_x` o `rodillo_y` bloquea el eje indicado | Reacciones en kN |
| `loads` | Opcional. `node`, `fx`, `fy` en N, hasta ±10¹² por componente. Las componentes omitidas valen cero | Resultante nodal en kN |

El importador normaliza `rodillo` con `direction` igual a `x` o `y`. Al editar una carga se reemplaza la suma del nudo. Se admiten de 1 a 150 nudos, hasta 500 barras y 500 cargas en 1 MiB. E y la tensión admisible van de 1 a 10¹⁵ Pa, A de 10⁻¹⁰ a 100 m². L debe superar 10⁻⁹ m. Una edición incompleta puede guardarse aunque todavía sea inestable.

**Exportar** descarga JSON en unidades SI. El navegador guarda el último modelo validado en `localStorage` del origen. Deshacer conserva hasta 30 cambios en memoria. Los modelos permanecen en el dispositivo. Para conservar una copia independiente, exporta antes de borrar los datos del sitio o editar en otra pestaña. Si falla la lectura, se conserva el contenido anterior hasta la primera edición. Si otra pestaña cambió el archivo, exporta y recarga.

## Del nudo a la fuerza axial

Next.js y TypeScript validan la entrada y dibujan el SVG. El [worker](web/public/worker.mjs) carga el WASM local una vez y pasa JSON UTF-8 mediante [el adaptador](web/public/solve.mjs). Cada petición lleva un número. La interfaz descarta respuestas atrasadas y oculta la tabla mientras cambia el modelo. Rust devuelve `u` en m y `r` en N por pares X/Y, y `axial` en N por barra, o un código de error.

Para una barra recta, el vector unitario es (c, s) = (Δx, Δy)/L. Con t = [−c, −s, c, s], el alargamiento es t·uₑ. La ley de Hooke da N = (EA/L)t·uₑ. Al proyectar N en cada extremo se obtiene kₑ = (EA/L)tᵀt. El motor suma las contribuciones en K, impone desplazamientos nulos en los apoyos y resuelve Kff·uf = Ff por Cholesky con escalado diagonal. Las reacciones salen de Ku − F.

El azul representa tracción positiva y el rojo compresión negativa. La tensión normal es N/A. Solo se muestra utilización si se indica `allowable`, mediante |N|/(A·allowable). El 100 % corresponde a la tensión elegida. No se comprueban pandeo, uniones ni normativa. Se suponen nudos articulados, pequeñas deformaciones, elasticidad lineal y cargas nodales estáticas. Los marcos siguen en la CLI.

Se rechaza el modelo sin barras, con menos barras que grados libres o con pérdida de rigidez. Antes de resolver, se exige que Kff − 10⁻⁸‖Kff‖∞ I admita Cholesky. La cota por suma absoluta de fila puede descartar casos próximos al límite que Python admite con valores singulares. Un pivote escalado ≤ 10⁻¹⁰ también detiene el cálculo. En grados libres se exige un residuo ≤ 10⁻⁷ máx(1 N, ‖F‖∞).

## Reproducir la validación

Desde la raíz tras compilar, con Python 3.12 en Linux y la misma herramienta Rust. Playwright arranca la aplicación de producción en el puerto 3142. Si ya hay Chromium, se puede omitir la descarga y pasar `CHROMIUM_PATH=/usr/bin/chromium npm test` desde `web/`.

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]" openseespy==3.8.0.0
.venv/bin/python -m pytest -q
cargo test --locked --manifest-path web/engine/Cargo.toml
OPENBLAS_NUM_THREADS=1 .venv/bin/python web/tests/validate.py
cd web
npm run check
npx playwright install chromium
npm test
npm run bench
```

Si Git no logra crear enlaces duros al clonar en la prueba de la guardia, define `TMPDIR` en un directorio temporal del mismo volumen. [Studio](.github/workflows/studio.yml) automatiza la parte web. El flujo Pruebas conserva la matriz Python.

[El contraste](web/tests/validate.py) construye un modelo OpenSeesPy independiente con elementos Truss, material Elastic y análisis estático lineal. Compara cada componente de desplazamiento, reacción y axil del WASM con ese cálculo y con Python. Usa la triangular, la Pratt, la hiperestática y tres mallas arriostradas. La tolerancia por valor es 10⁻⁶ |referencia| más 10⁻¹⁰ m o 10⁻⁸ N. En los seis casos, los errores absolutos máximos frente a OpenSeesPy fueron 2,53 × 10⁻¹⁷ m y 5,98 × 10⁻¹⁰ N. Frente a Python fueron 2,34 × 10⁻¹⁷ m y 6,02 × 10⁻¹⁰ N.

[Medición](web/tests/bench.mjs) en Linux x64, Intel Xeon Platinum 8573C, 2 CPU disponibles, Node 24.22.3 y Rust 1.90.0 en modo release. Cada malla recibe cargas en el borde superior. Tras 30 calentamientos se ordenan 200 tiempos de `performance.now()` y se toman los puestos 100 y 190. Incluye JSON, copias y cálculo en WASM ya cargado. Excluye arranque, mensajería y dibujo. Los tiempos varían con el equipo.

| Nudos | Barras | Mediana (ms) | p95 (ms) |
|---:|---:|---:|---:|
| 16 | 33 | 0,124 | 0,498 |
| 49 | 120 | 0,620 | 1,331 |
| 100 | 250 | 3,385 | 5,357 |

## Biblioteca Python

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

Estructuras en 3D, análisis no lineal y dimensionamiento profesional.
