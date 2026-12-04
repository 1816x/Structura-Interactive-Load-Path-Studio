# Cómo lo hacemos

## Lenguaje y pruebas

**Hacemos:** Python 3.11 o posterior, numpy para ensamblar y resolver la matriz de rigidez, pytest en `.venv`. El comando de la suite es `.venv/bin/python -m pytest -q`.

**Porque:** el sistema es lineal, denso y pequeño. Esta etapa necesita un oráculo que se pueda contrastar con casos de libro, y no había código previo al que engancharse.

**Descartamos:** un solver escrito a mano en Python puro, que repetiría el mismo álgebra con más código. También queda fuera de esta etapa un motor que corra en el navegador. La dirección que se ha nombrado para eso, y que no está decidida, es Rust compilado a WASM, una interfaz en Next.js y OpenSeesPy.

**Lo reabriríamos si:** hace falta una pantalla o que el cálculo corra dentro del navegador. Esa decisión es de producto y la toma Santiago. Hasta entonces el motor de esta etapa sigue siendo el oráculo en Python.

## Método de trabajo

**Hacemos:** el estado vive en `.proyecto/`. Cada cambio se comprueba ejecutándolo. Lo que llega a `main` lo fusiona Santiago. Los comandos de prueba y el hecho de que no hay interfaz están en `.proyecto/config.yaml`.

**Porque:** la conversación se pierde; los ficheros no. El código va sin comentarios y la prosa sigue `estilo.md`.

**Descartamos:** versionar el archivo del método, una rama intermedia de integración, y cualquier flujo en el que el agente fusione o despliegue solo.

**Lo reabriríamos si:** el repositorio pasa a tener interfaz. Entonces se instala el pack de diseño, que hoy no corresponde.

## Ramas

La rama de trabajo es `cursor/…` y sale de `main`. El agente abre un pull request hacia `main` y no lo fusiona. No hay force-push, no hay `--no-verify` y no hay push directo a `main`.

## Modelo numérico

Unidades coherentes, sin conversión. Los ejemplos usan m, N y Pa. Un momento queda en unidad de fuerza por unidad de longitud.

### Armadura

Rigidez directa de barra de celosía en 2D. Grados de libertad `ux`, `uy` por nodo. La axial sale del alargamiento proyectado: tracción positiva, compresión negativa.

`rodillo_x` anula `ux` y deja `uy` libre. `rodillo_y` anula `uy` y deja `ux` libre (el rodillo de un puente). El nombre es el eje retenido, que es también el eje de la reacción. En la componente libre la reacción publicada es 0: el apoyo no empuja en esa dirección.

Inestable, en la armadura, en este orden:

1. Si barras + reacciones < 2 × nodos, el mensaje dice cuántos vínculos faltan. Esa desigualdad es necesaria en una armadura plana: no marca como inestable una estructura que sí se sostiene.
2. Si el conteo pasa pero el menor valor singular de la matriz reducida es ≤ 10⁻⁸ veces el mayor, el mensaje dice que la matriz es singular. Cubre el mecanismo geométrico (barras colineales, por ejemplo).

La tolerancia de las pruebas de libro es relativa, 10⁻⁶. En un cero exacto la tolerancia relativa no está definida; ahí se usa un absoluto de 10⁻⁸. La tabla imprime como cero lo que queda por debajo de 10⁻⁹ veces el mayor desplazamiento, o de la mayor fuerza, según el bloque.

Las referencias no salen de una página escaneada. Son la solución cerrada de tres configuraciones clásicas: la triangular isostática, la Pratt de dos paneles resuelta por nudos y trabajo virtual, y la celosía de tres barras de grado 1. Las fórmulas viven en `tests/test_casos_libro.py`, al lado del JSON de `ejemplos/`.

Las claves del JSON están en inglés (`nodes`, `bars`, `supports`, `loads`). El texto que ve quien ejecuta el programa está en castellano.

### Marco

Una barra con inercia `I` convierte el modelo en marco. Sin ninguna `I`, el cálculo de la armadura no cambia. En un marco, una barra sin `I` es articulada: se ensambla solo con su axil, en `ux` y `uy`. No aporta cortante ni momento. `releases` en esa barra no cabe, porque ya está articulada. `qy` tampoco: no hay flexión que lo resista. `qx` sí, como carga axial repartida.

Grados de libertad `ux`, `uy`, `rz` por nodo. El giro es antihorario positivo. La barra es de Euler-Bernoulli: axil y flexión desacoplados en ejes locales. El eje local x va de i a j. El eje local y sale de girar ese eje 90° en sentido antihorario.

`qx` y `qy` son fuerza por unidad de longitud en esos ejes. El vector de empotramiento perfecto entra en la recuperación de esfuerzos. Al nudo se le aplica el opuesto. N es tracción positiva. V y M son la fuerza y el momento que el nudo ejerce sobre la barra. En el resultado, `axiales` repite N del extremo i. Los dos extremos están en `esfuerzos`.

La tabla escribe nudos y extremos. Una sola barra entre dos apoyos no enseña la flecha 5wL⁴/384EI ni el momento wL²/8. Están en el vano. Para verlos hace falta un nudo en el centro, como en `ejemplos/viga-simple.json`.

`fijo` retiene `ux` y `uy` y deja el giro libre, igual que en la armadura. `empotrado` retiene los tres. `rodillo_x` y `rodillo_y` no retienen el giro. `releases` admite `i`, `j` o los dos: corta el giro de ese extremo y lo condensa antes de ensamblar. La lista `axial_releases` acepta los mismos extremos en barras con `I`. Al liberar uno, la rigidez axial local queda en cero. El extremo conectado equilibra la resultante `qx·L`. Con ambos libres, la suma de las `qx` de la barra debe ser cero. La flexión se calcula con las liberaciones de giro de `releases`.

Inestable, en el marco, en este orden:

1. Con menos de 3 coacciones, el mensaje dice cuántas faltan para tres.
2. Un giro libre con diagonal nula y sin momento se saca del sistema y se queda en cero. Es un giro que ninguna barra de marco ata. Al nudo solo llegan barras articuladas, o la barra que llegaba liberó ese extremo. Si ese giro es el único grado libre, la estructura se resuelve igual: ese giro queda en cero y las reacciones salen del empotramiento. Si el momento en ese giro pasa de 10⁻⁸ veces el mayor término del vector de cargas, el mensaje dice que la matriz es singular. Una traslación con diagonal nula también lo dice, haya carga o no: el nudo no está sujeto en esa dirección.
3. Con el resto se escala cada fila y cada columna por la raíz de su diagonal. Si el menor valor singular es ≤ 10⁻⁸ veces el mayor, el mensaje dice que la matriz es singular. El umbral es el mismo número que en la armadura. La matriz a la que se aplica no.

El escalado evita el falso mecanismo cuando el axil y la flexión están en grados de libertad distintos. No recupera la flexión si, en el mismo grado, EA/L y EI/L³ se suman y el cociente pasa de unas 10⁸. Float64 se queda con el axil y el marco puede salir torcido o singular. Lo mismo pasa si una barra articulada muy rígida une dos nudos cuyo alargamiento el equilibrio pone a cero: el área no cambia la flecha, y por encima de ese cociente el cálculo puede llamar singular a un voladizo que sí se sostiene. Las secciones de los ejemplos no llegan a ese cociente.

La tolerancia de las pruebas no cambia: relativa 10⁻⁶, y absoluto 10⁻⁸ donde el cero exacto deja la relativa sin definir. En la tabla de un marco, traslaciones, giros, fuerzas y momentos tienen cada uno su máximo. Lo que queda por debajo de 10⁻⁹ veces ese máximo se imprime como cero.

Las referencias no salen de una página escaneada. Viven en `tests/test_marcos.py`, al lado del JSON de `ejemplos/`. Son la solución cerrada de estos casos:

- viga empotrada con carga en la punta, y la misma viga puesta de pie, para el cambio de ejes;
- viga simplemente apoyada con carga uniforme: flecha central 5wL⁴/384EI y momento wL²/8;
- viga biempotrada: momentos de extremo wL²/12;
- marco de `ejemplos/portico.json`, reducido a corrimiento, giro y desplazamiento vertical del dintel;
- viga biempotrada con liberación de giro en un extremo: cortantes 5wL/8 y 3wL/8, momento wL²/8;
- voladizo con tirante vertical articulado: la rigidez de punta 3EI/L³ en paralelo con EA/H del tirante, y el giro 3v/2L de la viga con momento nulo en la punta;
- columna con tirante diagonal articulado: la misma reducción, con el axil del tirante en los dos ejes. Con área de tirante nula vuelve a PH³/3EI y −PH²/2EI;
- nudo interno al que solo llegan barras articuladas: el giro queda en cero y el voladizo sigue en PL³/3EI.

Esas tres últimas son la reducción del método de la rigidez directa, anclada a las flechas del voladizo. No salen de una página de libro abierta para el tirante.

La matriz local es la del método de la rigidez directa para la viga de Euler-Bernoulli. Las flechas y los momentos son las fórmulas de la resistencia de materiales.
