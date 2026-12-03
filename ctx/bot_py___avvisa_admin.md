# bot.py — _avvisa_admin

```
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


```
