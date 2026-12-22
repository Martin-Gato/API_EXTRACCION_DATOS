"""Query-builder liviano: arma SQL parametrizado a partir de filtros de columna,
con listas blancas de tablas/columnas permitidas (nunca se interpola el nombre
de una tabla o columna que no esté en estas listas)."""

from app.db import conexion

TABLAS_CATALOGO = {
    "clientes": "clientes",
    "productos": "productos",
    "regiones": "regiones",
}

COLUMNAS_FILTRABLES_VENTAS = {"region_id", "cliente_id", "producto_id"}

CONSULTA_VENTAS_BASE = """
    select v.id, v.fecha, v.cantidad, v.monto_total,
           c.id as cliente_id, c.nombre as cliente_nombre,
           p.id as producto_id, p.nombre as producto_nombre,
           r.id as region_id, r.nombre as region_nombre
    from ventas v
    join clientes c on c.id = v.cliente_id
    join productos p on p.id = v.producto_id
    join regiones r on r.id = v.region_id
"""


def construir_filtros_ventas(
    fecha_desde: str | None,
    fecha_hasta: str | None,
    region_id: int | None,
    cliente_id: int | None,
    producto_id: int | None,
) -> tuple[str, list]:
    condiciones: list[str] = []
    parametros: list = []

    if fecha_desde:
        condiciones.append("v.fecha >= ?")
        parametros.append(fecha_desde)
    if fecha_hasta:
        condiciones.append("v.fecha <= ?")
        parametros.append(fecha_hasta)
    if region_id is not None:
        condiciones.append("v.region_id = ?")
        parametros.append(region_id)
    if cliente_id is not None:
        condiciones.append("v.cliente_id = ?")
        parametros.append(cliente_id)
    if producto_id is not None:
        condiciones.append("v.producto_id = ?")
        parametros.append(producto_id)

    clausula = f" where {' and '.join(condiciones)}" if condiciones else ""
    return clausula, parametros


def listar_ventas(
    fecha_desde: str | None,
    fecha_hasta: str | None,
    region_id: int | None,
    cliente_id: int | None,
    producto_id: int | None,
    pagina: int,
    por_pagina: int,
) -> list[dict]:
    clausula, parametros = construir_filtros_ventas(fecha_desde, fecha_hasta, region_id, cliente_id, producto_id)
    sql = f"{CONSULTA_VENTAS_BASE}{clausula} order by v.fecha desc limit ? offset ?"
    with conexion() as con:
        filas = con.execute(sql, [*parametros, por_pagina, (pagina - 1) * por_pagina]).fetchall()
        return [dict(f) for f in filas]


def contar_ventas(
    fecha_desde: str | None,
    fecha_hasta: str | None,
    region_id: int | None,
    cliente_id: int | None,
    producto_id: int | None,
) -> int:
    clausula, parametros = construir_filtros_ventas(fecha_desde, fecha_hasta, region_id, cliente_id, producto_id)
    sql = f"select count(*) as total from ventas v{clausula}"
    with conexion() as con:
        return con.execute(sql, parametros).fetchone()["total"]


def listar_catalogo(tabla: str, filtros: dict[str, str], pagina: int, por_pagina: int) -> list[dict]:
    nombre_tabla = TABLAS_CATALOGO[tabla]  # KeyError si no está en la lista blanca -> lo atrapa el router
    with conexion() as con:
        columnas_tabla = {fila["name"] for fila in con.execute(f"pragma table_info({nombre_tabla})")}
        condiciones, parametros = [], []
        for columna, valor in filtros.items():
            if columna not in columnas_tabla:
                continue  # solo se filtra por columnas que realmente existen en la tabla
            condiciones.append(f"{columna} = ?")
            parametros.append(valor)
        clausula = f" where {' and '.join(condiciones)}" if condiciones else ""
        sql = f"select * from {nombre_tabla}{clausula} limit ? offset ?"
        filas = con.execute(sql, [*parametros, por_pagina, (pagina - 1) * por_pagina]).fetchall()
        return [dict(f) for f in filas]
