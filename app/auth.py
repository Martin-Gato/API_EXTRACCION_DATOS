import hashlib
import hmac
import json
import os
import time
from pathlib import Path

from fastapi import Header, HTTPException, status

from app.config import APIKEYS_PATH, SECRET_KEY

_cache: dict | None = None
_cache_mtime: float | None = None


def hash_clave(clave: str) -> str:
    # SECRET_KEY actúa como "pepper": aunque se filtre el archivo de hashes,
    # no alcanza para fuerza bruta sin conocer también esta clave del servidor.
    return hashlib.sha256((clave + SECRET_KEY).encode()).hexdigest()


def _cargar_claves() -> dict:
    global _cache, _cache_mtime
    ruta = Path(APIKEYS_PATH)
    if not ruta.exists():
        return {}
    mtime = ruta.stat().st_mtime
    if _cache is not None and mtime == _cache_mtime:
        return _cache
    _cache = json.loads(ruta.read_text())
    _cache_mtime = mtime
    return _cache


def verificar_api_key(x_api_key: str | None = Header(None, alias="X-API-Key")) -> str:
    if not x_api_key:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Falta el header X-API-Key")

    claves = _cargar_claves()
    hash_recibido = hash_clave(x_api_key)

    for nombre, info in claves.items():
        if hmac.compare_digest(info["hash"], hash_recibido):
            if info.get("revocada"):
                break
            expira_en = info.get("expira_en")
            if expira_en is not None and time.time() > expira_en:
                break
            return nombre

    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="API key inválida o vencida")
