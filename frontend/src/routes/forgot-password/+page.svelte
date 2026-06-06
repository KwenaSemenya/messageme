<script lang="ts">
	import { apiForgotPassword } from '$lib/api/client';
	import Logo from '$lib/components/Logo.svelte';

	let email = $state('');
	let sent = $state(false);
	let loading = $state(false);
	let error = $state('');

	async function handleSubmit(e: SubmitEvent) {
		e.preventDefault();
		loading = true;
		error = '';
		try {
			await apiForgotPassword(email);
			sent = true;
		} catch {
			error = 'Something went wrong. Please try again.';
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

		{#if sent}
			<div style="text-align:center;padding:16px 0">
				<div style="width:56px;height:56px;background:var(--brand-light);border-radius:50%;display:flex;align-items:center;justify-content:center;margin:0 auto 16px;color:var(--brand)">
					<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>
				</div>
				<h2 style="font-size:20px;font-weight:700;margin-bottom:8px">Check your inbox</h2>
				<p style="font-size:14px;color:var(--text-secondary);margin-bottom:24px">
					If an account exists for <strong>{email}</strong>, a reset link has been sent.
				</p>
				<a href="/login" class="btn btn-primary w-full" style="padding:12px 20px;font-size:15px">Back to sign in</a>
			</div>
		{:else}
			<h1 class="auth-title">Forgot password?</h1>
			<p class="auth-subtitle">Enter your email and we'll send you a reset link</p>

			<form class="auth-form" onsubmit={handleSubmit}>
				<div class="form-group">
					<label class="label" for="email">Email</label>
					<input id="email" class="input" type="email" placeholder="you@example.com" bind:value={email} required />
				</div>

				{#if error}
					<p class="error-msg">{error}</p>
				{/if}

				<button type="submit" class="btn btn-primary w-full" disabled={loading} style="padding:12px 20px;font-size:15px">
					{loading ? 'Sending…' : 'Send reset link'}
				</button>
			</form>

			<p class="auth-footer"><a href="/login">← Back to sign in</a></p>
		{/if}
	</div>
</div>
