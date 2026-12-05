# RA1: informes, tablero y móvil

Agregar esta sección al README principal.

## Informes (`/informes`)
Búsqueda por rango de fechas, estado, categoría, ciudad y texto; descarga en PDF y Excel; envío por correo. Cada rol ve solo su alcance.
Variables de entorno (ver `backend/.env.example`): `SMTP_HOST`, `SMTP_PUERTO`, `SMTP_USUARIO`, `SMTP_CLAVE`, `SMTP_REMITENTE`. Sin ellas el envío responde 503.

## Tablero (`/tablero`)
Power BI incrustado por iframe. Solo administrador y organizador. Variable: `POWERBI_URL` (debe empezar por `https://app.powerbi.com/`).
Datos: ejecutar `backend/scripts/powerbi_vistas.sql` en la base (`psql -v clave=<clave nueva> -f ...`); crea la vista `vw_bi_tablero` y el rol de solo lectura `powerbi_lectura`. Guía: `docs/ra1/GUIA_POWER_BI.md`.
Datos ficticios para demostración: `python backend/scripts/datos_demo.py`.

## Móvil (`mobile/`)
Capacitor 6 sobre la aplicación publicada. APK: workflow `.github/workflows/apk.yml` (Actions → Compilar APK) o Android Studio abriendo `mobile/android`. Ver `mobile/README.md`.

## Pruebas
`cd backend && TEST_DATABASE_URL=postgresql://usuario:clave@localhost:5432/pruebas pytest` (29 pruebas). La base de pruebas se borra y recrea en cada corrida; nunca apuntar a Neon.
