import base64
import json
import os
from typing import Dict, List, Optional

try:
    from openai import OpenAI
except Exception:
    OpenAI = None

from .schemas import TemplateSpec


def _get_openai_client() -> Optional["OpenAI"]:
    if OpenAI is None:
        return None
    
    api_key = os.getenv("OPENAI_API_KEY") or os.getenv("LLM_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL") or os.getenv("LLM_BASE_URL")
    
    if not api_key:
        if base_url:
            api_key = "lm-studio"
        else:
            return None
    
    try:
        if base_url:
            client = OpenAI(api_key=api_key, base_url=base_url)
        else:
            client = OpenAI(api_key=api_key)
        return client
    except Exception:
        return None


def extract_with_vision(image_bytes: bytes, template: TemplateSpec) -> Dict[str, Optional[str]]:
    """Extrae datos directamente de la imagen usando visión del LLM"""
    client = _get_openai_client()
    if client is None:
        return {col: None for col in template.columns}

    # Convertir imagen a base64
    image_b64 = base64.b64encode(image_bytes).decode('utf-8')
    
    # Prompt específico para facturas argentinas
    system_prompt = """
Eres un experto en facturas argentinas. Analiza esta imagen de factura y extrae EXACTAMENTE estos campos:

- Fecha: formato DD/MM/YYYY
- Tipo: A, B o C (tipo de factura) 
- Punto de Venta: código de 4-5 dígitos antes del guión
- Número Desde: número después del guión
- Número Hasta: mismo que Número Desde
- Cód. Autorización: código CAE (14 dígitos alfanuméricos)
- Tipo Doc. Emisor: siempre "CUIT"
- Nro. Doc. Emisor: CUIT del emisor (11 dígitos)
- Denominación Emisor: nombre de la empresa
- Tipo Cambio: valor numérico si aparece
- Moneda: PESOS, USD, etc.
- Imp. Neto Gravado: importe neto gravado
- Imp. Neto No Gravado: importe neto no gravado  
- Imp. Op. Exentas: importe exento
- Otros Tributos: otros tributos
- IVA: importe IVA
- Imp. Total: importe total

Responde SOLO con JSON válido. Si no encuentras un campo, usa cadena vacía "".
"""

    user_prompt = f"Analiza esta factura y extrae los campos solicitados. Campos: {template.columns}"

    try:
        # Usar GPT-4 Vision (funciona mejor que modelos pequeños)
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system", 
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": user_prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_b64}"
                            }
                        }
                    ]
                }
            ],
            temperature=0,
            max_tokens=800
        )
        
        content = response.choices[0].message.content
        print(f"=== RESPUESTA LLM VISION ===\n{content}\n=== FIN ===")
        
        # Parsear JSON de respuesta
        try:
            # Extraer JSON de la respuesta
            if "```json" in content:
                json_str = content.split("```json")[1].split("```")[0].strip()
            elif "{" in content:
                start = content.find("{")
                end = content.rfind("}") + 1
                json_str = content[start:end]
            else:
                json_str = content
                
            result = json.loads(json_str)
            
            # Asegurar que todos los campos estén presentes
            final_result = {}
            for col in template.columns:
                val = result.get(col, "")
                final_result[col] = str(val).strip() if val else None
                
            return final_result
            
        except json.JSONDecodeError as e:
            print(f"Error parseando JSON: {e}")
            print(f"Contenido: {content}")
            return {col: None for col in template.columns}
            
    except Exception as e:
        print(f"Error en vision: {e}")
        return {col: None for col in template.columns}


def extract_from_image(image_bytes: bytes, template: TemplateSpec) -> Dict[str, Optional[str]]:
    """Función principal - usa visión directa"""
    return extract_with_vision(image_bytes, template)


# Mantener funciones existentes para compatibilidad pero simplificar
def extract_from_pdf(pdf_bytes: bytes, template: TemplateSpec) -> List[Dict[str, Optional[str]]]:
    """Para PDFs, convertir a imágenes y usar visión"""
    try:
        import fitz
    except ImportError:
        raise RuntimeError("Instala 'pymupdf' para soporte PDF")
    
    rows = []
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    
    for page in doc:
        try:
            # Renderizar página como imagen
            pix = page.get_pixmap(dpi=200, alpha=False)
            image_bytes = pix.tobytes("png")
            
            # Usar visión directa
            result = extract_with_vision(image_bytes, template)
            rows.append(result)
            
        except Exception as e:
            print(f"Error procesando página PDF: {e}")
            rows.append({col: None for col in template.columns})
    
    return rows