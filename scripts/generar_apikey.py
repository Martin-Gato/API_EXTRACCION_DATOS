"""CLI para generar, listar y revocar API keys de la demo.

Uso:
  python -m scripts.generar_apikey crear <nombre> [--dias 7]
  python -m scripts.generar_apikey listar
  python -m scripts.generar_apikey revocar <nombre>
"""

import argparse
import json
import secrets
import time
from pathlib import Path

from app.auth import hash_clave
from app.config import APIKEYS_PATH


def _leer() -> dict:
    ruta = Path(APIKEYS_PATH)
    if not ruta.exists():
        return {}
    return json.loads(ruta.read_text())


def _guardar(claves: dict) -> None:
    ruta = Path(APIKEYS_PATH)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(claves, indent=2))


def crear(nombre: str, dias: int | None) -> None:
    claves = _leer()
    clave_plana = secrets.token_urlsafe(32)
    claves[nombre] = {
        "hash": hash_clave(clave_plana),
        "creado_en": time.time(),
        "expira_en": (time.time() + dias * 86400) if dias else None,
        "revocada": False,
    }
    _guardar(claves)
    print(f"API key para '{nombre}' (guardala, no se vuelve a mostrar):\n{clave_plana}")


def listar() -> None:
    for nombre, info in _leer().items():
        estado = "revocada" if info.get("revocada") else "activa"
        print(f"{nombre}: {estado}, expira_en={info.get('expira_en')}")


def revocar(nombre: str) -> None:
    claves = _leer()
    if nombre not in claves:
        print(f"No existe una API key llamada '{nombre}'.")
        return
    claves[nombre]["revocada"] = True
    _guardar(claves)
    print(f"API key '{nombre}' revocada.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="accion", required=True)

    p_crear = subparsers.add_parser("crear")
    p_crear.add_argument("nombre")
    p_crear.add_argument("--dias", type=int, default=None, help="Vencimiento en días (omitir = sin vencimiento)")

    subparsers.add_parser("listar")

    p_revocar = subparsers.add_parser("revocar")
    p_revocar.add_argument("nombre")

    args = parser.parse_args()

    if args.accion == "crear":
        crear(args.nombre, args.dias)
    elif args.accion == "listar":
        listar()
    elif args.accion == "revocar":
        revocar(args.nombre)
