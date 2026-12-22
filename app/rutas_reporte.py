import io
from typing import Literal

import pandas as pd
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse

from app.auth import verificar_api_key
from app.consultas import contar_ventas, listar_ventas

router = APIRouter(prefix="/api/v1/ventas", tags=["ventas"], dependencies=[Depends(verificar_api_key)])


@router.get("")
def obtener_ventas(
    fecha_desde: str | None = None,
    fecha_hasta: str | None = None,
    region_id: int | None = None,
    cliente_id: int | None = None,
    producto_id: int | None = None,
    pagina: int = Query(1, ge=1),
    por_pagina: int = Query(50, ge=1, le=500),
    formato: Literal["json", "csv", "xlsx"] = "json",
):
    filas = listar_ventas(fecha_desde, fecha_hasta, region_id, cliente_id, producto_id, pagina, por_pagina)

    if formato == "json":
        total = contar_ventas(fecha_desde, fecha_hasta, region_id, cliente_id, producto_id)
        return {"total": total, "pagina": pagina, "por_pagina": por_pagina, "resultados": filas}

    df = pd.DataFrame(filas)
    buffer = io.BytesIO()
    if formato == "csv":
        buffer.write(df.to_csv(index=False).encode("utf-8"))
        media_type = "text/csv"
        nombre_archivo = "ventas.csv"
    else:
        df.to_excel(buffer, index=False, engine="openpyxl")
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        nombre_archivo = "ventas.xlsx"

    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type=media_type,
        headers={"Content-Disposition": f"attachment; filename={nombre_archivo}"},
    )


@router.get("/total")
def obtener_total_ventas(
    fecha_desde: str | None = None,
    fecha_hasta: str | None = None,
    region_id: int | None = None,
    cliente_id: int | None = None,
    producto_id: int | None = None,
):
    return {"total": contar_ventas(fecha_desde, fecha_hasta, region_id, cliente_id, producto_id)}
