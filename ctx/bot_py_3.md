# bot.py — parte 3/6

```
    try:
        cb = getattr(update, "callback_query", None) if update else None
        if cb:
            await cb.answer(f"ERRORE {testo}", show_alert=True)
            return True
        msg = getattr(update, "message", None) if update else None
        if msg:
            await msg.answer(f"<b>ERRORE</b>\n<code>{testo}</code>")
    except Exception:
        pass
    return True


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


async def _get(url, proxy=None, etichetta=""):
    try:
        conn = make_connector(proxy)
        kw = {}
        if proxy and not proxy.startswith("socks"):
            kw["proxy"] = proxy
        async with aiohttp.ClientSession(
                connector=conn, timeout=aiohttp.ClientTimeout(total=20, connect=8)) as s:
            async with s.get(url, **kw) as r:
                corpo = (await r.text())[:90]
                print(f"   {etichetta}: HTTP {r.status} {corpo}")
                return r.status == 200
    except Exception as e:
        print(f"   {etichetta}: {type(e).__name__}")
        return False


async def _attendi_rete(bot) -> bool:
    for i in range(1, 4):
        try:
            me = await bot.me()
            print(f"Avviato come @{me.username}")
            return True
        except Exception as e:
            print(f"Telegram non raggiungibile ({type(e).__name__}), tentativo {i}/3")
            traceback.print_exc()
            await asyncio.sleep(5)
    return False


async def _registra_comandi(bot):
    for tentativo in range(1, 3):
        try:
            await bot.set_my_commands(USER_CMDS, scope=BotCommandScopeDefault())
            for uid in config.SUPER_ADMINS:
```
