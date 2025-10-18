#!/usr/bin/env python3
"""Script para ejecutar el extractor de facturas"""

import os
import sys
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

def main():
    print("🚀 Iniciando Extractor de Facturas con Llama Vision")
    print(f"📍 LM Studio: {os.getenv('LLM_BASE_URL', 'No configurado')}")
    print(f"🤖 Modelo: {os.getenv('LLM_MODEL', 'No configurado')}")
    print()
    
    try:
        import uvicorn
        uvicorn.run(
            "main:app",
            host="0.0.0.0", 
            port=8000,
            reload=True
        )
    except KeyboardInterrupt:
        print("\n👋 Aplicación cerrada")
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()