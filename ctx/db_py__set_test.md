# db.py — set_test

```
async def set_test(lid, ok, note):
    async with _pool.acquire() as c:
        await c.execute("UPDATE lists SET tested=TRUE, test_ok=$1, test_note=$2 WHERE id=$3",
                        ok, (note or "")[:400], lid)


```
