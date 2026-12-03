# handlers.py — _avvisa

```
async def _avvisa(cb, e):
    print(f"PAGINA: {type(e).__name__}: {e}")
    if cb is None:
        return
    try:
        await cb.answer(f"ERRORE: {type(e).__name__}: {e}"[:195], show_alert=True)
    except Exception:
        pass

```
