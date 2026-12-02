# bot.py — parte 2/3

```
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
                try:
                    await bot.set_my_commands(ADMIN_CMDS, scope=BotCommandScopeChat(chat_id=uid))
                except Exception:
                    pass
            print("Comandi registrati")
            return
        except Exception as e:
            print(f"Comandi non registrati ({type(e).__name__})")
            await asyncio.sleep(15)


async def _avvisa_admin(bot):
    testo = ("♻️ <b>Nuova versione attiva</b>\n\n"
             "Il bot è stato aggiornato. Riapri il pannello con /admin: "
             "i pulsanti vecchi possono essere diversi.")
    destinatari = set(config.SUPER_ADMINS)
    for r in await db.all_admins():
        destinatari.add(r["user_id"])
    for uid in destinatari:
        try:
            await bot.send_message(uid, testo)
        except Exception:
            pass


async def avvisa_admin(bot, solo=None):
    testo = ("♻️ <b>Bot ricaricato</b>\n\n"
             "Comandi e pannello sono stati riallineati. Riapri con /admin.")
    destinatari = {solo} if solo else set(config.SUPER_ADMINS)
    if not solo:
        for r in await db.all_admins():
            destinatari.add(r["user_id"])
    for uid in destinatari:
        try:
            await bot.send_message(uid, testo)
        except Exception:
            pass


async def run_once():
    await db.init()

    api = (os.getenv("TELEGRAM_API") or "").strip().rstrip("/") or None
    proxy = (os.getenv("PROXY_URL") or "").strip() or None
    base = api or "https://api.telegram.org"
    getme = f"{base}/bot{config.BOT_TOKEN}/getMe"

    if api:
        print(f"Relay configurato: {api}")

    via_relay = via_direct = via_proxy = False

    if api:
        print("--- TEST R: relay ---")
        via_relay = await _get(getme, None, "telegram via relay")

    if not via_relay:
        print("--- TEST B: telegram diretto ---")
        via_direct = await _get(getme, None, "telegram diretto")

    if not via_relay and not via_direct and proxy:
        print(f"--- TEST C: proxy {_mask(proxy)} ---")
        via_proxy = await _get(getme, proxy, "telegram via proxy")

    if not (via_relay or via_direct or via_proxy):
        print("=== NESSUNA VIA VALIDA ===")
        if not api:
            print("Crea il relay Cloudflare e imposta TELEGRAM_API")
        await db.close()
        return

    if via_relay:
        print("Via scelta: relay")
        session = nuova_sessione(None, api)
        polling_timeout = 20
    elif via_direct:
        print("Via scelta: diretta")
        session = nuova_sessione(None)
        polling_timeout = 30
    else:
        print("Via scelta: proxy")
        session = nuova_sessione(proxy)
        polling_timeout = 30

    bot = Bot(config.BOT_TOKEN, session=session,
              default=DefaultBotProperties(parse_mode=ParseMode.HTML))

    if not await _attendi_rete(bot):
        try:
            await bot.session.close()
        except Exception:
            pass
        await db.close()
        return

    dp = build_dispatcher()
    try:
        await bot.delete_webhook(drop_pending_updates=True)
    except Exception as e:
        print(f"delete_webhook saltato: {type(e).__name__}")

    await _registra_comandi(bot)
    asyncio.create_task(_avvisa_admin(bot))
    print("POLLING ATTIVO")

    try:
        await dp.start_polling(bot, polling_timeout=polling_timeout)
    finally:
        try:
            await bot.session.close()
        except Exception:
            pass
        await db.close()


async def supervisor():
    logging.basicConfig(level=logging.INFO)
    await start_health_once()
    while True:
        try:
```
