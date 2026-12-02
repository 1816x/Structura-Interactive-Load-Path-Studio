---
name: planear
description: Parte un brief ya escrito en memoria del repo e issues, sin implementar. Úsala al abrir una etapa nueva a partir de docs/brief.md.
---

# Planear

Parte de `docs/brief.md` y de lo que ya exista en `.proyecto/`. No hagas una entrevista: en una ejecución de cloud agent nadie contesta a media tarea. Lo que sí necesite una decisión de Santiago queda escrito como issue, no como pregunta en el aire.

No escribas código de producto en este paso.

## 1. Qué hacemos

Si `.proyecto/que-hacemos.md` ya dice el hueco, para quién y qué queda fuera, no lo reescribas para que suene nuevo. Completa solo lo que falte:

- qué es, en dos frases;
- para quién, con una situación concreta;
- cuándo estará terminado, con criterios que se puedan ejecutar;
- qué queda fuera, y por qué;
- restricciones;
- palabras que aquí significan una cosa y no otra.

## 2. Cómo lo hacemos

Lee el código antes si ya existe: media decisión ya está tomada.

Solo las decisiones caras de cambiar. Para cada una, cuatro líneas:

- **Hacemos**
- **Porque**
- **Descartamos**
- **Lo reabriríamos si**

Escríbelas en `.proyecto/como-lo-hacemos.md`. Descartar evita repetir el mismo debate. «Lo reabriríamos si» evita quedarse atado a un motivo que ya no existe.

Este repositorio hoy no tiene interfaz. No crees un manual de interfaz.

## 3. Tareas

Cada tarea lleva verbo y objeto, un comando exacto y sus dependencias. Cabe si toca como mucho 5 ficheros y 3 subtareas.

Escribe `.proyecto/tareas.md` con el sello y la tabla:

```markdown
---
estado_escrito_contra: <git rev-parse HEAD>
---

# Tareas

⬜ pendiente · 🔄 en curso · ✅ hecha · ⛔ bloqueada · ❌ descartada

## Etapa 1 — <qué funciona al terminarla>

| # | | Tarea | Se comprueba con | Necesita |
|---|---|-------|------------------|----------|
| 1 | ⬜ | <verbo + objeto> | <comando> | — |
```

No detalles más allá de la etapa siguiente. El sello es el SHA de `main` en el momento de escribir, o de `HEAD` si ya estás en la rama.

## 4. Issues

Abre un issue por tarea, con la plantilla `tarea-agent-ready`, en borrador si la plataforma lo permite, y sin la etiqueta `agent-ready`. Esa etiqueta la pone Santiago cuando quiere que un agente la tome.

Cada issue lleva objetivo, qué no tocar, el comando exacto y la lista de nueve.

Las preguntas que no puedas cerrar van en un issue titulado «Decisiones para Santiago», también sin `agent-ready`.

## 5. Antes de cerrar el diseño

Lanza `abogado-del-diablo` sobre lo escrito. Cada objeción dice cómo se rompe, con una entrada concreta. Si el plan aguanta, el informe lo dice.

No crees una rama intermedia entre la tarea y `main`. La rama de cada tarea saldrá de `main` cuando toque `/trabajar`.

Cierra con un commit de los ficheros de `.proyecto/` y, si añadiste una decisión, de `docs/design-decisions.md`.
