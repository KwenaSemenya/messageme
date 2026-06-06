<script lang="ts">
	import { goto } from '$app/navigation';
	import { page } from '$app/stores';
	import { onMount } from 'svelte';
	import { apiRegister } from '$lib/api/client';
	import { setUser } from '$lib/stores/auth';
	import Logo from '$lib/components/Logo.svelte';

	let email = $state('');
	let username = $state('');
	let display_name = $state('');
	let password = $state('');
	let error = $state('');
	let loading = $state(false);
	let inviteToken = $state('');

	onMount(() => {
		const u = new URL(window.location.href);
		inviteToken = u.searchParams.get('invite') ?? '';
	});

	async function handleSubmit(e: SubmitEvent) {
		e.preventDefault();
		if (!email || !username || !display_name || !password) { error = 'Please fill in all fields'; return; }
		if (password.length < 8) { error = 'Password must be at least 8 characters'; return; }
		loading = true;
		error = '';
		try {
			const data = await apiRegister({ email, username, display_name, password });
			setUser(data.user);
			if (inviteToken) {
				goto(`/invite/${inviteToken}`);
			} else {
				goto('/inbox');
			}
		} catch (err: any) {
			error = err.message ?? 'Registration failed';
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
		<h1 class="auth-title">Create account</h1>
		<p class="auth-subtitle">Start messaging in seconds</p>

		<form class="auth-form" onsubmit={handleSubmit}>
			<div class="form-group">
				<label class="label" for="display_name">Display name</label>
				<input id="display_name" class="input" type="text" placeholder="Your name" bind:value={display_name} required />
			</div>
			<div class="form-group">
				<label class="label" for="username">Username</label>
				<input id="username" class="input" type="text" placeholder="username" bind:value={username} autocomplete="username" required />
			</div>
			<div class="form-group">
				<label class="label" for="email">Email</label>
				<input id="email" class="input" type="email" placeholder="you@example.com" bind:value={email} autocomplete="email" required />
			</div>
			<div class="form-group">
				<label class="label" for="password">Password</label>
				<input id="password" class="input" type="password" placeholder="Min. 8 characters" bind:value={password} autocomplete="new-password" required minlength="8" />
			</div>

			{#if error}
				<p class="error-msg">
					<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>
					{error}
				</p>
			{/if}

			<button type="submit" class="btn btn-primary w-full" disabled={loading} style="padding:12px 20px;font-size:15px">
				{#if loading}<span class="spinner" style="width:16px;height:16px;border-color:rgba(255,255,255,.3);border-top-color:#fff"></span>{/if}
				{loading ? 'Creating account…' : 'Create account'}
			</button>
		</form>

		<p class="auth-footer">Already have an account? <a href="/login">Sign in</a></p>
	</div>
</div>
