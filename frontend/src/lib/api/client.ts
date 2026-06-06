import { browser } from '$app/environment';
import { goto } from '$app/navigation';
import { PUBLIC_API_URL } from '$env/static/public';

const BASE = PUBLIC_API_URL || 'http://localhost:8000/api';

function getTokens() {
	if (!browser) return { access: null, refresh: null };
	return {
		access: localStorage.getItem('access_token'),
		refresh: localStorage.getItem('refresh_token'),
	};
}

function setTokens(access: string, refresh: string) {
	localStorage.setItem('access_token', access);
	localStorage.setItem('refresh_token', refresh);
}

export function clearTokens() {
	localStorage.removeItem('access_token');
	localStorage.removeItem('refresh_token');
}

async function refreshTokens(): Promise<boolean> {
	const { refresh } = getTokens();
	if (!refresh) return false;
	try {
		const res = await fetch(`${BASE}/auth/refresh`, {
			method: 'POST',
			headers: { 'Content-Type': 'application/json' },
			body: JSON.stringify({ refresh_token: refresh }),
		});
		if (!res.ok) return false;
		const data = await res.json();
		setTokens(data.access_token, data.refresh_token);
		return true;
	} catch {
		return false;
	}
}

export async function apiFetch(
	path: string,
	options: RequestInit & { skipAuth?: boolean } = {}
): Promise<Response> {
	const { access } = getTokens();
	const headers: Record<string, string> = {
		...(options.body && !(options.body instanceof FormData)
			? { 'Content-Type': 'application/json' }
			: {}),
		...(options.headers as Record<string, string>),
	};
	if (access && !options.skipAuth) {
		headers['Authorization'] = `Bearer ${access}`;
	}

	let res = await fetch(`${BASE}${path}`, { ...options, headers });

	if (res.status === 401 && !options.skipAuth) {
		const ok = await refreshTokens();
		if (ok) {
			const { access: newAccess } = getTokens();
			headers['Authorization'] = `Bearer ${newAccess}`;
			res = await fetch(`${BASE}${path}`, { ...options, headers });
		} else {
			clearTokens();
			goto('/login');
		}
	}
	return res;
}

// ── Auth ────────────────────────────────────────────────────────────
export async function apiRegister(payload: {
	email: string;
	username: string;
	password: string;
	display_name: string;
}) {
	const res = await apiFetch('/auth/register', {
		method: 'POST',
		body: JSON.stringify(payload),
		skipAuth: true,
	});
	const data = await res.json();
	if (!res.ok) throw new Error(data.detail ?? 'Registration failed');
	setTokens(data.access_token, data.refresh_token);
	return data;
}

export async function apiLogin(email: string, password: string) {
	const res = await apiFetch('/auth/login', {
		method: 'POST',
		body: JSON.stringify({ email, password }),
		skipAuth: true,
	});
	const data = await res.json();
	if (!res.ok) throw new Error(data.detail ?? 'Login failed');
	setTokens(data.access_token, data.refresh_token);
	return data;
}

export async function apiForgotPassword(email: string) {
	const res = await apiFetch('/auth/forgot-password', {
		method: 'POST',
		body: JSON.stringify({ email }),
		skipAuth: true,
	});
	return res.json();
}

export async function apiResetPassword(token: string, new_password: string) {
	const res = await apiFetch('/auth/reset-password', {
		method: 'POST',
		body: JSON.stringify({ token, new_password }),
		skipAuth: true,
	});
	const data = await res.json();
	if (!res.ok) throw new Error(data.detail ?? 'Reset failed');
	return data;
}

// ── Users ────────────────────────────────────────────────────────────
export async function apiGetMe() {
	const res = await apiFetch('/users/me');
	if (!res.ok) throw new Error('Failed to load user');
	return res.json();
}

export async function apiUpdateMe(payload: { display_name?: string; show_last_seen?: boolean }) {
	const res = await apiFetch('/users/me', { method: 'PATCH', body: JSON.stringify(payload) });
	const data = await res.json();
	if (!res.ok) throw new Error(data.detail ?? 'Update failed');
	return data;
}

export async function apiUploadAvatar(file: File) {
	const form = new FormData();
	form.append('file', file);
	const res = await apiFetch('/users/me/avatar', { method: 'POST', body: form });
	const data = await res.json();
	if (!res.ok) throw new Error(data.detail ?? 'Upload failed');
	return data;
}

export async function apiRegenerateInvite() {
	const res = await apiFetch('/users/me/regenerate-invite', { method: 'POST' });
	const data = await res.json();
	if (!res.ok) throw new Error(data.detail ?? 'Failed');
	return data;
}

// ── Conversations ────────────────────────────────────────────────────
export async function apiListConversations() {
	const res = await apiFetch('/conversations');
	if (!res.ok) throw new Error('Failed to load conversations');
	return res.json();
}

export async function apiGetMessages(convId: string) {
	const res = await apiFetch(`/conversations/${convId}/messages`);
	if (!res.ok) throw new Error('Failed to load messages');
	return res.json();
}

export async function apiMarkRead(convId: string) {
	const res = await apiFetch(`/conversations/${convId}/read`, { method: 'POST' });
	return res.json();
}

export async function apiUseInvite(token: string) {
	const res = await apiFetch(`/conversations/invite/${token}`, { method: 'POST' });
	const data = await res.json();
	if (!res.ok) throw new Error(data.detail ?? 'Invalid invite');
	return data;
}
