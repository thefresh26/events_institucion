from app.core.database import Database

# Reporte "Inscripciones y asistencia por evento". Une 8 tablas: inscripcion, evento, estado_inscripcion, categoria_evento,
# ciudad (del evento), organizador, colegio y inscripcion_estudiante (agregada). Solo valores descriptivos: ningun id sale al usuario.
BASE = """
    FROM inscripcion i
    JOIN evento e ON e.id = i.id_evento
    JOIN estado_inscripcion ei ON ei.id = i.id_estado
    JOIN categoria_evento ca ON ca.id = e.id_categoria
    JOIN ciudad ci ON ci.id = e.id_ciudad
    JOIN organizador o ON o.id = e.id_organizador
    JOIN colegio c ON c.id = i.id_colegio
    LEFT JOIN (SELECT id_inscripcion, count(*) AS inscritos, count(*) FILTER (WHERE asistio) AS asistentes
               FROM inscripcion_estudiante WHERE estado = true GROUP BY id_inscripcion) s ON s.id_inscripcion = i.id
"""
COLUMNAS = """
    e.nombre AS evento, ca.nombre AS categoria, ci.nombre AS ciudad, o.nombre AS organizador, c.nombre AS colegio,
    ei.nombre AS estado_inscripcion, e.fecha_inicio AS fecha_evento,
    coalesce(s.inscritos, 0) AS estudiantes, coalesce(s.asistentes, 0) AS asistentes,
    CASE WHEN coalesce(s.inscritos, 0) = 0 THEN 0 ELSE round(100.0 * coalesce(s.asistentes, 0) / s.inscritos, 1) END AS pct_asistencia
"""


class ReporteRepository:
    def __init__(self):
        self.db = Database()

    @staticmethod
    def _donde(f: dict, id_organizador: int | None, id_colegio: int | None):
        """Condiciones y valores. Todo va como parametro (%s): nunca se concatena lo que escribe el usuario."""
        cond, val = ["i.estado = true", "e.estado = true"], []
        if id_organizador is not None:  # el alcance sale del servidor, no del cliente
            cond.append("e.id_organizador = %s"); val.append(id_organizador)
        if id_colegio is not None:
            cond.append("i.id_colegio = %s"); val.append(id_colegio)
        if f.get("desde"):
            cond.append("e.fecha_inicio >= %s"); val.append(f["desde"])
        if f.get("hasta"):
            cond.append("e.fecha_inicio < (%s::date + 1)"); val.append(f["hasta"])
        if f.get("estado"):
            cond.append("ei.nombre = %s"); val.append(f["estado"])
        if f.get("categoria"):
            cond.append("ca.nombre = %s"); val.append(f["categoria"])
        if f.get("ciudad"):
            cond.append("ci.nombre = %s"); val.append(f["ciudad"])
        if f.get("q"):
            cond.append("(e.nombre ILIKE %s OR c.nombre ILIKE %s)"); val += [f"%{f['q']}%"] * 2
        return " AND ".join(cond), val

    def buscar(self, f: dict, id_organizador=None, id_colegio=None, limite=50, desplazamiento=0):
        donde, val = self._donde(f, id_organizador, id_colegio)
        with self.db.get_connection() as conn:
            cur = conn.cursor()
            cur.execute(f"SELECT count(*) AS n {BASE} WHERE {donde};", val)
            total = cur.fetchone()["n"]
            cur.execute(f"SELECT {COLUMNAS} {BASE} WHERE {donde} ORDER BY e.fecha_inicio DESC, e.nombre, c.nombre LIMIT %s OFFSET %s;",
                        val + [limite, desplazamiento])
            return total, cur.fetchall()

    def opciones(self):
        """Valores para los selectores del formulario (nombres, no ids)."""
        with self.db.get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT nombre FROM categoria_evento WHERE estado = true ORDER BY nombre;")
            categorias = [r["nombre"] for r in cur.fetchall()]
            cur.execute("SELECT nombre FROM ciudad WHERE estado = true ORDER BY nombre;")
            ciudades = [r["nombre"] for r in cur.fetchall()]
            cur.execute("SELECT nombre FROM estado_inscripcion WHERE estado = true ORDER BY id;")
            estados = [r["nombre"] for r in cur.fetchall()]
            return {"categorias": categorias, "ciudades": ciudades, "estados": estados}
