import sqlite3
from contextlib import closing

from config import RUTA_BD

ESQUEMA = (
    """
    CREATE TABLE IF NOT EXISTS Clientes (
        id_cliente TEXT PRIMARY KEY,
        nombre     TEXT NOT NULL,
        distrito   TEXT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS Producto (
        id_producto TEXT PRIMARY KEY,
        descripcion TEXT NOT NULL,
        stock       INTEGER NOT NULL CHECK (stock >= 0)
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS Pedidos (
        id_pedido   TEXT PRIMARY KEY,
        fecha       TEXT NOT NULL CHECK (fecha IS date(fecha)),
        cantidad    INTEGER NOT NULL CHECK (cantidad > 0),
        id_cliente  TEXT NOT NULL,
        id_producto TEXT NOT NULL,
        FOREIGN KEY (id_cliente) REFERENCES Clientes (id_cliente),
        FOREIGN KEY (id_producto) REFERENCES Producto (id_producto)
    )
    """,
)

def conectar():
    conexion = sqlite3.connect(RUTA_BD)
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion

def crear_tablas(conexion):
    with conexion:
        conexion.execute("BEGIN")
        for sentencia in ESQUEMA:
            conexion.execute(sentencia)


def mostrar_esquema(conexion):
    tablas = conexion.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table'"
    ).fetchall()

    for (tabla,) in tablas:
        print(f"\n{tabla}")
        for columna in conexion.execute(f"PRAGMA table_info({tabla})"):
            print(columna)


def main():
    with closing(conectar()) as conexion:
        crear_tablas(conexion)
        mostrar_esquema(conexion)


if __name__ == "__main__":
    main()