<script>
	import { onMount } from 'svelte';
		import { obtenerOpciones, buscarReporte, urlExportar, enviarReporte } from '$lib/services/api_reporte.js';
	import Header from '$lib/components/Header.svelte';
	import Card from '$lib/components/Card.svelte';
	import Boton from '$lib/components/Boton.svelte';
	import Insignia from '$lib/components/Insignia.svelte';
	import TablaDatos from '$lib/components/TablaDatos.svelte';
	import SinDatos from '$lib/components/SinDatos.svelte';
	import { avisar } from '$lib/components/Mensaje.svelte';

	const TAMANO = 200; // filas que pide al servidor por pagina; la tabla las muestra de 10 en 10
	let opciones = $state({ categorias: [], ciudades: [], estados: [] });
	let filtros = $state({ desde: '', hasta: '', estado: '', categoria: '', ciudad: '', q: '' });
	let resultado = $state(null); // { total, pagina, filas }
	let cargando = $state(false);
	let correo = $state('');
	let enviando = $state(false);

	const rangoMalo = $derived(filtros.desde && filtros.hasta && filtros.hasta < filtros.desde);
	const paginas = $derived(resultado ? Math.max(1, Math.ceil(resultado.total / TAMANO)) : 1);

	async function buscar(pagina = 1) {
		if (rangoMalo) return avisar('La fecha final no puede ser anterior a la inicial', true);
		cargando = true;
		try {
			resultado = await buscarReporte(filtros, pagina, TAMANO);
		} catch (e) {
			avisar(e.message, true);
		}
		cargando = false;
	}
	function limpiar() {
		filtros = { desde: '', hasta: '', estado: '', categoria: '', ciudad: '', q: '' };
		buscar();
	}
	async function enviar(formato) {
		if (!correo.includes('@')) return avisar('Escribe un correo válido', true);
		enviando = true;
		try {
			const r = await enviarReporte(formato, correo, filtros);
			avisar(r.mensaje);
		} catch (e) {
			avisar(e.message, true);
		}
		enviando = false;
	}
	onMount(async () => {
		try {
			opciones = await obtenerOpciones();
		} catch (e) {
			avisar(e.message, true);
		}
		buscar();
	});
</script>

<svelte:head><title>Informes | Conexión Escolar</title></svelte:head>

<Header titulo="Informes" subtitulo="Inscripciones y asistencia por evento. Filtra, exporta a PDF o Excel y envía por correo." />
<Card>
	<form class="filtros" onsubmit={(e) => { e.preventDefault(); buscar(); }}>
		<div><label for="d">Evento desde</label><input id="d" type="date" bind:value={filtros.desde} /></div>
		<div><label for="h">Evento hasta</label><input id="h" type="date" bind:value={filtros.hasta} min={filtros.desde} /></div>
		<div><label for="es">Estado de la inscripción</label>
			<select id="es" bind:value={filtros.estado}><option value="">Todos</option>{#each opciones.estados as e}<option value={e}>{e}</option>{/each}</select></div>
		<div><label for="ca">Categoría</label>
			<select id="ca" bind:value={filtros.categoria}><option value="">Todas</option>{#each opciones.categorias as c}<option value={c}>{c}</option>{/each}</select></div>
		<div><label for="ci">Ciudad</label>
			<select id="ci" bind:value={filtros.ciudad}><option value="">Todas</option>{#each opciones.ciudades as c}<option value={c}>{c}</option>{/each}</select></div>
		<div><label for="q">Evento o colegio</label><input id="q" bind:value={filtros.q} maxlength="80" placeholder="Texto a buscar" /></div>
		<div class="acc">
			<Boton tipo="submit" disabled={cargando || rangoMalo}>Buscar</Boton>
			<Boton variante="borde" onclick={limpiar}>Limpiar</Boton>
		</div>
	</form>
	{#if rangoMalo}<p class="err" role="alert">La fecha final no puede ser anterior a la inicial.</p>{/if}
</Card>

<Card class="tabla" style="margin-top:14px">
	{#if resultado}
		<div class="barra">
			<strong>{resultado.total} registros</strong>
			<span>
				<a class="btn s" href={urlExportar('pdf', filtros)} download>Descargar PDF</a>
				<a class="btn s o" href={urlExportar('xlsx', filtros)} download>Descargar Excel</a>
			</span>
		</div>
		<TablaDatos
			filas={resultado.filas}
			porPagina={10}
			vacio="No hay inscripciones con esos criterios."
			columnas={[
				{ t: 'Evento', k: 'evento' }, { t: 'Categoría', k: 'categoria' }, { t: 'Ciudad', k: 'ciudad' }, { t: 'Colegio', k: 'colegio' },
				{ t: 'Estado', k: 'estado_inscripcion' }, { t: 'Fecha del evento', k: 'fecha_evento' }, { t: 'Estudiantes', k: 'estudiantes' },
				{ t: 'Asistentes', k: 'asistentes' }, { t: '% asist.', k: 'pct_asistencia' }
			]}
		>
			{#snippet fila(r)}
				<tr>
					<td><strong>{r.evento}</strong></td><td>{r.categoria}</td><td>{r.ciudad}</td><td>{r.colegio}</td>
					<td><Insignia valor={r.estado_inscripcion} /></td><td>{new Date(r.fecha_evento).toLocaleDateString('es-CO', { dateStyle: 'medium' })}</td>
					<td>{r.estudiantes}</td><td>{r.asistentes}</td><td>{r.pct_asistencia} %</td>
				</tr>
			{/snippet}
		</TablaDatos>
		{#if paginas > 1}
			<div class="barra">
				<Boton variante="borde" pequeno disabled={resultado.pagina <= 1 || cargando} onclick={() => buscar(resultado.pagina - 1)}>Anterior</Boton>
				<span class="mut">Página {resultado.pagina} de {paginas}</span>
				<Boton variante="borde" pequeno disabled={resultado.pagina >= paginas || cargando} onclick={() => buscar(resultado.pagina + 1)}>Siguiente</Boton>
			</div>
		{/if}
	{:else}
		<SinDatos texto="Cargando…" />
	{/if}
</Card>

<Card style="margin-top:14px">
	<h3>Enviar por correo</h3>
	<p class="mut">Se envía el reporte con los mismos criterios de arriba, como archivo adjunto.</p>
	<div class="row">
		<input type="email" bind:value={correo} placeholder="correo@ejemplo.com" aria-label="Correo de destino" maxlength="254" />
		<Boton disabled={enviando} onclick={() => enviar('pdf')}>Enviar PDF</Boton>
		<Boton variante="borde" disabled={enviando} onclick={() => enviar('xlsx')}>Enviar Excel</Boton>
	</div>
</Card>

<style>
	.filtros { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; align-items: end; }
	.acc { display: flex; gap: 8px; }
	.barra { display: flex; justify-content: space-between; align-items: center; gap: 10px; padding: 10px 16px; flex-wrap: wrap; }
	.barra span { display: flex; gap: 8px; align-items: center; }
</style>
