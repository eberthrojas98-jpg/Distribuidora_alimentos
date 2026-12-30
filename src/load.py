
class PedidoRechazado(Exception):
    """El pedido no cumple una regla de negocio."""


def existe(conexion, sql, valor):
    return conexion.execute(sql, (valor,)).fetchone() is not None


def guardar_pedido(conexion, pedido):
    id_pedido, fecha, cantidad, id_cliente, id_producto = pedido  # noqa: RUF059

    anterior = conexion.execute(
        "SELECT id_pedido, fecha, cantidad, id_cliente, id_producto "
        "FROM Pedidos WHERE id_pedido = ?",
        (id_pedido,),
    ).fetchone()
    if anterior == pedido:
        return "ya procesado"
    if anterior:
        raise PedidoRechazado("Número repetido con datos distintos")

    if not existe(conexion, "SELECT 1 FROM Clientes WHERE id_cliente = ?", id_cliente):
        raise PedidoRechazado("Cliente no registrado")
    if not existe(conexion, "SELECT 1 FROM Producto WHERE id_producto = ?", id_producto):
        raise PedidoRechazado("Producto no registrado")

    with conexion:  # descuento y registro: ambos o ninguno
        cursor = conexion.execute(
            "UPDATE Producto SET stock = stock - ? "
            "WHERE id_producto = ? AND stock >= ?",
            (cantidad, id_producto, cantidad),
        )
        if cursor.rowcount == 0:
            raise PedidoRechazado("Stock insuficiente")

        conexion.execute(
            "INSERT INTO Pedidos "
            "(id_pedido, fecha, cantidad, id_cliente, id_producto) "
            "VALUES (?, ?, ?, ?, ?)",
            pedido,
        )
    return "registrado"