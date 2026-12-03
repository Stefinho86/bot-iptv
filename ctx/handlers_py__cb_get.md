# handlers.py — cb_get

```
@user_router.callback_query(F.data == "u:get")
async def cb_get(cb: CallbackQuery, bot: Bot):
    if cb.message.chat.type == "private":
        await cb.answer("Preparo la lista...")
        try:
            return await _avvio_consegna(cb.message, cb.from_user, bot,
                                         await kb.is_admin_cb(cb))
        except Exception as e:
            traceback.print_exc()
            try:
                await bot.send_message(
                    cb.from_user.id,
                    f"<b>Errore</b>\n<code>{type(e).__name__}: {_esc(str(e))[:200]}</code>")
            except Exception:
                pass
            return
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

```
