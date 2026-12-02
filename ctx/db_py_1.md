# db.py — parte 1/12

```
import datetime as dt
import json

import asyncpg

import config
from services import chiavi_lista

SCHEMA = """
CREATE TABLE IF NOT EXISTS admins(
  user_id BIGINT PRIMARY KEY, username TEXT, added_by BIGINT, added_at TIMESTAMPTZ NOT NULL);

CREATE TABLE IF NOT EXISTS admin_names(
  username TEXT PRIMARY KEY, added_by BIGINT, added_at TIMESTAMPTZ NOT NULL);

CREATE TABLE IF NOT EXISTS users(
  user_id BIGINT PRIMARY KEY, username TEXT, full_name TEXT, first_seen TIMESTAMPTZ NOT NULL,
  last_request TIMESTAMPTZ, next_available TIMESTAMPTZ,
  banned BOOLEAN NOT NULL DEFAULT FALSE, ban_reason TEXT);

CREATE TABLE IF NOT EXISTS lists(
  id SERIAL PRIMARY KEY, kind TEXT NOT NULL, payload JSONB NOT NULL, label TEXT,
  status TEXT NOT NULL DEFAULT 'free', added_by BIGINT, added_at TIMESTAMPTZ NOT NULL,
  tested BOOLEAN NOT NULL DEFAULT FALSE, test_ok BOOLEAN NOT NULL DEFAULT FALSE, test_note TEXT,
    scadenza TIMESTAMPTZ);

CREATE TABLE IF NOT EXISTS assignments(
  id SERIAL PRIMARY KEY, list_id INTEGER NOT NULL, user_id BIGINT NOT NULL,
  assigned_at TIMESTAMPTZ NOT NULL, expires_at TIMESTAMPTZ, revoked BOOLEAN NOT NULL DEFAULT FALSE,
  thanks_deadline TIMESTAMPTZ, thanked_at TIMESTAMPTZ);

CREATE TABLE IF NOT EXISTS anon_verified(
  chat_id BIGINT PRIMARY KEY, user_id BIGINT NOT NULL, verified_at TIMESTAMPTZ NOT NULL);

CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);

CREATE TABLE IF NOT EXISTS logs(
  id SERIAL PRIMARY KEY, ts TIMESTAMPTZ NOT NULL, actor BIGINT, action TEXT NOT NULL, detail TEXT);

CREATE INDEX IF NOT EXISTS idx_lists_status ON lists(status);
CREATE INDEX IF NOT EXISTS idx_assign_user ON assignments(user_id);
CREATE INDEX IF NOT EXISTS idx_assign_when ON assignments(assigned_at DESC);
"""

DEFAULTS = {
    "cooldown_days": "7",
    "enabled": "1",
    "send_proof": "1",
    "max_attempts": "3",
    "anon_ttl_min": "120",
    "group_id": "0",
    "group_only": "1",
    "group_link": "",
    "thanks_min": "10",
    "lista_validita_giorni": "30",
    "silenzio_on": "0",
    "silenzio_da": "00:00",
    "silenzio_a": "07:00",
    "sil_totale": "0",
    "sil_g_liste": "1",
```
