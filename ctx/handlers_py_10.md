# handlers.py — parte 10/23

```
            inviati += 1
        except Exception as e:
            print(f"avviso admin {admin_id}: {type(e).__name__}: {e}")
    await db.log(uid, "pun_notify", f"lista {row['list_id']} · {inviati} admin")

    if not inviati and gid:
        try:
            await bot.send_message(gid,
                "ℹ️ Nessun admin raggiungibile in privato: provvedete voi.",
                link_preview_options=NO_PREVIEW)
        except Exception:
            pass

async def deliver(msg, user, bot, adm=False, dove=None):
    uid = user.id

    async def _say(testo, kbd=None):
        if dove:
            return await bot.send_message(dove, testo, reply_markup=kbd,
                                          link_preview_options=NO_PREVIEW)
        return await msg.answer(testo, reply_markup=kbd,
                                link_preview_options=NO_PREVIEW)

    async def _foto(path, caption):
        if dove:
            return await bot.send_photo(dove, FSInputFile(path), caption=caption,
                                        link_preview_options=NO_PREVIEW)
        return await msg.answer_photo(FSInputFile(path), caption=caption,
                                      link_preview_options=NO_PREVIEW)

    if await db.get_int("enabled") == 0 and not adm:
        return await _say("Bot momentaneamente spento. Riprova più tardi.")
    await db.touch_user(uid, user.username, user.full_name)
    u = await db.get_user(uid)
    if u and u["banned"]:
        return await _say(f"Sei bannato. Motivo: {u['ban_reason'] or 'non indicato'}")
    if not adm and not await kb.member_ok(bot, uid):
        return await _say(await kb.not_member_text(), await kb.join_kb())
    if uid in BUSY:
        return await _say("Sto già preparando la tua lista, attendi.")
    BUSY.add(uid)
    try:
        u = await db.get_user(uid)
        if u and u["banned"]:
            return await _say(f"Sei bannato. Motivo: {u['ban_reason'] or 'non indicato'}")

        days = await db.get_int("cooldown_days")
        if not adm and u and u["next_available"]:
            nxt = u["next_available"]
            if dt.datetime.now(dt.timezone.utc) < nxt:
                left = nxt - dt.datetime.now(dt.timezone.utc)
                txt = _fmt(await db.get_setting("deny_text"),
                           when=_ora(nxt, "%d/%m/%Y alle %H:%M"),
                           left=_human(left),
                           name=_esc(user.first_name or "utente"))
                return await _say(txt)

        if await db.free_count() == 0:
            return await _say(_fmt(await db.get_setting("no_lists"),
                                   name=_esc(user.first_name or "utente")))

        chosen = payload = shot = None
        for _ in range(await db.get_int("max_attempts")):
            row = await db.random_free_ok() or await db.random_free()
            if not row:
                break
            p = await db.payload_of(row)
            res = await test_list(row["kind"], p)
            await db.set_test(row["id"], res.ok, res.note)
            if res.ok:
                chosen, payload, shot = row, p, res.frame
                break

        if not chosen:
            return await _say(_fmt(await db.get_setting("broken_all"),
                                   name=_esc(user.first_name or "utente")))

        minuti = await db.get_int("thanks_min") or 10
        adesso = dt.datetime.now(dt.timezone.utc)
        exp = adesso + dt.timedelta(days=days)
        deadline = None if adm else adesso + dt.timedelta(minutes=minuti)
        aid = await db.assign(chosen["id"], uid, exp, deadline)
        if aid is None:
            return await _say("Errore interno nella consegna. Riprova più tardi.")
        if not adm:
            await db.set_next(uid, exp)
        await db.log(uid, "consegna", f"lista {chosen['id']}")

        nome = user.first_name or "utente"
        bot_tag = await _bot_tag(bot)
        frase = _fmt(await db.get_setting("ph_consegna"),
                     name=_esc(nome), days=days, bot=bot_tag)
        caption = (f"<b>La tua lista IPTV</b> (#{chosen['id']})\n\n"
                   f"{_payload_text(chosen['kind'], payload)}\n\n"
                   f"Prossima lista: <b>{_ora(exp)}</b>\n\n"
                   f"{frase}")
        if shot and await db.get_int("send_proof") == 1:
            await _foto(shot, caption)
            shot.unlink(missing_ok=True)
        else:
            await _say(caption)

        if deadline:
            avviso = _fmt(await db.get_setting("ph_richiesta"),
                          name=_esc(nome), minuti=minuti, bot=bot_tag,
                          group=(await db.get_setting("group_link") or ""))
            await _say(avviso, await kb.join_kb())
            asyncio.create_task(
                _controlla_ringraziamento(bot, uid, aid, minuti, nome, user.username))
    finally:
        BUSY.discard(uid)

# ==================== PANNELLO ====================
@admin_router.message(Command("admin"))
async def panel(msg: Message, state: FSMContext):
    await state.clear()
    await msg.answer(await _quadro(await db.stats()),
                     reply_markup=await kb.admin_menu())

@admin_router.message(Command("stato"))
async def stato_cmd(msg: Message, bot: Bot, state: FSMContext):
    await state.clear()
    await msg.answer(await _stato_text(msg, bot),
                     reply_markup=await kb.admin_menu())

@admin_router.callback_query(F.data == "a:stato")
async def cb_stato(cb: CallbackQuery, bot: Bot):
    await cb.answer()
    await _edit(cb.message, await _stato_text(cb.message, bot),
                await kb.admin_menu())

@admin_router.message(Command("comandi"))
async def comandi_cmd(msg: Message, state: FSMContext):
    await state.clear()
    await msg.answer(_comandi_text(), reply_markup=kb.nav("a:menu"))

@admin_router.message(Command("verifica"))
async def verifica_cmd(msg: Message, bot: Bot):
    await _ask_verify(msg, bot)

@admin_router.message(Command("deverifica"))
async def deverifica_cmd(msg: Message):
    await db.clear_anon_verified(msg.chat.id)
    await msg.answer("Verifica revocata per questa chat.",
                     reply_markup=await kb.admin_menu())

@admin_router.callback_query(F.data == "a:verify")
async def cb_verify(cb: CallbackQuery, bot: Bot):
    await cb.answer()
    await _ask_verify(cb.message, bot, edit=True)
```
