# handlers.py — _sono_admin

```
async def _sono_admin(cb):
    """Risponde solo se NON e' admin: e' l'unica risposta in quel caso."""
    try:
        if await kb.is_admin_cb(cb):
            return True
    except Exception as e:
        await _avvisa(cb, e)
        return True
    try:
        await cb.answer("Non sei amministratore", show_alert=True)
    except Exception:
        pass
    return False

```
