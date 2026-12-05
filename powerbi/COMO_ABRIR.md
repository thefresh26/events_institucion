# Cómo abrir el tablero (proyecto de Power BI, formato .pbip)

Generado automáticamente y NO probado en Power BI Desktop (no estaba disponible donde se generó). Si algo no abre, usa `docs/ra1/GUIA_POWER_BI.md`.

1. Power BI Desktop → Archivo → Opciones → Características de versión preliminar → activar **Formato de proyecto de Power BI (.pbip)** y **Almacenar informe con el formato de metadatos mejorado (PBIR)**. Reiniciar.
2. Archivo → Abrir informe → Examinar → `tablero_conexion_escolar.pbip`.
3. Inicio → Transformar datos → Editar parámetros: poner `Servidor` (host de Neon) y `Base` (normalmente `neondb`).
4. Credenciales: usuario `powerbi_lectura` y la clave que se puso al ejecutar `backend/scripts/powerbi_vistas.sql`. Cifrado activado.
5. Actualizar. Deben verse 4 tarjetas, 6 gráficos y 2 segmentaciones.
6. En el gráfico "Colegios con más estudiantes": panel Filtros → `colegio` → Tipo de filtro "N superiores" = 10, por `Estudiantes inscritos`.
7. Verificar que los KPIs coinciden con la app y que los 2 filtros cambian todo.
8. Archivo → Guardar como `.pbix` (entregable E4) y publicar con la cuenta que corresponda.
