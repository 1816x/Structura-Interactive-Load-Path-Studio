---
name: retomar
description: Resume en unas veinte líneas dónde quedó el repositorio. Invócala a mano al retomar una sesión local; una ejecución nueva de cloud agent ya lee el estado al empezar.
disable-model-invocation: true
---

# Retomar

Cada ejecución empieza sin memoria de la anterior. Lo que hace falta está en ficheros. No abras el código todavía: se abre cuando se sepa qué tarea toca.

## 1. Sello

Compara `estado_escrito_contra` con `git rev-parse HEAD`.

| Resultado | Qué hacer |
|---|---|
| Coinciden, o el sello es prefijo de `HEAD` | Los apuntes están al día. |
| Difieren y el diario ya cuenta esos commits | Sigue, y no lo repitas como si fuera un hallazgo. |
| Difieren y hay código sin anotar | Reconstruye la entrada del diario desde el diff antes de proponer trabajo. |
| No hay sello | El cierre de esta pasada lo pone. Sigue. |

## 2. Lee solo esto

1. `.proyecto/que-hacemos.md`
2. `.proyecto/como-lo-hacemos.md`
3. `.proyecto/tareas.md`
4. Las últimas tres entradas de `.proyecto/diario.md` (las de abajo, no las primeras).
5. `.proyecto/config.yaml`, para el comando de pruebas y si hay interfaz.

Si falta `diario.md`, créalo vacío. Si faltan los otros, dilo: hace falta `/planear`, y no lo impongas en la misma respuesta.

## 3. Informa en unas veinte líneas

- **Qué es esto.** Dos frases.
- **Sello.** Coincide o no, y con qué SHA.
- **Hecho y pendiente.** La fila ✅ o 🔄 o ⬜ que importa, no la tabla entera.
- **Último callejón.** Lo que el diario marca como «No funcionó» o «Descubrí», si existe.
- **Qué toca.** Una sola acción siguiente, con su comando de comprobación.

No propongas una segunda tarea. No fusiones nada.
