<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { apiResetPassword } from '$lib/api/client';
	import Logo from '$lib/components/Logo.svelte';

	let token = $state('');
	let password = $state('');
	let confirm = $state('');
	let error = $state('');
	let success = $state(false);
	let loading = $state(false);

	onMount(() => {
		const u = new URL(window.location.href);
		token = u.searchParams.get('token') ?? '';
		if (!token) goto('/login');
	});

	async function handleSubmit(e: SubmitEvent) {
		e.preventDefault();
		if (password.length < 8) { error = 'Password must be at least 8 characters'; return; }
		if (password !== confirm) { error = 'Passwords do not match'; return; }
		loading = true; error = '';
		try {
			await apiResetPassword(token, password);
			success = true;
			setTimeout(() => goto('/login'), 2000);
		} catch (err: any) {
			error = err.message ?? 'Reset failed';
		} finally {
			loading = false;
		}
	}
</script>

<div class="auth-page">
	<div class="auth-card">
		<div class="auth-logo">
			<Logo />
			<span class="auth-logo-text">MessageMe</span>
		</div>
		<h1 class="auth-title">Set new password</h1>
		<p class="auth-subtitle">Choose a strong password</p>

		{#if success}
			<div style="text-align:center;padding:16px 0;color:var(--success);font-weight:600">
				Password reset! Redirecting to login…
			</div>
		{:else}
			<form class="auth-form" onsubmit={handleSubmit}>
				<div class="form-group">
					<label class="label" for="pw">New password</label>
					<input id="pw" class="input" type="password" placeholder="Min. 8 characters" bind:value={password} required minlength="8" />
				</div>
				<div class="form-group">
					<label class="label" for="cpw">Confirm password</label>
					<input id="cpw" class="input" type="password" placeholder="Repeat password" bind:value={confirm} required />
				</div>
				{#if error}
					<p class="error-msg">{error}</p>
				{/if}
				<button type="submit" class="btn btn-primary w-full" disabled={loading} style="padding:12px;font-size:15px">
					{loading ? 'Saving…' : 'Reset password'}
				</button>
			</form>
		{/if}
	</div>
</div>
