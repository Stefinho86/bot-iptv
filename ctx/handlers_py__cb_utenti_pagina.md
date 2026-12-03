# handlers.py — cb_utenti_pagina

```
@page_router.callback_query(F.data.startswith("a:u:"))
@admin_router.callback_query(F.data.startswith("a:u:"))
async def cb_utenti_pagina(cb: CallbackQuery):
    pagina, corrente = _coppia(cb.data)
    await _apri_utenti(cb, pagina, corrente)

```
