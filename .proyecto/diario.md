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
