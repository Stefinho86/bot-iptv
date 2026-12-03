# handlers.py — cb_utenti_vecchio

```
@page_router.callback_query(F.data.startswith("lu"))
@admin_router.callback_query(F.data.startswith("lu"))
async def cb_utenti_vecchio(cb: CallbackQuery):
    pagina, corrente = _coppia(cb.data)
    await _apri_utenti(cb, pagina, corrente)

```
