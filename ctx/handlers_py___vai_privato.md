# handlers.py — _vai_privato

```
async def _vai_privato(msg, bot, battuta=True, extra=""):
    """Nel gruppo il bot non consegna mai: barzelletta e pulsante per il privato."""
    nome = _esc(msg.from_user.first_name or "bello")
    parti = [extra] if extra else []
    if battuta and await db.get_int("joke_on") == 1:
        parti.append(await _barzelletta())
        parti.append(_fmt(await db.get_setting("joke_testo"), name=nome))
    elif not extra:
        parti.append(_fmt(await db.get_setting("ph_privato"), name=nome))
    try:
        await msg.reply("\n\n".join(parti),
                        reply_markup=_kbd_privato(await bot.me()),
                        link_preview_options=NO_PREVIEW)
    except Exception as e:
        print(f"vai_privato: {type(e).__name__}: {e}")

```
