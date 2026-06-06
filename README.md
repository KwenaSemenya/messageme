# MessageMe

A real-time 1-on-1 web messaging application built with SvelteKit, FastAPI, and PostgreSQL.

## Features

- **Auth** — Register, login, logout, password reset via email, JWT sessions
- **Invite Links** — Every user has a permanent personal invite link; opening it creates a conversation
- **Inbox** — Conversations sorted by recent activity with unread badges
- **Real-time Messaging** — WebSocket-powered with read receipts and last seen timestamps
- **Profile & Settings** — Edit display name, profile picture, and privacy preferences

## Tech Stack

| Layer    | Technology                        |
|----------|-----------------------------------|
| Frontend | SvelteKit, TypeScript             |
| Backend  | FastAPI, SQLAlchemy, Alembic      |
| Database | PostgreSQL                        |
| Auth     | JWT (access + refresh tokens)     |
| Realtime | WebSockets                        |

## Project Structure

```
MessageMe/
├── frontend/   # SvelteKit app (port 5173)
├── backend/    # FastAPI app (port 8000)
└── README.md
```

## Getting Started

### Prerequisites
- Node.js 18+
- Python 3.11+
- PostgreSQL 14+

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in your values
alembic upgrade head
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
cp .env.example .env   # fill in your values
npm run dev
```
