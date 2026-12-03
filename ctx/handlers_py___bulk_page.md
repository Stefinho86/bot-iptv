# handlers.py — _bulk_page

```
def _bulk_page(cid, page):
    d = BULK[cid]
    items = d["items"]
    sel = d["sel"]
    dub = d.get("dub") or set()
    pagine = max(1, (len(items) - 1) // BULK_PER_PAGE + 1)
    page = max(0, min(page, pagine - 1))
    inizio = page * BULK_PER_PAGE
    righe = []
    for i in range(inizio, min(inizio + BULK_PER_PAGE, len(items))):
        segno = "🔁 " if i in dub else ""
        righe.append(segno + _bulk_line(i + 1, items[i]))
    testo = (f"<b>Scegli quali salvare</b> — pagina {page + 1}/{pagine}\n"
             f"Selezionate: {len(sel)} su {len(items)}\n"
             f"🔁 = già presente in archivio\n\n" + "\n".join(righe))
    kbd = []
    for i in range(inizio, min(inizio + BULK_PER_PAGE, len(items))):
        kbd.append([InlineKeyboardButton(text=("✅ " if i in sel else "⬜ ") + str(i + 1),
                                         callback_data=f"a:btg:{cid}:{i}:{page}")])
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"a:bpg:{cid}:{page - 1}"))
    nav.append(InlineKeyboardButton(text=f"{page + 1}/{pagine}", callback_data="a:noop"))
    if (page + 1) * BULK_PER_PAGE < len(items):
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"a:bpg:{cid}:{page + 1}"))
    kbd.append(nav)
    kbd.append([InlineKeyboardButton(text=f"💾 SALVA SELEZIONATE ({len(sel)})",
                                     callback_data=f"a:bok:{cid}")])
    kbd.append([InlineKeyboardButton(text="⬅️ Riepilogo", callback_data=f"a:ball:{cid}")])
    kbd.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
    return testo, InlineKeyboardMarkup(inline_keyboard=kbd)

```
