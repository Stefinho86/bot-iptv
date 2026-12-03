# handlers.py — _need_target

```
async def _need_target(msg):
    await msg.answer("Non riesco a risolvere quel nome. Telegram permette di cercare uno "
                     "@username solo se il bot quella persona l'ha già incontrata.\n\n"
                     "Inoltra qui un suo messaggio, oppure mandami il suo ID numerico." + HINT,
                     reply_markup=kb.nav("a:menu"))

```
