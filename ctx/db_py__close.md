# db.py — close

```
async def close():
    if _pool:
        await _pool.close()


```
