# handlers.py — _pubblica

```
async def _pubblica(msg, testo, kbd_url, kbd_senza_url, edit=True):
    """Modifica con URL, poi modifica senza URL, poi nuovo messaggio.
    None se mostrata, NONMOD se identica, altrimenti l'eccezione."""
    if edit:
        try:
            await msg.edit_text(testo, reply_markup=kbd_url,
                                link_preview_options=NO_PREVIEW)
            return None
        except Exception as e:
            if "not modified" in str(e).lower():
                return NONMOD
        try:
            await msg.edit_text(testo, reply_markup=kbd_senza_url,
                                link_preview_options=NO_PREVIEW)
            return None
        except Exception:
            pass
    try:
        await msg.answer(testo, reply_markup=kbd_senza_url,
                         link_preview_options=NO_PREVIEW)
        return None
    except Exception as e:
        return e

```
