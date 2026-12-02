# handlers.py — parte 8/22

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
    if await db.get_int("enabled") == 0:
        return
    row = await db.ultima_non_ringraziata(msg.from_user.id)
    if not row:
        return
    aid = await db.mark_thanked(msg.from_user.id)
    if not aid:
        return
    await db.log(msg.from_user.id, "thanks", f"lista {row['list_id']}")
    if not await orario.consenti("sil_g_ringraziamenti"):
        return
    if not await orario.consenti("sil_p_conferme"):
        return
    nome = msg.from_user.first_name or "utente"
    testo = _fmt(await db.get_setting("ph_ok"), name=_esc(nome), bot=await _bot_tag(bot))
    await _rispondi(msg, testo)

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
```
