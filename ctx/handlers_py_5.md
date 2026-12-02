# handlers.py — parte 5/23

```
        if d.get("uid") == uid:
            MULTI.pop(cid, None)
    for cid, it in list(TMP.items()):
        if it.get("uid") == uid:
            TMP.pop(cid, None)
    for cid, d in list(BULK.items()):
        if d.get("uid") == uid:
            BULK.pop(cid, None)

# ==================== BARZELLETTE ====================
def _barzelletta_interna():
    """Pesca una barzelletta italiana diversa dall'ultima usata."""
    if not BARZELLETTE:
        return "..."
    scelta = random.choice(BARZELLETTE)
    for _ in range(8):
        if scelta != _ULTIMA[0]:
            break
        scelta = random.choice(BARZELLETTE)
    _ULTIMA[0] = scelta
    return scelta

def _da_json(dati):
    """Estrae una battuta dai formati possibili del servizio."""
    if isinstance(dati, dict):
        elenco = dati.get("jokes")
        if isinstance(elenco, list):
            valide = [str(x).strip() for x in elenco if str(x).strip()]
            if valide:
                return random.choice(valide)
        testo = (dati.get("joke") or dati.get("text") or dati.get("battuta") or "")
        if not testo and dati.get("setup"):
            testo = (str(dati["setup"]) + "\n\n" +
                     str(dati.get("delivery") or dati.get("punchline") or ""))
        if str(testo).strip():
            return str(testo).strip()
        return ""
    if isinstance(dati, list) and dati:
        primo = dati[0]
        if isinstance(primo, str):
            valide = [str(x).strip() for x in dati if str(x).strip()]
            return random.choice(valide) if valide else ""
        if isinstance(primo, dict):
            testo = primo.get("joke") or primo.get("text") or ""
            return str(testo).strip()
    return ""

async def _barzelletta():
    url = (await db.get_setting("joke_api") or "").strip()
    if not url:
        return _barzelletta_interna()
    try:
        timeout = aiohttp.ClientTimeout(total=6)
        async with aiohttp.ClientSession(timeout=timeout) as s:
            async with s.get(url) as r:
                if r.status == 200:
                    dati = await r.json(content_type=None)
                    testo = _da_json(dati)
                    if testo:
                        _ULTIMA[0] = testo
                        return testo
    except Exception as e:
        print(f"barzelletta: {type(e).__name__}: {e}")
    return _barzelletta_interna()

def _kbd_privato(me):
    return InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✍️ Scrivimi in privato",
                             url=f"https://t.me/{me.username}")]])

async def _vai_privato(msg, bot, battuta=True, extra=""):
    """Nel gruppo il bot non consegna mai: barzelletta e pulsante per il privato."""
    nome = _esc(msg.from_user.first_name or "bello")
    parti = [extra] if extra else []
    if battuta and await db.get_int("joke_on") == 1:
        parti.append(await _barzelletta())
        parti.append(_fmt(await db.get_setting("joke_testo"), name=nome))
    elif not extra:
        parti.append(_fmt(await db.get_setting("ph_privato"), name=nome))
    try:
        await msg.reply("\n\n".join(parti),
                        reply_markup=_kbd_privato(await bot.me()),
                        link_preview_options=NO_PREVIEW)
    except Exception as e:
        print(f"vai_privato: {type(e).__name__}: {e}")

async def _conferma_grazie(msg, bot, registrato=True):
    testo = ("🙏 Grazie a te! Ringraziamento registrato."
             if registrato else "🙏 Prego!")
    try:
        await msg.reply(testo, reply_markup=_kbd_privato(await bot.me()),
                        link_preview_options=NO_PREVIEW)
    except Exception:
        pass

async def _reclamo(msg, bot):
    testo = _fmt(await db.get_setting("ph_reclamo"),
                 name=_esc(msg.from_user.first_name or "bello"),
                 bot=await _bot_tag(bot))
    try:
        await msg.reply(testo, reply_markup=_kbd_privato(await bot.me()),
                        link_preview_options=NO_PREVIEW)
    except Exception:
        pass

# ============================================================
# FINE BLOCCO 1 — nel tuo file, subito dopo, c'è:
# # ==================== PAGINE ====================
# ============================================================

# ==================== PAGINE ====================
async def _sono_admin(cb):
    """Risponde solo se NON e' admin: e' l'unica risposta in quel caso."""
    try:
        if await kb.is_admin_cb(cb):
            return True
    except Exception as e:
        await _avvisa(cb, e)
        return True
    try:
        await cb.answer("Non sei amministratore", show_alert=True)
    except Exception:
        pass
    return False

def _pagine(tot, per=PER_PAGE):
    return max(1, (tot + per - 1) // per)

def _taglio(righe, page, per=PER_PAGE):
    pagine = _pagine(len(righe), per)
    page = max(0, min(int(page), pagine - 1))
    fetta = righe[page * per:(page + 1) * per]
    if not fetta and page > 0:
        page = 0
        fetta = righe[:per]
        pagine = _pagine(len(righe), per)
    return page, pagine, fetta

def _coppia(data):
    """Legge a:u:<pagina>:<corrente> (o a:n:...) oppure lu:<pagina>."""
    pezzi = (data or "").split(":")
    if len(pezzi) >= 4 and pezzi[1] in ("u", "n"):
        try:
            return int(pezzi[2]), int(pezzi[3])
        except ValueError:
            pass
    if len(pezzi) >= 2:
        try:
            return int(pezzi[1]), None
        except ValueError:
```
