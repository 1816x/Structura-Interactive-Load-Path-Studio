# Ejecución manual de CI

El PR #8 agrega `workflow_dispatch` a Pruebas y Seguridad. Mantiene
`pull_request` y `push` a `main`, sin cambiar trabajos ni permisos.

Una vez que ambos flujos estén en la rama por defecto, abrir **Actions**,
seleccionar cada flujo y pulsar **Run workflow** en `main`. Confirmar que
ambas ejecuciones tengan evento `workflow_dispatch` y terminen en éxito.
La suite local no comprueba ese botón.
