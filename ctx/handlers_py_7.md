# handlers.py — parte 7/56

```
    """Riga singola: numero, nome cliccabile, username, ID."""
    link = _link(r["user_id"], r["username"])
    nome = _esc(_nome(r))
    u = _pulisci_user(r["username"])
    utente = f"@{_esc(u)}" if u else "no username"
    segno = "🚫" if bannato else "✅"
    coda = f" · <i>{_esc(motivo)}</i>" if motivo else ""
    return (f'{segno} {n}. <a href="{link}">{nome}</a> · {utente} · '
            f"<code>{r['user_id']}</code>{coda}")

def _etichetta_btn(n, r):
    """Testo del pulsante: numero, nome, username e ID. ID mai tagliato."""
    nome = _nome(r)
    if len(nome) > 16:
        nome = nome[:15] + "…"
    u = _pulisci_user(r["username"])
    utente = f"@{u}" if u else "no user"
    if len(utente) > 12:
        utente = utente[:11] + "…"
    return f"{n}. {nome} · {utente} · {r['user_id']}"

async def _bot_tag(bot):
    try:
        return "@" + (await bot.me()).username
    except Exception:
        return "@bot"

async def _edit(target, testo, kbd=None):
    try:
        await target.edit_text(testo, reply_markup=kbd,
                               link_preview_options=NO_PREVIEW)
        return True
    except Exception as e:
        if "not modified" in str(e).lower():
            return True
        try:
            await target.answer(testo, reply_markup=kbd,
                                link_preview_options=NO_PREVIEW)
            return True
        except Exception:
            return False

async def _mostra(cb, testo, kbd=None):
    errore = None
    try:
        await cb.message.edit_text(testo, reply_markup=kbd,
                                   link_preview_options=NO_PREVIEW)
        return True
    except Exception as e:
        errore = e
        if "not modified" in str(e).lower():
            return True
    try:
        await cb.message.answer(testo, reply_markup=kbd,
                                link_preview_options=NO_PREVIEW)
        return True
    except Exception as e:
        errore = e
    try:
        await cb.answer(f"{type(errore).__name__}: {errore}"[:195], show_alert=True)
```
