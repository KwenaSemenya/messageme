<script lang="ts">
	import { goto } from '$app/navigation';
	import { onMount } from 'svelte';
	import { browser } from '$app/environment';

	onMount(() => {
		if (!browser) return;
		const token = localStorage.getItem('access_token');
		goto(token ? '/inbox' : '/login');
	});
</script>

<div class="auth-page">
	<div class="spinner"></div>
</div>
