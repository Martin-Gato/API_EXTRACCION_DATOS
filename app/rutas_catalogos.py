from fastapi import APIRouter, Depends, HTTPException, Query, Request, status

from app.auth import verificar_api_key
from app.consultas import TABLAS_CATALOGO, listar_catalogo

router = APIRouter(prefix="/api/v1/catalogos", tags=["catalogos"], dependencies=[Depends(verificar_api_key)])


@router.get("/{tabla}")
def obtener_catalogo(
    tabla: str,
    request: Request,
    pagina: int = Query(1, ge=1),
    por_pagina: int = Query(100, ge=1, le=1000),
):
    if tabla not in TABLAS_CATALOGO:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"'{tabla}' no es un catálogo válido. Disponibles: {', '.join(TABLAS_CATALOGO)}",
        )

    # Cualquier query param que no sea pagina/por_pagina se interpreta como filtro de columna.
    filtros = {
        clave: valor
        for clave, valor in request.query_params.items()
        if clave not in {"pagina", "por_pagina"}
    }
    resultados = listar_catalogo(tabla, filtros, pagina, por_pagina)
    return {"tabla": tabla, "pagina": pagina, "por_pagina": por_pagina, "resultados": resultados}
