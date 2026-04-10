from pydantic import BaseModel, ConfigDict
from datetime import date

# 1. Clase Base: Contiene los campos comunes
class TransactionBase(BaseModel):
    date: date
    description: str
    amount: float
    user_id: int

# 2. Esquema para Crear: Lo usamos cuando guardamos la data luego de pasar por la IA
class TransactionCreate(TransactionBase):
    category: str

# 3. Esquema de Respuesta: Lo que le devolvemos al cliente por la API
class TransactionResponse(TransactionBase):
    id: int
    category: str

    # Esta configuración es clave: le dice a Pydantic que sea capaz de 
    # leer los datos directamente de los objetos de SQLAlchemy (que no son diccionarios)
    model_config = ConfigDict(from_attributes=True)