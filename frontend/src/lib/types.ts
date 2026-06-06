export interface User {
	id: string;
	email: string;
	username: string;
	display_name: string;
	avatar_url: string | null;
	invite_token: string;
	show_last_seen: boolean;
	last_seen: string | null;
	created_at: string;
}

export interface UserPublic {
	id: string;
	username: string;
	display_name: string;
	avatar_url: string | null;
	last_seen: string | null;
	show_last_seen: boolean;
}

export interface Message {
	id: string;
	conversation_id: string;
	sender_id: string;
	content: string;
	sent_at: string;
	read_at: string | null;
}

export interface ConversationOut {
	id: string;
	other_user: UserPublic;
	last_message: Message | null;
	unread_count: number;
	created_at: string;
}
