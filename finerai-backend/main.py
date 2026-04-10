from fastapi import FastAPI
from contextlib import asynccontextmanager

from core.database import engine, Base
from api import transactions

# Este "lifespan" se ejecuta justo antes de que el servidor empiece a recibir peticiones
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Aquí le decimos a SQLAlchemy: "Ve a la base de datos y crea todas las tablas que definimos"
    Base.metadata.create_all(bind=engine)
    yield
    # Si ponemos código aquí abajo, se ejecutaría cuando apagamos el servidor

app = FastAPI(
    title="FinerAI Backend",
    description="API para procesar y categorizar finanzas personales con IA",
    version="1.0.0",
    lifespan=lifespan
)

# Conectamos las rutas que creamos en api/transactions.py
app.include_router(transactions.router, prefix="/api/v1/transactions", tags=["Transactions"])

# Una ruta simple para verificar que el servidor está vivo
@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "¡El motor de FinerAI está corriendo!"}