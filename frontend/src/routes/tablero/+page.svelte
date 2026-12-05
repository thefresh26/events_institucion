<script>
	import { onMount } from 'svelte';
	import { obtenerTablero } from '$lib/services/api_reporte.js';
	import Header from '$lib/components/Header.svelte';
	import Card from '$lib/components/Card.svelte';
	import SinDatos from '$lib/components/SinDatos.svelte';
	import { avisar } from '$lib/components/Mensaje.svelte';

	let url = $state(null); // null = cargando, '' = sin configurar
	onMount(async () => {
		try {
			url = (await obtenerTablero()).url;
		} catch (e) {
			url = '';
			avisar(e.message, true);
		}
	});
</script>

<svelte:head><title>Tablero | Conexión Escolar</title></svelte:head>

<Header titulo="Tablero" subtitulo="Indicadores de eventos, inscripciones y asistencia (Power BI)." />
{#if url}
	<!-- La URL viene del servidor (variable POWERBI_URL) y solo se acepta si es de app.powerbi.com -->
	<iframe class="tablero" title="Tablero de indicadores de Conexión Escolar" src={url} allowfullscreen></iframe>
{:else if url === ''}
	<Card><SinDatos texto="El tablero todavía no está publicado. Configura POWERBI_URL en el servidor (ver README)." /></Card>
{/if}

<style>
	.tablero { width: 100%; height: calc(100vh - 190px); min-height: 480px; border: 1px solid var(--bd, #d8dee9); border-radius: 10px; background: #fff; }
</style>
