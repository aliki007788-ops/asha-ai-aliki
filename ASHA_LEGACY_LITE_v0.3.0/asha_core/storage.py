# -*- coding: utf-8 -*-
"""ASHA local persistence. Python 3.8+, standard library only."""
from __future__ import print_function

import os
import re
import sqlite3
import time
import uuid
import secrets
import unicodedata
from contextlib import contextmanager

SCHEMA_VERSION = 1
LOCAL_SCOPE = "local-owner"


def normalize_text(value):
    """Normalize common Persian/Arabic variants for local text search."""
    value = unicodedata.normalize("NFC", value or "")
    value = value.replace("ي", "ی").replace("ى", "ی").replace("ك", "ک")
    value = value.replace("ـ", "")
    value = re.sub(r"[\u064B-\u065F\u0670]", "", value)
    value = value.replace("\u200c", " ")
    return " ".join(value.lower().split())


class Store(object):
    def __init__(self, path):
        self.path = os.path.abspath(path)
        parent = os.path.dirname(self.path)
        if parent and not os.path.isdir(parent):
            os.makedirs(parent)
        self._initialize()

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.path, timeout=15)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA foreign_keys=ON")
            conn.execute("PRAGMA secure_delete=ON")
            conn.execute("PRAGMA journal_mode=DELETE")
            conn.execute("PRAGMA synchronous=FULL")
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _initialize(self):
        with self.connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                created_at INTEGER NOT NULL,
                last_activity INTEGER NOT NULL,
                absolute_expires_at INTEGER NOT NULL,
                idle_timeout_s INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS messages (
                message_id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
                role TEXT NOT NULL CHECK(role IN ('user','assistant','system')),
                content TEXT NOT NULL,
                created_at INTEGER NOT NULL
            );
            CREATE INDEX IF NOT EXISTS ix_messages_session ON messages(session_id, created_at);

            CREATE TABLE IF NOT EXISTS consents (
                consent_id TEXT PRIMARY KEY,
                scope TEXT NOT NULL,
                purpose TEXT NOT NULL,
                allowed_types TEXT NOT NULL,
                granted_at INTEGER NOT NULL,
                expires_at INTEGER NOT NULL,
                revoked_at INTEGER
            );
            CREATE INDEX IF NOT EXISTS ix_consents_scope ON consents(scope, expires_at, revoked_at);

            CREATE TABLE IF NOT EXISTS memories (
                memory_id TEXT PRIMARY KEY,
                lineage_id TEXT NOT NULL,
                content TEXT NOT NULL,
                normalized_content TEXT NOT NULL,
                memory_type TEXT NOT NULL CHECK(memory_type IN ('fact','preference','project','note')),
                scope TEXT NOT NULL,
                consent_id TEXT NOT NULL REFERENCES consents(consent_id),
                source TEXT NOT NULL,
                created_at INTEGER NOT NULL,
                expires_at INTEGER NOT NULL,
                active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1))
            );
            CREATE INDEX IF NOT EXISTS ix_memories_scope ON memories(scope, active, expires_at);
            CREATE INDEX IF NOT EXISTS ix_memories_lineage ON memories(lineage_id);

            CREATE TABLE IF NOT EXISTS learning_examples (
                example_id TEXT PRIMARY KEY,
                question TEXT NOT NULL,
                preferred_answer TEXT NOT NULL,
                created_at INTEGER NOT NULL,
                active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1))
            );

            CREATE TABLE IF NOT EXISTS skills (
                skill_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                version TEXT NOT NULL,
                enabled INTEGER NOT NULL DEFAULT 1 CHECK(enabled IN (0,1)),
                builtin INTEGER NOT NULL DEFAULT 1 CHECK(builtin IN (0,1))
            );

            CREATE TABLE IF NOT EXISTS audit_events (
                event_id TEXT PRIMARY KEY,
                event_type TEXT NOT NULL,
                subject_id TEXT,
                created_at INTEGER NOT NULL
            );
            """)
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version < SCHEMA_VERSION:
                db.execute("PRAGMA user_version={}".format(SCHEMA_VERSION))

    def _audit(self, db, event_type, subject_id=None):
        db.execute("INSERT INTO audit_events VALUES (?,?,?,?)",
                   (uuid.uuid4().hex, event_type, subject_id, int(time.time())))

    def get_session(self, session_id):
        now = int(time.time())
        with self.connect() as db:
            row = db.execute("SELECT session_id FROM sessions WHERE session_id=? AND absolute_expires_at>? AND last_activity + idle_timeout_s>?",
                             (session_id, now, now)).fetchone()
        return row[0] if row else None

    def start_session(self, absolute_ttl_s=86400, idle_timeout_s=7200):
        now = int(time.time())
        absolute_ttl_s = max(300, min(int(absolute_ttl_s), 86400))
        idle_timeout_s = max(60, min(int(idle_timeout_s), 7200))
        session_id = secrets.token_hex(32)
        with self.connect() as db:
            db.execute("INSERT INTO sessions VALUES (?,?,?,?,?)",
                       (session_id, now, now, now + absolute_ttl_s, idle_timeout_s))
            self._audit(db, "session.started", session_id)
        return session_id

    def prune_expired_sessions(self):
        now = int(time.time())
        with self.connect() as db:
            rows = db.execute(
                "SELECT session_id FROM sessions WHERE absolute_expires_at<=? OR last_activity + idle_timeout_s<=?",
                (now, now)).fetchall()
            ids = [row[0] for row in rows]
            db.execute("DELETE FROM sessions WHERE absolute_expires_at<=? OR last_activity + idle_timeout_s<=?",
                       (now, now))
            for sid in ids:
                self._audit(db, "session.expired", sid)
        return len(ids)

    def touch_session(self, session_id):
        now = int(time.time())
        with self.connect() as db:
            cur = db.execute("UPDATE sessions SET last_activity=? WHERE session_id=? AND absolute_expires_at>? AND last_activity + idle_timeout_s>?",
                             (now, session_id, now, now))
            return cur.rowcount == 1

    def session_active(self, session_id):
        now = int(time.time())
        with self.connect() as db:
            row = db.execute("SELECT 1 FROM sessions WHERE session_id=? AND absolute_expires_at>? AND last_activity + idle_timeout_s> ?",
                             (session_id, now, now)).fetchone()
        return row is not None

    def add_message(self, session_id, role, content):
        if role not in ("user", "assistant", "system"):
            raise ValueError("Invalid message role")
        if len(content) > 32000:
            raise ValueError("Message exceeds 32,000 characters")
        with self.connect() as db:
            db.execute("INSERT INTO messages VALUES (?,?,?,?,?)",
                       (uuid.uuid4().hex, session_id, role, content, int(time.time())))

    def get_history(self, session_id, limit=12):
        with self.connect() as db:
            rows = db.execute("SELECT role,content FROM messages WHERE session_id=? ORDER BY created_at DESC LIMIT ?",
                              (session_id, max(1, min(int(limit), 40)))).fetchall()
        return [dict(row) for row in reversed(rows)]

    def clear_session(self, session_id):
        with self.connect() as db:
            cur = db.execute("DELETE FROM sessions WHERE session_id=?", (session_id,))
            if cur.rowcount:
                self._audit(db, "session.cleared", session_id)
            return cur.rowcount == 1

    def grant_memory_consent(self, days=30, purpose="user_requested_memory"):
        days = max(1, min(int(days), 30))
        now = int(time.time())
        consent_id = secrets.token_hex(16)
        with self.connect() as db:
            db.execute("INSERT INTO consents VALUES (?,?,?,?,?,?,NULL)",
                       (consent_id, LOCAL_SCOPE, purpose, "fact,preference,project,note", now, now + days * 86400))
            self._audit(db, "memory.consent.granted", consent_id)
        return consent_id

    def active_consent(self, scope=LOCAL_SCOPE):
        now = int(time.time())
        with self.connect() as db:
            row = db.execute("SELECT consent_id,allowed_types FROM consents WHERE scope=? AND revoked_at IS NULL AND expires_at>? ORDER BY granted_at DESC LIMIT 1",
                             (scope, now)).fetchone()
        return dict(row) if row else None

    def revoke_memory_consent(self, delete_items=False, scope=LOCAL_SCOPE):
        now = int(time.time())
        with self.connect() as db:
            rows = db.execute("SELECT consent_id FROM consents WHERE scope=? AND revoked_at IS NULL", (scope,)).fetchall()
            ids = [row[0] for row in rows]
            db.execute("UPDATE consents SET revoked_at=? WHERE scope=? AND revoked_at IS NULL", (now, scope))
            if delete_items:
                # Delete all records for this scope, including records attached to
                # consents that had already been revoked in an earlier operation.
                db.execute("DELETE FROM memories WHERE scope=?", (scope,))
            self._audit(db, "memory.consent.revoked", scope)
        if delete_items:
            self.vacuum()
        return len(ids)

    def remember(self, content, memory_type="note", days=30, source="explicit_user_command"):
        content = (content or "").strip()
        if not content:
            raise ValueError("متن حافظه خالی است.")
        if memory_type not in ("fact", "preference", "project", "note"):
            raise ValueError("نوع حافظه نامعتبر است.")
        consent = self.active_consent()
        if not consent:
            raise PermissionError("برای ذخیره حافظه ابتدا /consent را اجرا کنید.")
        allowed = set(consent["allowed_types"].split(","))
        if memory_type not in allowed:
            raise PermissionError("این نوع حافظه در رضایت فعلی مجاز نیست.")
        now = int(time.time())
        days = max(1, min(int(days), 30))
        memory_id = secrets.token_hex(8)
        with self.connect() as db:
            db.execute("INSERT INTO memories VALUES (?,?,?,?,?,?,?,?,?,?,1)",
                       (memory_id, memory_id, content, normalize_text(content), memory_type,
                        LOCAL_SCOPE, consent["consent_id"], source, now,
                        min(now + days * 86400, self._consent_expiry(db, consent["consent_id"]))))
            self._audit(db, "memory.created", memory_id)
        return memory_id

    def _consent_expiry(self, db, consent_id):
        row = db.execute("SELECT expires_at FROM consents WHERE consent_id=?", (consent_id,)).fetchone()
        return int(row[0]) if row else int(time.time())

    def search_memories(self, query="", limit=20):
        now = int(time.time())
        q = normalize_text(query)
        with self.connect() as db:
            sql = ("SELECT m.memory_id,m.content,m.memory_type,m.created_at FROM memories m "
                   "JOIN consents c ON c.consent_id=m.consent_id "
                   "WHERE m.scope=? AND m.active=1 AND m.expires_at>? "
                   "AND c.revoked_at IS NULL AND c.expires_at>? ")
            args = [LOCAL_SCOPE, now, now]
            if q:
                # Treat user text literally; do not let % and _ widen a memory search.
                escaped = q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
                sql += "AND m.normalized_content LIKE ? ESCAPE '\\' "
                args.append("%" + escaped + "%")
            sql += "ORDER BY m.created_at DESC LIMIT ?"
            args.append(max(1, min(int(limit), 100)))
            rows = db.execute(sql, args).fetchall()
        return [dict(row) for row in rows]

    def forget(self, memory_id):
        with self.connect() as db:
            row = db.execute("SELECT memory_id FROM memories WHERE memory_id=?", (memory_id,)).fetchone()
            if not row:
                return False
            db.execute("DELETE FROM memories WHERE memory_id=?", (memory_id,))
            self._audit(db, "memory.deleted", memory_id)
        self.vacuum()
        return True

    def vacuum(self):
        conn = sqlite3.connect(self.path, timeout=15)
        try:
            conn.execute("PRAGMA secure_delete=ON")
            conn.execute("VACUUM")
        finally:
            conn.close()

    def save_learning_example(self, question, preferred_answer):
        question = (question or "").strip()
        answer = (preferred_answer or "").strip()
        if not question or not answer:
            raise ValueError("پرسش و پاسخ هر دو لازم‌اند.")
        if len(question) > 4000 or len(answer) > 8000:
            raise ValueError("نمونه آموزشی بیش از حد طولانی است.")
        example_id = secrets.token_hex(8)
        with self.connect() as db:
            db.execute("INSERT INTO learning_examples VALUES (?,?,?,?,1)",
                       (example_id, question, answer, int(time.time())))
            self._audit(db, "learning.example.saved", example_id)
        return example_id

    def list_learning_examples(self, limit=20):
        with self.connect() as db:
            rows = db.execute("SELECT example_id,question,preferred_answer,created_at FROM learning_examples WHERE active=1 ORDER BY created_at DESC LIMIT ?",
                              (max(1, min(int(limit), 100)),)).fetchall()
        return [dict(row) for row in rows]

    def delete_learning_example(self, example_id):
        with self.connect() as db:
            cur = db.execute("DELETE FROM learning_examples WHERE example_id=?", (example_id,))
            if cur.rowcount:
                self._audit(db, "learning.example.deleted", example_id)
            return cur.rowcount == 1

    def register_skill(self, skill_id, title, description, version="0.3.0"):
        with self.connect() as db:
            db.execute("INSERT OR IGNORE INTO skills(skill_id,title,description,version,builtin) VALUES (?,?,?,?,1)",
                       (skill_id, title, description, version))

    def list_skills(self):
        with self.connect() as db:
            rows = db.execute("SELECT skill_id,title,description,version,enabled FROM skills ORDER BY skill_id").fetchall()
        return [dict(row) for row in rows]

    def audit(self, event_type, subject_id=None):
        with self.connect() as db:
            self._audit(db, event_type, subject_id)
