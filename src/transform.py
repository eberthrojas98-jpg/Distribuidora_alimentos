from datetime import date, datetime

from config import FORMATOS_FECHA


def limpiar_codigo(valor, campo):
    codigo = str(valor or "").strip().upper()
    if not codigo:
        raise ValueError(f"Falta {campo}")
    return codigo

def limpiar_fecha(valor):
    if isinstance(valor, date):                 # incluye datetime
        return valor.strftime("%Y-%m-%d")
    for formato in FORMATOS_FECHA:
        try:
            fecha = datetime.strptime(str(valor).strip(), formato)
            return fecha.strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError(f"Fecha inválida: {valor}")

def limpiar_cantidad(valor):
    if not isinstance(valor, int) or valor <= 0:
        raise ValueError(f"Cantidad inválida: {valor}")
    return valor


def limpiar_ventas(registro):
    return (
        limpiar_codigo(registro["nro_pedido"], "el codigo del pedido"),
        limpiar_fecha(registro["fecha"]),
        limpiar_cantidad(registro["cantidad"]),
        limpiar_codigo(registro["codigo_cliente"], "el codigo del cliente"),
        limpiar_codigo(registro["codigo_producto"], "el codigo del producto"),
    )