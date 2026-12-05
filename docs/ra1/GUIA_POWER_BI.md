# Guía para armar el tablero en Power BI (RA1 · Módulo 1)

Diseño pedido por el profesor (rojo = KPIs, verde = gráficos de barras o circulares, violeta = filtros):

```
┌───────────┬───────────┬───────────┬───────────┐  ┌──────────────┐
│  KPI 1    │  KPI 2    │  KPI 3    │  KPI 4    │  │  FILTRO 1    │
│  (rojo)   │  (rojo)   │  (rojo)   │  (rojo)   │  │  Periodo     │
└───────────┴───────────┴───────────┴───────────┘  │  (violeta)   │
┌──────────┐ ┌──────────┐ ┌──────────┐             └──────────────┘
│ Gráfico 1│ │ Gráfico 2│ │ Gráfico 3│             ┌──────────────┐
│ (verde)  │ │ (verde)  │ │ (verde)  │             │  FILTRO 2    │
└──────────┘ └──────────┘ └──────────┘             │  Categoría   │
┌──────────┐ ┌──────────┐ ┌──────────┐             │  (violeta)   │
│ Gráfico 4│ │ Gráfico 5│ │ Gráfico 6│             └──────────────┘
└──────────┘ └──────────┘ └──────────┘
```

## 1. Preparar la base (una sola vez)

1. Abre la consola SQL de Neon (o `psql`) con el usuario dueño y ejecuta `backend/scripts/powerbi_vistas.sql`, pasando una contraseña nueva:
   `psql "<cadena de conexión>" -v clave='UnaClaveLarga' -f backend/scripts/powerbi_vistas.sql`
2. Eso crea la vista `vw_bi_tablero` y el usuario `powerbi_lectura`, que **solo puede leer esa vista** (no ve estudiantes, correos ni contraseñas).
3. Si la base está casi vacía, carga datos ficticios: `python -m scripts.datos_demo`.

## 2. Conectar Power BI Desktop

1. **Obtener datos → Base de datos PostgreSQL**. Servidor: el host de Neon. Base: la de Neon (por defecto `neondb`).
2. Credenciales de base de datos: usuario `powerbi_lectura` y la clave del paso anterior. Activa el cifrado (Neon exige SSL).
3. Modo de conectividad: **Importar** (ver justificación en el informe).
4. Selecciona solo `vw_bi_tablero` y **Transformar datos** para revisar los tipos: `fecha_evento` = Fecha; `periodo` = Texto; los demás números = Número entero.

## 3. Medidas DAX (Modelado → Nueva medida)

```DAX
Eventos = DISTINCTCOUNT(vw_bi_tablero[num_evento])

Colegios participantes =
CALCULATE(DISTINCTCOUNT(vw_bi_tablero[colegio]), vw_bi_tablero[estado_inscripcion] = "aceptada")

Estudiantes inscritos =
CALCULATE(SUM(vw_bi_tablero[estudiantes_inscritos]), vw_bi_tablero[estado_inscripcion] = "aceptada")

Tasa de asistencia =
DIVIDE(
    CALCULATE(SUM(vw_bi_tablero[asistentes]),
              vw_bi_tablero[estado_evento] = "cerrado", vw_bi_tablero[estado_inscripcion] = "aceptada"),
    CALCULATE(SUM(vw_bi_tablero[estudiantes_inscritos]),
              vw_bi_tablero[estado_evento] = "cerrado", vw_bi_tablero[estado_inscripcion] = "aceptada")
)
```
Formato de `Tasa de asistencia`: porcentaje con 1 decimal.

## 4. Los 4 KPIs (rojo) — visual **Tarjeta**

| # | KPI | Medida | Fórmula | Fuente | Periodo |
|---|---|---|---|---|---|
| 1 | Eventos | `Eventos` | Eventos publicados o cerrados | `evento` | Según filtro |
| 2 | Colegios participantes | `Colegios participantes` | Colegios distintos con inscripción aceptada | `inscripcion`, `colegio` | Según filtro |
| 3 | Estudiantes inscritos | `Estudiantes inscritos` | Suma de estudiantes en inscripciones aceptadas | `inscripcion_estudiante` | Según filtro |
| 4 | Tasa de asistencia | `Tasa de asistencia` | Asistentes ÷ inscritos en eventos cerrados | `inscripcion_estudiante.asistio` | Según filtro |

## 5. Los 6 gráficos (verde) — solo barras o circular

| # | Visual | Eje / Leyenda | Valores | Pregunta de negocio |
|---|---|---|---|---|
| 1 | Barras agrupadas | `categoria` | `Eventos` | ¿Qué categorías de evento se organizan más? |
| 2 | Circular | `estado_evento` | `Eventos` | ¿Cuántos eventos siguen abiertos y cuántos ya se cerraron? |
| 3 | Columnas agrupadas | `periodo` | `Estudiantes inscritos` | ¿Cómo evoluciona la participación mes a mes? |
| 4 | Barras agrupadas (Top 10) | `colegio` (filtro Top N = 10 por `Estudiantes inscritos`) | `Estudiantes inscritos` | ¿Qué colegios participan más? |
| 5 | Circular | `estado_inscripcion` | Recuento de `num_evento` | ¿Qué proporción de inscripciones se aceptan, rechazan o siguen pendientes? |
| 6 | Barras agrupadas | `ciudad` | `Tasa de asistencia` | ¿En qué ciudades asisten más los estudiantes inscritos? |

## 6. Los 2 filtros (violeta) — visual **Segmentación de datos**

1. `periodo` (estilo Lista o Menú desplegable).
2. `categoria` (estilo Lista).
Ambos filtran los 4 KPIs y los 6 gráficos porque todo sale de la misma vista.

## 7. Publicar e incrustar

1. Guarda el archivo como `Tablero_Conexion_Escolar.pbix` (entregable E4).
2. **Archivo → Publicar → Power BI** (cuenta institucional).
3. En el servicio web: **Archivo → Insertar informe → Publicar en la web (público)** o, si la licencia lo permite, **Sitio web o portal** (seguro). Copia el enlace.
4. En el servidor (Render → Environment) o en `backend/.env`, define `POWERBI_URL=<enlace>` (debe empezar por `https://app.powerbi.com/`). Reinicia el servicio.
5. Entra a la app con Administrador u Organizador → **Tablero**: debe verse el iframe.

> **Seguridad:** "Publicar en la web" es **público**. Por eso la vista solo contiene datos de demostración o agregables (sin estudiantes ni datos personales). Si usan datos reales, usar la opción segura (inserción con inicio de sesión) o publicar únicamente agregados.

## 8. Actualización de datos

En el servicio de Power BI: **Conjunto de datos → Actualización programada** (por ejemplo, 1 vez al día a las 6:00 a. m.). Credenciales: `powerbi_lectura`. Se elige Importar y no DirectQuery para no cargar la base transaccional con cada clic de los usuarios.

## 9. Evidencias que debes tomar

- Captura de Power BI Desktop con el diseño final (KPIs, 6 gráficos, 2 filtros).
- Captura de la app (módulo **Tablero**) mostrando el iframe.
- El archivo `.pbix` y la URL publicada.
