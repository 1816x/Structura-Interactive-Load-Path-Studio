---
name: trabajar
description: Lleva una tarea ya definida hasta un pull request comprobado. Úsala cuando hay un issue asignado o una fila pendiente en .proyecto/tareas.md y toca implementar.
---

# Trabajar

Una tarea, de punta a punta. El estado queda en ficheros, no en el chat.

## 1. Leer el issue

Lee el objetivo, qué no tocar y el comando exacto. Si falta el comando, la tarea no está definida: completa el issue y no toques código.

Si no hay issue y la fila está en `.proyecto/tareas.md`, usa esa fila. Márcala 🔄 y guarda el fichero antes de seguir, para que un corte deje la marca puesta.

## 2. Medir si cabe

Estos límites se cuentan, no se estiman:

| Señal | Qué hacer |
|---|---|
| Toca más de 5 ficheros | Partirla. |
| Tiene más de 3 subtareas | Partirla. |
| No hay un comando que la dé por buena | Definirla antes de tocar código. |
| Cambia dos subsistemas a la vez | Partirla por el límite entre ellos. |

Partir es escribir las tareas nuevas y abrir los issues hijos. Empieza por la primera.

## 3. Implementar

La rama sale de `main` y se llama `cursor/…`. No sale de la rama de la tarea anterior.

Lee solo la parte de `.proyecto/como-lo-hacemos.md` que aplique, los ficheros que vas a tocar y el diario, por si esto ya se intentó. El código va sin comentarios.

Antes de dar el diff por bueno, lanza subagentes en este orden:

1. `senior-dev` sobre el diff.
2. `auditor`, si hay cifras, fechas o totales.
3. `paranoico`, si el cambio toca credenciales, red o permisos.

Lo que `senior-dev` marque como bloquea se arregla antes de seguir. Mejora y gusto se anotan; no se reescribe el cambio por gusto.

## 4. Comprobar

Ejecuta el comando exacto. Luego demuestra, con una prueba, cada punto que aplique:

1. **Dos veces.** Ejecutar o guardar dos veces da el mismo resultado, sin duplicados.
2. **Falla a la mitad.** Si algo truena a medio camino, no queda nada a medias.
3. **«Ok» de verdad.** Si la operación no cambió nada, no responde ok.
4. **Vacío.** Sin datos, o con alcance vacío, no hace nada raro.
5. **No pierde lo que traía.** Lo que ya estaba sigue igual.
6. **Valores.** Las pruebas comparan cifras esperadas, no solo que el proceso corre.
7. **Córrelas tú.** Corre las pruebas de los ficheros que tocaste y entrégalas en verde. Aquí el comando de la suite es el de `.proyecto/config.yaml`.
8. **Quién más lo usa.** Busca quién llama a lo que cambiaste y corre también esas pruebas.
9. **Lo que ve el usuario.** Si hay interfaz, las pruebas comprueban lo que se ve. Si `ui` es `no`, este punto no aplica y se dice en el pull request.

Un punto que no aplica se escribe como tal. No se da por cubierto en silencio.

## 5. El mismo commit

En un solo commit van el código, `tareas.md` en ✅, el sello `estado_escrito_contra` (el SHA de `HEAD` antes de este commit), la entrada de `diario.md` y, si hubo una decisión de diseño, `docs/design-decisions.md`.

La entrada del diario usa estas líneas, con dato real o «—»:

- **Hice**
- **Comprobé**
- **Descubrí**
- **No funcionó**
- **Sigue**

El mensaje del commit es Conventional Commits, atómico, con la fecha real del sistema. No hay commit vacío ni cambio cosmético.

## 6. Pull request

Usa `.github/pull_request_template.md`. En el cuerpo, deja «Decisiones para Santiago» y «NO REPITAS ESTO» aunque alguna quede en «—».

No fusiones. No empujes a `main`. No uses `--force` ni `--no-verify`.

## 7. Después de abrirlo

Suscríbete al pull request y a su CI si las herramientas de esta sesión lo permiten. El arreglo automático de CI cubre fallos de GitHub Actions en pull requests abiertos por el agente. Si no basta, dilo en el pull request con el fallo concreto. No fusiones para «desbloquear».
