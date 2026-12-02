import json
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / ".cursor" / "hooks" / "guardia.py"


def decidir(comando, cwd=None, crudo=None):
    if crudo is None:
        crudo = json.dumps({"command": comando, "cwd": str(cwd or RAIZ)})
    proc = subprocess.run(
        ["python3", str(SCRIPT)],
        input=crudo,
        text=True,
        capture_output=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    datos = json.loads(proc.stdout)
    return datos["permission"]


def test_deja_pasar_pruebas_y_el_push_de_la_rama():
    assert decidir(".venv/bin/python -m pytest -q") == "allow"
    assert decidir("git status") == "allow"
    assert decidir('git commit -m "test: guarda la guardia"') == "allow"
    assert decidir("git push origin cursor/instalar-workflow-grokbuild-685a") == "allow"
    assert decidir("git log --oneline main") == "allow"
    assert decidir("pip install --force-reinstall numpy") == "allow"
    assert decidir('gh pr comment 2 --body "hola"') == "allow"
    assert decidir("gh api repos/1816x/Structura-Interactive-Load-Path-Studio/commits/dc19b59") == "allow"


def test_niega_push_a_main_force_y_despliegue():
    assert decidir("git push origin main") == "deny"
    assert decidir("git push origin master") == "deny"
    assert decidir("git push --force origin HEAD") == "deny"
    assert decidir("git push -f origin HEAD") == "deny"
    assert decidir("git push --force-with-lease") == "deny"
    assert decidir("git push origin +cursor/foo") == "deny"
    assert decidir("git push origin HEAD:main") == "deny"
    assert decidir("git push --all") == "deny"
    assert decidir('git commit --no-verify -m "x"') == "deny"
    assert decidir("git push --no-verify") == "deny"
    assert decidir("gh pr merge 2") == "deny"
    assert decidir("gh pr merge") == "deny"
    assert decidir("vercel --prod") == "deny"
    assert decidir("vercel deploy --prod") == "deny"
    assert decidir("npx vercel --prod") == "deny"
    assert decidir("git filter-repo --invert-paths --path secreto.zip") == "deny"
    assert decidir("git filter-branch --index-filter true") == "deny"
    assert decidir("gh repo delete ejemplo/repo") == "deny"
    assert decidir("gh secret set TOKEN") == "deny"
    assert decidir("gh api --method POST repos/ejemplo/repo") == "deny"
    assert decidir("echo ok && git push --force origin HEAD") == "deny"
    assert decidir("git push origin main && echo ok") == "deny"


def test_dos_veces_da_el_mismo_fallo():
    comando = "git push origin main"
    assert decidir(comando) == "deny"
    assert decidir(comando) == "deny"


def test_stdin_vacio_o_roto_niega():
    assert decidir("", crudo="") == "deny"
    assert decidir("", crudo="esto no es json") == "deny"
    assert decidir("", crudo="{}") == "deny"


def _rama(tmp_path, nombre):
    destino = tmp_path / "repo"
    subprocess.run(["git", "clone", "--local", str(RAIZ), str(destino)], check=True, capture_output=True)
    subprocess.run(["git", "checkout", "-B", nombre], cwd=destino, check=True, capture_output=True)
    return destino


def test_push_de_head_depende_de_la_rama(tmp_path):
    en_main = _rama(tmp_path, "main")
    assert decidir("git push", cwd=en_main) == "deny"
    assert decidir("git push -u origin HEAD", cwd=en_main) == "deny"
    assert decidir("git push origin cursor/otra", cwd=en_main) == "allow"
    trabajo = tmp_path / "trabajo"
    subprocess.run(["git", "clone", "--local", str(RAIZ), str(trabajo)], check=True, capture_output=True)
    subprocess.run(["git", "checkout", "-B", "cursor/ejemplo"], cwd=trabajo, check=True, capture_output=True)
    assert decidir("git push -u origin HEAD", cwd=trabajo) == "allow"
    assert decidir("git push", cwd=trabajo) == "allow"
