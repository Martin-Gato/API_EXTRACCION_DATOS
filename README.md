# API de extracción de datos (demo)

> Demo pública con datos **100% sintéticos**, reconstruida desde cero a partir de un patrón
> de arquitectura que usé en un proyecto real de extracción de datos (un ERP exponiendo
> reportes y catálogos de referencia vía una API REST propia). No contiene código ni datos
> de ese proyecto — es una reimplementación limpia del mismo patrón, pensada para mostrar
> el enfoque técnico.

## Qué hace

- `GET /api/v1/ventas`: reporte de ventas paginado y filtrable (por fecha, cliente, producto,
  región), con salida en `json`, `csv` o `xlsx`.
- `GET /api/v1/ventas/total`: conteo rápido con los mismos filtros, sin traer los registros.
- `GET /api/v1/catalogos/{tabla}`: acceso genérico a tablas de referencia (`clientes`,
  `productos`, `regiones`) controlado por una lista blanca — no se puede consultar
  cualquier tabla de la base, solo las habilitadas explícitamente.
- Autenticación por header `X-API-Key`: las claves se guardan como hash SHA-256 (nunca en
  texto plano), con vencimiento opcional y comparación resistente a timing attacks
  (`hmac.compare_digest`).

## Cómo correrlo

```bash
python -m venv venv
venv\Scripts\activate          # en Windows
pip install -r requirements.txt

copy .env.example .env         # completar SECRET_KEY (ver instrucciones en el archivo)

# (opcional) regenerar los datos sintéticos desde cero:
python -m datos.semilla

# generar una API key de prueba:
python -m scripts.generar_apikey crear "local-dev"

uvicorn app.main:app --reload
```

La base `datos/demo.db` ya viene sembrada con ~2000 ventas sintéticas, así que el primer
paso de `datos.semilla` es opcional — solo hace falta si querés regenerar los datos.

Documentación interactiva (Swagger) en `http://127.0.0.1:8000/docs`.

## Ejemplos

```bash
curl -H "X-API-Key: <tu-clave>" \
  "http://127.0.0.1:8000/api/v1/ventas?fecha_desde=2026-01-01&pagina=1&por_pagina=10"

curl -H "X-API-Key: <tu-clave>" \
  "http://127.0.0.1:8000/api/v1/ventas?formato=xlsx" -o ventas.xlsx

curl -H "X-API-Key: <tu-clave>" \
  "http://127.0.0.1:8000/api/v1/catalogos/productos?categoria=Electr%C3%B3nica"
```

## Con Docker

```bash
docker build -t api-extraccion-demo .
docker run -p 8000:8000 --env-file .env api-extraccion-demo
```

## Arquitectura

```
app/
  main.py              # app FastAPI, registro de routers
  auth.py              # autenticación por X-API-Key (hash + expiración)
  config.py            # carga de variables de entorno, falla rápido si falta SECRET_KEY
  db.py                # conexión a SQLite
  consultas.py         # query-builder: filtros dinámicos parametrizados + listas blancas
  modelos.py           # modelos de respuesta (Pydantic)
  rutas_reporte.py      # endpoints de ventas
  rutas_catalogos.py    # endpoint genérico de catálogos
datos/
  semilla.py            # genera los datos sintéticos (Faker)
  demo.db                # base ya sembrada
scripts/
  generar_apikey.py      # CLI para crear/listar/revocar API keys
```

Decisiones de diseño que vale la pena señalar:
- **Listas blancas en todo lo dinámico**: tanto las columnas filtrables del reporte como
  las tablas accesibles por el endpoint de catálogos están explícitamente permitidas en
  código — nunca se interpola un nombre de tabla/columna que venga directo del request.
- **Sin secretos de respaldo**: si falta `SECRET_KEY`, la app no arranca (falla rápido con
  un mensaje claro) en vez de usar un valor por defecto inseguro.
- **Multi-formato de salida** (JSON/CSV/Excel) en el mismo endpoint, útil cuando quien
  consume el reporte no siempre es otro sistema sino a veces una persona que lo abre en Excel.
