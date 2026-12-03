# db.py — set_anon_verified

```
async def set_anon_verified(chat_id, user_id):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO anon_verified(chat_id,user_id,verified_at) VALUES($1,$2,$3) "
                        "ON CONFLICT(chat_id) DO UPDATE SET user_id=excluded.user_id, "
                        "verified_at=excluded.verified_at", chat_id, user_id, now())


```
