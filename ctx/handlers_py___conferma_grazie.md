# handlers.py — _conferma_grazie

```
async def _conferma_grazie(msg, bot, registrato=True):
    testo = ("🙏 Grazie a te! Ringraziamento registrato."
             if registrato else "🙏 Prego!")
    try:
        await msg.reply(testo, reply_markup=_kbd_privato(await bot.me()),
                        link_preview_options=NO_PREVIEW)
    except Exception:
        pass

```
