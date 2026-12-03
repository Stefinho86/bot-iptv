# handlers.py — _pausa_text

```
async def _pausa_text(name=""):
    fine = ""
    for chiave in ("sil_fine", "sleep_end"):
        valore = (await db.get_setting(chiave) or "").strip()
        if valore:
            fine = valore
            break
    return _fmt(await db.get_setting("pausa"),
                name=_esc(name or "utente"), fine=fine or "07:00")


```
