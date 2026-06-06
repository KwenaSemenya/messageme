<script lang="ts">
	import { goto } from '$app/navigation';
	import { apiLogin } from '$lib/api/client';
	import { setUser } from '$lib/stores/auth';
	import Logo from '$lib/components/Logo.svelte';

	let email = $state('');
	let password = $state('');
	let error = $state('');
	let loading = $state(false);

	async function handleSubmit(e: SubmitEvent) {
		e.preventDefault();
		if (!email || !password) { error = 'Please fill in all fields'; return; }
		loading = true;
		error = '';
		try {
			const data = await apiLogin(email, password);
			setUser(data.user);
			goto('/inbox');
		} catch (err: any) {
			error = err.message ?? 'Login failed';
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
		<h1 class="auth-title">Welcome back</h1>
		<p class="auth-subtitle">Sign in to continue messaging</p>

		<form class="auth-form" onsubmit={handleSubmit}>
			<div class="form-group">
				<label class="label" for="email">Email</label>
				<input id="email" class="input" class:error={!!error} type="email" placeholder="you@example.com" bind:value={email} autocomplete="email" required />
			</div>
			<div class="form-group">
				<label class="label" for="password">Password</label>
				<input id="password" class="input" class:error={!!error} type="password" placeholder="••••••••" bind:value={password} autocomplete="current-password" required />
			</div>

			{#if error}
				<p class="error-msg">
					<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
					{error}
				</p>
			{/if}

			<button type="submit" class="btn btn-primary w-full" disabled={loading} style="padding:12px 20px;font-size:15px">
				{#if loading}<span class="spinner" style="width:16px;height:16px;border-color:rgba(255,255,255,.3);border-top-color:#fff"></span>{/if}
				{loading ? 'Signing in…' : 'Sign in'}
			</button>
		</form>

		<div style="text-align:right;margin-top:12px">
			<a href="/forgot-password" style="font-size:13px;color:var(--brand)">Forgot password?</a>
		</div>

		<p class="auth-footer">Don't have an account? <a href="/register">Sign up</a></p>
	</div>
</div>
