<script lang="ts">
	import { onMount } from 'svelte';
	import { browser } from '$app/environment';
	import { apiGetMe } from '$lib/api/client';
	import { setUser } from '$lib/stores/auth';
	import '../app.css';

	let { children } = $props();

	onMount(async () => {
		if (!browser) return;
		const token = localStorage.getItem('access_token');
		if (token) {
			try {
				const user = await apiGetMe();
				setUser(user);
			} catch {
				setUser(null);
			}
		} else {
			setUser(null);
		}
	});
</script>

{@render children()}
