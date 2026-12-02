---
estado_escrito_contra: a3b83240821bced72061beb69a79637fb5453f00
---

# Tareas

⬜ pendiente · 🔄 en curso · ✅ hecha · ⛔ bloqueada · ❌ descartada

## Etapa 1 — Oráculo numérico de la armadura plana

| # | | Tarea | Se comprueba con | Necesita |
|---|---|-------|------------------|----------|
| 1 | ✅ | Calcular el equilibrio de una armadura plana | `.venv/bin/python -m pytest -q` | — |

Entrada JSON, rigidez directa, CLI `structura solve` y tabla de desplazamientos, reacciones y axiales.

Comprobación del 1 de diciembre de 2026: `.venv/bin/python -m pytest -q` terminó `18 passed`. La CLI resolvió `ejemplos/triangular.json`, `ejemplos/pratt.json` y `ejemplos/hiperestatica.json`. `ejemplos/inestable-faltan-barras.json` y `ejemplos/inestable-colineal.json` salieron con código 1 y un mensaje que dice que la estructura es inestable, sin tabla.

## Etapa 2 — Marco plano, en el mismo modelo

| # | | Tarea | Se comprueba con | Necesita |
|---|---|-------|------------------|----------|
| 2 | ✅ | Calcular el equilibrio de un marco plano | `.venv/bin/python -m pytest -q` | 1 |

Barras con inercia, 3 grados de libertad por nudo, carga nodal y repartida uniforme, liberación de giro en el extremo, reacciones y esfuerzos de extremo. La armadura de la etapa 1 se resuelve igual.

La tarea pasa de 5 ficheros. El modelo, la rigidez, la CLI, las pruebas y los tres JSON son un solo incremento: sin uno de ellos no se contrastan la viga apoyada ni el marco. Partirlo dejaría un solver que no corre esos casos. Los ficheros de `.proyecto/` van en el mismo commit, como pide el método.

Comprobación del 2 de diciembre de 2026: `.venv/bin/python -m pytest -q` terminó `47 passed`.
