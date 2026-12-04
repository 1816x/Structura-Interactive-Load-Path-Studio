# Decisiones de diseño

## 2 de diciembre de 2026 — El oráculo se queda en Python

**Hacemos:** el motor de esta etapa sigue en Python 3.11+ y numpy.

**Porque:** las pruebas ya contrastan la triangular, la Pratt y la celosía de tres barras con su solución cerrada. Sirve para fiarse del número.

**Descartamos:** reescribir ahora el solver a otro lenguaje. Un motor en el navegador (Rust a WASM, Next.js, OpenSeesPy) queda nombrado y sin decidir.

**Lo reabriríamos si:** hace falta la pantalla o que el cálculo corra dentro del navegador. Lo decide Santiago.

## 2 de diciembre de 2026 — El método de trabajo entra sin interfaz

**Hacemos:** `AGENTS.md`, skills, verificadores, reglas, hook, entorno y CI viven en el repositorio. La memoria sigue en `.proyecto/`. El sello `estado_escrito_contra` apunta al `main` sobre el que se escribieron los apuntes.

**Porque:** un cloud agent empieza cada ejecución sin la conversación anterior. Lo que no está en ficheros no existe. Lo que la máquina puede impedir (push a `main`, force-push, `--no-verify`, merge, despliegue a producción) lo impide el hook, y la CI corre las pruebas en cada pull request.

**Descartamos:** el pack de diseño, porque `ui` es `no`. También una rama intermedia de integración: la rama de trabajo sale de `main` y el pull request lo fusiona Santiago.

**Lo reabriríamos si:** aparece una interfaz. Entonces se añade el pack de diseño y su manual, no antes.

## 2 de diciembre de 2026 — El marco usa el mismo modelo que la armadura

**Hacemos:** una barra con `I` se resuelve como viga-columna de Euler-Bernoulli, con `ux`, `uy` y `rz`. Sin `I`, sigue siendo armadura. El comando sigue siendo `structura solve`.

**Porque:** el hueco era fiarse del número de un marco con los mismos casos de libro, no abrir otro programa. `fijo` no pasa a significar empotramiento: en la armadura ya quiere decir que se anulan `ux` y `uy`.

**Descartamos:** un subcomando aparte, y mezclar en un mismo archivo barras con `I` y barras sin ella. También queda fuera liberar un desplazamiento que no sea el giro.

**Lo reabriríamos si:** hace falta una barra articulada dentro de un marco, o una liberación de axil o de cortante.

## 2 de diciembre de 2026 — Una barra sin inercia puede ir dentro de un marco

**Hacemos:** si alguna barra trae `I`, el modelo es marco. Las que no la traen se ensamblan como barras de armadura, articuladas en los dos extremos. El giro de un nudo donde solo llegan esas barras se queda en cero cuando nadie aplica momento ahí. Si ese giro es el único grado libre, la estructura se resuelve igual.

**Porque:** un tirante no tiene flexión. Ponerle una `I` inventada le creaba un momento. Ese giro suelto no mueve la estructura: ninguna barra lo ata. La traslación con diagonal nula sí es un mecanismo, con carga o sin ella, y el cálculo la rechaza.

**Descartamos:** seguir exigiendo `I` en todas las barras, y borrar también la traslación de diagonal nula como si fuera ese giro.

**Lo reabriríamos si:** hace falta liberar el axil o el cortante. Sigue fuera.

## 3 de diciembre de 2026 — Liberación de axil en una barra de marco

La lista `axial_releases` permite elegir el extremo con axil nulo aunque ese mismo extremo transmita cortante y momento. La barra de Euler-Bernoulli desacopla axil y flexión en sus ejes locales. Al liberar un extremo se anula la rigidez axial entre los nudos y el otro extremo equilibra la carga axial repartida. Con ambos extremos libres, la carga axial repartida debe sumar cero.
