<script lang="ts">
	import { onMount, onDestroy, tick } from 'svelte';
	import { browser } from '$app/environment';
	import { page } from '$app/stores';
	import { currentUser } from '$lib/stores/auth';
	import { conversations } from '$lib/stores/conversations';
	import { apiGetMessages, apiMarkRead } from '$lib/api/client';
	import Avatar from '$lib/components/Avatar.svelte';
	import type { Message, ConversationOut } from '$lib/types';
	import { PUBLIC_WS_URL, PUBLIC_API_URL } from '$env/static/public';

	const WS_BASE = PUBLIC_WS_URL || 'ws://localhost:8000';
	const API_BASE = (PUBLIC_API_URL || 'http://localhost:8000/api').replace('/api', '');

	const convId = $derived($page.params.id);
	const conv = $derived($conversations.find((c) => c.id === convId) as ConversationOut | undefined);

	let messages = $state<Message[]>([]);
	let draft = $state('');
	let ws = $state<WebSocket | null>(null);
	let messagesEl = $state<HTMLElement | null>(null);
	let typing = $state(false);
	let otherTyping = $state(false);
	let typingTimer: ReturnType<typeof setTimeout>;
	let otherOnline = $state(false);
	let otherLastSeen = $state<string | null>(null);
	let loaded = $state(false);

	// Re-init when convId changes
	$effect(() => {
		if (!browser || !convId) return;
		loaded = false;
		messages = [];
		init(convId);
		return () => {
			ws?.close();
		};
	});

	async function init(id: string) {
		try {
			const data = await apiGetMessages(id);
			messages = data;
			await tick();
			scrollToBottom();
		} catch {
			// handled
		} finally {
			loaded = true;
		}
		connectWS(id);
		apiMarkRead(id).catch(() => {});
	}

	function connectWS(id: string) {
		ws?.close();
		const token = localStorage.getItem('access_token');
		if (!token) return;
		const sock = new WebSocket(`${WS_BASE}/ws/${id}?token=${encodeURIComponent(token)}`);

		sock.onopen = () => { otherOnline = false; };

		sock.onmessage = async (e) => {
			const data = JSON.parse(e.data);
			if (data.type === 'message') {
				const exists = messages.find((m) => m.id === data.id);
				if (!exists) {
					messages = [...messages, data as Message];
					await tick();
					scrollToBottom();
				}
				if (data.sender_id !== $currentUser?.id) {
					sock.send(JSON.stringify({ type: 'read' }));
				}
				// Update sidebar preview
				conversations.update((convs) =>
					convs.map((c) =>
						c.id === id
							? { ...c, last_message: data, unread_count: data.sender_id !== $currentUser?.id ? 0 : c.unread_count }
							: c
					)
				);
			} else if (data.type === 'read_receipt') {
				messages = messages.map((m) =>
					m.id === data.message_id ? { ...m, read_at: data.read_at } : m
				);
			} else if (data.type === 'typing') {
				otherTyping = data.typing;
				if (data.typing) {
					await tick();
					scrollToBottom();
				}
			} else if (data.type === 'presence') {
				otherOnline = data.online;
				otherLastSeen = data.last_seen;
			}
		};

		sock.onerror = () => {};
		sock.onclose = () => {
			// Attempt reconnect after 3s if page is still active
			setTimeout(() => {
				if (document.visibilityState === 'visible') connectWS(id);
			}, 3000);
		};

		ws = sock;
	}

	function sendMessage() {
		const content = draft.trim();
		if (!content || !ws || ws.readyState !== WebSocket.OPEN) return;
		ws.send(JSON.stringify({ type: 'message', content }));
		draft = '';
		sendTyping(false);
	}

	function sendTyping(isTyping: boolean) {
		if (!ws || ws.readyState !== WebSocket.OPEN) return;
		ws.send(JSON.stringify({ type: 'typing', typing: isTyping }));
	}

	function handleKeydown(e: KeyboardEvent) {
		if (e.key === 'Enter' && !e.shiftKey) {
			e.preventDefault();
			sendMessage();
		} else {
			if (!typing) { typing = true; sendTyping(true); }
			clearTimeout(typingTimer);
			typingTimer = setTimeout(() => { typing = false; sendTyping(false); }, 2000);
		}
	}

	function scrollToBottom() {
		if (messagesEl) messagesEl.scrollTop = messagesEl.scrollHeight;
	}

	function formatTime(dateStr: string) {
		return new Date(dateStr).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
	}

	function formatLastSeen(dateStr: string | null) {
		if (!dateStr) return '';
		const d = new Date(dateStr);
		const now = new Date();
		const diff = now.getTime() - d.getTime();
		if (diff < 60_000) return 'last seen just now';
		if (diff < 3_600_000) return `last seen ${Math.floor(diff / 60_000)}m ago`;
		if (d.toDateString() === now.toDateString()) return `last seen today at ${d.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}`;
		return `last seen ${d.toLocaleDateString([], { month: 'short', day: 'numeric' })}`;
	}

	function isMine(msg: Message) {
		return msg.sender_id === $currentUser?.id;
	}

	// Group messages by sender proximity
	function shouldShowAvatar(i: number) {
		if (i === 0) return true;
		return messages[i].sender_id !== messages[i - 1].sender_id;
	}

	onDestroy(() => {
		ws?.close();
		clearTimeout(typingTimer);
	});
</script>

{#if conv}
	<!-- Header -->
	<div class="chat-header">
		<Avatar src={conv.other_user.avatar_url} name={conv.other_user.display_name} online={otherOnline} />
		<div class="chat-header-info">
			<div class="chat-header-name">{conv.other_user.display_name}</div>
			<div class="chat-header-status">
				{#if otherOnline}
					<span style="color:var(--online);font-weight:500">● Online</span>
				{:else if conv.other_user.show_last_seen}
					{formatLastSeen(otherLastSeen ?? conv.other_user.last_seen)}
				{:else}
					<span>@{conv.other_user.username}</span>
				{/if}
			</div>
		</div>
	</div>

	<!-- Messages -->
	<div class="messages-container" bind:this={messagesEl}>
		{#if !loaded}
			<div style="display:flex;justify-content:center;padding:40px">
				<div class="spinner"></div>
			</div>
		{:else if messages.length === 0}
			<div class="empty-state" style="flex:1">
				<div class="empty-state-icon">
					<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
				</div>
				<h3>Start the conversation</h3>
				<p>Say hi to {conv.other_user.display_name}!</p>
			</div>
		{:else}
			{#each messages as msg, i (msg.id)}
				{@const mine = isMine(msg)}
				<div style="display:flex;flex-direction:column;align-items:{mine ? 'flex-end' : 'flex-start'}">
					<div class="message {mine ? 'mine' : 'theirs'}">
						{msg.content}
					</div>
					<div class="message-meta {mine ? 'mine' : 'theirs'}">
						<span>{formatTime(msg.sent_at)}</span>
						{#if mine}
							<span class="tick {msg.read_at ? 'read' : ''}">
								{#if msg.read_at}✓✓{:else}✓{/if}
							</span>
						{/if}
					</div>
				</div>
			{/each}

			{#if otherTyping}
				<div class="typing-indicator">
					<span class="typing-dot"></span>
					<span class="typing-dot"></span>
					<span class="typing-dot"></span>
				</div>
			{/if}
		{/if}
	</div>

	<!-- Input bar -->
	<div class="chat-input-bar">
		<textarea
			class="chat-input"
			placeholder="Type a message…"
			bind:value={draft}
			onkeydown={handleKeydown}
			rows="1"
		></textarea>
		<button
			class="send-btn"
			onclick={sendMessage}
			disabled={!draft.trim()}
			aria-label="Send message"
		>
			<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>
		</button>
	</div>

{:else if loaded}
	<div class="empty-state">
		<p>Conversation not found.</p>
		<a href="/inbox" class="btn btn-ghost" style="margin-top:12px">Back to inbox</a>
	</div>
{:else}
	<div style="display:flex;justify-content:center;align-items:center;height:100%">
		<div class="spinner" style="width:32px;height:32px"></div>
	</div>
{/if}
