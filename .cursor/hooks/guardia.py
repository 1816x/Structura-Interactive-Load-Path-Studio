#!/usr/bin/env python3
import json
import os
import re
import shlex
import subprocess
import sys

RAMAS_PROTEGIDAS = {"main", "master"}
REF_PROTEGIDA = {"refs/heads/main", "refs/heads/master"}
GIT_CON_ARGUMENTO = {
    "-C",
    "-c",
    "--git-dir",
    "--work-tree",
    "--namespace",
    "--super-prefix",
    "--config-env",
}
PUSH_CON_ARGUMENTO = {"-o", "--push-option", "--receive-pack", "--exec", "--repo"}
METODOS_ESCRITURA = {"POST", "PUT", "PATCH", "DELETE"}


def responder(permiso, motivo=None):
    salida = {"permission": permiso}
    if motivo:
        texto = (
            "Bloqueado por .cursor/hooks/guardia.py: "
            + motivo
            + ". La rama se publica con un pull request; Santiago fusiona. "
            + "La protección de rama en GitHub es la barrera que manda."
        )
        salida["user_message"] = texto
        salida["agent_message"] = texto
    json.dump(salida, sys.stdout, ensure_ascii=False)
    sys.stdout.write("\n")


def partir(comando):
    partes = []
    buf = []
    cita = None
    i = 0
    while i < len(comando):
        c = comando[i]
        if cita:
            buf.append(c)
            if c == cita and comando[i - 1] != "\\":
                cita = None
            i += 1
            continue
        if c in "\"'":
            cita = c
            buf.append(c)
            i += 1
            continue
        if comando.startswith("&&", i) or comando.startswith("||", i):
            partes.append("".join(buf))
            buf = []
            i += 2
            continue
        if c in ";\n|":
            partes.append("".join(buf))
            buf = []
            i += 1
            continue
        buf.append(c)
        i += 1
    partes.append("".join(buf))
    return [p.strip() for p in partes if p.strip()]


def base(token):
    return token.replace("\\", "/").rsplit("/", 1)[-1]


def rama_actual(cwd):
    try:
        salida = subprocess.check_output(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=cwd or None,
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=3,
        )
    except (subprocess.SubprocessError, OSError):
        return None
    nombre = salida.strip()
    if not nombre or nombre == "HEAD":
        return None
    return nombre


def es_protegida(nombre):
    if nombre in RAMAS_PROTEGIDAS or nombre in REF_PROTEGIDA:
        return True
    return False


def destino_refspec(refspec):
    cuerpo = refspec[1:] if refspec.startswith("+") else refspec
    if ":" in cuerpo:
        return cuerpo.split(":", 1)[1]
    return cuerpo


def motivos_texto(segmento):
    motivos = []
    if "--no-verify" in segmento:
        motivos.append("el comando lleva --no-verify")
    if "filter-repo" in segmento or "filter-branch" in segmento:
        motivos.append("el comando reescribe historial")
    if re.search(r"\bgh\s+pr\s+merge\b", segmento):
        motivos.append("gh pr merge está prohibido; el pull request lo fusiona Santiago")
    if re.search(r"\bgh\s+repo\s+delete\b", segmento):
        motivos.append("gh repo delete está prohibido")
    if re.search(r"\bgh\s+secret\b", segmento):
        motivos.append("gh secret está prohibido")
    if re.search(r"\bvercel\b", segmento) and "--prod" in segmento:
        motivos.append("vercel --prod está prohibido; producción sale del merge a main")
    if re.search(r"\bgh\s+api\b", segmento):
        if re.search(
            r"(?:--method|-X)(?:=|\s+)(?:POST|PUT|PATCH|DELETE)\b",
            segmento,
            re.IGNORECASE,
        ):
            motivos.append("gh api de escritura está prohibido")
        elif re.search(r"(?:^|\s)(?:-f|-F|--field|--raw-field|--input)(?:\s|=|$)", segmento):
            motivos.append("gh api de escritura está prohibido")
    return motivos


def saltar_globales(tokens, inicio):
    i = inicio
    directorios = []
    while i < len(tokens):
        a = tokens[i]
        if a in GIT_CON_ARGUMENTO:
            if a == "-C" and i + 1 < len(tokens):
                directorios.append(tokens[i + 1])
            i += 2
            continue
        if a.startswith("--") and "=" in a and a.split("=", 1)[0] in {
            "--git-dir",
            "--work-tree",
            "--namespace",
            "--super-prefix",
            "--exec-path",
            "--config-env",
        }:
            i += 1
            continue
        if a in {"-p", "--paginate", "-P", "--no-pager", "--bare", "--no-replace-objects", "--literal-pathspecs"}:
            i += 1
            continue
        if a.startswith("-c") and a != "-c":
            i += 1
            continue
        break
    return i, directorios


def resolver_cwd(cwd, directorios):
    actual = cwd or os.getcwd()
    for parte in directorios:
        actual = parte if os.path.isabs(parte) else os.path.join(actual, parte)
    return actual


def motivos_push(tokens, cwd):
    i, directorios = saltar_globales(tokens, 1)
    if i >= len(tokens) or tokens[i] != "push":
        return []
    i += 1
    fuerza = False
    todo = False
    repo = None
    refspecs = []
    while i < len(tokens):
        a = tokens[i]
        if a == "--":
            refspecs.extend(tokens[i + 1 :])
            break
        if a in PUSH_CON_ARGUMENTO:
            if a == "--repo" and i + 1 < len(tokens):
                repo = tokens[i + 1]
            i += 2
            continue
        if a.startswith("--repo="):
            repo = a.split("=", 1)[1]
            i += 1
            continue
        if a.startswith("--"):
            nombre = a.split("=", 1)[0]
            if nombre in {"--force", "--force-with-lease", "--force-if-includes"}:
                fuerza = True
            elif nombre in {"--all", "--branches", "--mirror"}:
                todo = True
            i += 1
            continue
        if a.startswith("-") and len(a) > 1:
            letras = a[1:]
            if "o" in letras:
                antes = letras.split("o", 1)[0]
                if "f" in antes:
                    fuerza = True
                if letras.endswith("o"):
                    i += 2
                    continue
            else:
                if "f" in letras:
                    fuerza = True
            i += 1
            continue
        if repo is None:
            repo = a
        else:
            refspecs.append(a)
        i += 1

    if fuerza:
        return ["git push con --force, -f o --force-with-lease"]
    if todo:
        return ["git push --all o --mirror puede actualizar main"]
    if repo in RAMAS_PROTEGIDAS:
        return ["git push hacia main"]
    if any(ref.startswith("+") for ref in refspecs):
        return ["git push con refspec forzado (+)"]

    cwd_real = resolver_cwd(cwd, directorios)
    if not refspecs:
        rama = rama_actual(cwd_real)
        if rama is None or es_protegida(rama):
            return ["git push de la rama actual, que es main o no se pudo leer"]
        return []

    for ref in refspecs:
        destino = destino_refspec(ref)
        if destino in {"HEAD", ""}:
            rama = rama_actual(cwd_real)
            if rama is None or es_protegida(rama):
                return ["git push HEAD hacia main, o la rama actual no se pudo leer"]
            continue
        if es_protegida(destino):
            return ["git push actualiza main"]
    return []


def juzgar(comando, cwd):
    motivos = []
    for segmento in partir(comando):
        motivos.extend(motivos_texto(segmento))
        try:
            tokens = shlex.split(segmento, posix=True)
        except ValueError:
            if re.search(r"\bgit\b", segmento) and re.search(r"\bpush\b", segmento):
                if re.search(
                    r"--force\b|--force-with-lease|--force-if-includes|(?:^|\s)-[A-Za-z]*f(?:\s|$)",
                    segmento,
                ) or re.search(r"(?:^|\s)(?:\+)?(?:refs/heads/)?(?:main|master)(?:\s|$)", segmento):
                    motivos.append("git push peligroso que no se pudo partir")
            continue
        idx = next((n for n, t in enumerate(tokens) if base(t) in {"git", "git.exe"}), None)
        if idx is None:
            continue
        motivos.extend(motivos_push(tokens[idx:], cwd))
    vistos = []
    for motivo in motivos:
        if motivo not in vistos:
            vistos.append(motivo)
    return vistos


def main():
    crudo = sys.stdin.read()
    if not crudo.strip():
        responder("deny", "la guardia no recibió el comando")
        return 0
    try:
        datos = json.loads(crudo)
    except json.JSONDecodeError:
        responder("deny", "la guardia recibió JSON inválido")
        return 0
    comando = datos.get("command")
    if not isinstance(comando, str) or not comando.strip():
        responder("deny", "la guardia no encontró un comando")
        return 0
    cwd = datos.get("cwd")
    if not isinstance(cwd, str) or not cwd.strip():
        cwd = os.getcwd()
    motivos = juzgar(comando, cwd)
    if motivos:
        responder("deny", "; ".join(motivos))
        return 0
    responder("allow")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        responder("deny", "la guardia falló al juzgar: %s" % exc)
        sys.exit(0)
