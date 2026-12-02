# handlers.py — parte 4/23

```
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
        return None
    uid = await db.find_by_username(name)
    if uid:
        return uid
    try:
        chat = await bot.get_chat("@" + name)
        return chat.id
    except Exception:
        pass
    righe = await db.find_users(name)
    if len(righe) == 1:
        return righe[0]["user_id"]
    return None

async def _target(msg, raw=None):
    uid = _forwarded_uid(msg)
    if uid:
        return uid
    return await resolve_uid(msg.bot, raw if raw is not None else (msg.text or ""))

async def _need_target(msg):
    await msg.answer("Non riesco a risolvere quel nome. Telegram permette di cercare uno "
                     "@username solo se il bot quella persona l'ha già incontrata.\n\n"
                     "Inoltra qui un suo messaggio, oppure mandami il suo ID numerico." + HINT,
                     reply_markup=kb.nav("a:menu"))

async def _stato_text(msg, bot):
    gid = await db.get_group_id()
    gonly = await db.get_int("group_only")
    en = await db.get_int("enabled")
    acceso, da, a = await orario.impostazioni()
    fascia = orario.stato_breve(acceso, da, a)
    ora = dt.datetime.now(ROMA).strftime("%H:%M")
    in_fascia = await orario.attiva()
    totale = await _silenzio_totale()
    if msg.from_user.id == kb.ANON_ID:
        who = await db.get_anon_verified(msg.chat.id)
        tu = f"verificato come <code>{who}</code>" if who else "NON verificato"
    else:
        try:
            m = await bot.get_chat_member(gid, msg.from_user.id) if gid else None
            tu = f"stato membro: {m.status}" if m else "gruppo non impostato"
        except Exception as e:
            tu = f"errore lettura membri: {type(e).__name__}"
    return (f"Gruppo configurato: <code>{gid}</code>\n"
            f"Filtro gruppo: {'ON' if gonly else 'OFF (tutti passano)'}\n"
            f"Bot: {'attivo' if en else 'spento'}\n"
            f"🌙 {fascia} · ora Roma {ora} · "
            f"{'DENTRO la fascia' if in_fascia else 'fuori fascia'}\n"
            f"🔕 Silenzio totale: {'ON' if totale else 'OFF'}\n"
            f"Tu: {tu}\n"
            f"Ora server: {_ora(dt.datetime.now(dt.timezone.utc))} (Europe/Rome)")

def _blocchi(testo):
    fuori, corrente = [], []
    for riga in (testo or "").splitlines():
        if riga.strip():
            corrente.append(riga.strip())
        elif corrente:
            fuori.append(corrente)
            corrente = []
    if corrente:
        fuori.append(corrente)
    return fuori

def _parse_m3u(testo):
    out = []
    for riga in (testo or "").splitlines():
        r = riga.strip()
        if r.startswith("http"):
            out.append({"kind": "m3u", "label": r[:40], "payload": {"url": r}})
    return out

def _parse_xtream(testo):
    out = []
    for b in _blocchi(testo):
        if len(b) < 3:
            continue
        server = b[0]
        if not server.startswith("http"):
            server = "http://" + server
        if not re.match(r"^https?://[^\s/]+", server):
            continue
        out.append({"kind": "xtream", "label": server.rstrip("/"),
                    "payload": {"server": server.rstrip("/"),
                                "username": b[1], "password": b[2]}})
    return out

def _parse_stalker(testo):
    out = []
    for b in _blocchi(testo):
        if len(b) < 2:
            continue
        portal = b[0]
        if not portal.startswith("http"):
            portal = "http://" + portal
        if not re.match(r"^https?://[^\s/]+", portal):
            continue
        mac = b[1].upper().replace("-", ":")
        if not MAC_RE.match(mac):
            continue
        out.append({"kind": "stalker", "label": portal.rstrip("/"),
                    "payload": {"portal": portal.rstrip("/"), "mac": mac}})
    return out

def _pulisci(uid):
    for cid, d in list(MULTI.items()):
```
