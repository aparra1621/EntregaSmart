\# EntregaSmart



\## Proyecto final de Base de Datos II



EntregaSmart es un sistema de gestión y monitoreo de pedidos y entregas desarrollado para optimizar el seguimiento logístico, identificar retrasos, gestionar incidencias y analizar pérdidas económicas.



El proyecto integra una base de datos relacional, una API REST, una interfaz web, un proceso ETL automatizado y dashboards de inteligencia de negocios.



\## Funcionalidades principales



\- Gestión de clientes, productos, pedidos y entregas.

\- Gestión de repartidores e incidencias.

\- Semáforo inteligente de entregas.

\- Generación de alertas por retrasos.

\- Confirmación de entregas mediante códigos QR.

\- Análisis de pérdidas económicas.

\- Automatización del proceso ETL.

\- Visualización de indicadores mediante Power BI.

\- Pruebas funcionales y de rendimiento.



\## Tecnologías utilizadas



\- MariaDB: sistema gestor de base de datos.

\- HeidiSQL: administración y consultas SQL.

\- MySQL Workbench: edición de scripts SQL.

\- Python: lenguaje de programación.

\- FastAPI: desarrollo de la API REST.

\- SQLAlchemy: mapeo objeto-relacional (ORM).

\- Pandas: procesamiento y transformación de datos.

\- HTML, CSS y JavaScript: interfaz web.

\- Swagger UI: documentación interactiva de la API.

\- Power BI: inteligencia de negocios y visualización.

\- Postman: pruebas funcionales.

\- Apache JMeter: pruebas de rendimiento.

\- Draw.io: diseño del modelo entidad-relación.

\- Visual Studio Code: desarrollo del código fuente.

\- Programador de tareas de Windows: automatización del ETL.

\- Git y GitHub: gestión del código fuente.



\## Estructura del repositorio



| Carpeta | Contenido |

|---|---|

| API REST | Código fuente de la API, frontend y proceso ETL. |

| Base de datos SQL | Scripts de creación, configuración y pruebas de la base de datos. |

| Modelo entidad relacion | Diagrama entidad-relación editable e imagen PNG. |

| Power BI | Dashboards de inteligencia de negocios. |

| Pruebas JMeter | Planes de carga, resultados y reportes de rendimiento. |

| Pruebas Postman | Colección de solicitudes para probar la API REST. |



\## Instalación y ejecución



\### 1. Configuración de la base de datos



Instalar MariaDB e iniciar su servicio.



Ejecutar los scripts principales de la carpeta Base de datos SQL respetando sus dependencias:



1\. creacion\_base\_datos.sql

2\. creacion\_tablas.sql

3\. insercion\_datos.sql

4\. creacion\_vistas.sql

5\. procedimientos\_almacenados.sql

6\. creacion\_tablas\_etl.sql

7\. creacion\_usuario\_api.sql

8\. automatizacion\_alertas.sql



Antes de ejecutar creacion\_usuario\_api.sql, establecer una contraseña propia para el usuario api\_pedidos.



Los scripts de prueba y verificación se ejecutan posteriormente, según sea necesario.



\### 2. Configuración de la API REST



Abrir CMD dentro de la carpeta API REST.



Crear el entorno virtual:



```cmd

python -m venv venv

```



Activar el entorno virtual:



```cmd

venv\\Scripts\\activate.bat

```



Instalar las dependencias:



```cmd

python -m pip install -r requirements.txt

```



Crear el archivo de configuración local:



```cmd

copy .env.example .env

```



Editar el archivo .env y establecer la contraseña configurada en MariaDB.



\### 3. Ejecutar la API REST



```cmd

python -m uvicorn main:app

```



Mantener abierta la terminal mientras se utiliza el sistema.



\### 4. Acceso al sistema



\- Panel web: http://127.0.0.1:8000/panel

\- Documentación Swagger: http://127.0.0.1:8000/docs

\- API REST: http://127.0.0.1:8000/



\### 5. Proceso ETL



El proceso ETL se encuentra en la carpeta API REST/etl.



Permite extraer, transformar y cargar información para el análisis de indicadores logísticos y económicos.



Para ejecutarlo manualmente desde API REST, con el entorno virtual activado:



```cmd

python etl\\proceso\_etl.py

```



También se incluye el archivo ejecutar\_etl.bat para facilitar su ejecución.



La automatización puede configurarse mediante el Programador de tareas de Windows con un intervalo de cinco minutos, ajustando las rutas de ejecución al equipo donde se instale el proyecto.



\### 6. Dashboard de Power BI



Abrir el archivo:



EntregaSmart\_Dashboard\_ConexionDB.pbix



Instalar el controlador MariaDB ODBC 3.1 de 64 bits y configurar la conexión utilizando los siguientes parámetros:



\- Servidor: 127.0.0.1:3306

\- Base de datos: sistema\_pedidos\_entregas

\- Usuario: api\_pedidos

\- Contraseña: la configurada durante la instalación.



El dashboard utiliza DirectQuery y datos procesados mediante ETL. Si es necesario, actualizar las rutas de archivos CSV importados para que coincidan con la ubicación del proyecto.



La actualización automática de las páginas del dashboard está configurada en intervalos de 30 segundos en Power BI Desktop.



\### 7. Pruebas funcionales con Postman



Importar la colección JSON disponible en la carpeta Pruebas Postman.



Mantener la API REST en ejecución para realizar las solicitudes correspondientes.



\### 8. Pruebas de rendimiento con JMeter



Abrir los archivos JMX disponibles en la carpeta Pruebas JMeter.



Se incluyen pruebas de carga para:



\- 10 usuarios concurrentes.

\- 25 usuarios concurrentes.

\- 50 usuarios concurrentes.



Los resultados JTL y los reportes HTML se encuentran disponibles en el repositorio.



\## Seguridad



Las credenciales reales de conexión no deben almacenarse en el repositorio.



Se proporciona el archivo .env.example como plantilla para configurar las variables de entorno de cada instalación.



\## Finalidad académica



Proyecto desarrollado como parte de la asignatura Base de Datos II, con el propósito de aplicar conocimientos de bases de datos relacionales, desarrollo de servicios REST, integración de sistemas, automatización, inteligencia de negocios y pruebas de software.

