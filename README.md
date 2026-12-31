# Automatización de pedidos: Distribuidora Andina

Proyecto de práctica con una empresa y datos ficticios.

## Problema
Los vendedores envían pedidos en archivos Excel. Revisarlos a mano toma tiempo y puede duplicar pedidos o aprobar productos sin stock.

## Solución
UiPath organiza los archivos y coordina el proceso; Python valida los pedidos, actualiza SQLite y genera un reporte en Excel, que se envía por correo.

```mermaid
flowchart LR
    A[Carpeta de entrada] --> B[UiPath: pendientes]
    B --> C[Python]
    C <--> D[(SQLite)]
    C --> E[Reporte Excel]
    C --> F[UiPath: procesados / erroneos]
    E --> G[Correo]
```

## Tecnologías
UiPath (VB.NET), Python, openpyxl, SQLite y Gmail SMTP.

## Estructura
```text
├── src/       Código Python
├── uipath/    Proyecto de UiPath
├── ventas/    Insumos de ejemplos para ejecutar el proyecto
└── data/      maestros, pendientes, procesados, erroneos, reportes
```

## Reglas de negocio
- Se rechazan clientes o productos no registrados, cantidades inválidas y pedidos sin stock suficiente.
- Un número de pedido no se registra dos veces.
- Un archivo dañado o sin las columnas requeridas va a `erroneos`; los demás se siguen procesando.

## Instalación y ejecución
Requisitos: Windows, Python 3 y UiPath Studio.

```powershell
pip install -r requirements.txt
python src/database.py
python src/load_maestros.py
```

Después, abre el flujo de uipath (su desarrollo esta explicado aqui [README_UIPATH](README_UIPATH.md)) y ejecutalo.

## Limitaciones
- Pensado para una sola ejecución a la vez.
- Al reprocesar pedidos ya registrados, el reporte los marca como ya procesados.
## Demostración

https://github.com/user-attachments/assets/5600be92-44cf-4fa1-9ac2-ab21a3fac250

