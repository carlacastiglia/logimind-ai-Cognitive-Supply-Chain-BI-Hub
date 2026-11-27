-- ============================================================
-- Vistas auxiliares para Power BI — TransAndes Logistics
-- ============================================================

CREATE OR REPLACE VIEW vw_envios_completo AS
SELECT
    fe.envio_id,
    fe.orden_numero,
    fe.fecha_despacho,
    fe.fecha_entrega_prometida,
    fe.fecha_entrega_real,
    fe.horas_transito_prometidas,
    fe.horas_transito_real,
    ROUND(fe.horas_transito_real - fe.horas_transito_prometidas, 2)   AS horas_demora,
    fe.costo_flete,
    fe.costo_presupuestado,
    ROUND(fe.costo_flete - fe.costo_presupuestado, 2)                 AS desviacion_costo,
    ROUND((fe.costo_flete - fe.costo_presupuestado)
          / NULLIF(fe.costo_presupuestado, 0) * 100, 2)               AS desviacion_costo_pct,
    fe.peso_kg,
    fe.volumen_m3,
    ROUND(fe.costo_flete / NULLIF(fe.peso_kg, 0), 2)                  AS costo_por_kg,
    fe.tipo_carga,
    fe.estado_entrega,
    fe.motivo_demora,
    fe.es_anomalia,
    fe.score_anomalia,
    dr.ruta_codigo,
    dr.origen,
    dr.destino,
    dr.distancia_km,
    dr.tipo_corredor,
    dt.empresa_fletera,
    dt.tipo_flota,
    dt.sla_acordado_horas,
    co.cd_nombre   AS cd_origen,
    cd.cd_nombre   AS cd_destino,
    co.region      AS region_origen,
    cd.region      AS region_destino,
    dtm.fecha,
    dtm.año,
    dtm.trimestre,
    dtm.mes,
    dtm.nombre_mes,
    dtm.semana_año,
    dtm.nombre_dia,
    dtm.es_fin_de_semana,
    dtm.es_feriado
FROM fact_envios fe
LEFT JOIN dim_rutas                 dr  ON fe.ruta_id          = dr.ruta_id
LEFT JOIN dim_transportistas        dt  ON fe.transportista_id = dt.transportista_id
LEFT JOIN dim_centros_distribucion  co  ON fe.cd_origen_id     = co.cd_id
LEFT JOIN dim_centros_distribucion  cd  ON fe.cd_destino_id    = cd.cd_id
LEFT JOIN dim_tiempo                dtm ON fe.tiempo_id        = dtm.tiempo_id;


CREATE OR REPLACE VIEW vw_kpis_transportista AS
SELECT
    dt.empresa_fletera,
    dt.tipo_flota,
    dt.sla_acordado_horas,
    COUNT(*)                                                           AS total_envios,
    ROUND(AVG(fe.horas_transito_real), 2)                             AS lead_time_prom_horas,
    ROUND(AVG(fe.horas_transito_real - fe.horas_transito_prometidas), 2) AS demora_prom_horas,
    ROUND(SUM(CASE WHEN fe.estado_entrega = 'A tiempo' THEN 1 ELSE 0 END)
          * 100.0 / COUNT(*), 2)                                       AS otif_pct,
    ROUND(SUM(CASE WHEN fe.estado_entrega IN ('Siniestrado','Devuelto') THEN 1 ELSE 0 END)
          * 100.0 / COUNT(*), 2)                                       AS tasa_incidencias_pct,
    ROUND(SUM(fe.costo_flete) / NULLIF(SUM(fe.peso_kg), 0), 2)       AS costo_por_kg,
    ROUND((SUM(fe.costo_flete) - SUM(fe.costo_presupuestado))
          / NULLIF(SUM(fe.costo_presupuestado), 0) * 100, 2)          AS desviacion_ppto_pct,
    COUNT(CASE WHEN fe.es_anomalia THEN 1 END)                         AS anomalias_ia
FROM fact_envios fe
JOIN dim_transportistas dt ON fe.transportista_id = dt.transportista_id
WHERE fe.fecha_entrega_real IS NOT NULL
GROUP BY dt.empresa_fletera, dt.tipo_flota, dt.sla_acordado_horas;


CREATE OR REPLACE VIEW vw_kpis_mensual AS
SELECT
    dtm.año,
    dtm.mes,
    dtm.nombre_mes,
    dr.tipo_corredor,
    COUNT(*)                                                           AS total_envios,
    ROUND(AVG(fe.horas_transito_real), 2)                             AS lead_time_prom,
    ROUND(SUM(CASE WHEN fe.estado_entrega = 'A tiempo' THEN 1 ELSE 0 END)
          * 100.0 / COUNT(*), 2)                                       AS otif_pct,
    ROUND(SUM(fe.costo_flete) / NULLIF(SUM(fe.peso_kg), 0), 2)       AS costo_por_kg,
    SUM(fe.costo_flete)                                                AS costo_total,
    SUM(fe.peso_kg)                                                    AS peso_total_kg
FROM fact_envios fe
JOIN dim_tiempo  dtm ON fe.tiempo_id = dtm.tiempo_id
JOIN dim_rutas   dr  ON fe.ruta_id   = dr.ruta_id
GROUP BY dtm.año, dtm.mes, dtm.nombre_mes, dr.tipo_corredor
ORDER BY dtm.año, dtm.mes;
