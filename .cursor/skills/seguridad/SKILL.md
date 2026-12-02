---
name: seguridad
description: Revisa alertas de dependencias, CodeQL y secretos, y abre un pull request por grupo sin descartar nada. Úsala cuando Dependabot, el code scanning o el secret scanning tengan avisos.
---

# Seguridad

Lista las alertas abiertas de Dependabot, de code scanning y de secret scanning. Si una herramienta de esta sesión no puede leerlas, dilo y no inventes que están en cero.

## Cómo se agrupan

Un pull request por grupo de dependencias, no uno por cada paquete suelto si Dependabot ya las agrupó. El código de producto y una subida de dependencia no van en el mismo commit.

CodeQL y los secretos no se mezclan con un bump de librerías. Cada clase en su pull request.

## Cómo se clasifican

Pasa `paranoico` sobre el diff antes de pedir la fusión. El criterio es el suyo: qué se filtra, a quién, y si hay que arreglarlo antes de publicar o solo conviene saberlo.

## Qué no haces

- No descartes una alerta. Ni aunque te parezca falso positivo. La clasificación queda en el pull request y la decisión es de Santiago.
- No uses `--no-verify` para colar un commit que el detector paró.
- No pongas el secreto, ni un recorte, en el issue, en el commit ni en el informe. Di el fichero y la línea.
- No fusiones el pull request.
