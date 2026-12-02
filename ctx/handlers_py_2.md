# handlers.py — parte 2/23

```
    joke_testo = State()
    joke_api = State()
    sil_da = State()
    sil_a = State()

class Ask(StatesGroup):
    wait = State()

# ==================== AIUTI ====================
def _ora(valore, fmt="%d/%m/%Y %H:%M"):
    try:
        return valore.astimezone(ROMA).strftime(fmt)
    except Exception:
        return "-"

def _fmt(testo, **valori):
    """Riempie solo i segnaposto conosciuti. Le graffe estranee restano scritte."""
    def sostituisci(m):
        chiave = m.group(1)
        return str(valori[chiave]) if chiave in valori else m.group(0)
    return SEGNAPOSTO_RE.sub(sostituisci, testo or "")

def _num(data, idx):
    try:
        return int((data or "").split(":")[idx])
    except Exception:
        return 0

def _human(delta):
    s = int(delta.total_seconds())
    d, s = divmod(s, 86400)
    h, s = divmod(s, 3600)
    m = s // 60
    out = []
    if d:
        out.append(f"{d}g")
    if h:
        out.append(f"{h}h")
    if m and not d:
        out.append(f"{m}m")
    return " ".join(out) or "pochi minuti"


def _tabella(intestazioni, righe, larghezze=None, coda=None):
    """Tabella monospace: dentro <pre> gli spazi tengono le colonne dritte."""
    teste = [_esc(str(h)) for h in intestazioni]
    celle = [[_esc(str(c)) for c in r] for r in righe]

    def misura(v):
        return len(v)

    if larghezze is None:
        larghezze = [max([misura(teste[i])] + [misura(r[i]) for r in celle])
                     for i in range(len(teste))]

    def taglia(v, w):
        if len(v) <= w:
            return v
        t = v[:max(1, w - 1)]
        if t.count("&") > t.count(";"):
            t = t[:t.rfind("&")]
        return t + "…"

    def componi(vals):
        return "  ".join(
            taglia(v, larghezze[i]).ljust(larghezze[i]) for i, v in enumerate(vals)).rstrip()

    out = [componi(teste), "━" * (sum(larghezze) + 2 * (len(larghezze) - 1))]
    for r in celle:
        out.append(componi(r))
    if coda:
        out.append(coda)
    return "<pre>" + "\n".join(out) + "</pre>"


def _giorni_residui(scadenza):
    if not scadenza:
        return "—"
    delta = (scadenza - dt.datetime.now(dt.timezone.utc)).days
    if delta < 0:
        return f"scaduta da {-delta}g"
    if delta == 0:
        return "oggi"
    return f"{delta}g"

async def _silenzio_totale():
    """Silenzio totale: solo gli admin passano, nessuna lista, nessuna risposta."""
    return await db.get_int("sil_totale") == 1

async def _quadro(s):
    acceso, da, a = await orario.impostazioni()
    fascia = orario.stato_breve(acceso, da, a)
    bot_on = await db.get_int("enabled")
    return (f"<b>Pannello admin</b>\n\n"
            f"📋 Libere: {s['free']} · 📤 Assegnate: {s['assigned']}\n"
            f"👤 Utenti: {s['users']} · 🛡 Admin: {s['admins']} · 👑 Proprietario: {s['super']}\n"
            f"🚫 Bannati: {s['banned']}\n"
            f"{'⚡ Bot attivo' if bot_on else '⛔ Bot spento'} · 🌙 {fascia}\n\n"
            f"🕐 {_ora(dt.datetime.now(dt.timezone.utc))}")

async def _statistiche_text():
    s = await db.stats()
    gid = await db.get_group_id()
    gonly = await db.get_int("group_only")
    en = await db.get_int("enabled")
    cool = await db.get_int("cooldown_days")
    minuti = await db.get_int("thanks_min")
    punizione = _esc(await db.get_setting("punizione"))
    acceso, da, a = await orario.impostazioni()
    fascia = orario.stato_breve(acceso, da, a)
    totale = await _silenzio_totale()
    return ("<b>📊 Statistiche</b>\n\n"
            f"📋 Liste libere: <b>{s['free']}</b>\n"
            f"📤 Liste assegnate: <b>{s['assigned']}</b>\n"
            f"🗂 Totale liste: <b>{s['free'] + s['assigned']}</b>\n\n"
            f"👤 Utenti: <b>{s['users']}</b>\n"
            f"🚫 Bannati: <b>{s['banned']}</b>\n"
            f"🛡 Admin: <b>{s['admins']}</b> · 👑 Proprietario: <b>{s['super']}</b>\n\n"
            f"👥 Gruppo: <code>{gid or 'non impostato'}</code>\n"
            f"🚦 Filtro gruppo: {'ON' if gonly else 'OFF (tutti passano)'}\n"
            f"⚡ Bot: {'ATTIVO' if en else 'SPENTO'}\n"
            f"🌙 Fascia: {fascia}\n"
            f"🔕 Silenzio totale: {'ON' if totale else 'OFF'}\n"
            f"⏳ Attesa: {cool} giorni · ⏱ Ringraziamento: {minuti} min\n"
            f"⚖️ Punizione: {punizione}\n\n"
            f"🕐 {_ora(dt.datetime.now(dt.timezone.utc))}")

def _comandi_text():
    return ("<b>📖 Comandi</b>\n\n"
            "<b>👤 Utente</b>\n"
            "/start-avvia il bot e mostra il benvenuto\n"
            "/lista-ricevi una lista IPTV (nel gruppo risponde con la barzelletta)\n"
            "/mio-la tua lista attuale e lo stato del ringraziamento\n"
            "/ping-verifica che il bot risponda (chat id e tipo chat)\n\n"
            "<b>🎬 Liste</b>\n"
            "/aggiungi-inserisci una lista (M3U, Xtream, Stalker, foto o txt)\n"
            "/liberi-liste non assegnate\n"
            "/assegnazioni-storico consegne con i ringraziamenti\n"
            "/revoca-ritira un'assegnazione\n"
            "/esporta-esporta le liste libere in JSON\n"
            "/log-scarica il file di log attività\n\n"
            "<b>👥 Utenti</b>\n"
            "/utenti-cerca un utente\n"
            "/elenco-elenco utenti a pagine\n"
            "/bannati-elenco utenti bannati\n"
            "/ban-blocca un utente\n"
            "/unban-sblocca un utente\n"
            "/reset-azzera l'attesa di un utente\n\n"
            "<b>🛡 Amministratori</b>\n"
            "/admin_add-aggiungi un amministratore\n"
```
