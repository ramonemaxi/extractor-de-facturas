from io import BytesIO
from typing import List, Dict, Optional
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment


def build_excel(columns: List[str], rows: List[Dict[str, Optional[str]]]) -> bytes:
    """Construye archivo Excel con los datos extraídos"""
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Facturas"
    
    # Escribir encabezados
    for col_idx, column in enumerate(columns, 1):
        cell = ws.cell(row=1, column=col_idx, value=column)
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal='center')
    
    # Escribir datos
    for row_idx, row_data in enumerate(rows, 2):
        for col_idx, column in enumerate(columns, 1):
            value = row_data.get(column, "")
            ws.cell(row=row_idx, column=col_idx, value=value or "")
    
    # Ajustar anchos de columna
    for col_idx, column in enumerate(columns, 1):
        max_length = max(
            len(str(column)),
            max(len(str(row.get(column, "") or "")) for row in rows) if rows else 0
        )
        ws.column_dimensions[ws.cell(row=1, column=col_idx).column_letter].width = min(max_length + 2, 50)
    
    # Guardar en BytesIO
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output.getvalue()