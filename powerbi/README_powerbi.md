# LogiMind AI — Tablero Ejecutivo en Power BI

Tablero analítico diseñado en **Power BI Desktop** para el monitoreo de operaciones logísticas, cumplimiento de SLA (OTIF), eficiencia de costos por corredor y auditoría de anomalías en envíos críticos (`>1.65x` sobre el presupuesto).

---

## 1. Modelo de Datos (Esquema Estrella)

El modelo se alimenta desde vistas SQL definidas en [`queries/star_schema_views.sql`](./queries/star_schema_views.sql) siguiendo una arquitectura de esquema estrella:

* **Tabla de Hechos:**
  * `public fact_envios`: contiene los registros transaccionales de cada envío (`envio_id`, `fecha_despacho`, `costo_presupuestado`, `costo_flete`, `horas_transito_prometidas`, `horas_transito_real`, `motivo_demora`, `es_anomalia`, `score_anomalia`).
* **Tablas de Dimensiones:**
  * `public dim_tiempo`: calendario para análisis temporal (`año`, `mes`, `fecha`, `trimestre`).
  * `public dim_transportistas`: catálogo de empresas fleteras (`empresa_fletera`).
  * `public dim_rutas`: clasificación de corredores logísticos (`tipo_corredor`: Urbano, Interurbano, Alta Montaña, Frontera).
  * `public dim_centros_distribucion`: orígenes y destinos operativos (CDs).
* **Tabla Auxiliar / IA:**
  * `Explicacion_IA`: protocolos operativos y recomendaciones narrativas generadas por LogiMind AI.

---

## 2. Medidas DAX Principales (`_Medidas`)

| Medida | Descripción |
| :--- | :--- |
| **`Total Envios`** | Conteo total de envíos despachados en el período seleccionado. |
| **`OTIF %`** | Porcentaje de entregas *On-Time In-Full* frente al total de envíos. |
| **`Lead Time Promedio (hrs)`** | Tiempo promedio real de tránsito en horas. |
| **`Lead Time Real vs. Prometido`** | Relación porcentual entre el tiempo real de entrega y el tiempo comprometido. |
| **`Variacion MoM Lead Time`** | Variación porcentual mes contra mes (*Month-over-Month*) del Lead Time. |
| **`Demora Promedio Atrasos (hrs)`** | Promedio de horas de retraso calculado únicamente sobre envíos atrasados. |
| **`Costo por Kg (CLP)`** | Costo promedio del flete por kilogramo transportado. |
| **`Desvio Presupuestario %`** | Porcentaje de sobrecosto real respecto al presupuesto estimado. |
| **`Desviacion Costo Total (CLP)`** | Diferencia monetaria acumulada entre el costo real y el presupuestado. |
| **`Envios Criticos (>1.65x)`** | Cantidad de envíos cuyo costo real supera en más de `1.65x` el costo presupuestado. |
| **`Flag Anomalia IA %`** | Porcentaje de envíos marcados como anómalos por el modelo de detección. |

---

## 3. Estructura del Tablero (3 Páginas)

Todas las páginas comparten un **encabezado consistente** y **3 segmentadores desplegables sincronizados** (`Año`, `Transportista` y `Corredor`) para mantener el contexto de filtrado al navegar.

### Página 1: Resumen Ejecutivo & SLA
Vista de alto nivel orientada a dirección y gerencia de operaciones:
* **Franja de KPIs:** 7 tarjetas compactas con formato condicional tipo semáforo (`OTIF %`: Rojo `< 85%`, Amarillo `85%–92%`, Verde `>= 92%`; `Desvio Presupuestario %`: Verde `< 5%`, Amarillo `5%–10%`, Rojo `>= 10%`).
* **Evolución Mensual (Volumen vs. OTIF %):** gráfico combinado de columnas y línea ordenado cronológicamente por `año` y `mes`.
* **Ranking de Transportistas por Desvío Presupuestario:** barras horizontales con semáforo de color y tooltips enriquecidos.
* **Panel LogiMind AI:** cuadro narrativo con recomendaciones y protocolos operativos para corredores críticos.

### Página 2: Corredores y CDs
Análisis táctico para detectar ineficiencias geográficas y cuellos de botella:
* **Matriz de Desempeño por Corredor:** cruza volumen, `OTIF %`, Lead Time, demoras, costo por Kg y desvío presupuestario con reglas de semáforo por celda.
* **Cuellos de Botella por Centro de Distribución:** gráfico de barras ordenado de mayor a menor según `Demora Promedio Atrasos (hrs)`.
* **Costo por Kg vs. OTIF % por Corredor:** gráfico combinado con línea constante de meta SLA (`92%`).

### Página 3: Auditoría de Anomalías
Vista operativa enfocada en el control de sobrecostos y trazabilidad de casos críticos:
* **Dispersión de Costos (Presupuestado vs. Real):** identifica visualmente los *outliers* de tarifa coloreados por `tipo_corredor`.
* **Árbol de Descomposición (Desglose de Anomalías y Sobrecostos):** permite explorar interactivamente la `Desviacion Costo Total (CLP)` desglosada por `tipo_corredor`, `empresa_fletera` y Centro de Distribución.
* **Tabla de Detalle de Envíos Críticos (`>1.65x`):** filtrada a nivel de objeto visual (`Envios Criticos (>1.65x) >= 1`), mostrando `envio_id`, `empresa_fletera`, `fecha_despacho`, `tipo_corredor`, costos, desvío, demora, `motivo_demora` y `score_anomalia`.

---

## 4. Cómo Reproducir el Tablero

1. Ejecutar el script [`queries/star_schema_views.sql`](./queries/star_schema_views.sql) en la base de datos PostgreSQL para crear las vistas del esquema estrella.
2. Abrir el archivo `.pbix` en **Power BI Desktop**.
3. Ir a **Inicio → Transformar datos → Configuración de origen de datos** y actualizar la cadena de conexión a tu servidor local o remoto.
4. Hacer clic en **Actualizar** para cargar los datos y validar las métricas.