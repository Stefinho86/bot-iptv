# handlers.py — _ask_verify

```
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

```
