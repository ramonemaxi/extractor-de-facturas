import os
import tempfile
from typing import List
from uuid import uuid4

from fastapi import FastAPI, File, UploadFile, Request, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates

from vision_extractor import extract_invoice_data
from excel_builder import build_excel

app = FastAPI(title="Extractor de Facturas con Llama Vision")

# Configurar templates
templates = Jinja2Templates(directory="templates")

# Columnas predefinidas para facturas argentinas
INVOICE_COLUMNS = [
    "Fecha",
    "Tipo", 
    "Punto de Venta",
    "Número Desde",
    "Número Hasta",
    "Cód. Autorización",
    "Tipo Doc. Emisor",
    "Nro. Doc. Emisor", 
    "Denominación Emisor",
    "Tipo Cambio",
    "Moneda",
    "Imp. Neto Gravado",
    "Imp. Neto No Gravado",
    "Imp. Op. Exentas", 
    "Otros Tributos",
    "IVA",
    "Imp. Total"
]

# Para almacenar archivos temporalmente
temp_files = {}


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request,
        "model": os.getenv("LLM_MODEL"),
        "results": None,
        "columns": INVOICE_COLUMNS,
        "download_id": None,
        "errors": []
    })


@app.post("/process", response_class=HTMLResponse)
async def process_invoices(request: Request, files: List[UploadFile] = File(...)):
    errors = []
    results = []
    
    for file in files:
        try:
            # Validar que sea imagen
            if not file.content_type or not file.content_type.startswith("image/"):
                errors.append(f"Archivo no soportado: {file.filename}")
                continue
            
            # Leer imagen
            content = await file.read()
            
            # Extraer datos con Llama Vision
            print(f"\n=== Procesando {file.filename} ===")
            extracted_data = extract_invoice_data(content, INVOICE_COLUMNS)
            
            # Agregar filename para referencia
            extracted_data["_filename"] = file.filename
            results.append(extracted_data)
            
        except Exception as e:
            errors.append(f"Error procesando {file.filename}: {str(e)}")
            print(f"Error: {e}")
    
    download_id = None
    
    if results:
        try:
            # Generar Excel
            excel_data = build_excel(INVOICE_COLUMNS, results)
            
            # Guardar temporalmente
            download_id = str(uuid4())
            temp_files[download_id] = excel_data
            
        except Exception as e:
            errors.append(f"Error generando Excel: {str(e)}")
    
    return templates.TemplateResponse("index.html", {
        "request": request,
        "results": results,
        "columns": INVOICE_COLUMNS,
        "download_id": download_id,
        "errors": errors
    })


@app.get("/download/{file_id}")
async def download_excel(file_id: str):
    if file_id not in temp_files:
        raise HTTPException(status_code=404, detail="Archivo no encontrado")
    
    excel_data = temp_files[file_id]
    
    # Crear archivo temporal
    with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx") as tmp_file:
        tmp_file.write(excel_data)
        tmp_path = tmp_file.name
    
    # Limpiar del cache
    del temp_files[file_id]
    
    return FileResponse(
        path=tmp_path,
        filename="facturas_extraidas.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


@app.get("/health")
async def health():
    return {"status": "ok", "model": os.getenv("LLM_MODEL", "llama-3.2-11b-vision-instruct")}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)