# handlers.py — parte 19/58

```

# ==================== VERIFICA ANONIMI ====================
async def _ask_verify(target, bot, edit=False):
    me = await bot.me()
    tok = kb.new_token(target.chat.id)
    url = f"https://t.me/{me.username}?start=verif_{tok}"
    kbd = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Verifica ora", url=url)],
        [InlineKeyboardButton(text="🔄 Ho verificato", callback_data="v:check")],
    ])
    testo = ("Stai scrivendo in <b>anonimo</b>, quindi non so chi sei.\n\n"
             "Premi «Verifica ora»: si apre la chat privata, premi START e la verifica "
             "si completa da sola. Vale in modo permanente finché resti admin.")
    if edit:
        await _edit(target, testo, kbd)
    else:
        await target.answer(testo, reply_markup=kbd)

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
```
