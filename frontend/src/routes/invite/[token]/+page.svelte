<script lang="ts">
	import { goto } from '$app/navigation';
	import { page } from '$app/stores';
	import { onMount } from 'svelte';
	import { browser } from '$app/environment';
	import { apiUseInvite } from '$lib/api/client';
	import { currentUser } from '$lib/stores/auth';
	import Logo from '$lib/components/Logo.svelte';

	let status = $state<'loading' | 'redirecting' | 'error'>('loading');
	let errorMsg = $state('');
	const token = $derived($page.params.token);

	onMount(async () => {
		if (!browser) return;
		const accessToken = localStorage.getItem('access_token');
		if (!accessToken) {
			// Not logged in — redirect to register with invite context
			goto(`/register?invite=${token}`);
			return;
		}
		try {
			const conv = await apiUseInvite(token);
			status = 'redirecting';
			goto(`/conversation/${conv.id}`);
		} catch (err: any) {
			status = 'error';
			errorMsg = err.message ?? 'Invalid invite link';
		}
	});
</script>

<div class="auth-page">
	<div class="auth-card" style="text-align:center">
		<div class="auth-logo" style="justify-content:center">
			<Logo />
			<span class="auth-logo-text">MessageMe</span>
		</div>

		{#if status === 'loading' || status === 'redirecting'}
			<div style="display:flex;flex-direction:column;align-items:center;gap:16px;padding:24px 0">
				<div class="spinner" style="width:32px;height:32px;border-width:3px"></div>
				<p style="color:var(--text-secondary);font-size:14px">
					{status === 'redirecting' ? 'Opening conversation…' : 'Processing invite…'}
				</p>
			</div>
		{:else}
			<div style="padding:24px 0">
				<div style="width:56px;height:56px;background:#fee2e2;border-radius:50%;display:flex;align-items:center;justify-content:center;margin:0 auto 16px;color:var(--danger)">
					<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/></svg>
				</div>
				<h2 style="font-size:18px;font-weight:700;margin-bottom:8px">Invite error</h2>
				<p style="font-size:14px;color:var(--text-secondary);margin-bottom:24px">{errorMsg}</p>
				<a href="/inbox" class="btn btn-primary">Go to inbox</a>
			</div>
		{/if}
	</div>
</div>
