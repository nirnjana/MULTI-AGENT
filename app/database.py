import json
import sqlite3
from pathlib import Path
from uuid import uuid4


class ConversationStore:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self):
        with self._connect() as db:
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    agent TEXT,
                    sources TEXT NOT NULL DEFAULT '[]',
                    created_at TEXT NOT NULL
                )
                """
            )
            columns = {row[1] for row in db.execute("PRAGMA table_info(messages)").fetchall()}
            if "user_id" not in columns:
                db.execute("ALTER TABLE messages ADD COLUMN user_id INTEGER")
            db.execute(
                "CREATE INDEX IF NOT EXISTS idx_messages_session ON messages(session_id, id)"
            )
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    public_id TEXT NOT NULL UNIQUE,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    password_hash TEXT NOT NULL,
                    is_admin INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                )
                """
            )
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    user_id INTEGER,
                    rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
                    comment TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )
                """
            )
            db.execute(
                """
                CREATE TABLE IF NOT EXISTS escalations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ticket_id TEXT NOT NULL UNIQUE,
                    session_id TEXT NOT NULL,
                    user_id INTEGER,
                    reason TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'open',
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )
                """
            )

    def add(self, session_id, role, content, created_at, agent=None, sources=None, user_id=None):
        with self._connect() as db:
            db.execute(
                "INSERT INTO messages(session_id, role, content, agent, sources, created_at, user_id) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (session_id, role, content, agent, json.dumps(sources or []), created_at, user_id),
            )

    def history(self, session_id: str, limit: int = 12):
        with self._connect() as db:
            rows = db.execute(
                "SELECT role, content, agent, created_at FROM messages WHERE session_id = ? ORDER BY id DESC LIMIT ?",
                (session_id, limit),
            ).fetchall()
        return [dict(row) for row in reversed(rows)]

    def create_user(self, name, email, password_hash, created_at, is_admin=False):
        public_id = str(uuid4())
        try:
            with self._connect() as db:
                cursor = db.execute(
                    "INSERT INTO users(public_id, name, email, password_hash, created_at, is_admin) VALUES (?, ?, ?, ?, ?, ?)",
                    (public_id, name, email.lower(), password_hash, created_at, int(is_admin)),
                )
                user_id = cursor.lastrowid
        except sqlite3.IntegrityError as exc:
            raise ValueError("An account with this email already exists") from exc
        return self.get_user_by_id(user_id)

    def get_user_by_email(self, email):
        with self._connect() as db:
            row = db.execute("SELECT * FROM users WHERE email = ? COLLATE NOCASE", (email,)).fetchone()
        return dict(row) if row else None

    def get_user_by_id(self, user_id):
        with self._connect() as db:
            row = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return dict(row) if row else None

    def user_sessions(self, user_id):
        with self._connect() as db:
            rows = db.execute(
                """SELECT session_id, MAX(created_at) AS updated_at,
                MAX(CASE WHEN role = 'user' THEN content END) AS preview,
                COUNT(*) AS message_count FROM messages WHERE user_id = ?
                GROUP BY session_id ORDER BY updated_at DESC""",
                (user_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    def add_feedback(self, session_id, user_id, rating, comment, created_at):
        with self._connect() as db:
            db.execute(
                "INSERT INTO feedback(session_id, user_id, rating, comment, created_at) VALUES (?, ?, ?, ?, ?)",
                (session_id, user_id, rating, comment, created_at),
            )

    def create_escalation(self, session_id, user_id, reason, created_at):
        ticket_id = f"NOVA-{uuid4().hex[:8].upper()}"
        with self._connect() as db:
            db.execute(
                "INSERT INTO escalations(ticket_id, session_id, user_id, reason, created_at) VALUES (?, ?, ?, ?, ?)",
                (ticket_id, session_id, user_id, reason, created_at),
            )
        return ticket_id

    def analytics(self):
        with self._connect() as db:
            conversations = db.execute("SELECT COUNT(DISTINCT session_id) FROM messages").fetchone()[0]
            messages = db.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
            users = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            open_tickets = db.execute("SELECT COUNT(*) FROM escalations WHERE status = 'open'").fetchone()[0]
            satisfaction = db.execute("SELECT ROUND(AVG(rating), 2) FROM feedback").fetchone()[0]
            agents = db.execute(
                "SELECT agent, COUNT(*) AS count FROM messages WHERE agent IS NOT NULL GROUP BY agent ORDER BY count DESC"
            ).fetchall()
        return {"users": users, "conversations": conversations, "messages": messages,
                "open_escalations": open_tickets, "satisfaction": satisfaction,
                "agent_usage": [dict(row) for row in agents]}
