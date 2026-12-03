# utils.py — anon_is_admin

```
async def anon_is_admin(chat_id) -> bool:
    try:
        uid = await db.get_anon_verified(chat_id)
        if not uid:
            return False
        return await db.is_admin(uid)
    except Exception as e:
        print(f"anon_is_admin: {type(e).__name__}: {e}")
        return False


```
