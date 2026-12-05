-- Vista para el tablero de Power BI (RA1) + usuario de SOLO LECTURA que solo ve esa vista.
-- Uso (la contrasena NO queda en el archivo; se pasa al ejecutar):
--   psql "<cadena de conexion de Neon con el usuario dueño>" -v clave='LaContrasenaDePowerBI' -f scripts/powerbi_vistas.sql
-- Una sola vista plana: cada fila es "evento x inscripcion" (los eventos sin inscripciones salen con colegio vacio).
-- Asi los dos filtros (periodo y categoria) afectan a los 4 KPIs y a los 6 graficos sin relaciones adicionales.
-- No incluye estudiantes, correos, documentos ni ids internos: solo datos agregables y nombres de instituciones.
CREATE OR REPLACE VIEW vw_bi_tablero AS
SELECT dense_rank() OVER (ORDER BY e.fecha_inicio, e.id) AS num_evento,   -- numero de negocio, no el id de la base
       e.nombre                      AS evento,
       ca.nombre                     AS categoria,
       ci.nombre                     AS ciudad,
       d.nombre                      AS departamento,
       o.nombre                      AS organizador,
       ee.nombre                     AS estado_evento,
       e.fecha_inicio::date          AS fecha_evento,
       to_char(e.fecha_inicio, 'YYYY-MM') AS periodo,
       e.cupo_colegios, e.cupo_estudiantes,
       c.nombre                      AS colegio,
       ei.nombre                     AS estado_inscripcion,
       coalesce(s.inscritos, 0)      AS estudiantes_inscritos,
       coalesce(s.asistentes, 0)     AS asistentes
FROM evento e
JOIN estado_evento ee      ON ee.id = e.id_estado
JOIN categoria_evento ca   ON ca.id = e.id_categoria
JOIN ciudad ci             ON ci.id = e.id_ciudad
JOIN departamento d        ON d.id = ci.id_departamento
JOIN organizador o         ON o.id = e.id_organizador
LEFT JOIN inscripcion i    ON i.id_evento = e.id AND i.estado = true
LEFT JOIN estado_inscripcion ei ON ei.id = i.id_estado
LEFT JOIN colegio c        ON c.id = i.id_colegio
LEFT JOIN (SELECT id_inscripcion, count(*) AS inscritos, count(*) FILTER (WHERE asistio) AS asistentes
           FROM inscripcion_estudiante WHERE estado = true GROUP BY id_inscripcion) s ON s.id_inscripcion = i.id
WHERE e.estado = true AND ee.nombre IN ('publicado', 'cerrado');

DO $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'powerbi_lectura') THEN
    CREATE ROLE powerbi_lectura LOGIN;
  END IF;
END $$;
ALTER ROLE powerbi_lectura PASSWORD :'clave';
REVOKE ALL ON ALL TABLES IN SCHEMA public FROM powerbi_lectura;
GRANT USAGE ON SCHEMA public TO powerbi_lectura;
GRANT SELECT ON vw_bi_tablero TO powerbi_lectura;
