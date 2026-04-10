from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from pydantic_settings import BaseSettings, SettingsConfigDict

# 1. Validación de variables de entorno con Pydantic
class Settings(BaseSettings):
    DATABASE_URL: str
    OPENAI_API_KEY: str

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()

# 2. Configuración del Engine de SQLAlchemy
# El engine es el motor que maneja las conexiones a la base de datos
engine = create_engine(settings.DATABASE_URL)

# 3. Fábrica de Sesiones
# Cada vez que necesitemos hablar con la DB, crearemos una sesión desde esta clase
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. Clase Base para los Modelos
# Todos nuestros modelos de tablas heredarán de esta clase
Base = declarative_base()

# 5. Dependencia para inyectar en FastAPI
# Esta función garantiza que la sesión se abra y se cierre de forma segura por cada petición
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()