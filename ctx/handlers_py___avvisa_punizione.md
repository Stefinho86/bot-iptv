# handlers.py — _avvisa_punizione

```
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

```
