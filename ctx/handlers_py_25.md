# handlers.py — parte 25/56

```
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
