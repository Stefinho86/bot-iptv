# utils.py — AnonUnverified

```
class AnonUnverified(BaseFilter):
    async def __call__(self, event) -> bool:
        try:
            user, sc, chat = _event_parts(event)
            if not user or user.id != ANON_ID or not sc:
                return False
            gid = await db.get_group_id()
            if gid and sc.id != gid:
                return False
            return not await anon_is_admin(sc.id)
        except Exception:
            return False


```
