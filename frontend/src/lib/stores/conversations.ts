import { writable } from 'svelte/store';
import type { ConversationOut } from '$lib/types';

export const conversations = writable<ConversationOut[]>([]);
export const activeConvId = writable<string | null>(null);
