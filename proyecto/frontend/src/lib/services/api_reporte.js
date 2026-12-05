import { peticion, URL_BASE } from './api_base.js';

// Convierte los criterios del formulario en query string (omite los vacios)
const query = (f) => new URLSearchParams(Object.entries(f).filter(([, v]) => v)).toString();

// GET -> nombres para los selectores (categorias, ciudades, estados)
export const obtenerOpciones = () => peticion('/reportes/opciones');

// GET -> una pagina de resultados { total, pagina, tamano, filas }
export const buscarReporte = (filtros, pagina = 1, tamano = 25) =>
	peticion(`/reportes/inscripciones?${query(filtros)}&pagina=${pagina}&tamano=${tamano}`);

// La descarga se hace con un enlace <a href download>, por eso se devuelve la URL
export const urlExportar = (formato, filtros) => `${URL_BASE}/reportes/inscripciones/exportar?${query({ ...filtros, formato })}`;

// POST -> envia el archivo por correo
export const enviarReporte = (formato, correo, filtros) =>
	peticion('/reportes/inscripciones/enviar', {
		method: 'POST',
		body: { formato, correo, filtros: Object.fromEntries(Object.entries(filtros).filter(([, v]) => v)) }
	});

// GET -> { url } del tablero de Power BI publicado ('' si todavia no esta configurado)
export const obtenerTablero = () => peticion('/tablero');
