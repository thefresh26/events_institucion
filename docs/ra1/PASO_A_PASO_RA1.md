# RA1 paso a paso (orden del profe: 1 Power BI, 2 Reportes, 3 Móvil)

Leyenda: HECHO = ya está en el repo y probado · TUYO = solo se puede hacer en tu computador/cuentas.

## 0. Preparar
1. HECHO: código en la rama `feature/abet-ra1`. Copia estos archivos a tu repo, `git add`, commit y push.
2. TUYO: `backend/.env` con tus claves (nunca se sube). Copia las variables nuevas de `backend/.env.example` (SMTP_*, POWERBI_URL).
3. TUYO: en Neon ejecuta `backend/scripts/powerbi_vistas.sql` (crea la vista y el rol `powerbi_lectura`; cámbiale la contraseña por una nueva).
4. Opcional: `python backend/scripts/datos_demo.py` carga datos ficticios para el tablero.

## 1. Power BI (Módulo 1) — 4 KPIs, 6 gráficos barras/circular, 2 filtros, iframe
1. HECHO: vista `vw_bi_tablero`, rol de lectura, página `/tablero`, endpoint `/tablero`, CSP.
2. TUYO: abre Power BI Desktop → Obtener datos → PostgreSQL → servidor de Neon → usuario `powerbi_lectura` → modo Importar → vista `vw_bi_tablero`.
3. TUYO: sigue `docs/ra1/GUIA_POWER_BI.md` (medidas DAX, 4 tarjetas arriba, 6 gráficos en 2 filas, 2 segmentaciones a la derecha, como en la foto del tablero).
4. TUYO: Publicar en Power BI Service → Archivo → Insertar informe → Publicar en la web. Copia la URL `https://app.powerbi.com/view?r=...`.
5. TUYO: en Render pon `POWERBI_URL=<esa URL>` y reinicia. Entra como administrador → módulo Tablero → captura de pantalla del iframe.
6. Entregable E4: archivo .pbix + URL + captura.

## 2. Reportes (Módulo 2) — 3+ criterios con rango de fechas, 3+ tablas, PDF, Excel, correo
1. HECHO: pantalla `/informes` (6 filtros, 8 tablas unidas), PDF y Excel con formato corporativo, envío por correo, sin ids internos, por rol.
2. TUYO: en Render configura SMTP_HOST, SMTP_PUERTO, SMTP_USUARIO, SMTP_CLAVE (puede ser un correo Gmail con contraseña de aplicación).
3. TUYO: genera un PDF, un Excel y envía uno a tu correo; captura el correo recibido (evidencia E5).
4. HECHO: ejemplos en `docs/ra1/evidencias/ejemplo_reporte.pdf/.xlsx`.

## 3. Móvil (Módulo 3) — APK en dispositivo real
1. HECHO: proyecto Capacitor en `mobile/` y flujo `.github/workflows/apk.yml`.
2. TUYO: sube la rama a GitHub → pestaña Actions → "APK" → Run workflow → descarga el artefacto `app-debug.apk`.
   (Alternativa: Android Studio, abrir `mobile/android` y Run.)
3. TUYO: instala el APK en un teléfono Android (permitir orígenes desconocidos), inicia sesión, navega, abre Tablero e Informes y descarga un PDF.
4. TUYO: graba el video de máximo 3 minutos (E6).

## 4. Entregables
| Código | Qué | Estado |
|---|---|---|
| E1 | Informe técnico | HECHO: `Informe_RA1.docx/.pdf` (25 páginas). TUYO: completar Anexo B (contribuciones), revisar URLs de referencias, actualizar secciones 5.2 y 5.3 con las capturas reales |
| E2 | Modelos y diagramas | HECHO (en el informe y en `evidencias/`) |
| E3 | Repo y README con `.env.example` | HECHO el código; TUYO: push |
| E4 | .pbix, URL, captura iframe | TUYO |
| E5 | Reportes, ejemplos, correo | HECHO salvo la captura del correo |
| E6 | APK + video 3 min | TUYO |
| E7 | Matriz de pruebas | HECHO en informe 5.4; ejecuta las "Pendiente" y cámbialas a Aprobado |
| E8 | Video demo 10 min o más | TUYO |
| E9 | Video sustentación máx. 10 min | TUYO |

## 5. Comprobar antes de entregar
- `cd backend && pytest` (29 pruebas pasan).
- Entrar con los 3 roles: el colegio NO ve Tablero; el organizador solo ve sus informes.
- Declarar el uso de IA (ya está en el informe).
- Revisar las preguntas orientadoras de la guía PROPUESTA_RA1: no pude verificarlas contra el texto original en esta sesión; revisa que el informe las responda.
