# Structura

## Qué es

Structura calcula el equilibrio estático lineal de una armadura plana o de un marco plano. Quien llega con nodos, barras, apoyos y cargas en un JSON obtiene desplazamientos y reacciones; en la armadura, la fuerza axial, y en el marco, los esfuerzos de extremo. Desde código o con `structura solve`.

El hueco es poder fiarse del número antes de que exista una pantalla. El mismo modelo se resuelve y se contrasta con casos conocidos.

## Para quién

Quien necesita comprobar una armadura o un marco plano pequeños contra una solución de libro, sin dibujar todavía la estructura.

## Estará terminado, en esta etapa, cuando

- `.venv/bin/python -m pytest -q` pasa.
- `structura solve` imprime desplazamientos, reacciones y axiales en las armaduras estables, y esfuerzos de extremo en los marcos. En un modelo inestable termina con código 1 y un mensaje claro, sin tabla.

## Fuera de alcance

Interfaz, dibujo, estructuras en 3D y comportamiento no lineal.

## Decisión de motor

**Hacemos:** el motor de esta etapa es Python 3.11 o posterior, con numpy.

**Porque:** hace de oráculo de los casos de libro. El sistema es un lineal denso y pequeño. No había código previo.

**Descartamos por ahora:** un motor en el navegador. La dirección nombrada, todavía sin decidir, es Rust compilado a WASM, una interfaz en Next.js y OpenSeesPy.

**Lo reabriríamos si:** Santiago decide que el cálculo tiene que correr en el navegador o que ya toca la pantalla. Hasta entonces no se reescribe el oráculo.

El detalle numérico está en `.proyecto/como-lo-hacemos.md`.
