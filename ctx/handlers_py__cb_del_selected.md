# handlers.py — cb_del_selected

```
@admin_router.callback_query(F.data.startswith("a:ddel:"))
async def cb_del_selected(cb: CallbackQuery):
    _, _, kind, page = cb.data.split(":")
    sel = DSEL.get(cb.from_user.id, set())
    if not sel:
        return await cb.answer("Nessuna lista selezionata", show_alert=True)
    await cb.answer()
    fatte = 0
    for lid in list(sel):
        if await db.del_list(lid):
            fatte += 1
    DSEL[cb.from_user.id] = set()
    await db.log(cb.from_user.id, "del_lists", str(fatte))
    await _edit(cb.message, f"🗑 Eliminate {fatte} liste.\n\nPannello:",
                await kb.admin_menu())

FILTRI_NOMI = {
    "all": "📚 Tutte",
    "attesa": "⏳ In attesa",
    "ok": "✅ Ringraziate",
    "ko": "❌ Non ringraziate",
    "rev": "↩️ Revocate",
}

```
