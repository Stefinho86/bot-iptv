# db.py — get_anon_verified

```
async def get_anon_verified(chat_id):
    async with _pool.acquire() as c:
        return await c.fetchval("SELECT user_id FROM anon_verified WHERE chat_id=$1", chat_id)


```
