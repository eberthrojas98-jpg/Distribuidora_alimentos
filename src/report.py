from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font

from config import CABECERA_INCIDENCIAS, CABECERA_RESUMEN, CARPETA_REPORTES


def escribir_hoja(hoja, cabecera, filas):
    hoja.append(cabecera)
    for fila in filas:
        hoja.append(fila)

    for celda in hoja[1]:
        celda.font = Font(bold=True)
    for columna in hoja.columns:
        ancho = max(len(str(celda.value or "")) for celda in columna)
        hoja.column_dimensions[columna[0].column_letter].width = ancho + 2


def armar_resumen(destinos, conteo):
    archivos = list(destinos.values())
    return [
        ("Archivos procesados", archivos.count("procesados")),
        ("Archivos erróneos", archivos.count("erroneos")),
        ("Préstamos registrados", conteo["registrado"]),
        ("Ya procesados", conteo["ya procesado"]),
        ("Rechazados", conteo["rechazado"]),
    ]


def generar_reporte(destinos, conteo, incidencias):
    libro = Workbook()

    hoja_resumen = libro.active
    hoja_resumen.title = "Resumen"
    escribir_hoja(hoja_resumen, CABECERA_RESUMEN, armar_resumen(destinos, conteo))
    escribir_hoja(libro.create_sheet("Incidencias"), CABECERA_INCIDENCIAS, incidencias)

    CARPETA_REPORTES.mkdir(parents=True, exist_ok=True)
    marca = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta = CARPETA_REPORTES / f"reporte_{marca}.xlsx"
    libro.save(ruta)
    return ruta