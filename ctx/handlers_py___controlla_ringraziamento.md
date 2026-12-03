# handlers.py — _controlla_ringraziamento

```
async def _controlla_ringraziamento(bot, uid, aid, minuti, nome, username):
    try:
        await asyncio.sleep(max(1, minuti) * 60)
        if not await orario.consenti("sil_n_punizioni"):
            while await orario.attiva():
                await asyncio.sleep(60)
        row = await db.get_assignment(aid)
        if not row or row["thanked_at"] or row["revoked"]:
            return
        await db.log(uid, "thanks_miss", f"lista {row['list_id']}")
        if not await orario.consenti("sil_n_avvisi"):
            await db.log(uid, "pun_saltata", f"lista {row['list_id']}")
            return
        await _avvisa_punizione(bot, uid, row, minuti, nome, username)
        frase = _fmt(await db.get_setting("ph_ko"), name=_esc(nome), bot=await _bot_tag(bot))
        try:
            await bot.send_message(uid, frase, link_preview_options=NO_PREVIEW)
        except Exception:
            pass
    except Exception as e:
        print(f"controlla_ringraziamento: {type(e).__name__}: {e}")
```
