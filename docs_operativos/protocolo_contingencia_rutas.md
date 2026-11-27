# PROTOCOLO DE CONTINGENCIA OPERATIVA EN RUTAS
## TransAndes Logistics — Código: TLA-PROTO-001
### Versión 2.4 | Vigencia: 2024–2025

---

## 1. OBJETIVO Y ALCANCE

Establece los procedimientos de respuesta ante interrupciones, desvíos o incidencias que afecten la normal operación del transporte de carga terrestre en la red de distribución de TransAndes Logistics.

**Aplica a:** Coordinadores de Torre de Control, Jefes de CD, Supervisores de Operaciones en Ruta y Empresas Fleters contratadas.

---

## 2. CLASIFICACIÓN DE ALERTAS

### NIVEL 1 — Alerta Amarilla (Demora Leve)
- **Definición:** Retraso proyectado entre el 10% y el 30% sobre el SLA acordado.
- **Ejemplos:** Tráfico inusual, desvío menor de ruta, demora en aduana menor a 4 horas.
- **Acción:** Monitoreo activo + notificación automática al cliente.
- **Responsable:** Coordinador de Torre de Control.
- **Tiempo máximo de respuesta:** 30 minutos desde detección.

### NIVEL 2 — Alerta Naranja (Demora Significativa)
- **Definición:** Retraso proyectado entre el 30% y el 100% sobre el SLA acordado.
- **Ejemplos:** Falla mecánica, cierre parcial de ruta, huelga portuaria, condiciones climáticas adversas.
- **Acción:** Activación de ruta alternativa + contacto con transportista + notificación al cliente + evaluación de penalidades.
- **Responsable:** Jefe de Operaciones de Turno.
- **Tiempo máximo de respuesta:** 60 minutos desde detección.

### NIVEL 3 — Alerta Roja (Incidencia Crítica)
- **Definición:** Retraso proyectado superior al 100% del SLA, o amenaza a la integridad de la carga.
- **Ejemplos:** Accidente vial con carga afectada, robo, cierre total de corredor por más de 24h, siniestro con víctimas.
- **Acción:** Cadena de mando + coordinación con seguros + reasignación de carga + soporte legal si aplica.
- **Responsable:** Gerente de Operaciones.
- **Tiempo máximo de respuesta:** 15 minutos desde detección.

---

## 3. ÁRBOL DE DECISIÓN POR ESCENARIO

### 3.1 Falla Mecánica del Vehículo en Ruta

```
¿El vehículo puede continuar en 2h?
├── SÍ → Alertar NIVEL 1. Registrar en sistema. Continuar monitoreo.
└── NO → ¿La carga puede ser transbordada?
         ├── SÍ → Coordinar vehículo de reemplazo (máx. 4h). Alertar NIVEL 2.
         └── NO (carga peligrosa/refrigerada) → Alertar NIVEL 3.
                  → Activar proveedor de emergencia en lista aprobada.
                  → Notificar a Jefe de CD más cercano.
                  → Si es carga refrigerada: activar protocolo cadena de frío.
```

### 3.2 Cierre de Ruta por Accidente o Manifestación

```
¿Existe ruta alternativa disponible en < 2h de desvío?
├── SÍ → Si costo adicional < 15% del flete: autorizar automáticamente.
│        Si costo adicional > 15%: escalar a Jefe de Operaciones.
└── NO → ¿El cierre es < 6 horas?
         ├── SÍ → Alertar NIVEL 2. Esperar reapertura. Notificar cliente.
         └── NO → Alertar NIVEL 3. Coordinar bodegaje temporal.
```

### 3.3 Demora en Aduana (Corredores Frontera)

```
¿La demora aduanera es < 12 horas?
├── SÍ → Alertar NIVEL 1. Registrar motivo. Notificar cliente.
└── NO → ¿Es por documentación incompleta del Transportista?
         ├── SÍ → Alertar NIVEL 2 + penalidad contractual al transportista.
         └── NO → Alertar NIVEL 2.
                  → Coordinar con agente de aduana TLA.
                  → Notificar extensión de SLA según Artículo 7 del contrato.
```

---

## 4. RUTAS ALTERNATIVAS APROBADAS

| Ruta Principal       | Ruta Alternativa                | Desvío Adicional | Autorización       |
|---------------------|----------------------------------|-----------------|---------------------|
| SCL → CCP (Ruta 5)  | SCL → CCP vía Ruta 45 (Colbún)  | +2.5 horas      | Automática (Niv. 2) |
| SCL → VAL (Ruta 68) | SCL → VAL vía Ruta 60 (Curauma) | +1.0 hora       | Automática (Niv. 1) |
| SCL → LAN → MDZ     | Paso Los Libertadores alternativo| +6.0 horas      | Jefe Operaciones    |
| ANF → SAL           | Vía Paso Socompa (ruta extendida)| +18.0 horas     | Gerente Operaciones |
| SCL → TMC (Ruta 5)  | Desvío interior Cabrero-Yumbel  | +1.5 horas      | Automática (Niv. 2) |

---

## 5. PROTOCOLO ESPECIAL — CADENA DE FRÍO

### 5.1 Rangos de temperatura por tipo de carga

| Tipo de Producto         | Temperatura Mínima | Temperatura Máxima | Acción si se supera el rango |
|--------------------------|--------------------|--------------------|------------------------------|
| Lácteos y derivados      | 2°C                | 6°C                | Alerta NIVEL 2 + muestreo    |
| Carnes frescas           | -1°C               | 4°C                | Alerta NIVEL 2 + muestreo    |
| Congelados               | -20°C              | -15°C              | Alerta NIVEL 3 + disposición |
| Productos farmacéuticos  | 2°C                | 8°C                | Alerta NIVEL 3 + notif. reg. |
| Flores y perecibles      | 4°C                | 10°C               | Alerta NIVEL 1 + seguimiento |

### 5.2 Acciones ante ruptura de cadena de frío

1. **Alerta inmediata** al Centro de Control y al cliente receptor.
2. **Registro fotográfico** del termógrafo con timestamp.
3. **Muestreo obligatorio** al llegar a destino: receptor debe firmar acta con observación de temperatura.
4. **Informe de Desviación de Temperatura (IDT)** enviado a Control de Calidad en máx. 4 horas.
5. **Decisión de disposición:** Solo el cliente receptor o Calidad de TransAndes puede autorizar aceptación de carga fuera de rango.

---

## 6. MATRIZ DE ESCALAMIENTO

| Nivel de Alerta | Contacto Primario           | Tiempo de Respuesta | Contacto Secundario         |
|----------------|-----------------------------|--------------------|-----------------------------|
| NIVEL 1        | Coordinador Torre de Control| 30 min             | —                           |
| NIVEL 2        | Jefe Operaciones de Turno   | 60 min             | Coordinador CD afectado      |
| NIVEL 3        | Gerente de Operaciones      | 15 min             | Gerencia General + Seguros   |

**Teléfonos de guardia 24/7:**
- **Torre de Control:** +56 2 2800 4400 (interno 1)
- **Jefe Turno Noche:** +56 9 8801 0001
- **Gerente Operaciones:** +56 9 8800 1234

---

*Protocolo aprobado por: Gerencia de Operaciones TransAndes Logistics*
*Código: TLA-PROTO-001 | Clasificación: Uso Interno*
