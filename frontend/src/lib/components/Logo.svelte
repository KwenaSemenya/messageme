<script lang="ts">
	let { size = 42 } = $props<{ size?: number }>();
</script>

<div class="auth-logo-icon" style="width:{size}px;height:{size}px;border-radius:{size*0.28}px">
	<svg width={size*0.52} height={size*0.52} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
		<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>
	</svg>
</div>
