"""Reproduce el corte histórico de enero 2027 en un espacio temporal privado."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TEMPLATE = "Walmart Intraday Telvista Enero 2027 2.0.xlsb"


def comprobar(path, expected):
    if not path.is_file():
        raise SystemExit(f"Falta el archivo {path}")
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise SystemExit(f"El archivo difiere del corte de referencia de diciembre de 2026: {path.name}")


def reproducir(destino):
    if destino and (destino.suffix.lower() != ".xlsb" or destino.exists()):
        raise SystemExit("Indica un nombre .xlsb nuevo. Se conservan todos los archivos existentes.")
    node = shutil.which("node")
    if not node:
        raise SystemExit("Se requiere Node.js en PATH.")
    manifest = json.loads((HERE / "corte.json").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="intraday_21_") as tmp:
        # Mantener las rutas relativas originales, sin que se elijan insumos más recientes.
        base = Path(tmp) / "proyecto"
        work = base / "aplicacion"
        (work / ".local/calculo").mkdir(parents=True)
        for name, digest in manifest["insumos"].items():
            relative = Path(".wfm_enero" if name == "datos.json" else "../actualizaciones") / name
            origin = ROOT / relative
            comprobar(origin, digest)
            target = base / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.symlink_to(origin.resolve())
        (work / "base.xlsb").symlink_to(Path(tmp) / "actualizaciones" / TEMPLATE)
        env = dict(os.environ, BASE=str(base), W=str(work), PYTHONDONTWRITEBYTECODE="1")
        env.pop("PYTHONOPTIMIZE", None)  # Los controles de los scripts usan assert.
        for script in ("leer.py", "plan.mjs", "colas.mjs", "consolidar.py",
                       "enero.py", "build.py", "package.py", "verify.py"):
            print(f"Ejecutando {script}", flush=True)
            runtime = node if script.endswith(".mjs") else sys.executable
            subprocess.run([runtime, str(HERE / script)], cwd=work, env=env, check=True)
            if script == "consolidar.py":
                for name, digest in manifest["archivos_internos"].items():
                    comprobar(work / "corte_21_dic" / name, digest)
        print("Validados el pronóstico, los cuatro CSV y el libro de enero 2027.")
        if destino:
            with destino.open("xb") as out:
                out.write((work / "validado.xlsb").read_bytes())
            print(f"Copia creada en {destino.resolve()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, help="Ruta nueva .xlsb. Sin esta opción solo valida.")
    reproducir(parser.parse_args().salida)
