from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]

CARPETA_DATOS = RAIZ / "data"
CARPETA_ENTRADA = CARPETA_DATOS / "maestros"
CARPETA_PENDIENTES = CARPETA_DATOS / "pendientes"
CARPETA_REPORTES = CARPETA_DATOS / "reportes"
RUTA_BD = CARPETA_DATOS / "distribuidora.db"

FORMATOS_FECHA = ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d")

COLUMNAS_VENTAS = ("nro_pedido", "fecha", "codigo_cliente", "codigo_producto", "cantidad")
CABECERA_RESUMEN = ("Indicador", "Cantidad")
CABECERA_INCIDENCIAS = ("Archivo", "Nro_Pedido", "Motivo")