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
