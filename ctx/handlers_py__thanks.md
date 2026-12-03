# handlers.py — thanks

```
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

```
