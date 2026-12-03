# handlers.py — cb_bannati_vecchio

```
@page_router.callback_query(F.data.startswith("lp"))
@admin_router.callback_query(F.data.startswith("lp"))
async def cb_bannati_vecchio(cb: CallbackQuery):
    pagina, corrente = _coppia(cb.data)
    await _apri_bannati(cb, pagina, corrente)

```
