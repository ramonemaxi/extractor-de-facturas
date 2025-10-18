import base64
import json
import os
from typing import Dict, List, Optional

from openai import OpenAI


def get_llm_client():
    """Conectar a LM Studio"""
    base_url = os.getenv("LLM_BASE_URL", "http://192.168.2.84:5544/v1")
    api_key = os.getenv("LLM_API_KEY", "lm-studio") 
    model = os.getenv("LLM_MODEL", "amoral-gemma3-12b-vision-i1")
    
    print(f"LLM: Initializing client with base_url: {base_url} and model: {model}")
    if "lm-studio" in api_key.lower() or "192.168" in base_url:
        print("LLM: Likely using LM Studio.")
    else:
        print("LLM: Using a custom LLM endpoint.")

    client = OpenAI(
        base_url=base_url,
        api_key=api_key
    )
    
    return client, model


def extract_invoice_data(image_bytes: bytes, columns: List[str]) -> Dict[str, Optional[str]]:
    """Extrae datos de factura usando visión directa"""
    
    client, model = get_llm_client()
    
    # Convertir imagen a base64
    image_b64 = base64.b64encode(image_bytes).decode('utf-8')
    
    # Prompt específico para facturas argentinas
    system_prompt = """Eres un experto en facturas argentinas. 

Analiza la imagen de la factura y extrae EXACTAMENTE estos campos:

- Fecha: formato DD/MM/YYYY
- Tipo: A, B o C (letra que aparece en "FACTURA X")
- Punto de Venta: primeros 4-5 dígitos del número de factura (antes del guión)
- Número Desde: dígitos después del guión en el número de factura
- Número Hasta: mismo valor que "Número Desde" 
- Cód. Autorización: código CAE (14 dígitos alfanuméricos)
- Tipo Doc. Emisor: siempre "CUIT" para facturas
- Nro. Doc. Emisor: CUIT del emisor (11 dígitos, puede tener guiones)
- Denominación Emisor: nombre completo de la empresa
- Tipo Cambio: valor del tipo de cambio si aparece
- Moneda: PESOS, USD, etc.
- Imp. Neto Gravado: importe neto gravado
- Imp. Neto No Gravado: importe neto no gravado
- Imp. Op. Exentas: importes exentos
- Otros Tributos: otros tributos
- IVA: importe total de IVA
- Imp. Total: importe total de la factura

IMPORTANTE:
- Responde SOLO con JSON válido
- Si no encuentras un campo, usa cadena vacía ""
- No inventes datos
- Los números deben estar sin separadores de miles (usa punto para decimales)

Ejemplo de respuesta:
{"Fecha": "13/08/2025", "Tipo": "A", "Punto de Venta": "00016", ...}"""

    user_prompt = f"Extrae los datos de esta factura. Campos requeridos: {columns}"

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": user_prompt},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}
                        }
                    ]
                }
            ],
            temperature=0,
            max_tokens=1000
        )
        
        content = response.choices[0].message.content
        print(f"=== RESPUESTA LLAMA VISION ===\n{content}\n=== FIN ===")
        
        # Parsear JSON
        try:
            # Buscar JSON en la respuesta
            if "```json" in content:
                json_str = content.split("```json")[1].split("```")[0].strip()
            elif "{" in content and "}" in content:
                start = content.find("{")
                end = content.rfind("}") + 1
                json_str = content[start:end]
            else:
                json_str = content
                
            result = json.loads(json_str)
            
            # Asegurar que todos los campos estén presentes
            final_result = {}
            for col in columns:
                val = result.get(col, "")
                final_result[col] = str(val).strip() if val else ""
                
            return final_result
            
        except json.JSONDecodeError as e:
            print(f"Error parseando JSON: {e}")
            print(f"Contenido recibido: {content}")
            return {col: "" for col in columns}
            
    except Exception as e:
        print(f"Error llamando a LLM: {e}")
        return {col: "" for col in columns}