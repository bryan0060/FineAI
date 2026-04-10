from sqlalchemy import Column, Integer, String, Float, Date
from core.database import Base

class Transaction(Base):
    __tablename__ = "transactions"

    # Definimos las columnas de nuestra tabla
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False)
    description = Column(String, index=True, nullable=False)
    amount = Column(Float, nullable=False)
    category = Column(String, index=True, nullable=False)
    
    # user_id nos permitirá en el futuro separar las finanzas de múltiples usuarios
    user_id = Column(Integer, index=True, nullable=False)