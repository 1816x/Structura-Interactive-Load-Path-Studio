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

## 3 de diciembre de 2026 — Reconstrucción hasta `bec7793`

El sello anterior era `5278e36`. La última entrada recoge las barras articuladas de `75bf06c`. El PR #7 las incorporó a `main` en `bec7793`. Ambos commits tienen el mismo árbol.

---

## 3 de diciembre de 2026 — Liberación de axil

**Hice.** Añadí `axial_releases` a las barras con `I`. La tabla de `structura solve` da N = 0 en cada extremo indicado.

**Comprobé.** `.venv/bin/python -m pytest -q` terminó con 74 pruebas aprobadas. Al liberar AB, BC toma los 1200 N de compresión. Al liberar ambos tramos, la CLI sale con código 1 y la salida estándar queda vacía, incluso sin carga. Los ocho JSON de `ejemplos/` dieron la misma salida estándar, salida de error y código que en `bec7793`.

**Descubrí.** En la barra inclinada de 5 m con `qx` de 100 N/m, liberar i deja Nj en −500 N. Liberar j deja Ni en 500 N. Con ambos libres, la barra necesita una resultante axial repartida nula para estar en equilibrio.

**No funcionó.** En la primera corrida de la base, la prueba de la guardia falló al clonar el repositorio local. Git detectó que un enlace duro del paquete de objetos difería de su origen. Reempaqueté los objetos locales y pasaron las 58 pruebas de la base.

**Sigue.** La liberación de cortante queda para la tarea siguiente.

---

## 17 de diciembre de 2026 — Reconstrucción hasta `584fb3f`

El PR #9 incorporó la liberación de axil en `6f8fc84`. El PR #8 añadió el disparo manual de los dos flujos y su guía. En `584fb3f`, Pruebas (50122887125) y Seguridad (50122892005) terminaron con éxito por `workflow_dispatch` en `main`.

---

## 17 de diciembre de 2026 — Liberación de cortante (#10)

**Hice.** Añadí `shear_releases` para liberar el cortante local en uno o ambos extremos. Con los dos giros conectados, la barra transmite un par proporcional a la diferencia de giros, con rigidez EI/L.

**Comprobé.** Pasaron las 87 pruebas. En una barra inclinada de 5 m con `qy` de −120 N/m, el extremo conectado toma 600 N. Si la barra pierde ambos giros y un cortante, la CLI identifica el mecanismo y sale con código 1 sin imprimir la tabla.

**Descubrí.** Al liberar el cortante de AB, BC toma los 900 N aplicados en B. Los momentos de AB son −810 y 810 N·m.

**No funcionó.** La primera referencia usaba la longitud de BC para el momento de AB. Corregí la cuenta con los 2 m de AB. En la prueba de la guardia, Git no pudo crear enlaces duros entre el repositorio y `/tmp`. Reempaquetar los objetos no lo resolvió. Con `TMPDIR=/workspace/scratch` pasaron las 74 pruebas de la base.

**Sigue.** Revisión del PR por Santiago.

---

## 18 de diciembre de 2026 — Reconstrucción hasta `066a643`

Los PR #4 y #5 actualizaron las acciones de GitHub y las dependencias de Python. El PR #11 incorporó a `main` la liberación de cortante descrita el 17 de diciembre.

---

## 18 de diciembre de 2026 — Ejemplo de cortante liberado (#13)

**Hice.** Documenté `shear_releases` en el README y añadí una viga de 3 m con el cortante libre en B.

**Comprobé.** La CLI devolvió Vi = 3000 N y Vj = 0 N en AB. Pasaron las 87 pruebas existentes.

**Descubrí.** B transmite 1500 N·m porque conserva la conexión de giro.

**No funcionó.** —

**Sigue.** Revisión del PR por Santiago.

---

## 26 de diciembre de 2026 — Inicio de la etapa web

El PR #14 incorporó el ejemplo de cortante en `c50885a`. La suite de la base pasó las 87 pruebas. Santiago amplió el alcance a armaduras 2D en el navegador. Conservamos el paquete Python y el PR #15 de dependencias por separado.

---

## 26 de diciembre de 2026 — Studio educativo de armaduras 2D

**Hice.** Integré el editor Next.js en español e inglés con el cálculo Rust/WASM en un worker. La vista SVG comparte el modelo SI con los ejemplos de Python. Los marcos permanecen en la CLI. El PR #16 reúne los incrementos para revisión.

**Comprobé.** Pasaron las 87 pruebas de Python y las 5 de Rust. El paquete de producción pasó las comprobaciones de tipos y los 10 recorridos de Chromium en escritorio y móvil emulado. Comparé los desplazamientos, las reacciones y los axiles de seis modelos con OpenSeesPy y con Python. En la malla de 100 nudos y 250 barras, la mediana del cálculo con intercambio JSON fue 3,385 ms y el p95 fue 5,357 ms. Los dos README detallan el equipo y el método.

**Descubrí.** Escalar las diagonales podía ocultar la pérdida de rigidez de una triangular con 0,00001 m de altura. La comprobación previa sobre la matriz sin escalar detecta ese caso. Repetí la medición tras incorporar ese control.

**No funcionó.** Ante un borrador ilegible, el primer arranque guardaba el puente de ejemplo sobre la copia original. Ahora espera una edición válida y detecta cambios de otra pestaña. Al comprobar los errores, Playwright encontraba también el aviso de navegación de Next.js. La prueba busca la alerta dentro del editor. El recorrido de arrastre reveló que volver al puente seleccionaba A. Ahora restaura G, el nudo de la lección.

**Sigue.** Santiago decide la fusión y el despliegue. La simulación es educativa.

---

## 27 de diciembre de 2026 — Exportación estática

**Hice.** Partí de `origin/main` en `aa32435`, que incorporó el PR #16. El historial remoto cambió y el árbol coincide con el de `8b386f8`. Preparé en `cursor/vercel-static` la exportación desde la raíz con Node 24 y Rust 1.90.0. La web conserva el worker y los ejemplos. La fase 2 queda documentada.

**Comprobé.** Pasaron 87 pruebas de Python, 5 de Rust y los seis contrastes de WASM con Python y OpenSeesPy. En Chromium pasaron 12 pruebas sobre la exportación y otras 12 sobre Next.js. Con Fy de −40 kN en G, las reacciones de A y E fueron 42,5 y 37,5 kN. BC y GH dieron 62,02 y −57,69 kN. Uy en C fue −5,3953 mm.

**Descubrí.** Dos compilaciones, una de ellas en una copia limpia sin rustup en la ruta, produjeron el mismo binario WASM de 171 389 bytes tras normalizar la ruta de Cargo.

**No funcionó.** Los primeros binarios incluían rutas distintas a las dependencias. Quitar los símbolos por sí solo conservaba esas rutas.

**Sigue.** Con autorización, comprobar el despliegue en Vercel y el acceso HTTPS sin sesión. No se ha enviado la rama ni publicado la aplicación.

## Vercel — comprobación de archivos

La imagen de Vercel compiló la web pero no incluía `cmp`. La comparación de los tres archivos exportados usa ahora `Buffer.equals` de Node 24.
