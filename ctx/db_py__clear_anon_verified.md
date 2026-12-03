# db.py — clear_anon_verified

```
async def clear_anon_verified(chat_id):
    async with _pool.acquire() as c:
        await c.execute("DELETE FROM anon_verified WHERE chat_id=$1", chat_id)


```
