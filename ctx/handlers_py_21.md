# handlers.py — parte 21/56

```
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
    esito = await classificatore.classifica(msg, bot, testo, ha_attesa)
    dorme = await orario.attiva()
    adm = await kb.is_admin_event(msg)
    totale = await _silenzio_totale()

    if esito == "ringraziamento":
        registrato = False
```
