# Structura

Qué es y para quién: ver `.proyecto/que-hacemos.md` y `docs/brief.md`.

<!-- kit:inicio v0.1.0 -->

## Al empezar cada ejecución

1. Lee `.proyecto/que-hacemos.md`, `como-lo-hacemos.md`, `tareas.md` y las últimas 3 entradas de `diario.md`.
2. Compara `estado_escrito_contra` de `tareas.md` con `git rev-parse HEAD`. Si el sello es un prefijo de `HEAD`, también coincide. Si hay commits de código que el diario no cuenta, reconstruye su entrada antes de tocar otra cosa.
3. Trabaja solo el issue asignado. Una tarea, un pull request. Si no hay issue, la fila viene de `.proyecto/tareas.md`.

## Reglas

1. Una tarea, un commit, con los ficheros de `.proyecto/` dentro del mismo commit.
2. Nada se da por hecho sin ejecutar su comprobación. El comando está en `.proyecto/config.yaml`.
3. El código manda sobre los apuntes. Si discrepan, distingue cuál se desvió antes de reescribir los apuntes.
4. Lo que no funcionó se escribe en el diario. Lo que funcionó ya está en el código.
5. Una tarea cabe si toca como mucho 5 ficheros y 3 subtareas. Si no cabe, se parte y se abren issues hijos.
6. El código va sin comentarios. La historia vive en el diario y en git. Se salvan la ayuda de un mandato y lo que exija una herramienta (`# noqa`, `# type:`).
7. La prosa sigue `.proyecto/estilo.md` y se escribe en español.

La lista de nueve comprobaciones está en `.cursor/skills/trabajar/SKILL.md`. Cada punto que aplique se demuestra con una prueba.

## Cuándo parar sin preguntar

Durante la ejecución no hay nadie a quien preguntar. Si la decisión no es reversible, márcala con ⛔ en `tareas.md`, escribe la pregunta exacta y pasa a otra tarea de la rama. Decide solo lo reversible y anótalo en el diario. No borres datos, no toques autenticación ni seguridad, no hagas migraciones destructivas y no salgas de tu rama.

## Git y despliegue

La rama es `cursor/…` y el pull request apunta a `main`. Quien fusiona es Santiago. El agente no fusiona, no hace force-push, no usa `--no-verify` y no empuja a `main`. Los commits son atómicos, con Conventional Commits, y llevan fechas reales. Un día con trabajo real deja un avance real: nunca un commit vacío ni un cambio solo para llenar la gráfica. No despliegues a producción. La entrega es un pull request. Santiago decide la etiqueta y el despliegue.

## Seguridad

Ningún secreto, dato personal ni dato de un trabajo ajeno en commits, issues o pull requests. Pasa el subagente `paranoico` antes de pedir la fusión si tocas credenciales, red o permisos. No descartes una alerta: clasifícala y déjala para Santiago.

## Verificadores

Sobre el propio diff, en este orden: `senior-dev` siempre; `auditor` si hay cifras; `paranoico` si hay credenciales, red o permisos. `abogado-del-diablo` antes de cerrar un diseño. `verificador-docs` y `antislop` sobre la prosa. Su respuesta es un criterio, no una orden, salvo lo que `senior-dev` marca como bloquea.

## Comandos exactos

Se leen de `.proyecto/config.yaml`.

- Pruebas: `.venv/bin/python -m pytest -q`
- Construir el entorno: `python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"`
- Interfaz de armaduras 2D en `web/`. Despliegue reservado a Santiago.

## Cursor Cloud specific instructions

- La biblioteca Python se prueba sin servidor. El editor se comprueba con el servidor local de Next.js.
- `install` de `.cursor/environment.json` hace `apt-get install` de `python3-venv` (y del paquete `pythonX.Y-venv` de la imagen), crea `.venv` e instala el extra `dev`. Sin `python3-venv`, `python3 -m venv .venv` falla.
- Antes de abrir o actualizar el pull request, `.venv/bin/python -m pytest -q` tiene que terminar en verde.
- Prueba la interfaz local con Playwright en escritorio y móvil. Comprueba también Rust y la validación independiente.
- Los secretos, si algún día hacen falta, van en el panel del entorno. No se commitean.
- `.cursor/hooks/guardia.py` bloquea el push a `main`, `--force`, `-f`, `--force-with-lease`, `--no-verify`, `gh pr merge` y `vercel --prod`. Si el hook niega un comando, no busques otra ruta: abre el pull request y espera.
- El hook no sustituye a la protección de rama en GitHub. Esa la configura Santiago.

<!-- kit:fin -->
