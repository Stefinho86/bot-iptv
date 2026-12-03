# bot.py — run_once

```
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


```
