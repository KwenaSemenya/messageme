<script lang="ts">
	import { conversations } from '$lib/stores/conversations';
	import { currentUser } from '$lib/stores/auth';
</script>

<div class="empty-state">
	<div class="empty-state-icon">
		<svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
			<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
		</svg>
	</div>
	<h3>Select a conversation</h3>
	<p>Choose a conversation from the sidebar, or share your invite link to start chatting with someone.</p>
	{#if $currentUser}
		<a href="/settings" class="btn btn-primary" style="margin-top:8px">Get my invite link</a>
	{/if}
</div>
