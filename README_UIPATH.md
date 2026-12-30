# Documentación del flujo de automatización en UiPath

## Proyecto: Distribuidora de alimentos

## 1. Objetivo

Este documento explica cómo se construyó el flujo de automatización en
UiPath para gestionar los archivos Excel de una distribuidora de
alimentos.

La automatización coordina el ingreso de archivos, el procesamiento
mediante un script externo de Python, la organización de los archivos
resultantes y el envío del reporte generado por correo electrónico.

El proyecto de UiPath no se incluye en este repositorio. La
documentación permite conocer su estructura y funcionamiento sin exponer
archivos de configuración ni rutas locales del entorno de desarrollo.

## 2. Arquitectura general

El flujo se implementó en un único archivo de UiPath: `Main.xaml`.
Dentro de este archivo se organizaron tres secuencias, que comparten las
variables cuyo ámbito es `Main`.

``` text
Main.xaml
│
├── 01_Recepcion
│   └── Busca archivos Excel en la carpeta de entrada
│       y los traslada a la carpeta de pendientes.
│
├── 02_Procesamiento
│   └── Ejecuta el script de Python, captura su resultado,
│       interpreta el JSON y organiza los archivos.
│
└── 03_Notificacion
    └── Envía por Gmail SMTP el reporte Excel generado.
```

### Responsabilidad de cada secuencia

  -----------------------------------------------------------------------
  Secuencia                           Responsabilidad
  ----------------------------------- -----------------------------------
  `01_Recepcion`                      Detectar archivos `.xlsx` y
                                      trasladarlos a la carpeta de
                                      pendientes.

  `02_Procesamiento`                  Ejecutar Python, recuperar la
                                      salida del proceso, interpretar el
                                      JSON y clasificar los archivos.

  `03_Notificacion`                   Enviar el reporte Excel generado
                                      por Python como adjunto mediante
                                      Gmail SMTP.
  -----------------------------------------------------------------------

Las secuencias están dentro de `Main.xaml`; por ello, no fue necesario
utilizar **Invocar flujo de trabajo** ni configurar argumentos de
entrada o salida para compartir datos entre ellas.

## 3. Estructura de carpetas

La automatización trabaja con una carpeta raíz de datos independiente de
la ubicación del proyecto de UiPath.

Una estructura de referencia para los directorios gestionados es:

``` text
Distribuidora_alimentos/
│
├── data/
│   ├── entrada/
│   ├── pendientes/
│   ├── procesados/
│   └── erroneos/
│
└── ... (script y archivos propios del procesamiento Python)
```

-   `entrada`: recibe los archivos Excel que deben procesarse.
-   `pendientes`: almacena los archivos detectados y preparados para el
    procesamiento.
-   `procesados`: destino de los archivos que completan correctamente el
    flujo.
-   `erroneos`: destino de los archivos que deben separarse por algún
    resultado o incidencia del procesamiento.

Los nombres anteriores describen la organización funcional de las
carpetas. Las rutas físicas se configuran en el entorno local y no se
publican en este documento.

### Separación entre UiPath y Python

El archivo `Main.xaml` pertenece al proyecto de UiPath, mientras que el
script de Python se encuentra en una ubicación independiente. Por tanto,
la ruta del script no debe suponerse relativa a la carpeta donde está
guardado `Main.xaml`.

La variable `in_RutaRaiz` representa la raíz de datos del proyecto de la
distribuidora. No representa necesariamente la carpeta de instalación de
UiPath ni la carpeta del proyecto de Studio.

## 4. Desarrollo del flujo paso a paso

## 4.1. Secuencia `01_Recepcion`

**Objetivo:** identificar los archivos Excel disponibles en la carpeta
de entrada y trasladarlos a la carpeta de pendientes.

### Paso 1. Definir las rutas de trabajo

La secuencia utiliza las variables `rutaEntrada` y `rutaPendientes` para
identificar los directorios de origen y destino.

Estas rutas se obtienen a partir de la configuración del proyecto y de
la carpeta raíz definida en `in_RutaRaiz`.

### Paso 2. Obtener los archivos Excel

Se utiliza una actividad **Asignar** para recuperar los archivos `.xlsx`
presentes en la carpeta de entrada:

``` vb
archivosEncontrados = Directory.GetFiles(rutaEntrada, "*.xlsx")
```

El resultado es un arreglo de cadenas (`String[]`) con las rutas
completas de los archivos encontrados.

El patrón `*.xlsx` limita la búsqueda a archivos de Excel con esa
extensión.

### Paso 3. Recorrer los archivos encontrados

Se utiliza una actividad **Para cada** para recorrer
`archivosEncontrados`.

-   Tipo de elemento: `String`.
-   Elemento actual: la ruta completa de un archivo.

En cada iteración se procesa un archivo de manera individual.

### Paso 4. Obtener el nombre del archivo

Dentro del recorrido, una actividad **Asignar** obtiene el nombre del
archivo a partir de su ruta:

``` vb
nombreArchivo = Path.GetFileName(itemArchivo)
```

De esta forma se separa el nombre del archivo de su ruta de origen.

### Paso 5. Trasladar el archivo a pendientes

Se utiliza la actividad **Mover archivo** para trasladar el archivo
desde la carpeta de entrada hasta la carpeta de pendientes.

La ruta de destino se construye combinando el directorio de pendientes
con el nombre del archivo:

``` vb
Path.Combine(rutaPendientes, nombreArchivo)
```

Al finalizar esta secuencia, los archivos Excel detectados dejan la
carpeta de entrada y quedan disponibles en `pendientes` para la
siguiente etapa.

**Resultado de la secuencia:** archivos `.xlsx` identificados y
trasladados a la carpeta de pendientes.

## 4.2. Secuencia `02_Procesamiento`

**Objetivo:** ejecutar el procesamiento desarrollado en Python,
recuperar la información devuelta por el script y organizar los archivos
según el resultado.

Esta secuencia conecta UiPath con el programa Python. UiPath se encarga
de coordinar la ejecución y gestionar el resultado; Python realiza la
lógica de procesamiento y genera el reporte Excel.

### Paso 1. Preparar la ejecución de Python

Se utilizan las variables de configuración para identificar:

-   El intérprete de Python (`rutaPython`).
-   La ubicación del script que debe ejecutarse.
-   La carpeta de trabajo y los archivos pendientes.

El script se encuentra fuera de la carpeta del proyecto de UiPath. Por
ello, su ubicación debe configurarse explícitamente en el entorno donde
se ejecute la automatización.

### Paso 2. Ejecutar el script

UiPath inicia el proceso de Python y espera el resultado de la
ejecución.

La integración recupera tres datos del proceso:

  Variable         Tipo       Uso
  ---------------- ---------- ---------------------------------------
  `codigoSalida`   `Int32`    Código de finalización del proceso.
  `salida`         `String`   Salida estándar producida por Python.
  `errores`        `String`   Salida de error del proceso.

Estos valores permiten a UiPath conocer cómo terminó la ejecución y
acceder al contenido devuelto por el script.

### Paso 3. Interpretar la respuesta JSON

Python devuelve información estructurada en formato JSON. UiPath
convierte esa respuesta en un objeto `JToken`, almacenado en la variable
`resultado`.

La deserialización permite acceder a las propiedades del JSON desde las
actividades y expresiones de UiPath.

Entre los datos recuperados se encuentra la ruta del reporte generado.

### Paso 4. Recuperar la ruta del reporte

Se asigna la ruta del reporte devuelta por Python a una variable
compartida:

``` vb
in_RutaReporte = resultado("reporte").ToString
```

`in_RutaReporte` almacena la ubicación del Excel que posteriormente se
adjuntará al correo.

Esta variable tiene ámbito `Main`, por lo que puede utilizarse
directamente desde `03_Notificacion`, sin transferirla mediante
argumentos entre archivos XAML.

### Paso 5. Organizar los archivos

Después del procesamiento, UiPath utiliza la información devuelta por
Python para gestionar la clasificación y el traslado de los archivos a
sus directorios correspondientes.

La estructura contempla los directorios `procesados` y `erroneos`,
destinados a separar los archivos según el resultado del procesamiento.

**Resultado de la secuencia:** proceso Python ejecutado, respuesta JSON
interpretada, ruta del reporte recuperada y archivos organizados según
el resultado.

> Nota de alcance: la lógica interna de validación y generación del
> Excel pertenece al script Python. Este documento se centra en la
> orquestación realizada desde UiPath y no atribuye a UiPath reglas de
> negocio que se ejecutan en Python.

## 4.3. Secuencia `03_Notificacion`

**Objetivo:** enviar por correo electrónico el reporte Excel generado
durante el procesamiento.

### Paso 1. Recuperar la ruta del reporte

La secuencia utiliza `in_RutaReporte`, variable compartida en el ámbito
`Main`.

Esta variable contiene la ruta que Python devolvió en el JSON y que
UiPath recuperó durante `02_Procesamiento`.

### Paso 2. Definir el destinatario

Se utiliza la variable `inCorreoDestino` para indicar la dirección de
correo electrónico a la que se enviará la notificación.

El destinatario debe configurarse para cada entorno. No se debe publicar
una dirección personal como configuración predeterminada del
repositorio.

### Paso 3. Enviar el correo mediante Gmail SMTP

La secuencia utiliza el envío por SMTP de Gmail para remitir el reporte
generado.

El archivo indicado por `in_RutaReporte` se incorpora como adjunto del
mensaje.

Las credenciales de Gmail deben mantenerse fuera del código y del
repositorio. En particular, no se debe incluir una contraseña de
aplicación ni otros secretos en archivos versionados.

**Resultado de la secuencia:** el reporte Excel generado por Python se
envía al destinatario configurado.

## 5. Comunicación entre las secuencias

La comunicación se realiza mediante variables compartidas dentro del
ámbito `Main`.

El caso más importante es el de `in_RutaReporte`:

``` text
02_Procesamiento
       │
       │ Python genera el reporte
       │ y devuelve su ruta en JSON
       ▼
UiPath deserializa la respuesta
       │
       ▼
resultado("reporte").ToString
       │
       ▼
in_RutaReporte
       │
       │ Variable con ámbito Main
       ▼
03_Notificacion
       │
       ▼
Adjunta y envía el reporte por Gmail SMTP
```

Este diseño evita crear flujos XAML independientes únicamente para
compartir información. Las tres secuencias permanecen dentro de
`Main.xaml` y utilizan las variables disponibles en ese ámbito.

## 6. Inventario de variables

El siguiente inventario resume las variables identificadas en el flujo:

  -----------------------------------------------------------------------
  Variable                Tipo                    Responsabilidad
  ----------------------- ----------------------- -----------------------
  `codigoSalida`          `Int32`                 Almacenar el código de
                                                  salida del proceso
                                                  Python.

  `errores`               `String`                Capturar la salida de
                                                  error de Python.

  `salida`                `String`                Capturar la salida
                                                  estándar de Python,
                                                  incluida la respuesta
                                                  que UiPath debe
                                                  interpretar.

  `rutaPython`            `String`                Indicar la ruta del
                                                  intérprete de Python.

  `rutaPendientes`        `String`                Identificar el
                                                  directorio de archivos
                                                  pendientes.

  `nombreArchivo`         `String`                Almacenar el nombre del
                                                  archivo que se está
                                                  gestionando.

  `rutaEntrada`           `String`                Identificar el
                                                  directorio de entrada.

  `archivosEncontrados`   `String[]`              Almacenar las rutas de
                                                  los archivos `.xlsx`
                                                  detectados.

  `itemArchivo`           `String`                Representar el archivo
                                                  actual durante el
                                                  recorrido.

  `in_RutaRaiz`           `String`                Identificar la carpeta
                                                  raíz de datos del
                                                  proyecto.

  `resultado`             `JToken`                Almacenar la respuesta
                                                  JSON deserializada.

  `in_RutaReporte`        `String`                Compartir la ruta del
                                                  reporte Excel con la
                                                  secuencia de
                                                  notificación.

  `inCorreoDestino`       `String`                Indicar el destinatario
                                                  del correo.
  -----------------------------------------------------------------------

Todas estas variables se definieron con ámbito `Main`, de acuerdo con la
estructura del flujo.

## 7. Manejo de rutas y configuración

Para facilitar la ejecución en otros equipos, las rutas locales deben
tratarse como configuración del entorno y no como valores universales
del proyecto.

Recomendaciones:

1.  Definir una carpeta raíz de datos mediante `in_RutaRaiz`.
2.  Construir las rutas de las carpetas de trabajo a partir de esa raíz.
3.  Configurar explícitamente la ubicación del intérprete y del script
    Python.
4.  No asumir que el script Python está dentro de la carpeta de
    `Main.xaml`.
5.  No publicar rutas absolutas que contengan nombres de usuario o
    directorios personales.
6.  No incluir credenciales SMTP ni contraseñas de aplicación en el
    repositorio.

La documentación omite deliberadamente las rutas absolutas utilizadas
durante el desarrollo.

## 8. Tecnologías utilizadas

-   **UiPath Studio:** orquestación del flujo, gestión de archivos y
    coordinación de las etapas.
-   **Python:** procesamiento de los archivos y generación del reporte
    Excel.
-   **JSON:** intercambio de resultados entre Python y UiPath.
-   **Newtonsoft.Json / JToken:** lectura de la respuesta JSON desde
    UiPath.
-   **Gmail SMTP:** envío del reporte generado por correo electrónico.

## 9. Decisiones de diseño

-   **Un único flujo principal:** las tres secuencias se encuentran en
    `Main.xaml`.
-   **Separación por responsabilidades:** recepción, procesamiento y
    notificación se implementan en secuencias distintas.
-   **Python como motor de procesamiento:** UiPath coordina la ejecución
    sin duplicar la lógica implementada en Python.
-   **Variables compartidas:** el ámbito `Main` permite intercambiar
    datos entre secuencias sin argumentos adicionales.
-   **Respuesta estructurada:** JSON permite que Python devuelva
    información que UiPath puede interpretar.
-   **Separación de configuración:** las rutas y credenciales deben
    adaptarse al entorno de ejecución y no quedar expuestas en el
    repositorio.

## 10. Alcance de esta documentación

Este documento describe la estructura y el funcionamiento del flujo de
UiPath sin distribuir el archivo `Main.xaml`.

La secuencia `01_Recepcion` se documenta con las operaciones y
expresiones identificadas durante su implementación. En
`02_Procesamiento` y `03_Notificacion` se describe la integración y el
comportamiento confirmados del flujo; no se inventa un inventario de
actividades internas que no haya sido verificado.

Para reproducir la automatización en otro equipo también se requiere
disponer del script Python, configurar las rutas del entorno, instalar
las dependencias necesarias y proporcionar las credenciales de correo de
forma segura.
