# handlers.py — deliver

```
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
        ultimo = ""
        for _ in range(await db.get_int("max_attempts")):
            row = await db.random_free_ok() or await db.random_free()
            if not row:
                break
            p = await db.payload_of(row)
            res = await test_list(row["kind"], p)
            await db.set_test(row["id"], res.ok,
                              getattr(res, "note", None) or getattr(res, "msg", "") or "")
            if res.ok:
                chosen, payload, shot = row, p, res.frame
                break
            ultimo = res.note

        if not chosen:
            return await _say(_fmt(await db.get_setting("broken_all"),
                                   name=_esc(user.first_name or "utente")))

        minuti = await db.get_int("thanks_min") or 10
        adesso = dt.datetime.now(dt.timezone.utc)
        exp = adesso + dt.timedelta(days=days)
        deadline = None if adm else adesso + dt.timedelta(minutes=minuti)
        aid = await db.assign(chosen["id"], uid, exp, deadline)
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
    except Exception as e:
        print(f"deliver: {type(e).__name__}: {e}")
        traceback.print_exc()
        try:
            await db.log(uid, "errore_consegna", f"{type(e).__name__}: {e}")
        except Exception:
            pass
        try:
            await _say(f"<b>Errore nella consegna</b>\n<code>{_esc(str(e))[:180]}</code>")
        except Exception:
            pass
    finally:
        BUSY.discard(uid)

# ==================== PANNELLO ====================
```
