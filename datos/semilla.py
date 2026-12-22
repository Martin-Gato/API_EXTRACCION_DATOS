"""Genera datos 100% sintéticos (Faker) y crea/sobrescribe datos/demo.db.

Uso: python -m datos.semilla
"""

import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

from faker import Faker

RUTA_DB = Path(__file__).parent / "demo.db"

N_CLIENTES = 40
N_PRODUCTOS = 25
N_REGIONES = 6
N_VENTAS = 2000

CATEGORIAS_PRODUCTO = ["Electrónica", "Hogar", "Ropa", "Alimentos", "Juguetes"]


def crear_esquema(con: sqlite3.Connection) -> None:
    con.executescript(
        """
        drop table if exists ventas;
        drop table if exists productos;
        drop table if exists clientes;
        drop table if exists regiones;

        create table regiones (
            id integer primary key,
            nombre text not null,
            pais text not null
        );

        create table clientes (
            id integer primary key,
            nombre text not null,
            ciudad text not null,
            email text not null
        );

        create table productos (
            id integer primary key,
            nombre text not null,
            categoria text not null,
            precio_unitario real not null
        );

        create table ventas (
            id integer primary key,
            fecha text not null,
            cliente_id integer not null references clientes(id),
            producto_id integer not null references productos(id),
            region_id integer not null references regiones(id),
            cantidad integer not null,
            monto_total real not null
        );

        create index ventas_fecha_idx on ventas (fecha);
        """
    )


def sembrar(con: sqlite3.Connection, fake: Faker) -> None:
    regiones = [(i, fake.unique.state(), "México") for i in range(1, N_REGIONES + 1)]
    con.executemany("insert into regiones values (?, ?, ?)", regiones)

    clientes = [
        (i, fake.company(), fake.city(), fake.company_email())
        for i in range(1, N_CLIENTES + 1)
    ]
    con.executemany("insert into clientes values (?, ?, ?, ?)", clientes)

    productos = [
        (i, fake.catch_phrase(), random.choice(CATEGORIAS_PRODUCTO), round(random.uniform(50, 5000), 2))
        for i in range(1, N_PRODUCTOS + 1)
    ]
    con.executemany("insert into productos values (?, ?, ?, ?)", productos)

    hoy = datetime.now()
    ventas = []
    for i in range(1, N_VENTAS + 1):
        producto = random.choice(productos)
        cantidad = random.randint(1, 20)
        fecha = (hoy - timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d")
        ventas.append(
            (
                i,
                fecha,
                random.randint(1, N_CLIENTES),
                producto[0],
                random.randint(1, N_REGIONES),
                cantidad,
                round(cantidad * producto[3], 2),
            )
        )
    con.executemany("insert into ventas values (?, ?, ?, ?, ?, ?, ?)", ventas)


def main() -> None:
    fake = Faker("es_MX")
    Faker.seed(42)
    random.seed(42)

    if RUTA_DB.exists():
        RUTA_DB.unlink()

    con = sqlite3.connect(RUTA_DB)
    try:
        crear_esquema(con)
        sembrar(con, fake)
        con.commit()
    finally:
        con.close()

    print(f"Base sembrada en {RUTA_DB} ({N_VENTAS} ventas, {N_CLIENTES} clientes, {N_PRODUCTOS} productos).")


if __name__ == "__main__":
    main()
