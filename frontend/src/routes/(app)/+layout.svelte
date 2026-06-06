<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { browser } from '$app/environment';
	import { page } from '$app/stores';
	import { currentUser, authLoading } from '$lib/stores/auth';
	import { conversations } from '$lib/stores/conversations';
	import { clearTokens, apiListConversations } from '$lib/api/client';
	import Avatar from '$lib/components/Avatar.svelte';
	import Logo from '$lib/components/Logo.svelte';

	let { children } = $props();
	let loadingConvs = $state(true);

	const currentPath = $derived($page.url.pathname);

	onMount(async () => {
		if (!browser) return;
		const token = localStorage.getItem('access_token');
		if (!token) { goto('/login'); return; }
	});

	$effect(() => {
		if (!$authLoading && !$currentUser) {
			goto('/login');
		}
		if ($currentUser && loadingConvs) {
			loadConversations();
		}
	});

	async function loadConversations() {
		try {
			const data = await apiListConversations();
			conversations.set(data);
		} catch {
			// handled
		} finally {
			loadingConvs = false;
		}
	}

	function logout() {
		clearTokens();
		currentUser.set(null);
		goto('/login');
	}

	function formatTime(dateStr: string) {
		const d = new Date(dateStr);
		const now = new Date();
		const diff = now.getTime() - d.getTime();
		if (diff < 60_000) return 'now';
		if (diff < 3_600_000) return `${Math.floor(diff / 60_000)}m`;
		if (d.toDateString() === now.toDateString()) return d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
		if (diff < 7 * 86_400_000) return d.toLocaleDateString([], { weekday: 'short' });
		return d.toLocaleDateString([], { month: 'short', day: 'numeric' });
	}

	function isActiveConv(convId: string) {
		return currentPath === `/conversation/${convId}`;
	}
</script>

{#if $authLoading}
	<div class="auth-page"><div class="spinner" style="width:32px;height:32px"></div></div>
{:else if $currentUser}
	<div class="app-shell">
		<!-- Sidebar -->
		<aside class="sidebar">
			<div class="sidebar-header">
				<div style="display:flex;align-items:center;gap:8px">
					<div style="width:32px;height:32px;background:var(--brand);border-radius:8px;display:flex;align-items:center;justify-content:center">
						<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
					</div>
					<span class="sidebar-title">MessageMe</span>
				</div>
				<div class="sidebar-actions">
					<a href="/settings" class="icon-btn" title="Settings">
						<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>
					</a>
				</div>
			</div>

			<div class="sidebar-body">
				{#if loadingConvs}
					<div style="display:flex;justify-content:center;padding:32px">
						<div class="spinner"></div>
					</div>
				{:else if $conversations.length === 0}
					<div style="padding:32px 16px;text-align:center">
						<div style="width:56px;height:56px;background:var(--brand-light);border-radius:50%;display:flex;align-items:center;justify-content:center;margin:0 auto 12px;color:var(--brand)">
							<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
						</div>
						<p style="font-size:14px;font-weight:600;color:var(--text-primary);margin-bottom:4px">No conversations yet</p>
						<p style="font-size:13px;color:var(--text-secondary)">Share your invite link to start chatting</p>
						<a href="/settings" style="display:inline-block;margin-top:16px;font-size:13px;color:var(--brand);font-weight:500">Get invite link →</a>
					</div>
				{:else}
					{#each $conversations as conv (conv.id)}
						<a href="/conversation/{conv.id}" class="conv-item" class:active={isActiveConv(conv.id)}>
							<Avatar src={conv.other_user.avatar_url} name={conv.other_user.display_name} />
							<div class="conv-info">
								<div class="conv-name truncate">{conv.other_user.display_name}</div>
								<div class="conv-preview">
									{#if conv.last_message}
										{conv.last_message.content}
									{:else}
										<span style="font-style:italic">New conversation</span>
									{/if}
								</div>
							</div>
							<div class="conv-meta">
								{#if conv.last_message}
									<span class="conv-time">{formatTime(conv.last_message.sent_at)}</span>
								{/if}
								{#if conv.unread_count > 0}
									<span class="badge">{conv.unread_count > 99 ? '99+' : conv.unread_count}</span>
								{/if}
							</div>
						</a>
					{/each}
				{/if}
			</div>

			<div class="sidebar-footer">
				<a href="/profile" style="display:flex;align-items:center;gap:10px;padding:8px;border-radius:var(--radius-md);transition:background .1s" onmouseenter={(e) => (e.currentTarget as HTMLElement).style.background='var(--surface-3)'} onmouseleave={(e) => (e.currentTarget as HTMLElement).style.background=''}>
					<Avatar src={$currentUser.avatar_url} name={$currentUser.display_name} size="sm" />
					<div style="flex:1;min-width:0">
						<div style="font-size:13px;font-weight:600;truncate">{$currentUser.display_name}</div>
						<div style="font-size:11px;color:var(--text-muted);truncate">@{$currentUser.username}</div>
					</div>
					<button onclick={logout} class="icon-btn" title="Sign out" style="flex-shrink:0">
						<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
					</button>
				</a>
			</div>
		</aside>

		<!-- Main content -->
		<main class="main-panel">
			{@render children()}
		</main>
	</div>
{/if}
