# handlers.py — parte 4/10

```

@anon_router.callback_query(F.data == "v:check")
async def cb_check(cb: CallbackQuery):
    if await kb.anon_is_admin(cb.message.chat.id):
        await cb.answer("Verificato. Ripeti il comando.", show_alert=True)
    else:
        await cb.answer("Non ancora verificato. Premi «Verifica ora».", show_alert=True)

@anon_router.message(AnonUnverified(), F.text.startswith("/"))
async def anon_cmd(msg: Message, bot: Bot):
    await _ask_verify(msg, bot)

@anon_router.callback_query(AnonUnverified())
async def anon_cb(cb: CallbackQuery, bot: Bot):
    await cb.answer("Prima devi verificarti", show_alert=True)
    await _ask_verify(cb.message, bot, edit=True)

# ==================== UTENTE ====================
async def _welcome(msg):
    days = await db.get_int("cooldown_days")
    txt = _fmt(await db.get_setting("welcome"),
               name=msg.from_user.first_name or "utente", days=days)
    await msg.answer(txt, reply_markup=kb.user_kb(days))

@user_router.message(Command("ping"))
async def ping(msg: Message):
    await msg.answer(f"pong\nchat_id: <code>{msg.chat.id}</code>\ntipo chat: {msg.chat.type}")

@user_router.message(CommandStart(deep_link=True))
async def start_verify(msg: Message, command: CommandObject, bot: Bot):
    args = command.args or ""
    if not args.startswith("verif_"):
        return await start(msg, bot)
    chat_id = kb.pop_token(args[6:])
    if not chat_id:
        return await msg.answer("Link scaduto o non valido. Torna nel gruppo e riprova.")
    await db.touch_user(msg.from_user.id, msg.from_user.username, msg.from_user.full_name)
    if not await db.is_admin(msg.from_user.id, msg.from_user.username):
        return await msg.answer("Sei un utente Telegram valido, ma non risulti tra gli "
                                "amministratori del bot.")
    await db.set_anon_verified(chat_id, msg.from_user.id)
    if await db.get_group_id() == 0:
        await db.set_setting("group_id", str(chat_id))
    nome = msg.from_user.first_name or "un admin"
    try:
        await bot.send_message(chat_id,
            f'✅ <a href="tg://user?id={msg.from_user.id}">{nome}</a> '
            f"è verificato come amministratore.\n"
            f"Puoi ripetere il comando. Resta valido finché sei admin.")
    except Exception:
        pass
    await db.log(msg.from_user.id, "anon_verify", str(chat_id))
    await msg.answer("Verifica completata e permanente.\nTorna nel gruppo e ripeti il comando.")

@user_router.message(Command("start"))
async def start(msg: Message, bot: Bot):
    await db.touch_user(msg.from_user.id, msg.from_user.username, msg.from_user.full_name)
    if await kb.is_admin_event(msg):
        return await msg.answer(await _quadro(await db.stats()),
                                reply_markup=await kb.admin_menu())
    if not await kb.member_ok(bot, msg.from_user.id):
        return await msg.answer(await kb.not_member_text(),
                                reply_markup=await kb.join_kb())
    await _welcome(msg)

@user_router.message(Command("mio"))
async def mine(msg: Message):
    a = await db.last_assignment(msg.from_user.id)
    if not a:
        return await msg.answer("Non hai liste attive. Scrivi /lista per riceverne una.")
    left = a["expires_at"] - dt.datetime.now(dt.timezone.utc)
    if left.total_seconds() <= 0:
        return await msg.answer(f"La lista #{a['list_id']} è scaduta. "
                                f"Scrivi /lista per una nuova.")
    resto = ""
    if a["thanks_deadline"]:
        if a["thanked_at"]:
            resto = f"\nRingraziamento: ✅ registrato ({_ora(a['thanked_at'], '%H:%M')})"
        else:
            manca = a["thanks_deadline"] - dt.datetime.now(dt.timezone.utc)
            resto = (f"\nRingraziamento: ⏳ mancano {max(0, int(manca.total_seconds() // 60))} minuti"
                     if manca.total_seconds() > 0
                     else "\nRingraziamento: ❌ non registrato")
    await msg.answer(f"Lista #{a['list_id']} ({a['kind']}), scade "
                     f"{_ora(a['expires_at'])} (tra {_human(left)}){resto}")

@user_router.callback_query(F.data == "u:get")
async def cb_get(cb: CallbackQuery, bot: Bot):
    if cb.message.chat.type == "private":
        await cb.answer("Preparo la lista...")
        return await _avvio_consegna(cb.message, cb.from_user, bot,
                                     await kb.is_admin_cb(cb))
    if await _silenzio_totale() and not await kb.is_admin_cb(cb):
        return await cb.answer("Silenzio totale, riprova più tardi", show_alert=True)
    await cb.answer("Te la mando in privato")
    testo = _fmt(await db.get_setting("ph_privato"),
                 name=_esc(cb.from_user.first_name or "bello"))
    try:
        await bot.send_message(cb.from_user.id, testo,
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(text="🎬 Ricevi la lista", callback_data="u:get")]]),
            link_preview_options=NO_PREVIEW)
    except Exception:
        try:
            await cb.message.answer(testo, reply_markup=_kbd_privato(await bot.me()),
                                    link_preview_options=NO_PREVIEW)
        except Exception:
            pass

@user_router.message(Ringrazia())
async def thanks(msg: Message, bot: Bot):
    if await _silenzio_totale():
        return
    row = await db.ultima_non_ringraziata(msg.from_user.id)
    if not row:
        return
    dorme = await orario.attiva()
    if dorme and not await orario.consenti("sil_g_ringraziamenti"):
        return
    aid = await db.mark_thanked(msg.from_user.id)
    if not aid:
        return
    await db.log(msg.from_user.id, "thanks", f"lista {row['list_id']}")
    nome = msg.from_user.first_name or "utente"
    testo = _fmt(await db.get_setting("ph_ok"),
                 name=_esc(nome), bot=await _bot_tag(bot))
    if dorme:
        if not await orario.consenti("sil_p_conferme"):
            return
        try:
            await bot.send_message(msg.from_user.id, testo,
                                   link_preview_options=NO_PREVIEW)
        except Exception:
            pass
        return
    try:
        await msg.reply(testo, link_preview_options=NO_PREVIEW)
    except Exception:
        pass

async def _avvio_consegna(msg: Message, user, bot: Bot, adm: bool):
    """Unico ingresso alle consegne. In privato applica le regole della fascia."""
    if msg.chat.type != "private":
        return await _vai_privato(msg, bot)
    if await _silenzio_totale() and not adm:
        return await msg.answer("🔕 Silenzio totale. Riprova più tardi.")
    if adm:
        return await deliver(msg, user, bot, adm)
    if await orario.attiva():
        _acceso, _da, a = await orario.impostazioni()
        if not await orario.consenti("sil_p_libere"):
            return await msg.answer(f"🌙 Fascia silenzio fino alle {a}. Riprova dopo.")
        if not await orario.consenti("sil_p_liste"):
            return await msg.answer(f"🌙 Fascia silenzio fino alle {a}: consegne sospese.")
    return await deliver(msg, user, bot, adm)

@user_router.message(Command("lista"))
async def cmd_lista(msg: Message, bot: Bot):
    if msg.chat.type != "private":
        if await _silenzio_totale():
            return
        if await orario.attiva():
            if not await orario.consenti("sil_g_liste"):
                return
            if not await orario.consenti("sil_g_barzellette"):
                return await _vai_privato(msg, bot, battuta=False)
            return await _vai_privato(msg, bot)
        return await _vai_privato(msg, bot)
    await _avvio_consegna(msg, msg.from_user, bot, await kb.is_admin_event(msg))

@user_router.message(Trigger(), F.text | F.photo | F.document)
async def mention_any(msg: Message, bot: Bot):
    if msg.chat.type == "private":
        return await _avvio_consegna(msg, msg.from_user, bot,
                                     await kb.is_admin_event(msg))

    testo = msg.text or msg.caption or ""
    ha_attesa = bool(await db.ultima_non_ringraziata(msg.from_user.id))
    esito = await classificatore.classifica(msg, bot, testo, ha_attesa)
    dorme = await orario.attiva()
    adm = await kb.is_admin_event(msg)
    totale = await _silenzio_totale()

    if esito == "ringraziamento":
        registrato = False
        if ha_attesa:
            aid = await db.mark_thanked(msg.from_user.id)
            if aid:
                registrato = True
                await db.log(msg.from_user.id, "thanks", "da gruppo")
        if totale and not adm:
            return
        if dorme and not await orario.consenti("sil_g_conferme"):
            return
        return await _conferma_grazie(msg, bot, registrato=registrato)

    if esito == "reclamo":
        await db.log(msg.from_user.id, "reclamo", "gruppo")
        if totale and not adm:
            return
        if dorme and not await orario.consenti("sil_g_conferme"):
            return
        return await _reclamo(msg, bot)

    if esito == "saluto":
        if totale and not adm:
            return
        if dorme and not await orario.consenti("sil_g_conferme"):
            return
        return await _vai_privato(msg, bot, battuta=False)

    # richiesta o ambiguo
    if adm:
        return await _vai_privato(msg, bot)
    if totale:
        return
    if dorme and not await orario.consenti("sil_g_liste"):
        return
    if dorme and not await orario.consenti("sil_g_barzellette"):
        return await _vai_privato(msg, bot, battuta=False)
    return await _vai_privato(msg, bot)

async def _controlla_ringraziamento(bot, uid, aid, minuti, nome, username):
    try:
        await asyncio.sleep(max(1, minuti) * 60)
        row = await db.get_assignment(aid)
        if not row or row["thanked_at"] or row["revoked"]:
            return
        await db.log(uid, "thanks_miss", f"lista {row['list_id']}")
        await _avvisa_punizione(bot, uid, row, minuti, nome, username)
        if not await orario.consenti("sil_n_avvisi"):
            return
        frase = _fmt(await db.get_setting("ph_ko"),
                     name=_esc(nome), bot=await _bot_tag(bot))
        try:
            await bot.send_message(uid, frase, link_preview_options=NO_PREVIEW)
        except Exception:
            pass
    except Exception as e:
        print(f"controlla_ringraziamento: {type(e).__name__}: {e}")

async def _avvisa_punizione(bot, uid, row, minuti, nome, username):
    """Nessun comando a bot esterni: avviso nel gruppo + privato a tutti gli admin."""
    if not await orario.consenti("sil_n_punizioni"):
        await db.log(uid, "pun_notify",
                     f"lista {row['list_id']} · saltato (fascia)")
        return
    punizione = (await db.get_setting("punizione") or "ammonizione").strip() or "ammonizione"
    u = _pulisci_user(username)
    menzione = f"@{u}" if u else f'<a href="tg://user?id={uid}">{_esc(nome)}</a>'
    valori = {"user": menzione, "name": _esc(nome), "id": uid, "minuti": minuti,
              "punizione": _esc(punizione), "lista": row["list_id"],
              "quando": _ora(dt.datetime.now(dt.timezone.utc))}

    gid = await db.get_group_id()
    if gid:
        try:
            await bot.send_message(gid,
                _fmt(await db.get_setting("pun_gruppo"), **valori),
                link_preview_options=NO_PREVIEW)
        except Exception as e:
            print(f"avviso gruppo: {type(e).__name__}: {e}")

    destinatari = set(config.SUPER_ADMINS)
    for r in await db.all_admins():
        destinatari.add(r["user_id"])
    destinatari.discard(uid)

    testo = _fmt(await db.get_setting("pun_admin"), **valori)
    inviati = 0
    for admin_id in destinatari:
        try:
            await bot.send_message(admin_id, testo, link_preview_options=NO_PREVIEW)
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

```
