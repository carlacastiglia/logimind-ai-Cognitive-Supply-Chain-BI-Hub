# 📊 Guía de Modelado y KPIs — Power BI (TransAndes Logistics)

## 1. Conexión y Tablas Importadas
- **Servidor:** `localhost:5432` | **Base de datos:** `logimind_db` | **Modo:** Importar
- **Tablas del modelo estrella:** `fact_envios`, `dim_tiempo`, `dim_rutas`, `dim_transportistas`, `dim_centros_distribucion`
- **Vistas de validación y consulta rápida:** `vw_envios_completo`, `vw_kpis_transportista`, `vw_kpis_mensual`

> Nota: Si Power BI Desktop solicita certificado SSL al conectar con el contenedor local, desmarca **Cifrar conexiones** en *Archivo → Opciones y configuración → Configuración de origen de datos → Editar permisos*.

---

## 2. Medidas DAX (`_Medidas`)

Crea una tabla vacía (`Especificar datos` → `_Medidas`) y agrega las siguientes medidas:

### 1. OTIF %
```dax
OTIF % =
DIVIDE(
    CALCULATE(
        COUNTROWS('fact_envios'),
        'fact_envios'[estado_entrega] = "A tiempo",
        NOT ISBLANK('fact_envios'[fecha_entrega_real])
    ),
    CALCULATE(
        COUNTROWS('fact_envios'),
        NOT ISBLANK('fact_envios'[fecha_entrega_real])
    ),
    0
)

Lead Time Real vs. Prometido =
DIVIDE(
    AVERAGE('fact_envios'[horas_transito_prometidas]),
    AVERAGE('fact_envios'[horas_transito_real]),
    0
)

Costo por Kg (CLP) =
DIVIDE(
    SUM('fact_envios'[costo_flete]),
    SUM('fact_envios'[peso_kg]),
    0
)

Desvio Presupuestario % =
DIVIDE(
    SUM('fact_envios'[costo_flete]) - SUM('fact_envios'[costo_presupuestado]),
    SUM('fact_envios'[costo_presupuestado]),
    0
)

Lead Time Promedio (hrs) = AVERAGE('fact_envios'[horas_transito_real])

Variacion MoM Lead Time =
VAR LeadTimeActual = [Lead Time Promedio (hrs)]
VAR LeadTimeMesAnterior =
    CALCULATE(
        [Lead Time Promedio (hrs)],
        DATEADD('dim_tiempo'[fecha], -1, MONTH)
    )
RETURN
DIVIDE(LeadTimeActual - LeadTimeMesAnterior, LeadTimeMesAnterior, 0)

Flag Anomalia IA % =
DIVIDE(
    CALCULATE(
        COUNTROWS('fact_envios'),
        'fact_envios'[es_anomalia] = TRUE()
    ),
    COUNTROWS('fact_envios'),
    0
)
```
---

### Paso 3: Conectar en Power BI Desktop y guardar el `.pbix`

1. En **Power BI Desktop**, importa las 5 tablas (`fact_envios`, `dim_*`) y las 3 vistas (`vw_*`).
2. Verifica las relaciones en la Vista de Modelo (`dim_tiempo[tiempo_id]` → `fact_envios[tiempo_id]`, `dim_rutas[ruta_id]` → `fact_envios[ruta_id]`, `dim_transportistas[transportista_id]` → `fact_envios[transportista_id]`, `dim_centros_distribucion[cd_id]` → `fact_envios[cd_origen_id]` activa y `cd_destino_id` inactiva).
3. Marca `dim_tiempo` como **Tabla de fechas** (usando `dim_tiempo[fecha]`) para que funcione `DATEADD` en **Variación MoM Lead Time**.
4. Guarda el archivo del reporte como `powerbi/LogiMind_TransAndes.pbix`.