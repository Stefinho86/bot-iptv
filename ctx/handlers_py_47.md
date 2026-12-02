# handlers.py — parte 47/58

```
                  InlineKeyboardMarkup(inline_keyboard=[nav] + bottoni + coda))

@admin_router.callback_query(F.data.in_({"a:freem3u", "a:freextream",
                                         "a:freestalker", "a:freeall"}))
async def cb_free_kind(cb: CallbackQuery):
    await cb.answer()
    kind = {"a:freem3u": "m3u", "a:freextream": "xtream",
            "a:freestalker": "stalker", "a:freeall": None}[cb.data]
    await _show_free(cb, kind, 0)

@admin_router.callback_query(F.data.startswith("a:fp:"))
async def cb_free_page(cb: CallbackQuery):
    await cb.answer()
    _, _, k, page = cb.data.split(":")
    await _show_free(cb, None if k == "all" else k, int(page))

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

def _stato_corto(r):
    if r["revoked"]:
        return "🚫"
    if r["thanked_at"]:
        return "✅ " + _ora(r["thanked_at"], "%H:%M")
    if r["thanks_deadline"]:
        manca = (r["thanks_deadline"] - dt.datetime.now(dt.timezone.utc)).total_seconds()
        return f"⏳ {max(1, int(manca // 60))}m" if manca > 0 else "❌"
    return "—"
```
