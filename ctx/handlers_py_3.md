# handlers.py — parte 3/22

```

def _pulisci_user(nome):
    n = (nome or "").strip().lstrip("@").strip()
    n = re.sub(r"[^A-Za-z0-9_]", "", n)
    return n[:32]

def _link(uid, username):
    n = _pulisci_user(username)
    return f"https://t.me/{n}" if n else f"tg://user?id={uid}"

def _etichetta(r, stato=""):
    nome = _nome(r)[:9]
    user = _pulisci_user(r["username"])[:9]
    user = f"@{user}" if user else "no username"
    return f"{stato} {nome} {user} · {r['user_id']}"[:48]

def _voce(n, r, bannato=False, motivo=None):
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
    except Exception:
        pass
    return False

async def _pubblica(msg, testo, kbd_url, kbd_senza_url, edit=True):
    """Modifica con URL, poi modifica senza URL, poi nuovo messaggio.
    None se mostrata, NONMOD se identica, altrimenti l'eccezione."""
    if edit:
        try:
            await msg.edit_text(testo, reply_markup=kbd_url,
                                link_preview_options=NO_PREVIEW)
            return None
        except Exception as e:
            if "not modified" in str(e).lower():
                return NONMOD
        try:
            await msg.edit_text(testo, reply_markup=kbd_senza_url,
                                link_preview_options=NO_PREVIEW)
            return None
        except Exception:
            pass
    try:
        await msg.answer(testo, reply_markup=kbd_senza_url,
                         link_preview_options=NO_PREVIEW)
        return None
    except Exception as e:
        return e

async def _esito(cb, errore, nota="", ok_testo=""):
    """Unica risposta al callback: cosi' l'avviso si vede sempre."""
    if cb is None:
        return
    try:
        if errore is NONMOD:
            await cb.answer(nota or "Nessuna modifica", show_alert=True)
        elif errore is not None:
            await cb.answer(f"ERRORE: {type(errore).__name__}: {errore}"[:195],
                            show_alert=True)
        else:
            await cb.answer(ok_testo)
    except Exception as e:
        print(f"esito: {type(e).__name__}: {e}")

async def _avvisa(cb, e):
    print(f"PAGINA: {type(e).__name__}: {e}")
    if cb is None:
        return
    try:
        await cb.answer(f"ERRORE: {type(e).__name__}: {e}"[:195], show_alert=True)
    except Exception:
        pass

def _forwarded_uid(msg):
    fo = getattr(msg, "forward_origin", None)
    if fo is not None:
        mittente = getattr(fo, "sender_user", None)
        if mittente:
            return mittente.id
        chat = getattr(fo, "sender_chat", None)
        if chat:
            return chat.id
        return None
    vecchio = getattr(msg, "forward_from", None)
    return vecchio.id if vecchio else None

async def resolve_uid(bot, text):
    text = (text or "").strip()
    if not text:
        return None
    if text.lstrip("-").isdigit():
        return int(text)
    name = text.lstrip("@").strip()
    if not name:
```
