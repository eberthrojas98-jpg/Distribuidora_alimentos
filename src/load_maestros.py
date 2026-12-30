import sqlite3
from contextlib import closing

from openpyxl import load_workbook

from config import CARPETA_ENTRADA, RUTA_BD

CARGAS = {
    "clientes.xlsx": "INSERT OR IGNORE INTO Clientes VALUES (?, ?, ?)",
    "stock.xlsx": "INSERT OR IGNORE INTO Producto VALUES (?, ?, ?)",
}


def leer_filas(ruta_excel):
    """Devuelve las filas del Excel, sin la cabecera."""
    with closing(load_workbook(ruta_excel, read_only=True)) as libro:
        return list(libro.active.iter_rows(min_row=2, values_only=True))


def cargar_datos_maestros():
    with closing(sqlite3.connect(RUTA_BD)) as conexion:  # noqa: SIM117
        with conexion:  # una sola transacción para ambas cargas
            for archivo, sentencia in CARGAS.items():
                filas = leer_filas(CARPETA_ENTRADA / archivo)
                conexion.executemany(sentencia, filas)
                print(f"{archivo}: {len(filas)} filas leídas")


if __name__ == "__main__":
    cargar_datos_maestros()