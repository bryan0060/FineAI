import io
import pandas as pd
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session

from core.database import get_db
from models.domain import Transaction
from models.schemas import TransactionCreate, TransactionResponse
from services.ai_service import categorize_transactions_batch

# Creamos el enrutador para esta sección de la API
router = APIRouter()

@router.post("/upload", response_model=list[TransactionResponse])
async def upload_transactions_csv(
    # Recibimos el archivo y la sesión de la base de datos
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # 1. Validación básica: Asegurarnos de que sea un CSV
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="El archivo debe ser un .csv")

    try:
        # Leemos el archivo directamente desde la memoria RAM sin guardarlo en el disco duro
        contents = await file.read()
        df = pd.read_csv(io.BytesIO(contents))
    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="El archivo CSV está vacío")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error al leer el CSV: {str(e)}")

    # 2. Verificar que el CSV tenga las columnas que necesitamos
    required_columns = {'date', 'description', 'amount', 'user_id'}
    if not required_columns.issubset(df.columns):
        raise HTTPException(
            status_code=400, 
            detail=f"El CSV no tiene el formato correcto. Faltan columnas: {required_columns - set(df.columns)}"
        )

    # 3. La Optimización: Extraemos solo las descripciones únicas
    # dropna() elimina filas vacías y unique() quita los duplicados
    unique_descriptions = df['description'].dropna().unique().tolist()
    
    # 4. Llamamos a la Inteligencia Artificial (¡Aquí ocurre la magia!)
    category_map = await categorize_transactions_batch(unique_descriptions)

    # 5. Mapeamos los resultados de vuelta a nuestro DataFrame de Pandas
    # Si por alguna razón la IA no categorizó una descripción, le ponemos "Otros"
    df['category'] = df['description'].map(lambda x: category_map.get(x, "Otros"))

    # 6. Guardar en Base de Datos
    saved_transactions = []
    
    # Convertimos el DataFrame a una lista de diccionarios para iterar fila por fila
    for record in df.to_dict(orient="records"):
        try:
            # Pydantic valida que los datos estén correctos
            transaction_data = TransactionCreate(**record)
            
            # SQLAlchemy crea el objeto para la base de datos
            db_transaction = Transaction(**transaction_data.model_dump())
            db.add(db_transaction)
            saved_transactions.append(db_transaction)
        except Exception as e:
            # Si una fila está corrupta, la saltamos y seguimos con el resto
            print(f"Error guardando fila {record}: {e}")
            continue 

    # Hacemos el commit (guardado final) de todas las transacciones de golpe
    db.commit()
    
    # Refrescamos los objetos para que tengan el ID que les asignó PostgreSQL
    for t in saved_transactions:
        db.refresh(t)

    # Devolvemos la lista de transacciones ya categorizadas y guardadas
    return saved_transactions