# handlers.py — cb_hist_page

```
@admin_router.callback_query(F.data.startswith("a:hist:"))
async def cb_hist_page(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":")
    filtro, pagina = "all", 0
    if len(pezzi) > 2:
        if pezzi[2] in FILTRI_NOMI:
            filtro = pezzi[2]
            if len(pezzi) > 3 and pezzi[3].isdigit():
                pagina = int(pezzi[3])
        elif pezzi[2].isdigit():
            pagina = int(pezzi[2])
    await cb.answer()
    await _hist(cb.message, filtro, pagina, edit=True)


```
