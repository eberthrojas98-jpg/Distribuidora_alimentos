
import json
from collections import Counter
from contextlib import closing

from config import CARPETA_PENDIENTES
from database import conectar
from extract import ArchivoInvalido, leer_ventas
from load import PedidoRechazado, guardar_pedido
from report import generar_reporte
from transform import limpiar_ventas


def procesar_archivo(conexion, ruta, conteo, incidencias):
    for registro in leer_ventas(ruta):
        try:
            pedido = limpiar_ventas(registro)
            estado = guardar_pedido(conexion, pedido)
            conteo[estado] += 1
        except (ValueError, PedidoRechazado) as error:
            conteo["rechazado"] += 1
            incidencias.append(
                (ruta.name, registro.get("nro_pedido"), str(error))
            )


def main():
    destinos, conteo, incidencias = {}, Counter(), []

    with closing(conectar()) as conexion:
        for ruta in sorted(CARPETA_PENDIENTES.glob("*.xlsx")):
            try:
                procesar_archivo(conexion, ruta, conteo, incidencias)
                destinos[ruta.name] = "procesados"
            except ArchivoInvalido as error:
                destinos[ruta.name] = "erroneos"
                incidencias.append((ruta.name, None, str(error)))

    # Generar el reporte
    ruta_reporte = generar_reporte(destinos, conteo, incidencias)

    # Resultado para UiPath
    resultado = {
        "destinos": destinos,
        "reporte": str(ruta_reporte)
    }

    print(json.dumps(resultado, ensure_ascii=False))

if __name__ == "__main__":
    main()