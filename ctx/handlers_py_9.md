# handlers.py — parte 9/23

```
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
```
