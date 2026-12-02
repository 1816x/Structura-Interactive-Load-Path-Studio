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

Rigidez directa de barra de celosía en 2D. Grados de libertad `ux`, `uy` por nodo. La axial sale del alargamiento proyectado: tracción positiva, compresión negativa.

`rodillo_x` anula `ux` y deja `uy` libre. `rodillo_y` anula `uy` y deja `ux` libre (el rodillo de un puente). El nombre es el eje retenido, que es también el eje de la reacción. En la componente libre la reacción publicada es 0: el apoyo no empuja en esa dirección.

Unidades coherentes, sin conversión. Los ejemplos usan m, N y Pa.

Inestable, en este orden:

1. Si barras + reacciones < 2 × nodos, el mensaje dice cuántos vínculos faltan. Esa desigualdad es necesaria en una armadura plana: no marca como inestable una estructura que sí se sostiene.
2. Si el conteo pasa pero el menor valor singular de la matriz reducida es ≤ 10⁻⁸ veces el mayor, el mensaje dice que la matriz es singular. Cubre el mecanismo geométrico (barras colineales, por ejemplo).

La tolerancia de las pruebas de libro es relativa, 10⁻⁶. En un cero exacto la tolerancia relativa no está definida; ahí se usa un absoluto de 10⁻⁸. La tabla imprime como cero lo que queda por debajo de 10⁻⁹ veces el mayor desplazamiento, o de la mayor fuerza, según el bloque.

Las referencias no salen de una página escaneada. Son la solución cerrada de tres configuraciones clásicas: la triangular isostática, la Pratt de dos paneles resuelta por nudos y trabajo virtual, y la celosía de tres barras de grado 1. Las fórmulas viven en `tests/test_casos_libro.py`, al lado del JSON de `ejemplos/`.

Las claves del JSON están en inglés (`nodes`, `bars`, `supports`, `loads`). El texto que ve quien ejecuta el programa está en castellano.
