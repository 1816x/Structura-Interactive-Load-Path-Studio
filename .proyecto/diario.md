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
