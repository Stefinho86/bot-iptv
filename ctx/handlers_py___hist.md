# handlers.py — _hist

```
async def _hist(target, filtro="all", page=0, edit=False):
    try:
        if filtro not in FILTRI_NOMI:
            filtro = "all"
        st = await db.assignments_stats()
        tot = st["si"]
        if not tot:
            testo = "Nessuna assegnazione registrata."
            kbd = kb.nav("a:menu")
            if edit:
                return await _edit(target, testo, kbd)
            return await target.answer(testo, reply_markup=kbd)
        quanti = await db.count_assignments(filtro)
        pagine = max(1, (quanti + PER_PAGE_HIST - 1) // PER_PAGE_HIST)
        page = max(0, min(int(page), pagine - 1))
        rows = await db.assignments_page(page * PER_PAGE_HIST, PER_PAGE_HIST, filtro)
        inizio = page * PER_PAGE_HIST
        corpo = []
        for scarto, r in enumerate(rows, 1):
            who = f"@{r['username']}" if r["username"] else (
                _nome(r) if r["full_name"] else str(r["user_id"]))
            corpo.append([str(inizio + scarto), _ora(r["assigned_at"], "%d/%m %H:%M"),
                          f"#{r['id']}", f"L{r['list_id']} {r['kind'] or '?'}",
                          who, _stato_corto(r)])
        tab = _tabella(["#", "DATA", "ASS.", "LISTA", "UTENTE", "STATO"], corpo,
                       larghezze=[3, 11, 5, 10, 18, 9])
        filtro_kb, riga = [], []
        for chiave, etichetta in FILTRI_NOMI.items():
            valore = {"all": st["si"], "attesa": st["attesa"], "ok": st["si"],
                      "ko": st["no"], "rev": st["rev"]}[chiave]
            segno = "• " if chiave == filtro else ""
            riga.append(InlineKeyboardButton(
                text=f"{segno}{etichetta} {valore}",
                callback_data=f"a:hist:{chiave}:0"))
        filtro_kb.append(riga[:3])
        filtro_kb.append(riga[3:])
        revoca = []
        for r in rows:
            if not r["revoked"]:
                revoca.append(InlineKeyboardButton(
                    text=f"↩️ #{r['id']}",
                    callback_data=f"a:rev:{r['id']}:{filtro}:{page}"))
        kbd_righe = list(filtro_kb)
        for i in range(0, len(revoca), 4):
            kbd_righe.append(revoca[i:i + 4])
        kbd_righe.append([
            InlineKeyboardButton(text="◀️" if page > 0 else "·",
                                 callback_data=f"a:hist:{filtro}:{max(0, page - 1)}"),
            InlineKeyboardButton(text=f"pag. {page + 1}/{pagine}",
                                 callback_data="a:noop"),
            InlineKeyboardButton(
                text="▶️" if page + 1 < pagine else "·",
                callback_data=f"a:hist:{filtro}:{min(pagine - 1, page + 1)}"),
        ])
        kbd_righe.append([InlineKeyboardButton(text="🖐 Ringraziamenti",
                                               callback_data="a:man")])
        kbd_righe.append([InlineKeyboardButton(text="⬅️ Indietro",
                                               callback_data="a:menu")])
        kbd_righe.append([InlineKeyboardButton(text="🏠 Menu",
                                               callback_data="a:menu")])
        testa = (f"<b>📤 Assegnazioni</b> · filtro <b>{FILTRI_NOMI[filtro]}</b> · "
                 f"{quanti} voci · pagina {page + 1}/{pagine}\n"
                 f"Totale {tot} · ✅ {st['si']} · ⏳ {st['attesa']} · "
                 f"❌ {st['no']} · 🚫 {st['rev']}")
        corpo_testo = f"{testa}\n\n{tab}" if rows else f"{testa}\n\n<i>Nessuna voce.</i>"
        kbd = InlineKeyboardMarkup(inline_keyboard=kbd_righe)
        if edit:
            return await _edit(target, corpo_testo, kbd)
        await target.answer(corpo_testo, reply_markup=kbd)
    except Exception as e:
        await _avvisa(None, e)
      
```
