# bot.py — parte 4/6

```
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
    sha = (os.getenv("GITHUB_SHA") or "").strip()
    if sha:
        if await db.get_setting("ultimo_commit") == sha:
            return
        await db.set_setting("ultimo_commit", sha)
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
```
