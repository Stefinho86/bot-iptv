# db.py — utenti_con_assegnazioni

```
async def utenti_con_assegnazioni():
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT u.user_id, u.username, u.full_name, COUNT(a.id) AS tot "
            "FROM assignments a JOIN users u ON u.user_id=a.user_id "
            "GROUP BY u.user_id, u.username, u.full_name "
            "ORDER BY COALESCE(u.full_name, u.username)")


```
