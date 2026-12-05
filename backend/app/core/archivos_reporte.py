"""Genera el PDF y el Excel del reporte con formato corporativo: logo, encabezado, pie con paginacion,
fecha de generacion y usuario que lo solicito. No lleva identificadores internos."""
import io
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from openpyxl import Workbook
from openpyxl.drawing.image import Image as XlImage
from openpyxl.styles import Alignment, Font, PatternFill
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfgen import canvas as lienzo
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle

AZUL, DORADO = "#1F3864", "#B8860B"
LOGO = Path(__file__).resolve().parents[3] / "frontend" / "static" / "logo.png"
TITULO = "Inscripciones y asistencia por evento"
ENCABEZADOS = ["Evento", "Categoría", "Ciudad", "Organizador", "Colegio", "Estado", "Fecha del evento", "Estudiantes", "Asistentes", "% asist."]
ZONA = ZoneInfo("America/Bogota")


def _fila(r):
    return [r["evento"], r["categoria"], r["ciudad"], r["organizador"], r["colegio"], r["estado_inscripcion"],
            r["fecha_evento"].astimezone(ZONA).strftime("%d/%m/%Y"), r["estudiantes"], r["asistentes"], float(r["pct_asistencia"])]


def _ahora():
    return datetime.now(ZONA).strftime("%d/%m/%Y %H:%M")


def _criterios(f: dict) -> str:
    nombres = {"desde": "Desde", "hasta": "Hasta", "estado": "Estado", "categoria": "Categoría", "ciudad": "Ciudad", "q": "Búsqueda"}
    partes = [f"{n}: {f[k]}" for k, n in nombres.items() if f.get(k)]
    return "; ".join(partes) or "Sin filtros"


class LienzoPaginado(lienzo.Canvas):
    """Canvas que conoce el total de paginas para escribir "Pagina X de Y" en el pie."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k); self._estados = []

    def showPage(self):
        self._estados.append(dict(self.__dict__)); self._startPage()

    def save(self):
        total = len(self._estados)
        for e in self._estados:
            self.__dict__.update(e)
            self.setFont("Helvetica", 8); self.setFillColor(colors.HexColor("#44546A"))
            self.drawRightString(self._pagesize[0] - 1.2 * cm, 0.8 * cm, f"Página {self._pageNumber} de {total}")
            super().showPage()
        super().save()


def generar_pdf(filas, filtros: dict, solicitante: str) -> bytes:
    buf = io.BytesIO()
    pagina = landscape(A4)
    doc = BaseDocTemplate(buf, pagesize=pagina, leftMargin=1.2 * cm, rightMargin=1.2 * cm, topMargin=2.9 * cm, bottomMargin=1.6 * cm,
                          title=TITULO, author="Conexión Escolar")
    fecha = _ahora()

    def decorar(c, d):
        w, h = pagina
        if LOGO.is_file():
            c.drawImage(str(LOGO), 1.2 * cm, h - 2.4 * cm, width=2.1 * cm, height=1.43 * cm, mask="auto")
        c.setFillColor(colors.HexColor(AZUL)); c.setFont("Helvetica-Bold", 15)
        c.drawString(3.6 * cm, h - 1.4 * cm, "Conexión Escolar")
        c.setFont("Helvetica", 10); c.setFillColor(colors.HexColor("#44546A"))
        c.drawString(3.6 * cm, h - 1.95 * cm, TITULO)
        c.setStrokeColor(colors.HexColor(DORADO)); c.setLineWidth(1.5); c.line(1.2 * cm, h - 2.6 * cm, w - 1.2 * cm, h - 2.6 * cm)
        c.setFont("Helvetica", 8); c.setFillColor(colors.HexColor("#44546A"))
        c.drawString(1.2 * cm, 0.8 * cm, f"Generado el {fecha} por {solicitante}")

    doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f")], onPage=decorar)])
    est = getSampleStyleSheet()
    celda = ParagraphStyle("c", parent=est["Normal"], fontSize=7.5, leading=9)
    elems = [Paragraph(f"<b>Criterios:</b> {_criterios(filtros)} &nbsp;&nbsp; <b>Registros:</b> {len(filas)}", est["Normal"]), Spacer(1, 6)]
    datos = [ENCABEZADOS] + [[Paragraph(str(v), celda) if i < 6 else v for i, v in enumerate(_fila(r))] for r in filas]
    anchos = [5.2, 2.6, 2.6, 3.6, 5.0, 2.0, 2.4, 1.9, 1.8, 1.6]
    t = Table(datos, colWidths=[a * cm for a in anchos], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(AZUL)), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 7.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F5FA")]),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#B8C2D0")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (7, 0), (-1, -1), "RIGHT")]))
    elems.append(t)
    doc.build(elems, canvasmaker=LienzoPaginado)
    return buf.getvalue()


def generar_excel(filas, filtros: dict, solicitante: str) -> bytes:
    wb = Workbook(); ws = wb.active; ws.title = "Reporte"
    if LOGO.is_file():
        img = XlImage(str(LOGO)); img.width, img.height = 76, 52; ws.add_image(img, "A1")
    ws["C1"] = "Conexión Escolar"; ws["C1"].font = Font(size=16, bold=True, color="1F3864")
    ws["C2"] = TITULO; ws["C2"].font = Font(size=11, color="44546A")
    ws["C3"] = f"Criterios: {_criterios(filtros)}"
    ws["C4"] = f"Generado el {_ahora()} por {solicitante}"
    ws.append([]); ws.append(ENCABEZADOS)
    cab = ws.max_row
    for c in ws[cab]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F3864"); c.alignment = Alignment(horizontal="center")
    for r in filas:
        ws.append(_fila(r))
    for i, ancho in enumerate([34, 14, 14, 22, 32, 12, 16, 12, 11, 10], start=1):
        ws.column_dimensions[chr(64 + i)].width = ancho
    ws.freeze_panes = ws.cell(row=cab + 1, column=1)
    ws.auto_filter.ref = f"A{cab}:J{ws.max_row}"
    ws.oddFooter.center.text = "Página &P de &N"; ws.oddFooter.right.text = "Conexión Escolar"
    ws.page_setup.orientation = "landscape"
    ws.print_title_rows = f"{cab}:{cab}"
    buf = io.BytesIO(); wb.save(buf)
    return buf.getvalue()
