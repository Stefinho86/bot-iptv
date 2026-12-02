# db.py — parte 3/5

```
async def touch_user(uid, username, full_name):
    async with _pool.acquire() as c:
        await c.execute(
            "INSERT INTO users(user_id,username,full_name,first_seen) VALUES($1,$2,$3,$4) "
            "ON CONFLICT(user_id) DO UPDATE SET username=excluded.username, "
            "full_name=excluded.full_name", uid, username, full_name, now())
        if username:
            migrato = await c.fetchval(
                "DELETE FROM admin_names WHERE lower(username)=lower($1) RETURNING username",
                username)
            if migrato:
                await c.execute(
                    "INSERT INTO admins(user_id,username,added_at) VALUES($1,$2,$3) "
                    "ON CONFLICT(user_id) DO NOTHING", uid, username, now())


async def get_user(uid):
    async with _pool.acquire() as c:
        return await c.fetchrow("SELECT * FROM users WHERE user_id=$1", uid)


async def set_next(uid, when):
    async with _pool.acquire() as c:
        await c.execute("UPDATE users SET last_request=$1, next_available=$2 WHERE user_id=$3",
                        now(), when, uid)


async def clear_next(uid):
    async with _pool.acquire() as c:
        await c.execute("UPDATE users SET next_available=NULL WHERE user_id=$1", uid)


async def ban(uid, reason):
    async with _pool.acquire() as c:
        await c.execute("UPDATE users SET banned=TRUE, ban_reason=$1 WHERE user_id=$2", reason, uid)


async def unban(uid):
    async with _pool.acquire() as c:
        await c.execute("UPDATE users SET banned=FALSE, ban_reason=NULL WHERE user_id=$1", uid)


async def find_users(q):
    q2 = q.lstrip("@")
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT * FROM users WHERE user_id::text=$1 OR username ILIKE $2 LIMIT 10",
            q2, f"%{q2}%")


async def find_by_username(name):
    async with _pool.acquire() as c:
        return await c.fetchval("SELECT user_id FROM users WHERE username ILIKE $1 LIMIT 1", name)


async def ensure_user(uid):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO users(user_id,first_seen) VALUES($1,$2) "
                        "ON CONFLICT(user_id) DO NOTHING", uid, now())


async def add_list(kind, payload, label, by):
    giorni = await get_int("lista_validita_giorni")
    scad = now() + dt.timedelta(days=giorni) if giorni > 0 else None
    async with _pool.acquire() as c:
        return await c.fetchval(
            "INSERT INTO lists(kind,payload,label,added_by,added_at,scadenza) "
            "VALUES($1,$2,$3,$4,$5,$6) RETURNING id",
            kind, json.dumps(payload, ensure_ascii=False), label, by, now(), scad)


async def lista_simile(kind, payload):
    chiavi = chiavi_lista(kind, payload)
    if not chiavi:
        return None
    async with _pool.acquire() as c:
        righe = await c.fetch(
            "SELECT id, kind, payload, status, label FROM lists WHERE kind=$1 ORDER BY id", kind)
    for r in righe:
        if chiavi & chiavi_lista(kind, json.loads(r["payload"])):
            return r
    return None


async def set_test(lid, ok, note):
    async with _pool.acquire() as c:
        await c.execute("UPDATE lists SET tested=TRUE, test_ok=$1, test_note=$2 WHERE id=$3",
                        ok, (note or "")[:400], lid)


async def free_count():
    async with _pool.acquire() as c:
        return await c.fetchval("SELECT COUNT(*) FROM lists WHERE status='free'")


async def random_free():
    async with _pool.acquire() as c:
        return await c.fetchrow("SELECT * FROM lists WHERE status='free' ORDER BY random() LIMIT 1")


async def random_free_ok():
    async with _pool.acquire() as c:
        return await c.fetchrow(
            "SELECT * FROM lists WHERE status='free' AND test_ok=TRUE ORDER BY random() LIMIT 1")


async def free_lists(limit=15):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT id,kind,label,added_at,scadenza FROM lists WHERE status='free' "
            "ORDER BY id DESC LIMIT $1", limit)


async def payload_of(row):
    return json.loads(row["payload"])


async def assign(lid, uid, expires_at, thanks_deadline=None):
    """Prende la lista solo se è ancora libera. None se qualcuno l'ha già presa."""
    async with _pool.acquire() as c:
        async with c.transaction():
            preso = await c.fetchval(
                "UPDATE lists SET status='assigned' WHERE id=$1 AND status='free' RETURNING id", lid)
            if not preso:
                return None
            return await c.fetchval(
                "INSERT INTO assignments(list_id,user_id,assigned_at,expires_at,thanks_deadline) "
                "VALUES($1,$2,$3,$4,$5) RETURNING id",
                lid, uid, now(), expires_at, thanks_deadline)


async def get_assignment(aid):
    async with _pool.acquire() as c:
        return await c.fetchrow("SELECT * FROM assignments WHERE id=$1", aid)


async def pending_thanks(uid):
    async with _pool.acquire() as c:
        return await c.fetchrow(
            "SELECT a.*, l.kind FROM assignments a LEFT JOIN lists l ON l.id=a.list_id "
            "WHERE a.user_id=$1 AND a.revoked=FALSE AND a.thanked_at IS NULL "
            "AND a.thanks_deadline IS NOT NULL AND a.thanks_deadline > $2 "
            "ORDER BY a.id DESC LIMIT 1", uid, now())


async def ultima_non_ringraziata(uid):
    """Ultima consegna ancora senza ringraziamento, anche se il tempo è scaduto."""
    async with _pool.acquire() as c:
        return await c.fetchrow(
            "SELECT a.*, l.kind FROM assignments a LEFT JOIN lists l ON l.id=a.list_id "
```
