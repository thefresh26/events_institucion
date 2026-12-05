import threading
import time
from types import SimpleNamespace

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import Response

from app.api.deps import repo as auth_repo, requerir_rol
from app.core import archivos_reporte, correo
from app.core.config import settings
from app.core.auditoria import ip_de
from app.core.database import Database
from app.models.reporte import EnvioReporte, Filtros, filtros_de_url
from app.repositories.reporte_repo import ReporteRepository

router = APIRouter(prefix="/reportes", tags=["Reportes"])
repo = ReporteRepository()
MAX_EXPORTAR = 10_000        # filas: arriba de esto el archivo pesa y tarda; se pide acotar el rango de fechas
MAX_CORREOS_HORA = 5         # por usuario (evita usar el servidor para enviar correo masivo)
TIPOS = {"pdf": "application/pdf", "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}
_envios: dict[int, list[float]] = {}
_lock = threading.Lock()


def alcance(u=Depends(requerir_rol("administrador", "organizador", "colegio"))):
    """Lo que el usuario puede ver sale del SERVIDOR: admin todo, organizador sus eventos, colegio sus inscripciones."""
    org = auth_repo.obtener_organizador(u.id) if u.rol == "organizador" else None
    col = auth_repo.obtener_colegio(u.id) if u.rol == "colegio" else None
    if (u.rol == "organizador" and org is None) or (u.rol == "colegio" and col is None):
        raise HTTPException(status_code=401, detail="No se pudo validar la sesión")
    return SimpleNamespace(usuario=u, id_organizador=org["id"] if org else None, id_colegio=col["id"] if col else None)


def _datos(f: Filtros, a, limite, desplazamiento=0):
    return repo.buscar(f.model_dump(exclude_none=True), a.id_organizador, a.id_colegio, limite, desplazamiento)


def _archivo(formato: str, f: Filtros, a):
    total, filas = _datos(f, a, MAX_EXPORTAR + 1)
    if total > MAX_EXPORTAR:
        raise HTTPException(status_code=422, detail=f"El reporte tiene {total} registros (máximo {MAX_EXPORTAR}). Acota el rango de fechas.")
    nombre = f"{a.usuario.nombre} {a.usuario.apellido}"
    generar = archivos_reporte.generar_pdf if formato == "pdf" else archivos_reporte.generar_excel
    return generar(filas, f.model_dump(exclude_none=True), nombre), total


def _auditar(a, accion: str, ip):
    with Database().get_connection() as conn:
        cur = conn.cursor()
        cur.execute("INSERT INTO auditoria (id_usuario, accion, tabla, registro_id, ip) VALUES (%s, %s, 'inscripcion', NULL, %s);",
                    (a.usuario.id, accion, ip))


@router.get("/opciones")
def opciones(_=Depends(alcance)):
    return repo.opciones()


@router.get("/inscripciones")
def buscar(f: Filtros = Depends(filtros_de_url), pagina: int = Query(1, ge=1), tamano: int = Query(25, ge=1, le=200), a=Depends(alcance)):
    total, filas = _datos(f, a, tamano, (pagina - 1) * tamano)
    return {"total": total, "pagina": pagina, "tamano": tamano, "filas": filas}


@router.get("/inscripciones/exportar")
def exportar(request: Request, formato: str = Query(..., pattern="^(pdf|xlsx)$"), f: Filtros = Depends(filtros_de_url), a=Depends(alcance)):
    contenido, total = _archivo(formato, f, a)
    _auditar(a, f"exportar_reporte_{formato}", ip_de(request))
    return Response(contenido, media_type=TIPOS[formato], headers={"Content-Disposition": f'attachment; filename="reporte_inscripciones.{formato}"',
                                                                  "X-Total-Registros": str(total)})


@router.post("/inscripciones/enviar")
def enviar(datos: EnvioReporte, request: Request, a=Depends(alcance)):
    ahora = time.time()
    with _lock:
        recientes = [t for t in _envios.get(a.usuario.id, []) if ahora - t < 3600]
        if len(recientes) >= MAX_CORREOS_HORA:
            raise HTTPException(status_code=429, detail="Llegaste al límite de correos por hora. Intenta más tarde.")
        _envios[a.usuario.id] = recientes + [ahora]
    contenido, total = _archivo(datos.formato, datos.filtros, a)
    try:
        correo.enviar(datos.correo, "Reporte de inscripciones y asistencia - Conexión Escolar",
                      f"Hola,\n\nAdjuntamos el reporte solicitado por {a.usuario.nombre} {a.usuario.apellido} ({total} registros).\n\nConexión Escolar",
                      f"reporte_inscripciones.{datos.formato}", contenido, TIPOS[datos.formato])
    except correo.CorreoNoConfigurado:
        raise HTTPException(status_code=503, detail="El envío de correo no está configurado en el servidor")
    except Exception:
        raise HTTPException(status_code=502, detail="No se pudo enviar el correo. Intenta de nuevo.")
    _auditar(a, f"enviar_reporte_{datos.formato}", ip_de(request))
    return {"mensaje": f"Reporte enviado a {datos.correo}", "registros": total}


# ---------------- Tablero (Power BI) ----------------
router_tablero = APIRouter(prefix="/tablero", tags=["Tablero"])
DOMINIO_POWERBI = "https://app.powerbi.com/"


@router_tablero.get("")
def tablero(_=Depends(requerir_rol("administrador", "organizador"))):
    """URL del tablero publicado. Solo se aceptan direcciones de Power BI (no se puede incrustar cualquier sitio)."""
    url = settings.powerbi_url
    return {"url": url if url.startswith(DOMINIO_POWERBI) else ""}
