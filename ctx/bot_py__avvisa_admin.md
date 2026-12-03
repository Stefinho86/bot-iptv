# bot.py — avvisa_admin

```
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


```
