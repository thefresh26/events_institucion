"""Datos FICTICIOS para probar reportes y el tablero (correos @demo-conexion.com). Idempotente: si ya existen, no repite.
Uso (desde backend/, con el .env listo):
    python -m scripts.datos_demo                 # ~25 eventos, 12 colegios
    python -m scripts.datos_demo --eventos 400 --colegios 60   # volumen para medir tiempos de los reportes
Todos los usuarios demo tienen la contrasena  Demo2026x  (solo para pruebas)."""
import argparse
import random
from datetime import datetime, timedelta, timezone

from app.core.database import Database
from app.core.security import hash_password

CLAVE = "Demo2026x"
NOMBRES = ["Ana", "Luis", "Marta", "Pedro", "Sofía", "Diego", "Laura", "Camilo", "Valeria", "Andrés", "Isabela", "Mateo"]
APELLIDOS = ["Pérez", "Gómez", "Rojas", "Díaz", "Vargas", "Castro", "Mora", "Silva", "Ortiz", "Reyes"]
TIPOS_EVENTO = ["Feria de ciencias", "Torneo intercolegiado", "Muestra cultural", "Olimpiada de matemáticas", "Concurso de robótica", "Jornada ambiental"]


def main(n_eventos: int, n_colegios: int):
    r = random.Random(2026)
    clave = hash_password(CLAVE)
    with Database().get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT count(*) AS n FROM usuario WHERE correo LIKE '%@demo-conexion.com';")
        if c.fetchone()["n"]:
            print("Ya hay datos demo (correos @demo-conexion.com); no se repite."); return
        c.execute("SELECT id, nombre FROM categoria_evento WHERE estado = true;"); cats = [x["id"] for x in c.fetchall()]
        c.execute("SELECT id FROM ciudad WHERE estado = true;"); ciudades = [x["id"] for x in c.fetchall()]
        c.execute("SELECT id FROM grado WHERE estado = true;"); grados = [x["id"] for x in c.fetchall()]
        c.execute("SELECT id, nombre FROM estado_evento;"); est_ev = {x["nombre"]: x["id"] for x in c.fetchall()}
        c.execute("SELECT id, nombre FROM estado_inscripcion;"); est_in = {x["nombre"]: x["id"] for x in c.fetchall()}
        c.execute("SELECT id FROM rol WHERE nombre = %s;", ("administrador",)); rol_admin = c.fetchone()["id"]
        c.execute("SELECT id FROM rol WHERE nombre = %s;", ("organizador",)); rol_org = c.fetchone()["id"]
        c.execute("SELECT id FROM rol WHERE nombre = %s;", ("colegio",)); rol_col = c.fetchone()["id"]

        def usuario(rol, correo, nombre, apellido):
            c.execute("INSERT INTO usuario (id_rol, correo, contrasena, nombre, apellido, activo) VALUES (%s,%s,%s,%s,%s,true) RETURNING id;",
                      (rol, correo, clave, nombre, apellido)); return c.fetchone()["id"]

        admin = usuario(rol_admin, "admin@demo-conexion.com", "Administrador", "Demo")
        orgs = []
        for k in range(3):
            u = usuario(rol_org, f"organizador{k + 1}@demo-conexion.com", "Organizador", f"Demo {k + 1}")
            c.execute("INSERT INTO organizador (id_usuario, nombre, nit, telefono) VALUES (%s,%s,%s,%s) RETURNING id;",
                      (u, f"Fundación Educativa {k + 1}", f"900{k + 1}00001-{k}", "3000000000")); orgs.append(c.fetchone()["id"])
        colegios = []  # (id_colegio, id_organizador)
        for k in range(n_colegios):
            o = orgs[k % 3]
            u = usuario(rol_col, f"colegio{k + 1}@demo-conexion.com", "Colegio", f"Demo {k + 1}")
            c.execute("INSERT INTO colegio (id_usuario, id_ciudad, id_organizador, nombre, nit, direccion, telefono) VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING id;",
                      (u, r.choice(ciudades), o, f"Colegio {r.choice(APELLIDOS)} {k + 1}", f"800{k + 1:06d}-1", "Calle 1 # 2-3", "3100000000"))
            colegios.append((c.fetchone()["id"], o))
        alumnos = {}  # id_colegio -> [id_estudiante]
        for cid, _ in colegios:
            alumnos[cid] = []
            for j in range(r.randint(15, 30)):
                c.execute("INSERT INTO estudiante (id_colegio, id_grado, nombre, apellido) VALUES (%s,%s,%s,%s) RETURNING id;",
                          (cid, r.choice(grados), r.choice(NOMBRES), f"{r.choice(APELLIDOS)} {j + 1}")); alumnos[cid].append(c.fetchone()["id"])
        hoy = datetime.now(timezone.utc)
        n_insc = 0
        for k in range(n_eventos):
            o = orgs[k % 3]
            inicio = hoy + timedelta(days=r.randint(-330, 60))
            estado = r.choices(["publicado", "cerrado", "pendiente", "borrador", "rechazado"], [6, 3, 1, 1, 1])[0]
            if inicio < hoy and estado == "publicado": estado = "cerrado"
            if inicio > hoy and estado == "cerrado": estado = "publicado"  # un evento futuro no puede estar cerrado
            c.execute("""INSERT INTO evento (id_organizador, id_categoria, id_ciudad, id_estado, id_aprobador, nombre, descripcion, lugar,
                         fecha_inicio, fecha_fin, cupo_colegios, cupo_estudiantes, fecha_aprobacion)
                         VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id;""",
                      (o, r.choice(cats), r.choice(ciudades), est_ev[estado], admin if estado in ("publicado", "cerrado") else None,
                       f"{r.choice(TIPOS_EVENTO)} {k + 1}", "Evento de demostración", "Coliseo municipal", inicio, inicio + timedelta(hours=6),
                       r.randint(5, 15), r.randint(10, 25), inicio - timedelta(days=10) if estado in ("publicado", "cerrado") else None))
            ev = c.fetchone()["id"]
            if estado not in ("publicado", "cerrado"): continue
            propios = [cid for cid, org in colegios if org == o]
            for cid in r.sample(propios, min(len(propios), r.randint(2, 8))):
                est = r.choices(["aceptada", "pendiente", "rechazada"], [6, 2, 1])[0]
                c.execute("INSERT INTO inscripcion (id_evento, id_colegio, id_estado) VALUES (%s,%s,%s) RETURNING id;", (ev, cid, est_in[est]))
                ins = c.fetchone()["id"]; n_insc += 1
                if est == "rechazada": continue
                pasado = inicio < hoy
                for al in r.sample(alumnos[cid], r.randint(3, min(12, len(alumnos[cid])))):
                    c.execute("INSERT INTO inscripcion_estudiante (id_inscripcion, id_estudiante, asistio) VALUES (%s,%s,%s);",
                              (ins, al, pasado and est == "aceptada" and r.random() < 0.82))
    print(f"Datos demo listos: {n_eventos} eventos, {len(colegios)} colegios, {n_insc} inscripciones. Contrasena: {CLAVE}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--eventos", type=int, default=25); p.add_argument("--colegios", type=int, default=12)
    a = p.parse_args(); main(a.eventos, a.colegios)
