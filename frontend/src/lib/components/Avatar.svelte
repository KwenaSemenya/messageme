<script lang="ts">
	const API = import.meta.env.PUBLIC_API_URL?.replace('/api', '') ?? 'http://localhost:8000';

	let {
		src = null,
		name = '?',
		size = 'md',
		online = false,
	} = $props<{
		src?: string | null;
		name?: string;
		size?: 'sm' | 'md' | 'lg';
		online?: boolean;
	}>();

	const initials = $derived(
		name
			.split(' ')
			.map((w) => w[0]?.toUpperCase())
			.slice(0, 2)
			.join('')
	);

	const fullSrc = $derived(
		src
			? src.startsWith('http')
				? src
				: `${API}${src}`
			: null
	);
</script>

<div class="conv-avatar">
	<div class={`avatar avatar-${size}`}>
		{#if fullSrc}
			<img src={fullSrc} alt={name} />
		{:else}
			{initials}
		{/if}
	</div>
	{#if online}
		<span class="online-dot"></span>
	{/if}
</div>
