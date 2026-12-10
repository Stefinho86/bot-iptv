# handlers.py — _risposta_tag

```
async def _risposta_tag(msg, nome=None):
    """Barzelletta e invito in privato, spenta da joke_on."""
    if await db.get_int("joke_on") == 0:
        return False
    battuta = await _barzelletta()
    chi = nome or (msg.from_user.first_name if msg.from_user else "") or "bello"
    coda = _fmt(await db.get_setting("joke_testo"), name=_esc(chi))
    await _rispondi(msg, f"{battuta}\n\n{coda}",
                    uid=msg.from_user.id if msg.from_user else None)
    return True

```
