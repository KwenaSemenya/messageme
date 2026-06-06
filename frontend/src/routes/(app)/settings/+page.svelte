<script lang="ts">
	import { browser } from '$app/environment';
	import { currentUser } from '$lib/stores/auth';
	import { apiRegenerateInvite } from '$lib/api/client';
	import { PUBLIC_FRONTEND_URL } from '$env/static/public';

	const FRONTEND = PUBLIC_FRONTEND_URL || (browser ? window.location.origin : 'http://localhost:5173');

	let toast = $state('');
	let regenerating = $state(false);
	let confirmRegen = $state(false);

	const inviteUrl = $derived($currentUser ? `${FRONTEND}/invite/${$currentUser.invite_token}` : '');

	function showToast(msg: string) {
		toast = msg;
		setTimeout(() => (toast = ''), 2500);
	}

	async function copyInvite() {
		try {
			await navigator.clipboard.writeText(inviteUrl);
			showToast('Invite link copied!');
		} catch {
			showToast('Could not copy — try manually');
		}
	}

	async function regenInvite() {
		if (!confirmRegen) { confirmRegen = true; return; }
		regenerating = true;
		confirmRegen = false;
		try {
			const updated = await apiRegenerateInvite();
			currentUser.update((u) => u ? { ...u, invite_token: updated.invite_token } : u);
			showToast('Invite link regenerated');
		} catch {
			showToast('Failed to regenerate');
		} finally {
			regenerating = false;
		}
	}
</script>

<div class="settings-page">
	<h1 style="font-size:22px;font-weight:700;margin-bottom:24px">Settings</h1>

	<div class="settings-section">
		<div class="settings-section-title">Invite Link</div>
		<div style="padding:16px 20px">
			<p style="font-size:13px;color:var(--text-secondary);margin-bottom:12px">
				Share your personal invite link to start a conversation with anyone.
			</p>
			<div class="invite-box">
				<span class="invite-box-url">{inviteUrl}</span>
				<button class="btn btn-ghost" style="padding:6px 14px;font-size:13px" onclick={copyInvite}>
					<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
					Copy
				</button>
			</div>
			<div style="margin-top:12px">
				{#if confirmRegen}
					<p style="font-size:13px;color:var(--danger);margin-bottom:8px">
						This will invalidate your current invite link. Are you sure?
					</p>
					<div style="display:flex;gap:8px">
						<button class="btn btn-danger" style="font-size:13px;padding:8px 16px" onclick={regenInvite} disabled={regenerating}>
							{regenerating ? 'Regenerating…' : 'Yes, regenerate'}
						</button>
						<button class="btn btn-ghost" style="font-size:13px;padding:8px 16px" onclick={() => (confirmRegen = false)}>Cancel</button>
					</div>
				{:else}
					<button class="btn btn-ghost" style="font-size:13px;padding:8px 16px;color:var(--danger);border-color:var(--danger)" onclick={regenInvite}>
						<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 4 23 10 17 10"/><polyline points="1 20 1 14 7 14"/><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"/></svg>
						Regenerate link
					</button>
				{/if}
			</div>
		</div>
	</div>

	<div class="settings-section">
		<div class="settings-section-title">Quick links</div>
		<a href="/profile" class="settings-row" style="display:flex;text-decoration:none">
			<div>
				<div class="settings-row-label">Edit profile</div>
				<div class="settings-row-hint">Display name, avatar</div>
			</div>
			<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="var(--text-muted)" stroke-width="2"><polyline points="9 18 15 12 9 6"/></svg>
		</a>
	</div>
</div>

{#if toast}
	<div class="toast">{toast}</div>
{/if}
