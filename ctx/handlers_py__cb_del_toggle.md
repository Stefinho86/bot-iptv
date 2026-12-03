# handlers.py — cb_del_toggle

```
@admin_router.callback_query(F.data.startswith("a:dtg:"))
async def cb_del_toggle(cb: CallbackQuery):
    await cb.answer()
    _, _, lid, kind, page = cb.data.split(":")
    sel = DSEL.setdefault(cb.from_user.id, set())
    if int(lid) in sel:
        sel.discard(int(lid))
    else:
        sel.add(int(lid))
    await _show_free(cb, None if kind == "all" else kind, int(page))

```
