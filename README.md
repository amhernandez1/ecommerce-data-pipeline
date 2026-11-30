# E-commerce Data Pipeline

**Pipeline ETL reproducible para el procesamiento, validación y análisis de datos de comercio electrónico.**

![Python](https://img.shields.io/badge/Python-3.14.3-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-3.1.1-150458?logo=pandas&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)
![Tests](https://img.shields.io/badge/Pruebas_locales-6%2F6-success)

**Autor:** Anyelo Manuel Hernandez Gonzalez · Estudiante de Ingeniería de Software
**Versión:** 1.0 · Noviembre de 2026 · Medellín, Colombia

## Descripción

El comercio electrónico genera información de clientes, pedidos, productos y pagos que suele estar distribuida en distintas fuentes. Este proyecto personal automatiza la extracción, transformación y carga de cinco archivos CSV del dataset público de Olist en una base de datos relacional PostgreSQL, con controles de calidad que facilitan su análisis mediante SQL.

El proyecto fue desarrollado de forma incremental como ejercicio práctico de ingeniería de datos e ingeniería de software.

## Resultados principales

| Indicador | Resultado observado |
| --- | ---: |
| Datasets integrados | 5 |
| Registros cargados y verificados por conteo | 448.369 |
| Claves foráneas | 4 |
| Claves primarias compuestas | 2 |
| Tiempo de carga inicial completa | 14,84 s |
| Tiempo de reejecución | 8,03 s |
| Nuevas inserciones al repetir la carga | 0 |
| Pruebas automatizadas aprobadas | 6/6 |
| Consultas empresariales ejecutadas | 6/6 |

## Arquitectura

```mermaid
flowchart TD
    A[5 archivos CSV de Olist] --> B[extract.py: lectura]
    B --> C[transform.py: conversión y controles de calidad]
    C --> D{Validaciones correctas}
    D -->|Sí| E[load.py: inserción parametrizada]
    D -->|No| F[Informar error y detener]
    E -->|Éxito| G[(PostgreSQL: 5 tablas)]
    E -->|Error de inserción| H[Rollback de la transacción actual]
    H --> F
    G --> I[Resumen de ejecución]
    G --> J[analytics.sql: consultas empresariales]
```

`main.py` coordina las fases ETL, mide los tiempos e informa el estado final. `analytics.sql` se ejecuta por separado. Cada tabla tiene una transacción independiente; la carga de todo el pipeline no constituye una única transacción global.

### Características técnicas

- Extracción centralizada mediante Pandas y rutas basadas en `pathlib`.
- Perfilamiento de nulos, duplicados, cardinalidad, fechas y distribuciones numéricas.
- Validación de claves primarias simples y compuestas, integridad referencial, formatos, rangos y categorías.
- Conservación de ceros iniciales en códigos postales y precisión monetaria mediante `Decimal` y `NUMERIC(10,2)`.
- Carga parametrizada con Psycopg, selección explícita de columnas y manejo de `commit`, `rollback` y cierre de conexiones.
- Prevención de duplicados mediante `ON CONFLICT DO NOTHING`.
- Credenciales mediante variables de entorno; modularización y reutilización de funciones (DRY).

## Modelo relacional y datasets

Fuente: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), publicado en Kaggle. Se utilizan cinco archivos de la colección; los CSV originales no se incluyen en el repositorio. Consulta las condiciones de uso del dataset en su página de origen.

| Tabla | Filas | Clave primaria |
| --- | ---: | --- |
| `customers` | 99.441 | `customer_id` |
| `orders` | 99.441 | `order_id` |
| `products` | 32.951 | `product_id` |
| `order_items` | 112.650 | `order_id`, `order_item_id` |
| `order_payments` | 103.886 | `order_id`, `payment_sequential` |
| **Total** | **448.369** | |

```mermaid
erDiagram
    CUSTOMERS ||--o| ORDERS : asociado
    ORDERS ||--o{ ORDER_ITEMS : contiene
    PRODUCTS ||--o{ ORDER_ITEMS : identifica
    ORDERS ||--o{ ORDER_PAYMENTS : registra
```

La relación Customers–Orders responde al modelo de Olist: `customer_id` identifica al cliente asociado a un pedido, mientras que `customer_unique_id` permite reconocer compradores recurrentes. `seller_id` se conserva sin clave foránea, ya que la tabla de vendedores no forma parte del alcance.

### Decisiones de calidad

No se eliminaron filas ni se imputaron valores sin evidencia suficiente. Se preservan los nulos permitidos por el esquema y se documentan las anomalías observadas: ocho pedidos entregados sin fecha real de entrega, seis pedidos cancelados con fecha de entrega, 610 productos con datos descriptivos ausentes, nueve pagos de valor cero y dos pagos con cero cuotas, entre otras. Los valores monetarios se leen como texto y se convierten a `Decimal` antes de cargar.

## Estructura del repositorio

```text
Ecommerce-data-pipeline/
├── data/
│   └── raw/                  # CSV descargados localmente
├── src/
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   └── main.py
├── sql/
│   ├── schema.sql
│   ├── test_setup.sql
│   └── analytics.sql
├── test/
│   ├── test_transform.py
│   └── test_rollback.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Instalación y ejecución

### 1. Requisitos previos

- Python 3.14.3 (versión utilizada en el desarrollo).
- PostgreSQL 17 en ejecución, con un usuario que pueda crear las tablas en su base de datos.
- Git y acceso a los cinco CSV de Olist.
- `psql` disponible en el PATH o pgAdmin para ejecutar el esquema SQL.

Las instrucciones siguientes corresponden a macOS/Linux con una terminal compatible con Bash o Zsh. Las versiones exactas se registraron con `pip freeze`; no se ha verificado aún su instalación en un entorno limpio ni en otros sistemas operativos.

### 2. Obtener el proyecto y preparar Python

Clona este repositorio utilizando la URL que aparece en el botón **Code** de GitHub y entra en su carpeta. Desde la raíz:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 3. Obtener los datos

Descarga los CSV desde la [página de Olist en Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Descomprime los archivos y crea la carpeta de datos:

```bash
mkdir -p data/raw
```

Coloca allí estos cinco archivos sin cambiar sus nombres:

```text
olist_customers_dataset.csv
olist_orders_dataset.csv
olist_products_dataset.csv
olist_order_items_dataset.csv
olist_order_payments_dataset.csv
```

### 4. Configurar las credenciales

```bash
cp .env.example .env
```

Edita `.env` con tu usuario y contraseña de PostgreSQL:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=ecommerce
DB_USER=your_username
DB_PASSWORD=your_password
```

No publiques `.env` ni incluyas credenciales reales en el código. La plantilla `.env.example` sí debe estar disponible en el repositorio.

### 5. Crear la base de datos y las tablas

Crea una base vacía llamada `ecommerce` desde pgAdmin o ejecuta, sustituyendo `your_username` por tu usuario:

```bash
psql -h localhost -p 5432 -U your_username -d postgres -c 'CREATE DATABASE ecommerce;'
psql -h localhost -p 5432 -U your_username -d ecommerce -v ON_ERROR_STOP=1 -f sql/schema.sql
```

El usuario debe disponer de permisos para crear la base de datos o un administrador debe crearla y asignarle los permisos necesarios. Si utilizas pgAdmin, abre Query Tool conectado a `ecommerce` y ejecuta el contenido de `sql/schema.sql`. El esquema está previsto para una base vacía; no debe volver a ejecutarse sobre tablas ya existentes.

### 6. Ejecutar el pipeline

```bash
python src/main.py
```

La primera ejecución sobre una base vacía inserta las filas. Una segunda ejecución con los mismos archivos no inserta registros adicionales. El proceso muestra los conteos, tiempos y estado final.

Para explorar las fuentes sin realizar cargas:

```bash
python src/extract.py all
```

También se puede sustituir `all` por `customers`, `orders`, `products`, `order_items` u `order_payments`.

## Pruebas

### Pruebas unitarias

No requieren una base de datos y utilizan datos sintéticos:

```bash
PYTHONPATH=src python -m unittest discover -s test -p 'test_transform.py' -v
```

Se comprueban cinco casos de Order Payments: pago válido, duplicados de clave compuesta, referencia inexistente, importe negativo y precisión monetaria inválida.

### Prueba de integración (rollback)

Crea una base independiente llamada `ecommerce_test`, utilizando el mismo usuario de conexión. Ejecuta únicamente en esa base `sql/test_setup.sql` para crear la tabla auxiliar vacía `etl_rollback_test`.

```bash
psql -h localhost -p 5432 -U your_username -d postgres -c 'CREATE DATABASE ecommerce_test;'
psql -h localhost -p 5432 -U your_username -d ecommerce_test -v ON_ERROR_STOP=1 -f sql/test_setup.sql
DB_NAME=ecommerce_test PYTHONPATH=src python -m unittest discover -s test -v
```

Si la base de pruebas ya existe, no es necesario volver a crearla. El test verifica el nombre de la base y que la tabla auxiliar esté vacía antes de intentar la inserción. La violación de `CHECK` se provoca intencionalmente; el resultado esperado tras el rollback es cero filas. Nunca se debe ejecutar la prueba de integración contra la base principal.

Resultado local observado: **6 pruebas aprobadas en 0,078 s**. Estas pruebas cubren escenarios seleccionados y no constituyen cobertura exhaustiva.

## Rendimiento y reproducibilidad

Las mediciones se obtuvieron en un MacBook Air M4 con 16 GB de RAM, PostgreSQL 17 local y Python 3.14.3. Se creó una base vacía con el esquema SQL, se insertaron las 448.369 filas y se verificaron los conteos en PostgreSQL. Después se repitió el pipeline con los mismos datos.

| Fase | Carga inicial | Reejecución |
| --- | ---: | ---: |
| Extract | 0,41 s | 0,42 s |
| Transform | 0,59 s | 0,60 s |
| Load | 13,84 s | 7,01 s |
| **Total** | **14,84 s** | **8,03 s** |

Son mediciones individuales, no un benchmark estadístico ni una garantía de rendimiento en otros equipos. La igualdad de conteos tampoco demuestra por sí sola la igualdad de todos los valores de origen y destino.

## Análisis empresarial

El archivo `sql/analytics.sql` contiene seis consultas que pueden ejecutarse mediante pgAdmin contra `ecommerce`, una vez completada la carga.

| Análisis | Hallazgo principal |
| --- | --- |
| Estados de pedidos | 96.478 de 99.441 pedidos marcados como entregados (97,02 %). |
| Métodos de pago | La tarjeta de crédito concentra el mayor valor de pagos registrados en pedidos entregados. |
| Evolución mensual | Noviembre de 2017 presenta el mayor valor mensual observado. |
| Categorías de productos | Belleza y salud lidera por valor de artículos; volumen y valor no son equivalentes. |
| Distribución geográfica | São Paulo concentra la mayor cantidad de compradores únicos por estado. |
| Cumplimiento logístico | 96.470 pedidos entregados con fecha real evaluados; 93,23 % a tiempo. |

Los importes corresponden a reales brasileños (BRL) y no representan necesariamente ganancias o ingresos netos. La evolución mensual se agrupa por fecha de compra, no por fecha de pago. El análisis de categorías excluye categorías desconocidas y el de puntualidad excluye ocho pedidos entregados sin fecha real.

## Limitaciones y mejoras futuras

- Procesamiento por lotes, local y en memoria; no se ha validado escalabilidad a volúmenes mayores.
- `ON CONFLICT DO NOTHING` evita duplicados, pero no actualiza registros existentes si cambia el origen.
- Transacciones independientes por tabla; una carga fallida no revierte las tablas previamente confirmadas.
- Las reglas de dominio se basan en los datos observados y requieren revisión si aparecen nuevas categorías o formatos.
- Las consultas no incluyen reseñas, costos operativos, márgenes ni la tabla de vendedores.
- Futuras mejoras: cargas por bloques o `COPY`, logging estructurado, ampliación de pruebas y automatización con CI.

## Autor

**Anyelo Manuel Hernandez Gonzalez**  
Estudiante de Ingeniería de Software | Enfoque en Ingeniería de Datos, Backend y Cloud Computing.

Proyecto personal de portafolio orientado a ingeniería de datos, bases de datos y automatización ETL.

## Agradecimientos

A Olist por disponibilizar el dataset público utilizado en este proyecto.
