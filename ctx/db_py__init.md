# db.py — init

```
async def init():
    global _pool
    _pool = await asyncpg.create_pool(
        config.DATABASE_URL, min_size=1, max_size=5, ssl=False, command_timeout=30)
    async with _pool.acquire() as c:
        await c.execute(SCHEMA)
        await c.execute(
            "ALTER TABLE assignments ADD COLUMN IF NOT EXISTS thanks_deadline TIMESTAMPTZ")
        await c.execute(
            "ALTER TABLE assignments ADD COLUMN IF NOT EXISTS thanked_at TIMESTAMPTZ")
        await c.execute("ALTER TABLE lists ADD COLUMN IF NOT EXISTS scadenza TIMESTAMPTZ")
        for k, v in DEFAULTS.items():
            await c.execute(
                "INSERT INTO settings(key,value) VALUES($1,$2) ON CONFLICT(key) DO NOTHING",
                k, v)
        await c.execute(
            "UPDATE lists SET scadenza = added_at + (s.v::int || ' days')::interval "
            "FROM (SELECT value v FROM settings WHERE key='lista_validita_giorni') s "
            "WHERE lists.scadenza IS NULL AND s.v::int > 0")
        versione = await c.fetchval("SELECT value FROM settings WHERE key='ph_ver'")
        if (versione or "") != PHRASE_VER:
            for k in FRASI_CHIAVI:
                await c.execute(
                    "UPDATE settings SET value=$2 WHERE key=$1 AND value=$3",
                    k, DEFAULTS[k], VECCHIE_FRASI[k])
            await c.execute(
                "INSERT INTO settings(key,value) VALUES('ph_ver',$1) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value", PHRASE_VER)
        await c.execute(
            "UPDATE settings SET value=$2 WHERE key='joke_api' AND (value='' OR value=$1)",
            VECCHIA_API, NUOVA_API)
        await c.execute("DELETE FROM settings WHERE key='warn_cmd'")


```
