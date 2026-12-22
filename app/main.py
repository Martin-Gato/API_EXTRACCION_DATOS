from fastapi import FastAPI

from app.rutas_catalogos import router as router_catalogos
from app.rutas_reporte import router as router_reporte

app = FastAPI(
    title="API de extracción de datos (demo)",
    description=(
        "Demo pública con datos 100% sintéticos, reconstruida desde cero a partir de un "
        "patrón de arquitectura que usé en un proyecto real de extracción de datos "
        "(ERP → API REST). No contiene código ni datos de ese proyecto."
    ),
    version="1.0.0",
)

app.include_router(router_reporte)
app.include_router(router_catalogos)


@app.get("/salud")
def salud():
    return {"estado": "ok"}
