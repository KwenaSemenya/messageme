<script lang="ts">
	import { currentUser } from '$lib/stores/auth';
	import { apiUpdateMe, apiUploadAvatar, apiRegenerateInvite } from '$lib/api/client';
	import Avatar from '$lib/components/Avatar.svelte';
	import { browser } from '$app/environment';
	import { PUBLIC_FRONTEND_URL } from '$env/static/public';

	const FRONTEND = PUBLIC_FRONTEND_URL || (browser ? window.location.origin : 'http://localhost:5173');

	let displayName = $state($currentUser?.display_name ?? '');
	let showLastSeen = $state($currentUser?.show_last_seen ?? true);
	let saving = $state(false);
	let uploading = $state(false);
	let toast = $state('');
	let toastType = $state<'success' | 'error'>('success');
	let fileInput = $state<HTMLInputElement | null>(null);

	const inviteUrl = $derived($currentUser ? `${FRONTEND}/invite/${$currentUser.invite_token}` : '');

	function showToast(msg: string, type: 'success' | 'error' = 'success') {
		toast = msg;
		toastType = type;
		setTimeout(() => (toast = ''), 2500);
	}

	async function saveProfile(e: SubmitEvent) {
		e.preventDefault();
		if (!displayName.trim()) { showToast('Display name cannot be empty', 'error'); return; }
		saving = true;
		try {
			const updated = await apiUpdateMe({ display_name: displayName.trim(), show_last_seen: showLastSeen });
			currentUser.update((u) => u ? { ...u, ...updated } : u);
			showToast('Profile saved!');
		} catch {
			showToast('Failed to save', 'error');
		} finally {
			saving = false;
		}
	}

	async function handleAvatarChange(e: Event) {
		const file = (e.target as HTMLInputElement).files?.[0];
		if (!file) return;
		// Validate
		const allowed = ['image/jpeg', 'image/png', 'image/webp', 'image/gif'];
		if (!allowed.includes(file.type)) { showToast('Only JPEG, PNG, WebP, or GIF allowed', 'error'); return; }
		if (file.size > 5 * 1024 * 1024) { showToast('File exceeds 5MB limit', 'error'); return; }
		uploading = true;
		try {
			const updated = await apiUploadAvatar(file);
			currentUser.update((u) => u ? { ...u, avatar_url: updated.avatar_url } : u);
			showToast('Avatar updated!');
		} catch (err: any) {
			showToast(err.message ?? 'Upload failed', 'error');
		} finally {
			uploading = false;
		}
	}

	async function copyInvite() {
		try {
			await navigator.clipboard.writeText(inviteUrl);
			showToast('Invite link copied!');
		} catch {
			showToast('Could not copy — try manually', 'error');
		}
	}
</script>

<div class="settings-page">
	<h1 style="font-size:22px;font-weight:700;margin-bottom:24px">Profile</h1>

	{#if $currentUser}
		<!-- Avatar -->
		<div class="settings-section">
			<div class="settings-section-title">Photo</div>
			<div style="padding:20px;display:flex;align-items:center;gap:20px">
				<div
					class="avatar-upload"
					onclick={() => fileInput?.click()}
					role="button"
					tabindex="0"
					title="Change photo"
					onkeydown={(e) => e.key === 'Enter' && fileInput?.click()}
				>
					<div class="avatar avatar-lg">
						{#if $currentUser.avatar_url}
							{@const src = $currentUser.avatar_url.startsWith('http') ? $currentUser.avatar_url : `http://localhost:8000${$currentUser.avatar_url}`}
							<img src={src} alt={$currentUser.display_name} />
						{:else}
							{$currentUser.display_name.slice(0, 2).toUpperCase()}
						{/if}
					</div>
					<div class="avatar-upload-overlay">
						{#if uploading}
							<div class="spinner" style="width:20px;height:20px;border-color:rgba(255,255,255,.3);border-top-color:#fff"></div>
						{:else}
							<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/></svg>
						{/if}
					</div>
				</div>
				<div>
					<div style="font-size:15px;font-weight:600">{$currentUser.display_name}</div>
					<div style="font-size:13px;color:var(--text-secondary);margin-top:2px">@{$currentUser.username}</div>
					<button
						class="btn btn-ghost"
						style="margin-top:10px;font-size:13px;padding:6px 14px"
						onclick={() => fileInput?.click()}
					>
						{uploading ? 'Uploading…' : 'Change photo'}
					</button>
				</div>
				<input
					type="file"
					accept="image/jpeg,image/png,image/webp,image/gif"
					style="display:none"
					bind:this={fileInput}
					onchange={handleAvatarChange}
				/>
			</div>
		</div>

		<!-- Profile form -->
		<div class="settings-section">
			<div class="settings-section-title">Info</div>
			<form onsubmit={saveProfile} style="padding:16px 20px;display:flex;flex-direction:column;gap:16px">
				<div class="form-group">
					<label class="label" for="dn">Display name</label>
					<input id="dn" class="input" type="text" bind:value={displayName} required />
				</div>
				<div class="form-group">
					<label class="label" for="uname">Username</label>
					<input id="uname" class="input" type="text" value="@{$currentUser.username}" disabled style="opacity:.6" />
				</div>
				<div class="form-group">
					<label class="label" for="uemail">Email</label>
					<input id="uemail" class="input" type="email" value={$currentUser.email} disabled style="opacity:.6" />
				</div>
				<button type="submit" class="btn btn-primary" style="align-self:flex-start;padding:10px 24px" disabled={saving}>
					{saving ? 'Saving…' : 'Save changes'}
				</button>
			</form>
		</div>

		<!-- Privacy -->
		<div class="settings-section">
			<div class="settings-section-title">Privacy</div>
			<div class="settings-row">
				<div>
					<div class="settings-row-label">Show last seen</div>
					<div class="settings-row-hint">Let others see when you were last active</div>
				</div>
				<label class="toggle">
					<input
						type="checkbox"
						bind:checked={showLastSeen}
						onchange={async () => {
							try {
								const updated = await apiUpdateMe({ show_last_seen: showLastSeen });
								currentUser.update((u) => u ? { ...u, show_last_seen: updated.show_last_seen } : u);
								showToast(showLastSeen ? 'Last seen visible' : 'Last seen hidden');
							} catch {
								showToast('Failed to update', 'error');
							}
						}}
					/>
					<span class="toggle-track"></span>
				</label>
			</div>
		</div>

		<!-- Invite link -->
		<div class="settings-section">
			<div class="settings-section-title">Invite Link</div>
			<div style="padding:16px 20px">
				<div class="invite-box">
					<span class="invite-box-url">{inviteUrl}</span>
					<button class="btn btn-ghost" style="padding:6px 14px;font-size:13px" onclick={copyInvite}>
						<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>
						Copy
					</button>
				</div>
				<p style="font-size:12px;color:var(--text-muted);margin-top:8px">
					Go to <a href="/settings" style="color:var(--brand)">Settings</a> to regenerate your link.
				</p>
			</div>
		</div>
	{/if}
</div>

{#if toast}
	<div class="toast" style="background:{toastType === 'error' ? 'var(--danger)' : 'var(--text-primary)'}">
		{toast}
	</div>
{/if}
