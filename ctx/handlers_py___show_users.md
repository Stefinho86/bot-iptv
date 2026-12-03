# handlers.py — _show_users

```
async def _show_users(msg, q):
    rows = await db.find_users(q)
    if not rows:
        return await msg.answer("Nessun utente trovato.",
                                reply_markup=kb.nav("a:menu"))
    corpo, azioni = [], []
    for n, r in enumerate(rows, 1):
        bannato = bool(r["banned"])
        corpo.append([str(n), _nome(r), _utente(r), str(r["user_id"]),
                      "sì" if bannato else "no",
                      _ora(r["next_available"]) if r["next_available"] else "—"])
        azioni.append(InlineKeyboardButton(
            text=f"{n}. {'♻️' if bannato else '🚫'}",
            callback_data=f"u:{'unban' if bannato else 'ban'}:{r['user_id']}"))
    tab = _tabella(["#", "NOME", "USERNAME", "ID", "BAN", "PROSSIMA"], corpo,
                   larghezze=[2, 16, 14, 12, 4, 12])
    righe_kbd = [azioni[i:i + 5] for i in range(0, len(azioni), 5)]
    righe_kbd.append([InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:menu")])
    righe_kbd.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
    await msg.answer(f"<b>👤 Trovati: {len(rows)}</b>\n\n{tab}",
                     reply_markup=InlineKeyboardMarkup(inline_keyboard=righe_kbd))
  
```
