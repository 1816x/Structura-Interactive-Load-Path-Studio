# Diario

Se añade al final, nunca se reescribe lo anterior. Lo viejo puede haber quedado
superado; ese es justamente el dato interesante.

Las líneas que más valen son **Descubrí** y **No funcionó**: lo que funcionó ya
vive en el código, lo que falló solo vive aquí.

---

## 1 de diciembre de 2026

En `main` solo estaba `development-workflow-main.zip`. Por dentro es el método de agentes (plantilla, verificadores, skills de pantalla), no un stack de cálculo. La única pista de pruebas es pytest en `.venv`.

Armé el solver en Python con numpy: triangular, Pratt de dos paneles y celosía hiperestática de tres barras, más el equilibrio global y los dos fallos de estabilidad.

**Descubrí:** en la Pratt, con E = 2×10¹¹ Pa y A = 10⁻³ m², la flecha del nudo central inferior bajo 12 kN es exactamente 7,2×10⁻⁴ m por trabajo virtual, y el programa la reproduce hasta el último dígito que imprime la tabla (`-7.200000e-04`). Las axiales de esa celosía (0, −8000, −6000, 10000 N) salen del método de los nudos con triángulos 3-4-5, sin depender de E ni de A.

**No funcionó:** `python3 -m venv .venv` a la primera, porque la imagen no traía `python3.12-venv`. Hubo que instalar ese paquete. Un primer criterio de «rodillo en x» sobre una barra horizontal también falló, y con razón: si los dos extremos tienen anulado `ux` y la barra no aporta rigidez vertical, el modelo es un mecanismo. La prueba que fija el sentido del rodillo usa una barra vertical. Ocultar el ruido de 10⁻¹³ mirando solo el máximo de cada columna tampoco sirvió: cuando la columna entera es residuo, el máximo es el propio residuo y la tabla lo enseñaba. El umbral quedó referido al mayor valor del bloque (todas las fuerzas, o todos los desplazamientos).

---

## 2 de diciembre de 2026

El oráculo y la memoria ya estaban. Faltaban las instrucciones de un cloud agent y una CI que corriera las pruebas.

**Hice:** `AGENTS.md`, skills, verificadores, reglas, el hook de git y de despliegue, el `install` del entorno con `python3-venv`, y la CI (pytest en 3.11 y 3.12, Dependabot, CodeQL y gitleaks). El sello `estado_escrito_contra` apunta a `dc19b59e07008485f9a10a6e69bbbbc2acce63d5`. `ia.yaml` pasó a `config.yaml`. No hay pack de interfaz.

**Comprobé:** `.venv/bin/python -m pytest -q` terminó `23 passed`. La guardia niega el push a `main`, `--force`, `--no-verify`, `gh pr merge` y `vercel --prod`, y deja pasar pytest y el push de una rama `cursor/…`.

**Descubrí:** sin el paquete `python3-venv` de la imagen, `python3 -m venv .venv` no arranca. El `install` lo instala, y también el paquete de la versión concreta de Python.

**No funcionó:** —

**Sigue:** Santiago fusiona. El hook no sustituye a la protección de rama en GitHub.

---

## 2 de diciembre de 2026

El commit `f4d42ac` quedó fuera de la entrada anterior.

**Hice:** —

**Comprobé:** —

**Descubrí:** la revisión de dependencias de GitHub Actions falla porque el grafo de dependencias no está activado, y un pull request no puede encenderlo. Quité esa revisión de `.github/workflows/seguridad.yml`. Dependabot sigue en `dependabot.yml`.

**No funcionó:** dejar esa revisión en la CI.

**Sigue:** —

---

## 2 de diciembre de 2026

La armadura ya se resolvía. Faltaba el marco plano, en el mismo `structura solve`.

**Hice:** barra de Euler-Bernoulli con `ux`, `uy` y `rz`, carga nodal (incluido `mz`), carga repartida uniforme `qx`/`qy`, liberación de giro en el extremo, reacciones y esfuerzos de extremo. Una barra con `I` pasa el modelo a marco. Sin `I`, la armadura no cambia. El sello `estado_escrito_contra` apunta a `a3b83240821bced72061beb69a79637fb5453f00`.

**Comprobé:** `.venv/bin/python -m pytest -q` terminó `47 passed`. La viga empotrada de 3 m con 1000 N en la punta da flecha 4,5×10⁻³ m, giro −2,25×10⁻³ rad y momento de empotramiento 3000 N·m. La viga simple da flecha central 1/1200 m y momento 2000 N·m. El marco de `ejemplos/portico.json` cuadra con la reducción a corrimiento, giro y desplazamiento vertical, y con el equilibrio de cada nudo. El voladizo en L con A = 0,02 m² e I = 10⁻⁵ m⁴ devuelve la reacción de la estática, (0, 1000 N, 4000 N·m).

**Descubrí:** el criterio de singularidad de la armadura (el menor valor singular ≤ 10⁻⁸ veces el mayor) declara inestable un marco que sí se sostiene, cuando EA/L es mucho mayor que EI/L³ y esos términos no comparten grado de libertad. En el marco el criterio se aplica después de escalar cada fila y cada columna por la raíz de su diagonal. Con A = 10⁶ m² e I = 10⁻⁸ m⁴, la flecha del voladizo horizontal sigue siendo PL³/3EI. Un giro liberado junto a un apoyo que no traba el giro dejaba la diagonal de ese giro en cero y el mismo criterio lo llamaba mecanismo. Si nadie aplica momento ahí, ese grado se saca y queda en cero. Así la viga con liberación en el rodillo da los cortantes 5wL/8 y 3wL/8.

**No funcionó:** contrastar el marco con la fórmula que desprecia la deformación axial usando un área de acero corriente. Con A = 0,01 m² el alargamiento del pilar mueve el resultado más que 10⁻⁶. La referencia de `ejemplos/portico.json` incluye el axil. Tampoco el escalado arregla el caso en que EA/L y EI/L³ se suman en el mismo grado y el cociente pasa de unas 10⁸: float64 ya perdió la flexión antes de resolver. Un voladizo en L con A = 10⁶ m² e I = 10⁻⁸ m⁴ sale singular. No es una sección de los ejemplos.

**Sigue:** mezclar en un mismo modelo una barra sin `I` y otra con `I`, y liberar el axil o el cortante. No hace falta para los casos de esta etapa.

---

## 2 de diciembre de 2026

El marco ya se resolvía si todas las barras traían `I`. Faltaba el tirante articulado en el mismo modelo. Faltaba saber por qué el PR #6 y el merge `5278e36` parecían no haber corrido Actions.

**Hice:** una barra sin `I` dentro de un marco se ensambla solo con su axil. El giro de un nudo al que no llega ninguna barra con `I` se saca si no hay momento, y se publica en cero. Una traslación con diagonal nula sigue siendo singular. El sello `estado_escrito_contra` apunta a `5278e3653295afd8264c9b9216ab9d5e3d4001f8`. El workflow de Actions no se tocó.

**Comprobé:** `.venv/bin/python -m pytest -q` terminó `58 passed`. El voladizo de 2 m con tirante vertical de 2 m, A = 10⁻⁴ m² e I = 10⁻⁵ m⁴, bajo 1000 N, da la flecha −P / (3EI/L³ + EA/H). La columna de 3 m con tirante a 4 m da el corrimiento de la reducción, y con área de tirante nula esa reducción vuelve a PH³/3EI. El nudo interno E, con solo barras articuladas, tiene giro 0 y el voladizo sigue en PL³/3EI.

**Descubrí:** en el PR #6 el commit `52b80b0` no tiene ningún workflow run ni ningún check run de Actions. El merge `5278e36` sí: Pruebas `46933996135` y Seguridad `46933996131`, las dos `push`, creadas a las 17:37:11Z del 2 de diciembre de 2026, 16 min 49 s después del commit (17:20:22Z), conclusión success, primer intento. No salen en el PR porque `pull_requests` de ese run está vacío. Los workflows están `active`. No tienen filtro `paths`. El mensaje no lleva `[skip ci]`. El PR no es de un fork y se fusionó. Así que no había conflicto al cerrarlo. La documentación de `pull_request` no incluye `closed` entre los tipos por defecto: el merge no dispara ese evento. Un `pull_request` abierto con `GITHUB_TOKEN` dejaría un run pendiente de aprobación, y aquí no hay run. La API de policies del repositorio respondió 403, así que no se pudo leer Settings → Actions → Policies. Una barra articulada con EA/L unas 10⁸ veces mayor que la flexión, y con alargamiento nulo por equilibrio, puede salir singular aunque la flecha no dependa del área.

**No funcionó:** buscar un arreglo en el YAML. La misma definición corrió en `a3b8324` y volvió a correr en el merge. La doc de Actions documenta demora y descarte para `schedule` bajo carga alta, no para `push`. No hay una página que explique este hueco del `opened`. Un primer corte declaraba singular la viga biempotrada cuando el único grado libre era el giro del apoyo del tirante.

**Sigue:** liberar el axil o el cortante. Santiago puede mirar Settings → Actions → Policies por si una regla de eventos o de actores esconde `pull_request`; si bloquea, el run existiría y fallaría con mensaje, y el del PR #6 no existe.

---

## 2 de diciembre de 2026

Pruebas y Seguridad solo arrancaban con un `pull_request` o con un `push` a `main`. No había forma de lanzarlas a mano cuando ese evento no creaba el run.

**Hice:** `workflow_dispatch` en `.github/workflows/ci.yml` y `.github/workflows/seguridad.yml`. El sello `estado_escrito_contra` apunta a `bec7793519db0538025142dd75dab197232e4ca1`.

**Comprobé:** `.venv/bin/python -m pytest -q` terminó `58 passed`. La documentación de `workflow_dispatch` dice que el evento solo dispara el workflow si el fichero está en la rama por defecto, y que el botón «Run workflow» aparece en esa condición. Este pull request no puede pulsarlo: la clave todavía no está en `main`.

**Descubrí:** GitHub Status tiene abierto el incidente `121bhnw0ptrb`, «Incident with Webhooks and Actions», desde las 16:26 UTC del 2 de diciembre de 2026, impacto critical. A las 19:08 UTC seguía en `investigating`. El aviso de las 17:02 UTC dice que algunos workflow runs pueden retrasarse o no arrancar. El de las 18:48 UTC dice que la entrega de webhooks se recuperó y que Actions sigue en recuperación, con el procesamiento de baja prioridad en pausa, así que algunos runs pueden ir tarde. El de las 19:08 UTC dice que los webhooks operan con normalidad. El de las 19:12 UTC pasa el incidente a `monitoring`: la degradación de Actions, Issues y Pull Requests quedó mitigada. Fuente: `https://www.githubstatus.com/incidents/121bhnw0ptrb`.

El PR #6 se abrió a las 17:10:16Z, cabeza `52b80b0`, autor 1816x, el mismo repositorio, sin borrador. No tiene workflow run ni check suite de `github-actions`. Las suites de vercel, claude, supabase y cursor en ese SHA se crearon a las 18:10:13Z, en `queued` y con cero checks. El merge `5278e36` es de las 17:20:22Z. Sus runs `46933996135` (Pruebas) y `46933996131` (Seguridad) son `push`, creados a las 17:37:11Z, 16 min 49 s después. Los jobs pasan a `started_at` 17:37:15Z. El retraso está antes de que exista el run, no en la cola del runner.

El PR #7 se abrió a las 18:47:13Z, cabeza `75bf06c`. Los runs `46947206155` (Pruebas) y `46947206317` (Seguridad) son `pull_request`, creados a las 19:05:26Z, 18 min 13 s después de abrir el PR. Los jobs arrancan a las 19:05:30Z. El PR ya se había fusionado a las 19:02:48Z (`bec7793`). A las 19:11 UTC ese merge tenía suites de otras apps desde las 19:02:50Z y ninguna de `github-actions`.

El PR #3, abierto a las 00:37:01Z, creó runs de `pull_request` a las 00:37:05Z. Los de Dependabot, a las 00:41:46Z y 00:42:12Z. Eso es anterior al incidente. El YAML no tiene filtro `paths`. Los mensajes no llevan `[skip ci]`. `pull_request` por defecto escucha `opened`, `synchronize` y `reopened`; el merge no es ese evento, es el `push` a `main`. Santiago confirmó que el repositorio no tiene policies de Actions. `GET /repos/1816x/Structura-Interactive-Load-Path-Studio/actions/permissions` respondió 403 a este token, así que la pantalla no se releyó desde aquí. No hay un run en `action_required`.

`GET /actions/runs?head_sha=75bf06cf83e4a72afb9e9704ec61235790bf924c` devolvió `total_count` 0 a las 19:11 UTC. `GET /actions/runs/46947206155` sí devuelve ese SHA y `event: pull_request`. El filtro por `head_sha` no sirve para afirmar que un commit no corrió. `gh run list` sí lista esos dos runs.

La doc de Actions reserva esa demora y ese descarte al evento `schedule`, bajo carga alta. No los escribe para `push` ni para `pull_request`.

**No funcionó:** tratar el hueco como un filtro del YAML. La misma definición corrió en segundos antes de las 16:26 UTC y, durante el incidente, o llegó tarde o no llegó.

**Sigue:** anotar en el pull request si este mismo cambio crea runs de `pull_request` y con qué retraso. Liberar el axil o el cortante.
