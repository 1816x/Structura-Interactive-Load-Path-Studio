---
estado_escrito_contra: dc19b59e07008485f9a10a6e69bbbbc2acce63d5
---

# Tareas

⬜ pendiente · 🔄 en curso · ✅ hecha · ⛔ bloqueada · ❌ descartada

## Etapa 1 — Oráculo numérico de la armadura plana

| # | | Tarea | Se comprueba con | Necesita |
|---|---|-------|------------------|----------|
| 1 | ✅ | Calcular el equilibrio de una armadura plana | `.venv/bin/python -m pytest -q` | — |

Entrada JSON, rigidez directa, CLI `structura solve` y tabla de desplazamientos, reacciones y axiales.

Comprobación del 1 de diciembre de 2026: `.venv/bin/python -m pytest -q` terminó `18 passed`. La CLI resolvió `ejemplos/triangular.json`, `ejemplos/pratt.json` y `ejemplos/hiperestatica.json`. `ejemplos/inestable-faltan-barras.json` y `ejemplos/inestable-colineal.json` salieron con código 1 y un mensaje que dice que la estructura es inestable, sin tabla.
