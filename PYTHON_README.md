# Módulos de Python

| Archivo | Responsabilidad |
|---|---|
| `config.py` | Rutas y constantes |
| `database.py` | Conexión y creación de tablas |
| `load_maestros.py` | Carga inicial de clientes y stock |
| `extract.py` | Lee cada Excel y valida columnas |
| `transform.py` | Limpia y valida cada fila |
| `load.py` | Registra pedidos y descuenta stock en una transacción |
| `report.py` | Genera las hojas Resumen e Incidencias |
| `main.py` | Coordina el proceso y entrega el resultado a UiPath |

## Salida de `main.py`
```json
{
  "destinos": {"pedidos_vendedor1.xlsx": "procesados"},
  "reporte": "ruta/al/reporte.xlsx"
}
```
