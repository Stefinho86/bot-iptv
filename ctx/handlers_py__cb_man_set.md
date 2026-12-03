# handlers.py — cb_man_set

```
@admin_router.callback_query(F.data.startswith("a:manset:"))
async def cb_man_set(cb: CallbackQuery):
    try:
        _, _, aid, si, uid = cb.data.split(":")
        aid, uid, si = int(aid), int(uid), si == "1"
        await db.set_thanked(aid, si)
        await db.log(cb.from_user.id, "thanks_man",
                     f"assegnazione {aid} -> {'si' if si else 'no'}")
        r = await db.get_assignment(aid)
        bottoni = [
            [InlineKeyboardButton(text="✅ SEGNA RINGRAZIATO",
                                 callback_data=f"a:manset:{aid}:1:{uid}")],
            [InlineKeyboardButton(text="❌ SEGNA NON RINGRAZIATO",
                                 callback_data=f"a:manset:{aid}:0:{uid}")],
            [InlineKeyboardButton(text="⬅️ Indietro", callback_data=f"a:manu:{uid}:0")],
            [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
        ]
        await cb.answer("Ringraziato" if si else "Non ringraziato")
        await _edit(cb.message,
                    f"<b>Assegnazione #{aid}</b>\n\n"
                    f"Lista: L#{r['list_id']}\n"
                    f"Data: {_ora(r['assigned_at'])}\n"
                    f"Stato attuale: {_stato_thanks(r)}",
                    InlineKeyboardMarkup(inline_keyboard=bottoni))
    except Exception as e:
        await _avvisa(cb, e)

# ==================== VERIFICA ANONIMI ====================
```
