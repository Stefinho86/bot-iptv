# handlers.py — parte 3/23

```
            "/admin_del-rimuovi un amministratore\n"
            "/verifica-verifica un admin che scrive in anonimo\n"
            "/deverifica-revoca la verifica della chat\n\n"
            "<b>⚙️ Sistema</b>\n"
            "/admin-pannello di controllo\n"
            "/orario-fascia silenzio e cosa resta acceso\n"
            "/silenzio-blocco totale: solo gli admin passano\n"
            "/stato-diagnostica di gruppo, filtro e bot\n"
            "/comandi-questo elenco\n"
            "/cooldown-giorni di attesa tra due liste\n"
            "/setgroup-gruppo autorizzato\n"
            "/setlink-link d'invito del gruppo\n"
            "/toggle-accendi o spegni il bot\n"
            "/annulla-interrompi l'operazione in corso\n\n"
            "<b>✏️ Personalizzazione</b>\n"
            "Nel gruppo il bot non consegna liste: risponde con la barzelletta e il "
            "pulsante per il privato. Le consegne sono solo in privato.\n"
            "Impostazioni → Fascia silenzio: cosa resta acceso nel gruppo, in privato e "
            "nelle notifiche, e il silenzio totale.\n"
            "Impostazioni → Frasi per l'utente: testi inviati agli utenti, invito in "
            "privato, reclamo e minuti per ringraziare.\n"
            "Impostazioni → Punizione mancato ringraziamento: cosa scrivere nel gruppo e "
            "agli admin quando il ringraziamento non arriva.\n"
            "Impostazioni → Barzellette sul tag: barzelletta quando il bot viene taggato "
            "nel gruppo.\n"
            "Pannello → Ringraziamenti manuali: segna a mano un ringraziamento.\n\n"
            "Tutti i comandi sugli utenti accettano ID, @username o inoltro.")

def _payload_text(kind, p):
    if kind == "xtream":
        return (f"Server: <code>{p['server']}</code>\nUtente: <code>{p['username']}</code>\n"
                f"Password: <code>{p['password']}</code>\n\n"
                f"M3U: <code>{p['server']}/get.php?username={p['username']}"
                f"&password={p['password']}&type=m3u_plus</code>")
    if kind == "stalker":
        return f"Portal: <code>{p['portal']}</code>\nMAC: <code>{p['mac']}</code>"
    return f"<code>{p['url']}</code>"

def _nome(r):
    return (r["full_name"] or "").strip() or "(senza nome)"

def _utente(r):
    return f"@{r['username']}" if r["username"] else "no username"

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
```
