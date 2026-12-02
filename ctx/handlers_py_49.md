# handlers.py — parte 49/58

```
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
      
@admin_router.message(Command("assegnazioni"))
async def hist_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    pagina = int(p[1]) - 1 if len(p) > 1 and p[1].strip().isdigit() else 0
    await _hist(msg, "all", max(0, pagina))


@admin_router.callback_query(F.data == "a:hist")
async def cb_hist(cb: CallbackQuery):
    await cb.answer()
    await _hist(cb.message, "all", 0, edit=True)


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


@admin_router.callback_query(F.data.startswith("a:rev:"))
async def revoke_cb(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":")
    aid, filtro, page = None, "all", 0
    if len(pezzi) > 2 and pezzi[2].isdigit():
        aid = int(pezzi[2])
    if len(pezzi) > 3 and pezzi[3] in FILTRI_NOMI:
        filtro = pezzi[3]
    if len(pezzi) > 4 and pezzi[4].isdigit():
        page = int(pezzi[4])
    row = await db.revoke(aid) if aid else None
    await cb.answer("Revocata" if row else "Non trovata")
    if row:
        await db.log(cb.from_user.id, "revoca", str(row["id"]))
    await _hist(cb.message, filtro, page, edit=True)


```
