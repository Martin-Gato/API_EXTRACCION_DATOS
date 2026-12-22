from typing import Any

from pydantic import BaseModel


class Venta(BaseModel):
    id: int
    fecha: str
    cliente_id: int
    cliente_nombre: str
    producto_id: int
    producto_nombre: str
    region_id: int
    region_nombre: str
    cantidad: int
    monto_total: float


class RespuestaPaginada(BaseModel):
    total: int
    pagina: int
    por_pagina: int
    resultados: list[dict[str, Any]]


class RespuestaTotal(BaseModel):
    total: int
