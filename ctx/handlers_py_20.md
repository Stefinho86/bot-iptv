# handlers.py — parte 20/58

```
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
```
