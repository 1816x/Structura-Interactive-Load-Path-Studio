# Cómo lo hacemos

## Lenguaje y pruebas

Python 3.11 o posterior, numpy para ensamblar y resolver la matriz de rigidez, pytest en `.venv`. El comando de la suite es `.venv/bin/python -m pytest -q`.

`development-workflow-main.zip` no nombra un lenguaje de producto. La única orden de pruebas que aparece en la plantilla es esa de pytest dentro de `.venv`. Numpy entra porque el trabajo es un sistema lineal denso y pequeño. Un solver escrito a mano en Python puro repetiría el mismo álgebra con más código; un lenguaje compilado no tenía código previo al que engancharse.

## El zip

No se versiona ya como archivo. Era el método de trabajo con agentes (plantilla de Claude Code y Codex, verificadores, skills de interfaz), no el solver. El commit `a3f2d98` lo conserva en el historial.

De ese método se queda lo que aplica a este repositorio: el estado en `.proyecto/`, la prosa en castellano según `estilo.md`, el código sin comentarios y la comprobación ejecutada, no razonada. No se copia el resto de la plantilla. Las skills de diseño van, según su propio README, a la máquina y no al repositorio, y el issue deja la interfaz fuera. El script `encargar` ni siquiera viene en el zip: la plantilla dice que hay que escribirlo para cada entorno. Esta sesión implementa el solver directamente porque el encargo es ese.

## Ramas

La plantilla separa `tarea/…`, `staging` y `main`, y pide que el agente no toque `main`. Esta entrega abre un pull request hacia `main` desde `cursor/solver-armadura-2d-c0cc` porque el encargo y las reglas de este agente lo piden así. No hay merge.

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
