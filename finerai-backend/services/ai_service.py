import json
import asyncio
from openai import AsyncOpenAI
from core.database import settings

# Instanciamos el cliente de OpenAI usando la llave que validamos en settings
client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

async def call_openai_for_chunk(chunk: list[str]) -> dict:
    """
    Función interna que habla con OpenAI. 
    Toma una lista pequeña de descripciones y devuelve un diccionario.
    """
    system_prompt = """
    Eres un experto analista de finanzas personales. 
    Tu tarea es categorizar descripciones de transacciones bancarias.
    Las categorías permitidas son: Alimentación, Transporte, Vivienda, Entretenimiento, Servicios, Salud, Ingresos, Otros.
    
    DEBES responder ÚNICAMENTE con un objeto JSON válido.
    Las claves del JSON deben ser exactamente las descripciones proporcionadas.
    Los valores deben ser la categoría asignada.
    """
    
    # Convertimos la lista de descripciones en un string JSON para el prompt
    user_content = json.dumps({"descriptions": chunk})

    try:
        response = await client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ],
            response_format={ "type": "json_object" }, # Obligamos a que sea JSON
            temperature=0.1 # Nivel de creatividad muy bajo, queremos respuestas mecánicas
        )
        
        # Transformamos el texto JSON que nos da la IA de vuelta a un diccionario de Python
        return json.loads(response.choices[0].message.content)
        
    except Exception as e:
        print(f"Error procesando chunk con OpenAI: {e}")
        # Mecanismo de defensa: Si OpenAI falla, no rompemos el servidor, 
        # asignamos "Otros" por defecto a este lote.
        return {desc: "Otros" for desc in chunk}

async def categorize_transactions_batch(descriptions: list[str]) -> dict:
    """
    Función principal. Divide la lista masiva en lotes seguros y 
    los procesa todos al mismo tiempo.
    """
    if not descriptions:
        return {}

    # Dividimos en lotes de 50 para evitar errores de límite de tokens
    CHUNK_SIZE = 50 
    chunks = [descriptions[i:i + CHUNK_SIZE] for i in range(0, len(descriptions), CHUNK_SIZE)]
    
    # Preparamos las tareas asíncronas. En este punto, no se están ejecutando aún.
    tasks = [call_openai_for_chunk(chunk) for chunk in chunks]
    
    # asyncio.gather dispara TODAS las peticiones a la vez y espera a que todas terminen.
    # Si hay 4 chunks, no tardaremos 4 veces más, porque se resuelven en paralelo.
    results = await asyncio.gather(*tasks)
    
    # Consolidamos los resultados de todos los lotes en un solo diccionario maestro
    final_mapping = {}
    for chunk_result in results:
        final_mapping.update(chunk_result)
        
    return final_mapping