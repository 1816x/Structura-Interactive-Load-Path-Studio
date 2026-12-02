---
name: revisar
description: Contrasta los apuntes con el código y abre un pull request solo si encuentra diferencias. Úsala al revisar .proyecto/, el README o docs/.
---

# Revisar

`.proyecto/` tiene que decir la verdad. Cuando deja de decirla, es peor que no tener nada.

No reescribas un apunte para que cuadre con un error. A veces el que se desvió fue el código. Distingue los dos antes de cambiar nada.

## 1. El sello

Lee `estado_escrito_contra` en `tareas.md` y compáralo con `git rev-parse HEAD`. Coincide si son iguales o si el sello es un prefijo del SHA.

Si difieren, `git log --oneline <sello>..HEAD` son los commits de después. Para cada uno: o el diario ya lo cuenta, o hay que reconstruir la entrada desde el diff. Empieza por ahí.

## 2. Tareas marcadas como hechas

Ejecuta la comprobación de cada fila ✅. De verdad, no de memoria. Las que fallen vuelven a ⬜ con una nota de qué falló.

## 3. Documentos

Lanza `verificador-docs` sobre `.proyecto/que-hacemos.md`, `.proyecto/como-lo-hacemos.md`, `docs/brief.md`, `docs/design-decisions.md` y `README.md`. Los veredictos son CIERTO, FALSO o SIN COMPROBAR.

Lanza `antislop` sobre la prosa que vayas a tocar. Solo quita.

Las filas FALSO son el trabajo de esta pasada. Una afirmación del README tiene que estar respaldada por una prueba o por un artefacto del repositorio. Si no, es FALSO o SIN COMPROBAR, y se dice cuál.

## 4. Tareas que ya no aplican

⬜ que el código volvió irrelevantes, ⛔ cuyo bloqueo ya no existe, criterios de `que-hacemos.md` que dejaron de tener sentido. No las borres en silencio: márcalas ❌ o reescríbelas, y di por qué.

## 5. Qué se entrega

Una tabla: qué dicen los apuntes, qué dice el código, qué hacemos.

Si no hay diferencias, no abras pull request y no hagas un commit vacío. Si las hay, un pull request con la plantilla, el sello actualizado y la entrada de diario. No fusiones.
