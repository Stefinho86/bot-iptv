# handlers.py — _esito

```
async def _esito(cb, errore, nota="", ok_testo=""):
    """Unica risposta al callback: cosi' l'avviso si vede sempre."""
    if cb is None:
        return
    try:
        if errore is NONMOD:
            await cb.answer(nota or "Nessuna modifica", show_alert=True)
        elif errore is not None:
            await cb.answer(f"ERRORE: {type(errore).__name__}: {errore}"[:195],
                            show_alert=True)
        else:
            await cb.answer(ok_testo)
    except Exception as e:
        print(f"esito: {type(e).__name__}: {e}")

```
