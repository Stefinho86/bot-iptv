# handlers.py — _conferma_grazie

```
async def _conferma_grazie(msg, bot, registrato=True):
    testo = ("🙏 Grazie a te! Ringraziamento registrato."
             if registrato else "🙏 Prego!")
    await _rispondi(msg, testo, _kbd_privato(await bot.me()),
                    uid=msg.from_user.id if msg.from_user else None)

```
