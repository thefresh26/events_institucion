# Conexión Escolar

Plataforma web para organizar eventos de colegios: los **organizadores** publican eventos, los **colegios** inscriben a sus estudiantes
(con autorización del acudiente) y el **administrador** aprueba eventos y gestiona usuarios, roles y módulos.

## Estructura (según la guía del profesor Bryan Fernandez)

```
backend/                      API principal (FastAPI + PostgreSQL)
  main.py                     crea la app y conecta cada módulo (include_router)
  app/core/database.py        clase Database.get_connection()  (psycopg2 + RealDictCursor)
  app/models/<modulo>.py      modelos Pydantic, uno por módulo
  app/repositories/<modulo>_repo.py   SQL puro con %s
  app/api/rutas_<modulo>.py   APIRouter de cada módulo
  app/frontend_dist/          frontend compilado que sirve FastAPI en producción
  scripts/schema.sql          esquema SQL de las 18 tablas (+ trigger actualizado)
  scripts/  tests/  requirements.txt  runtime.txt  .env.example
frontend/                     SvelteKit
  src/lib/components/         Navbar, Header, Footer, Card, Boton, CampoFormulario, Mensaje, Insignia, SinDatos, Modal
  src/lib/services/           api_<modulo>.js (único lugar con fetch: api_base.js)
  src/routes/                 una carpeta por sección
aux_api/                      API auxiliar (Express + MySQL)
ia/                           prácticas de IA sobre la base del proyecto (solo lectura), ver ia/README.md
  docker-compose.yml          Práctica 1: Open WebUI en Docker + Ollama
  text_to_sql/                Práctica 3: text-to-SQL con Open WebUI + Ollama
  groq_mcp/                   Práctica 4: Groq + MCP Toolbox + mcpo
  ia_lectura.sql              usuario de Neon de solo lectura para la IA
powerbi/                      proyecto de Power BI (.pbip) del tablero
mobile/                       app móvil Android (Capacitor), ver mobile/README.md
```

Flujo del backend: **ruta → repositorio → Database**. La conexión usa las variables `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`
y `DB_PORT` del `.env`, igual que la guía. Opcional: `DB_SSLMODE` (por ejemplo `require` para Neon); si no se define, no se envía.

### Qué se adaptó de la guía y por qué

- **Igual que la guía:** clase `Database` con las variables `DB_*`; repositorios con SQL puro y `%s`; un `APIRouter` por módulo
  conectado con `include_router`; 10 componentes en `lib/components`; un `api_<modulo>.js` por módulo en `lib/services`; una carpeta
  por sección en `routes/`; Navbar + contenido + Footer en `+layout.svelte`; `index.js` y `.npmrc` igual que mi-proyecto.
- **Adaptado a este proyecto:** la guía tiene un CRUD de estudiantes; aquí cada estudiante pertenece a un colegio (se filtra por la sesión)
  y el formulario no pide cédula ni ningún ID: el duplicado se evita por nombre, apellido y grado.
- **Por qué `main.py` es más grande y los services usan `peticion()`:** el proyecto tiene roles (administrador, organizador, colegio)
  y sesión por cookie. `main.py` agrega seguridad, CORS, el frontend compilado y 14 routers; `peticion()` en `api_base.js` envía la
  cookie y maneja los errores en un solo lugar.
- **Agregado fuera de la guía:** `aux_api/` (Express + MySQL), `ia/` (prácticas 1, 3 y 4) y las pruebas (`backend/tests/`, `aux_api/test/`).

## Ejecutar en el computador

**Backend** (desde `backend/`):

```
cd backend
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env          # completa DB_HOST, DB_NAME, DB_USER, DB_PASSWORD, DB_PORT y SECRET_KEY
uvicorn main:app --reload       # http://localhost:8000  ·  Swagger en /docs
```

Base nueva: `python -m scripts.inicializar_bd` (crea las tablas con `scripts/schema.sql` y los datos base) y luego
`python -m scripts.crear_admin` (también desde `backend/`).

**Frontend** (desde `frontend/`, con el backend corriendo):

```
cd frontend
npm install
npm run dev                     # http://localhost:5173  (/api se reenvía al puerto 8000)
```

**Pruebas** (desde `backend/`, con una base PostgreSQL **de prueba**, nunca Neon: se borra en cada corrida):

```
set TEST_DATABASE_URL=postgresql://postgres@localhost:5432/pruebas
python -m pytest tests -q
```

## Publicar el frontend en el backend

FastAPI sirve el frontend compilado desde `backend/app/frontend_dist`. Después de cambiar el frontend:

```
cd frontend
npm run build
# reemplazar el contenido de backend/app/frontend_dist por el de frontend/build
```

## Cómo el frontend usa la API auxiliar

El navegador solo habla con la API principal. Las peticiones a `/api/v1/aux/...` las reenvía `backend/app/api/rutas_aux.py` a Express (`AUX_API_URL`)
con el token de la sesión. Pantallas: **PQRS** (`/pqrs`), **Comunicados** (`/comunicados`) y **Valoraciones** (`/valoraciones`), con los tres roles.
Los módulos `pqrs`, `comunicados` y `valoraciones` se crean solos al arrancar el backend y se asignan a los tres roles.

## Rutas de la API principal (prefijo `/api/v1`)

Generadas de la app; la documentación interactiva está en `/docs`.

| Módulo | Método | Ruta |
|---|---|---|
| Catálogos | `GET` | `/catalogos/categorias` |
| Catálogos | `GET` | `/catalogos/ciudades` |
| Catálogos | `GET` | `/catalogos/grados` |
| Catálogos (CRUD admin) | `GET` | `/admin/catalogos/{tabla}` |
| Catálogos (CRUD admin) | `POST` | `/admin/catalogos/{tabla}` |
| Catálogos (CRUD admin) | `GET` | `/admin/catalogos/{tabla}/{registro_id}` |
| Catálogos (CRUD admin) | `PUT` | `/admin/catalogos/{tabla}/{registro_id}` |
| Catálogos (CRUD admin) | `DELETE` | `/admin/catalogos/{tabla}/{registro_id}` |
| Catálogos (CRUD admin) | `PATCH` | `/admin/catalogos/{tabla}/{registro_id}/estado` |
| Estudiantes | `GET` | `/estudiantes` |
| Estudiantes | `POST` | `/estudiantes` |
| Estudiantes | `GET` | `/estudiantes/{estudiante_id}` |
| Estudiantes | `PUT` | `/estudiantes/{estudiante_id}` |
| Estudiantes | `DELETE` | `/estudiantes/{estudiante_id}` |
| Eventos (organizador) | `GET` | `/organizador/eventos` |
| Eventos (organizador) | `POST` | `/organizador/eventos` |
| Eventos (organizador) | `PUT` | `/organizador/eventos/{evento_id}` |
| Eventos (organizador) | `DELETE` | `/organizador/eventos/{evento_id}` |
| Eventos (organizador) | `POST` | `/organizador/eventos/{evento_id}/enviar` |
| Eventos (colegio) | `GET` | `/colegio/eventos` |
| Eventos (administrador) | `GET` | `/admin/eventos` |
| Eventos (administrador) | `POST` | `/admin/eventos/{evento_id}/cerrar` |
| Eventos (administrador) | `PATCH` | `/admin/eventos/{evento_id}/decision` |
| Inscripciones (organizador) | `GET` | `/organizador/inscripciones` |
| Inscripciones (organizador) | `PATCH` | `/organizador/inscripciones/{inscripcion_id}` |
| Inscripciones (organizador) | `GET` | `/organizador/eventos/{evento_id}/asistencia` |
| Inscripciones (organizador) | `PUT` | `/organizador/eventos/{evento_id}/asistencia` |
| Inscripciones (organizador) | `GET` | `/organizador/eventos/{evento_id}/reporte/colegios.csv` |
| Inscripciones (organizador) | `GET` | `/organizador/eventos/{evento_id}/reporte/estudiantes.csv` |
| Inscripciones (colegio) | `GET` | `/colegio/inscripciones` |
| Inscripciones (colegio) | `POST` | `/colegio/eventos/{evento_id}/inscripcion` |
| Usuarios y roles (administrador) | `GET` | `/admin/roles` |
| Usuarios y roles (administrador) | `GET` | `/admin/usuarios` |
| Usuarios y roles (administrador) | `POST` | `/admin/usuarios` |
| Usuarios y roles (administrador) | `PATCH` | `/admin/usuarios/{usuario_id}` |
| Usuarios y roles (administrador) | `DELETE` | `/admin/usuarios/{usuario_id}` |
| Usuarios y roles (administrador) | `PUT` | `/admin/roles/{rol_id}/modulos` |
| Usuarios y roles (administrador) | `PATCH` | `/admin/usuarios/{usuario_id}/estado` |
| Usuarios y roles (administrador) | `POST` | `/admin/usuarios/{usuario_id}/restablecer` |
| Colegios (organizador) | `GET` | `/organizador/colegios` |
| Colegios (organizador) | `POST` | `/organizador/colegios` |
| Colegios (organizador) | `DELETE` | `/organizador/colegios/{colegio_id}` |
| Colegios (organizador) | `PATCH` | `/organizador/colegios/{colegio_id}/activo` |
| Colegios (administrador) | `GET` | `/admin/colegios` |
| Organizadores (administrador) | `GET` | `/admin/organizadores` |
| Organizadores (administrador) | `PATCH` | `/admin/organizadores/{organizador_id}/activo` |
| Administrador | `GET` | `/admin/resumen` |
| Autenticación | `POST` | `/auth/cambiar-contrasena` |
| Autenticación | `POST` | `/auth/login` |
| Autenticación | `POST` | `/auth/logout` |
| Autenticación | `GET` | `/auth/me` |
| Autenticación | `POST` | `/auth/registro/organizador` |

## Despliegue (Render)

API principal: Web Service del repositorio con:

| Campo | Valor |
|---|---|
| Root Directory | `backend` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `uvicorn main:app --host 0.0.0.0 --port 10000` |
| Variables | `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_PORT`, (opcional `DB_SSLMODE=require`), `SECRET_KEY`, `COOKIE_SECURE=true`, `FORZAR_HTTPS=true`, `FRONTEND_URL`, `AUX_API_URL` (URL de la API auxiliar) |

(10000 es el puerto que Render usa por defecto.)

API auxiliar: otro Web Service del mismo repositorio con **Root Directory `aux_api`** · Build `npm install` · Start `npm start` ·
variables `DB_HOST DB_PORT DB_USER DB_PASSWORD DB_NAME DB_SSL`, `SECRET_KEY` (**la misma** de la API principal) y `CORS_ORIGINS`. Ver `aux_api/README.md`.

## RA1: informes, tablero y móvil

### Informes (`/informes`)
Búsqueda por rango de fechas, estado, categoría, ciudad y texto; descarga en PDF y Excel; envío por correo. Cada rol ve solo su alcance.
Variables de entorno (ver `backend/.env.example`): `SMTP_HOST`, `SMTP_PUERTO`, `SMTP_USUARIO`, `SMTP_CLAVE`, `SMTP_REMITENTE`. Sin ellas el envío responde 503.

### Tablero (`/tablero`)
Power BI incrustado por iframe. Solo administrador y organizador. Variable: `POWERBI_URL` (debe empezar por `https://app.powerbi.com/`).
Datos: ejecutar `backend/scripts/powerbi_vistas.sql` en la base (`psql -v clave=<clave nueva> -f ...`); crea la vista `vw_bi_tablero` y el rol de solo lectura `powerbi_lectura`. Guía: `docs/ra1/GUIA_POWER_BI.md`.
Datos ficticios para demostración: `python backend/scripts/datos_demo.py`.

### Móvil (`mobile/`)
Capacitor 6 sobre la aplicación publicada. APK: workflow `.github/workflows/apk.yml` (Actions → Compilar APK) o Android Studio abriendo `mobile/android`. Ver `mobile/README.md`.

### Pruebas
`cd backend && TEST_DATABASE_URL=postgresql://usuario:clave@localhost:5432/pruebas pytest` (29 pruebas). La base de pruebas se borra y recrea en cada corrida; nunca apuntar a Neon.

## Mejoras futuras

- **Índices** (hoy solo existen los de llaves primarias y `UNIQUE`). Varias consultas filtran por columnas sin índice:
  `evento.id_organizador`, `evento.id_estado`, `inscripcion.id_colegio`, `colegio.id_organizador`, `usuario.id_rol`
  y `auditoria (tabla, registro_id)`. Con los volúmenes actuales no se nota; agregarlos si los datos crecen.
