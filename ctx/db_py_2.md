# db.py — parte 2/5

```
    return dt.datetime.now(dt.timezone.utc)


async def init():
    global _pool
    _pool = await asyncpg.create_pool(config.DATABASE_URL, min_size=1, max_size=5,
                                      ssl=False, command_timeout=30)
    async with _pool.acquire() as c:
        await c.execute(SCHEMA)
        await c.execute("ALTER TABLE assignments ADD COLUMN IF NOT EXISTS thanks_deadline TIMESTAMPTZ")
        await c.execute("ALTER TABLE assignments ADD COLUMN IF NOT EXISTS thanked_at TIMESTAMPTZ")
        for k, v in DEFAULTS.items():
            await c.execute("INSERT INTO settings(key,value) VALUES($1,$2) "
                            "ON CONFLICT(key) DO NOTHING", k, v)
        versione = await c.fetchval("SELECT value FROM settings WHERE key='ph_ver'")
        if (versione or "") != PHRASE_VER:
            for k in FRASI_CHIAVI:
                if k not in DEFAULTS:
                    continue
                await c.execute("UPDATE settings SET value=$2 WHERE key=$1 AND value=$3",
                                k, DEFAULTS[k], VECCHIE_FRASI[k])
            await c.execute("INSERT INTO settings(key,value) VALUES('ph_ver',$1) "
                            "ON CONFLICT(key) DO UPDATE SET value=excluded.value", PHRASE_VER)
        await c.execute("UPDATE settings SET value=$2 WHERE key='joke_api' "
                        "AND (value='' OR value=$1)", VECCHIA_API, NUOVA_API)
        await c.execute("DELETE FROM settings WHERE key='warn_cmd'")


async def close():
    if _pool:
        await _pool.close()


async def log(actor, action, detail=""):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO logs(ts,actor,action,detail) VALUES($1,$2,$3,$4)",
                        now(), actor, action, detail)


async def all_logs(limit=3000):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT g.id, g.ts, g.actor, g.action, g.detail, u.username, u.full_name "
            "FROM logs g LEFT JOIN users u ON u.user_id = g.actor "
            "ORDER BY g.id DESC LIMIT $1", limit)


async def get_setting(key):
    async with _pool.acquire() as c:
        val = await c.fetchval("SELECT value FROM settings WHERE key=$1", key)
    return val if val is not None else DEFAULTS.get(key, "")


async def get_int(key):
    try:
        return int(await get_setting(key))
    except (TypeError, ValueError):
        return int(DEFAULTS.get(key, "0"))


async def get_group_id():
    raw = (await get_setting("group_id") or "").strip()
    if raw and raw != "0":
        try:
            return int(raw)
        except ValueError:
            pass
    return config.GROUP_ID


async def set_setting(key, value):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO settings(key,value) VALUES($1,$2) "
                        "ON CONFLICT(key) DO UPDATE SET value=excluded.value", key, value)


async def is_admin(uid, username=None):
    if uid in config.SUPER_ADMINS:
        return True
    async with _pool.acquire() as c:
        if await c.fetchval("SELECT 1 FROM admins WHERE user_id=$1", uid) is not None:
            return True
        if username:
            return await c.fetchval(
                "SELECT 1 FROM admin_names WHERE lower(username)=lower($1)", username) is not None
    return False


async def add_admin_name(username, by):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO admin_names(username,added_by,added_at) VALUES($1,$2,$3) "
                        "ON CONFLICT(username) DO NOTHING", username.lstrip("@"), by, now())


async def del_admin_name(username):
    async with _pool.acquire() as c:
        await c.execute("DELETE FROM admin_names WHERE lower(username)=lower($1)",
                        username.lstrip("@"))


async def list_admin_names():
    async with _pool.acquire() as c:
        return await c.fetch("SELECT username FROM admin_names ORDER BY added_at")


async def add_admin(uid, username, by):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO admins(user_id,username,added_by,added_at) VALUES($1,$2,$3,$4) "
                        "ON CONFLICT(user_id) DO NOTHING", uid, username, by, now())


async def del_admin(uid):
    async with _pool.acquire() as c:
        await c.execute("DELETE FROM admins WHERE user_id=$1", uid)


async def list_admins():
    async with _pool.acquire() as c:
        return await c.fetch("SELECT user_id, username FROM admins ORDER BY added_at")


async def set_anon_verified(chat_id, user_id):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO anon_verified(chat_id,user_id,verified_at) VALUES($1,$2,$3) "
                        "ON CONFLICT(chat_id) DO UPDATE SET user_id=excluded.user_id, "
                        "verified_at=excluded.verified_at", chat_id, user_id, now())


async def get_anon_verified(chat_id):
    async with _pool.acquire() as c:
        return await c.fetchval("SELECT user_id FROM anon_verified WHERE chat_id=$1", chat_id)


async def clear_anon_verified(chat_id):
    async with _pool.acquire() as c:
        await c.execute("DELETE FROM anon_verified WHERE chat_id=$1", chat_id)


async def clear_anon_by_user(uid):
    async with _pool.acquire() as c:
        await c.execute("DELETE FROM anon_verified WHERE user_id=$1", uid)


async def touch_user(uid, username, full_name):
    async with _pool.acquire() as c:
        await c.execute(
            "INSERT INTO users(user_id,username,full_name,first_seen) VALUES($1,$2,$3,$4) "
            "ON CONFLICT(user_id) DO UPDATE SET username=excluded.username, "
            "full_name=excluded.full_name", uid, username, full_name, now())
        if username:
```
