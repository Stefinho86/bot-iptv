# bot.py — build_dispatcher

```
def build_dispatcher() -> Dispatcher:
    for r in (page_router, admin_router, anon_router, user_router):
        r._parent_router = None
    dp = Dispatcher()
    dp.include_router(page_router)
    dp.include_router(admin_router)
    dp.include_router(anon_router)
    dp.include_router(user_router)
    dp.errors.register(_errori)
    return dp


```
