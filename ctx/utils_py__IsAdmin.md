# utils.py — IsAdmin

```
class IsAdmin(BaseFilter):
    async def __call__(self, event) -> bool:
        try:
            user, sc, chat = _event_parts(event)
            if not user:
                return False
            if user.id == ANON_ID:
                if not sc:
                    return False
                return await anon_is_admin(sc.id)
            return await db.is_admin(user.id, user.username)
        except Exception as e:
            print(f"IsAdmin: {type(e).__name__}: {e}")
            return False


```
