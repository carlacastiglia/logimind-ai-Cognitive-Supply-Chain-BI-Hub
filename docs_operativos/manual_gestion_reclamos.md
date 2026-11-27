# MANUAL DE GESTIÓN DE RECLAMOS Y COMPENSACIONES
## TransAndes Logistics — Código: TLA-MAN-003
### Versión 1.8 | Vigencia: 2024–2025

---

## 1. PROPÓSITO

Define los procedimientos, plazos, responsabilidades y criterios de compensación para la gestión de reclamos ante incidencias en la prestación del servicio de transporte de carga.

**Objetivo:** Resolver el 90% de los reclamos Tipo A y B en máximo 10 días hábiles, y el 95% de los Tipo C dentro de 5 días hábiles.

---

## 2. CLASIFICACIÓN DE RECLAMOS

### TIPO A — Pérdida Total de Carga
Aplica cuando la totalidad del envío no puede ser entregada por robo confirmado, accidente con destrucción total, o extravío definitivo (carga no localizada tras 10 días de búsqueda).

- **Tiempo máximo de resolución:** 20 días hábiles.
- **Compensación base:** Valor declarado de la mercancía según factura comercial.
- **Documentación mínima:** Factura de venta, guía de despacho TLA, denuncia policial, formulario TLA-REC-001.

### TIPO B — Daño Parcial a la Carga
Aplica cuando parte del envío llega dañada, siendo aceptada la entrega con observación del receptor.

- **Tiempo máximo de resolución:** 10 días hábiles.
- **Compensación base:** Valor de la porción dañada según peritaje.
- **Documentación mínima:** Acta de recepción con observaciones firmada, registro fotográfico fechado, formulario TLA-REC-002.

### TIPO C — Demora en la Entrega (SLA incumplido)
Aplica cuando el envío fue entregado fuera del SLA acordado, una vez superada la Ventana de Tolerancia.

- **Tiempo máximo de resolución:** 5 días hábiles.
- **Compensación:** Descuento sobre próxima factura o crédito, según tabla del Artículo 4 del SLA correspondiente.
- **Documentación mínima:** Número de orden, timestamps del sistema TLA, formulario TLA-REC-003.

### TIPO D — Reclamo de Calidad de Servicio
Incidencias sin compensación económica directa: falta de comunicación, información incorrecta, trato inadecuado.

- **Tiempo máximo de resolución:** 3 días hábiles.
- **Acción:** Carta de disculpa formal + registro en historial del transportista.

---

## 3. FLUJO INTERNO DE GESTIÓN

**PASO 1: Recepción del Reclamo**
Canal: Portal web, email reclamos@transandes.cl, o llamada al +56 2 2800 4400 int. 3.
Tiempo límite cliente: 7 días hábiles desde la entrega (o fecha estimada si no hubo entrega).
Acción: Crear ticket en CRM con número correlativo TLA-REC-YYYY-NNNNNN.

**PASO 2: Validación y Clasificación (Día 1)**
Responsable: Ejecutivo de Reclamos.
Verificar orden_numero, estado_entrega, timestamps, fotos de entrega.
Clasificar como Tipo A, B, C o D. Notificar al cliente en máx. 24h.

**PASO 3: Recopilación de Evidencia (Días 1-3)**
Solicitar al Transportista: informe operativo, registros de GPS, fotos de carga.
Solicitar a CD de origen: registro de pesaje y embalaje.
Si hay daño físico: coordinar perito (Tipo A y B).

**PASO 4: Determinación de Responsabilidad (Días 3-5)**
Análisis de evidencia por Jefe de Reclamos.
Resultado: Responsabilidad de Transportista / Operador / Cliente / Fuerza Mayor.
Si es Responsabilidad Transportista: activar cláusula de penalidad del SLA.

**PASO 5: Propuesta de Compensación (Días 5-7)**
Calcular monto según tabla de compensaciones (Sección 4).
Si cliente acepta → Paso 6.
Si cliente rechaza → Proceso de mediación (máx. 5 días adicionales).

**PASO 6: Emisión de Nota de Crédito o Pago (Días 7-10)**
Generar nota de crédito o transferencia bancaria según acuerdo.
Registrar cierre del ticket en CRM.

**PASO 7: Recupero al Transportista (Paralelo, Días 1-15)**
Emitir cobro de penalidad según SLA.
Descontar de próxima liquidación si monto ≤ CLP 500.000.
Iniciar proceso de cobro formal si monto > CLP 500.000.

**PASO 8: Análisis de Causa Raíz y Cierre (Días 10-15)**
Documentar lección aprendida.
Si el transportista acumula más de 3 reclamos Tipo A o B en 90 días: iniciar revisión contractual.

---

## 4. TABLA DE COMPENSACIONES

### 4.1 Compensación por Demora (Tipo C)

La compensación máxima al cliente es el **50% del costo_flete** del envío afectado.

| Demora sobre SLA (horas) | Descuento sobre próxima factura |
|--------------------------|----------------------------------|
| 1 – 12                   | 5% del flete por hora            |
| 13 – 24                  | 3% del flete por hora adicional  |
| 25 – 48                  | 2% del flete por hora adicional  |
| > 48                     | 1% por hora, máximo 50% del total|

### 4.2 Compensación por Daño (Tipo B)

| Porcentaje de carga dañada | Compensación                                      |
|----------------------------|---------------------------------------------------|
| < 10%                      | Reposición de unidades dañadas a costo de factura |
| 10% – 30%                  | Reposición + 10% sobre flete del envío            |
| 31% – 60%                  | Reposición + 20% sobre flete + gestión prioritaria|
| > 60%                      | Tratamiento como Tipo A (pérdida total)           |

### 4.3 Compensación por Pérdida Total (Tipo A)

Cobertura hasta el valor declarado en factura, limitada por topes del seguro del transportista (Artículo 5.2 del SLA). El Operador adelanta el 30% del valor declarado dentro de 5 días hábiles de confirmada la pérdida.

### 4.4 Reclamos por Ruptura de Cadena de Frío

| Desviación de temperatura | Compensación                                             |
|---------------------------|----------------------------------------------------------|
| Hasta 2°C fuera de rango  | Muestreo de calidad a costo del Transportista            |
| 2°C – 5°C fuera de rango  | Muestreo + 25% del flete como crédito al cliente        |
| > 5°C fuera de rango      | Considerado daño parcial o total según evaluación       |

---

## 5. CRITERIOS DE ESCALAMIENTO

Escalar inmediatamente al Gerente de Operaciones y área legal cuando:

1. Monto del reclamo supere **UF 500** (aprox. CLP 17.000.000).
2. Incidencias con carga **peligrosa** con potencial afectación a terceros.
3. Reclamos de clientes categoría **Corporativa A** (facturación > CLP 500.000.000/año).
4. Disputas donde el transportista niega responsabilidad y monto supere **UF 100**.
5. Incidencias que generen cobertura mediática o quejas formales ante el SERNAC.
6. Cualquier situación con fallecidos o heridos graves.

---

## 6. KPIs DE GESTIÓN DE RECLAMOS

| KPI                              | Meta        | Fórmula                                             |
|----------------------------------|-------------|-----------------------------------------------------|
| Tasa de reclamos sobre envíos    | < 2%        | (N° reclamos / N° envíos totales) × 100             |
| Tiempo promedio resolución (TPR) | < 7 días    | Suma de días de resolución / N° reclamos cerrados   |
| Satisfacción post-reclamo (NPS)  | > 50 puntos | Encuesta de 1 a 10 enviada al cierre del ticket     |
| Tasa de recupero a transportista | > 80%       | (Montos recuperados / Montos compensados) × 100     |
| Reclamos reabiertos              | < 5%        | (Tickets reabiertos / Tickets cerrados) × 100       |

---

## 7. POLÍTICA DE REINCIDENCIA DE TRANSPORTISTAS

- **3 reclamos en 90 días:** Carta de advertencia formal + auditoría de flota programada.
- **5 reclamos en 90 días:** Suspensión preventiva de 30 días + Plan de Mejora Correctiva obligatorio.
- **8 reclamos en 90 días o 3 reclamos Tipo A:** Inicio de proceso de terminación anticipada de contrato.

---

*Manual aprobado por: Gerencia de Operaciones y Área Legal*
*Código: TLA-MAN-003 | Clasificación: Uso Interno — Confidencial*
