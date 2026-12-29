---
estado_escrito_contra: 93687f98b57d620587bda1f20eaedc3f5d062ef9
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

| # | | Tarea | Se comprueba con | Necesita |
|---|---|-------|------------------|----------|
| 3 | ✅ | Barras articuladas y de marco en el mismo modelo | `.venv/bin/python -m pytest -q` | 2 |

Una barra sin `I` dentro de un marco es de armadura: solo axil, articulada en los dos extremos. En un nudo donde solo llegan esas barras, el giro no entra en el sistema. La armadura sin ninguna `I` y el marco con `I` en todas las barras se resuelven como hasta ahora.

La tarea pasa de 5 ficheros. El modelo, el ensamblaje del marco, las pruebas y los apuntes que describen la regla son un solo incremento: sin la validación el solver no acepta el caso, y sin el solver la validación dejaría un `I` nulo en la rigidez. Los ficheros de `.proyecto/` van en el mismo commit, como pide el método.

Comprobación del 2 de diciembre de 2026: `.venv/bin/python -m pytest -q` terminó `58 passed`.

| # | | Tarea | Se comprueba con | Necesita |
|---|---|-------|------------------|----------|
| 4 | ✅ | Liberar el axil en uno o ambos extremos de una barra de marco | `.venv/bin/python -m pytest -q` | 3 |

El 3 de diciembre de 2026 pasaron las 74 pruebas. Con 1200 N en el nudo entre tramos, AB con axil liberado da 0 N y BC trabaja a compresión con −1200 N. Liberar también BC deja singular la traslación del nudo.

| # | | Tarea | Se comprueba con | Necesita |
|---|---|-------|------------------|----------|
| 5 | ✅ | Liberar el cortante local en barras de marco (#10) | `.venv/bin/python -m pytest -q` | 4 |

`shear_releases` admite `["i"]`, `["j"]` o `["i", "j"]` en barras con `I`. Con ambos extremos libres, la suma de las cargas uniformes `qy` debe ser cero. Liberar ambos giros y el cortante en al menos un extremo crea un mecanismo. El 17 de diciembre de 2026 pasaron las 87 pruebas.

| # | | Tarea | Se comprueba con | Necesita |
|---|---|-------|------------------|----------|
| 6 | ✅ | Documentar `shear_releases` con una viga de ejemplo (#13) | `.venv/bin/structura solve ejemplos/viga-cortante-liberado.json` | 5 |

## Etapa 3 — Studio educativo de armaduras 2D

Cada incremento parte del anterior en la rama de trabajo `cursor/studio-2d`. La revisión conjunta permite probar el contrato de extremo a extremo.

| # | Estado | Tarea | Comprobación |
|---|---|---|---|
| 7 | ✅ | Alcance y entorno | Oráculo Python y dependencias |
| 8 | ✅ | Ensamblaje y solución en Rust | Cargo y casos de libro |
| 9 | ✅ | Contrato JSON y worker | Compilación WASM y errores |
| 10 | ✅ | Edición, lecciones y diagramas | Next.js y TypeScript |
| 11 | ✅ | Contraste y rendimiento | OpenSeesPy y mediciones |
| 12 | ✅ | Recorridos y CI | Playwright y pytest |
| 13 | ✅ | Guías ES/EN y entrega | Demo local y PR |

## Etapa 4 — Preparación de Vercel

| # | Estado | Tarea | Comprobación |
|---|---|---|---|
| 14 | ✅ | Compilar la web estática desde la raíz | `npm run build:static` y comparación binaria entre dos entornos |
| 15 | ✅ | Verificar el puente Warren en inglés | `STRUCTURA_STATIC=1 npm --prefix web test` |
| 16 | ✅ | Documentar costes, publicación y viabilidad de la ampliación | `docs/vercel.md` |

La publicación, el envío de la rama y la fusión requieren autorización expresa. La ampliación de la plataforma queda en evaluación.
