# db.py — parte 4/12

```
            await c.execute(
                "INSERT INTO settings(key,value) VALUES('ph_ver',$1) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value", PHRASE_VER)
        await c.execute(
            "UPDATE settings SET value=$2 WHERE key='joke_api' AND (value='' OR value=$1)",
            VECCHIA_API, NUOVA_API)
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
```
