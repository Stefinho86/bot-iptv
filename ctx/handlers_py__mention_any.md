# handlers.py — mention_any

```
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

```
