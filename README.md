# Extractor de Facturas con Visión (TEST-VISION)

Este proyecto implementa un extractor de datos de facturas argentinas utilizando un modelo de lenguaje grande (LLM) con capacidades de visión. La aplicación permite a los usuarios subir imágenes (o PDFs, que son convertidos a imágenes) de facturas, procesarlas con el LLM para extraer campos específicos y luego descargar los resultados en un archivo Excel.

## Características

-   **Extracción de Datos con Visión:** Utiliza un LLM con visión (como GPT-4 Vision o un modelo local servido por LM Studio) para identificar y extraer información clave de facturas.
-   **Soporte para Imágenes y PDFs:** Procesa directamente imágenes y convierte PDFs a imágenes para su análisis.
-   **Generación de Excel:** Compila los datos extraídos de múltiples facturas en un único archivo Excel para facilitar su gestión.
-   **Interfaz Web Sencilla:** Una interfaz de usuario basada en FastAPI para subir archivos y visualizar los resultados.
-   **Campos Específicos:** Diseñado para extraer campos relevantes de facturas argentinas como Fecha, Tipo, Punto de Venta, Número, CUIT, Denominación Emisor, Importes (Neto Gravado, IVA, Total), etc.

## Estructura del Proyecto

-   `main.py`: Punto de entrada de la aplicación FastAPI, maneja las rutas web y la lógica principal.
-   `vision_extractor.py`: Contiene la lógica para interactuar con el LLM de visión y extraer los datos de las imágenes.
-   `excel_builder.py`: Funciones para construir el archivo Excel a partir de los datos extraídos.
-   `templates/`: Archivos HTML para la interfaz de usuario (e.g., `index.html`).
-   `.env`: Archivo para configurar variables de entorno (API keys, URLs de LLM).
-   `run.py`: Script para iniciar la aplicación Uvicorn.

## Despliegue y Ejecución

### Prerrequisitos

-   Python 3.9+
-   `pip` (administrador de paquetes de Python)
-   Un modelo de lenguaje grande con capacidades de visión (e.g., GPT-4 Vision, o un modelo local compatible con la API de OpenAI servido por LM Studio).

### Configuración del Entorno

1.  **Navegar a la carpeta del proyecto:**
    ```bash
    cd TEST-VISION
    ```

2.  **Crear y activar un entorno virtual (recomendado):**
    ```bash
    python -m venv .venv
    source .venv/bin/activate
    ```

3.  **Instalar dependencias:**
    Asegúrate de tener un archivo `requirements.txt` en la raíz de `TEST-VISION` con las dependencias necesarias (FastAPI, Uvicorn, python-dotenv, openai, openpyxl, pymupdf, etc.). Si no existe, puedes crearlo con:
    ```bash
    pip install fastapi uvicorn python-dotenv openai openpyxl "pymupdf==1.23.21"
    ```
    Luego, instala:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configurar variables de entorno:**
    Crea un archivo `.env` en la carpeta `TEST-VISION` con las siguientes variables. Estas variables configuran la conexión con tu LLM de visión.

    ```dotenv
    # Para usar LM Studio o un servidor compatible con la API de OpenAI
    LLM_BASE_URL="http://localhost:1234/v1" # O la URL de tu servidor LLM
    LLM_API_KEY="lm-studio" # O tu clave API si usas un servicio como OpenAI
    LLM_MODEL="gpt-4o-mini" # O el nombre del modelo que estás utilizando (e.g., "amoral-gemma3-12b-vision-i1" para LM Studio)

    # Si usas la API oficial de OpenAI directamente
    # OPENAI_API_KEY="tu_clave_api_openai"
    # OPENAI_MODEL="gpt-4o-mini"
    ```
    Asegúrate de que tu servidor LLM (e.g., LM Studio) esté corriendo y sirviendo el modelo en la `LLM_BASE_URL` especificada.

### Ejecución de la Aplicación

Para iniciar la aplicación, ejecuta el script `run.py`:

```bash
python run.py
```

La aplicación estará disponible en `http://0.0.0.0:8000` (o `http://localhost:8000`).

## Uso

1.  Abre tu navegador y ve a `http://localhost:8000`.
2.  Sube una o varias imágenes (o PDFs) de facturas argentinas.
3.  La aplicación procesará los archivos, extraerá los datos y mostrará los resultados en la interfaz.
4.  Podrás descargar un archivo Excel con todos los datos extraídos.

## Notas Adicionales

-   La precisión de la extracción de datos depende en gran medida del modelo LLM utilizado y la calidad de las imágenes de las facturas.
-   Asegúrate de que `pymupdf` esté instalado correctamente para el procesamiento de PDFs. Si tienes problemas, intenta instalar una versión específica como `pip install "pymupdf==1.23.21"`.
