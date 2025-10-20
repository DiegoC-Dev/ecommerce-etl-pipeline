# Prueba Técnica: Pipeline ETL de E-commerce (Local y Nube)

Este proyecto contiene la solución a la prueba técnica para el rol de Data Engineer, Se ha construido un pipeline ETL modular que extrae datos de una API de e-commerce, los transforma para resolver problemas de calidad de datos y permite la carga en dos entornos de destino: un Data Warehouse local en PostgreSQL y una instancia gestionada en **AWS RDS**.

## 🚀 Stack Tecnológico

*   **Entorno de Ejecución:** Ubuntu 22.04 LTS (ejecutado en VirtualBox)
*   **Lenguaje de Programación:** Python 3.8
*   **Librerías Principales:** Definidas en `requirements.txt`. Incluyen `pandas`, `requests` y `SQLAlchemy`.
*   **Base de Datos:** PostgreSQL (para despliegue local y en AWS RDS)
*   **Nube:** Amazon Web Services (AWS) - Relational Database Service (RDS)

## 🏛️ Arquitectura del Pipeline

El pipeline está diseñado con scripts modulares para garantizar la atomicidad y la facilidad de mantenimiento. El flujo de datos sigue un patrón ETL clásico, con un paso de validación explícito y la capacidad de cargar los datos tanto en un entorno local como en la nube.

```mermaid
graph TD
    A[<font size=5>🌐<br>API Externa] -->|1. extract.py| B(<b>raw_data/</b><br>📄 JSONs);
    B -->|2. transform.py| C(<b>processed_data/</b><br>📄 CSVs Limpios);
    C -->|3. check_duplicates.py| D{<font size=5>✔️<br><b>Quality Gate</b>};
    D -->|4a. load_local.py| E[<font size=5>💻<br>PostgreSQL Local];
    D -->|4b. load_cloud.py| F[<font size=5>☁️<br>AWS RDS];
```
*Si el visor de Markdown no es compatible con diagramas `mermaid`, la siguiente versión en texto plano representa el mismo flujo:*
```
[ API Externa ] ==> (1. Extract) ==> [ raw_data/ ] ==> (2. Transform) ==> [ processed_data/ ] ==> (3. Check Quality) --+--> (4a. Load Local) ==> [ PostgreSQL Local ]
                                                                                                                       |
                                                                                                                       +--> (4b. Load Cloud) ==> [ AWS RDS ]
```

1.  **Extract (`extract.py`):** Se conecta a la API REST, se autentica con una API Key y extrae los datasets de productos y compras, los resultados se guardan como archivos JSON en la carpeta `raw_data/`.

2.  **Transform (`transform.py`):** Orquesta la limpieza y estructuración de los datos, su principal característica es el **manejo avanzado de calidad de datos**, durante el análisis inicial, se detectó un problema crítico en la fuente: IDs de producto duplicados que apuntaban a productos completamente distintos. Para **preservar toda la información y garantizar la integridad referencial** en el Data Warehouse, se implementó una estrategia de **reasignación de IDs**: se genera una nueva secuencia única para cada producto y se crea un mapa de traducción para actualizar las referencias en los datos de compras, finalmente, genera archivos CSV limpios en `processed_data/`.

3.  **Check Quality (`check_duplicates.py`):** Este script opcional actúa como una **puerta de control de calidad (Quality Gate)**. Lee el archivo `products.csv` procesado y valida que la columna `id` no contenga duplicados, confirmando mediante programación el éxito de la estrategia de reasignación implementada en el paso anterior.

4.  **Load:** Se han desarrollado dos scripts de carga para distintos entornos:
    *   **`load_local.py`**: Carga los datos en una instancia local de PostgreSQL.
    *   **`load_cloud.py`**: Script robusto y transaccional que primero limpia las tablas de destino (`DELETE FROM...`) y luego carga los datos en la instancia de AWS RDS, garantizando una carga atómica y segura.

---

## ⚙️ Instrucciones de Ejecución

Sigue estos pasos para configurar el entorno y ejecutar el pipeline completo.

### 1. Configuración del Entorno

```bash
# 1. Clona o descomprime el proyecto en tu máquina local
cd ecommerce_etl_pipeline

# 2. Crea un entorno virtual
# Se recomienda crearlo fuera de la carpeta del proyecto si es compartida
python3 -m venv /ruta/a/tu/venv

# 3. Activa el entorno virtual
source /ruta/a/tu/venv/bin/activate

# 4. Instala las dependencias desde el archivo de requerimientos
pip install -r requirements.txt
```

### 2. Configuración del Pipeline

Antes de la ejecución, es necesario configurar las variables de conexión.

*   **`extract.py`**: La variable `API_KEY` debe ser inicializada con la clave de la API proporcionada.

*   **`load_local.py`**: Las constantes de conexión (`DB_USER`, `DB_PASSWORD`, etc.) deben ajustarse para que coincidan con las credenciales de la instancia de PostgreSQL **local**.

*   **`load_cloud.py`**: Las constantes de conexión (`DB_USER`, `DB_PASSWORD`, `DB_HOST`, etc.) deben ajustarse para que coincidan con las credenciales y el **endpoint** de la instancia de **AWS RDS**.

### 3. Ejecución del Pipeline

Los pasos de extracción y transformación son comunes para ambos entornos.

```bash
# (Asegúrate de que el entorno virtual esté activado)

# PASOS COMUNES:
# 1. Extraer los datos de la API
python3 extract.py

# 2. Transformar los datos crudos y limpiar duplicados
python3 transform.py

# 3. (Opcional pero recomendado): Verificar la calidad de los datos
# Este script confirma que la transformación ha resuelto el problema de IDs duplicados.
python3 check_duplicates.py
```
A continuación, elige una de las dos opciones de carga:

---
#### **Opción A: Ejecución en Entorno Local**

```bash
# 4. Crear/Resetear el esquema en la base de datos LOCAL
# Te pedirá la contraseña de tu usuario local de PostgreSQL
psql -U tu_usuario_local -d tu_db_local -f schema.sql

# 5. Cargar los datos en la base de datos LOCAL
python3 load_local.py
```
---
#### **Opción B: Ejecución en Entorno de Nube (AWS RDS)**

```bash
# 4. Crear/Resetear el esquema en la base de datos de la NUBE
# Te pedirá la contraseña de tu usuario de AWS RDS
# Reemplaza [TU_ENDPOINT_RDS] con la URL de tu base de datos
psql -h [TU_ENDPOINT_RDS] -U tu_usuario_rds -d tu_db_rds -f schema.sql

# 5. Cargar los datos en la base de datos de la NUBE
python3 load_cloud.py
```
*(Nota: El script `load_cloud.py` es autolimpiable, por lo que el paso de `psql` para la nube es opcional en ejecuciones posteriores, pero recomendado para la inicialización).*

---

## 📄 Script de Creación de Esquema (DDL)

El archivo `schema.sql` contiene las sentencias DDL para inicializar el Data Warehouse en cualquier entorno PostgreSQL.

---

## ✅ Verificación y Evidencia de Ejecución

El pipeline ha sido ejecutado y validado con éxito tanto en el entorno local como en el de la nube. La siguiente evidencia demuestra la correcta implementación y el resultado final.

### 1. Provisión de Infraestructura en la Nube

Se ha creado una instancia de base de datos PostgreSQL utilizando el servicio **AWS Relational Database Service (RDS)**, configurada dentro de la capa gratuita. La siguiente imagen muestra la instancia en estado "Disponible" desde la consola de AWS.

![Instancia de AWS RDS](screenshots/Base de datos en AWS.png)

### 2. Ejecución del Pipeline ETL

La siguiente imagen muestra la ejecución secuencial y exitosa de los scripts `extract.py`, `transform.py`, y `load_cloud.py`, culminando con la carga de todos los registros en la base de datos de AWS.

![Ejecución del Pipeline](screenshots/Pipeline en la nube.png)

### 3. Verificación de Datos en el Data Warehouse

Finalmente, se realizó una conexión directa a la base de datos en AWS RDS para verificar la integridad y coherencia de los datos. La siguiente consulta `JOIN` confirma que las relaciones entre las tablas son correctas y los datos están listos para el análisis.

![Verificación de Datos en AWS RDS](screenshots/Verificacion de datos en AWS.png)

*Por motivos de seguridad y siguiendo las mejores prácticas de la industria, no se proporcionan credenciales de acceso directo a la instancia de la base de datos.*````
