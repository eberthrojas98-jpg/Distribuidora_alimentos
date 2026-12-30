from contextlib import closing
from zipfile import BadZipFile

from openpyxl import load_workbook

from config import COLUMNAS_VENTAS


class ArchivoInvalido(Exception):
    """El archivo completo no se puede procesar."""


def leer_ventas(ruta):
    try:
        with closing(load_workbook(ruta, read_only=True)) as libro:
            filas = libro.active.iter_rows(values_only=True)
            cabecera = next(filas, ())
            faltantes = set(COLUMNAS_VENTAS) - set(cabecera)
            if faltantes:
                raise ArchivoInvalido(f"Faltan columnas: {sorted(faltantes)}")
            return [dict(zip(cabecera, fila)) for fila in filas if any(fila)]
    except BadZipFile as error:
        raise ArchivoInvalido("El archivo está dañado") from error