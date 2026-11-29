#!/usr/bin/env python3
"""
Escaner de secretos para CI/CD (GitHub Actions).
Revisa los archivos actuales y TODO el historial del repositorio.
Si encuentra una credencial, termina con error y el workflow falla (marca roja).

A gran escala, este control vive en el pipeline y protege a todo el equipo,
aunque alguien no tenga el hook local instalado.
"""

import re
import subprocess
import sys

PATRONES = [
    ("Token de pagos (shc_live)", re.compile(r"shc_live_[A-Za-z0-9]{8,}")),
    ("Clave JWT en claro (eyJ...)", re.compile(r"eyJ[A-Za-z0-9_\-]{15,}")),
    ("Credencial en URL de conexion", re.compile(r"postgres(?:ql)?://[^:\s]+:[^@\s]{6,}@")),
    ("Asignacion de secreto",
     re.compile(r"(?i)\b(api[_-]?key|secret|password|passwd|token|signing[_-]?key)\b\s*[=:]\s*['\"]?[A-Za-z0-9_\-]{8,}['\"]?\s*$")),
]
RUIDO = ("changeme", "change_me", "change-me", "your_", "your-", "placeholder",
         "${", "os.environ", "getenv", "<your", "xxxx", "example")


def es_ruido(linea):
    low = linea.lower()
    return any(t in low for t in RUIDO)


def coincide(linea):
    if es_ruido(linea):
        return None
    for nombre, patron in PATRONES:
        if patron.search(linea):
            return nombre
    return None


def git(args):
    return subprocess.run(["git"] + args, capture_output=True, text=True, errors="ignore").stdout


def main():
    hallazgos = []
    vistos = set()

    for archivo in git(["ls-files"]).splitlines():
        for n, linea in enumerate(git(["show", f"HEAD:{archivo}"]).splitlines(), 1):
            nombre = coincide(linea)
            if nombre and (archivo, linea.strip()) not in vistos:
                vistos.add((archivo, linea.strip()))
                hallazgos.append((f"{archivo}:{n}", nombre, linea.strip()))

    commit = "?"
    for linea in git(["log", "-p", "--all"]).splitlines():
        if linea.startswith("commit "):
            commit = linea.split()[1][:8]
        if linea.startswith("+") and not linea.startswith("+++"):
            cont = linea[1:]
            nombre = coincide(cont)
            if nombre and (commit, cont.strip()) not in vistos:
                vistos.add((commit, cont.strip()))
                hallazgos.append((f"historial {commit}", nombre, cont.strip()))

    if hallazgos:
        print("::error::Se detectaron credenciales en el repositorio")
        print("\n" + "=" * 60)
        print(" ESCANEO FALLIDO: credenciales expuestas")
        print("=" * 60)
        for origen, nombre, linea in hallazgos:
            print(f"  [!] {nombre}")
            print(f"      {origen}  ->  {linea}")
        print("=" * 60)
        sys.exit(1)

    print("Escaneo limpio: no se encontraron credenciales.")
    sys.exit(0)


if __name__ == "__main__":
    main()
