# handlers.py — parte 1/10

```
import asyncio
import datetime as dt
import io
import random
import shutil
import json
import re
import uuid
import inspect
from html import escape as _esc
from pathlib import Path
from zoneinfo import ZoneInfo

import aiohttp
from aiogram import Router, F, Bot
from aiogram.filters import Command, CommandStart, CommandObject, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (Message, CallbackQuery, FSInputFile,
                           InlineKeyboardMarkup, InlineKeyboardButton,
                           LinkPreviewOptions)

import classificatore
import db
import config
import orario
import utils as kb
from services import detect, detect_many, ocr_bytes, preview, test_list
from utils import IsAdmin, Trigger, NotCommand, AnonUnverified, Ringrazia

page_router = Router()
admin_router = Router()
admin_router.message.filter(IsAdmin())
admin_router.callback_query.filter(IsAdmin())
anon_router = Router()
user_router = Router()

BUSY = set()
TMP = {}
BULK = {}
MULTI = {}
DSEL = {}

ROMA = ZoneInfo("Europe/Rome")

MAC_RE = re.compile(r"^(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}$")
SEGNAPOSTO_RE = re.compile(r"\{(\w+)\}")

HINT = "\n\nScrivi /annulla per interrompere."

MAX_ANTEPRIMA = 15
PER_PAGE = 10
PER_PAGE_MAN = 8
PER_PAGE_HIST = 8

NONMOD = object()
NO_PREVIEW = LinkPreviewOptions(is_disabled=True)

BARZELLETTE = [
    "Un uomo entra in un bar e chiede un caffè. Il barista: «Decaffeinato?» "
    "«No, grazie, lo prendo qui.»",
    "Perché gli italiani non usano il GPS? Perché conoscono già tutte le scorciatoie "
    "e tutte le scuse.",
    "«Dottore, mi sento come un ponte.» «E cosa c'è sotto?» «L'acqua, dottore.»",
    "Al ristorante: «Cameriere, questo pollo è duro!» «E chi se ne frega, mica deve "
    "fare la caccia.»",
    "Perché il mare è salato? Perché ci hanno pisciato dentro i pesci per secoli.",
    "«Mamma, mi compri il gelato?» «No.» «E allora lo rubo.» «E allora compralo.»",
    "Un uomo va dal medico: «Dottore, quando mi alzo la mattina mi gira la testa.» "
    "«E chi te lo dice di alzarti?»",
    "Perché le donne vivono più degli uomini? Perché non devono sposarsi con un uomo.",
    "«Pronto, è il 118? Mia moglie sta per partorire!» «Respiri, signore.» "
    "«E poi?» «E poi si calmi, non è lei che deve partorire.»",
    "Un ubriaco entra in un bar alle nove del mattino e chiede un bicchiere d'acqua. "
    "Il barista lo guarda: «Ti senti bene?»",
    "Perché l'italiano medio mette il sale nel caffè? Perché ha sentito che fa bene "
    "alla pressione e lui non si fida di nessuno.",
    "«Come si chiama suo figlio?» «Mario, come il padre.» «E il padre?» «Mario.» "
    "«E suo marito?» «Mario.» «E lei?» «Maria.»",
    "Un uomo dice alla moglie: «Ho comprato una macchina nuova.» «E i soldi?» "
    "«Quelli li ho comprati dopo.»",
    "Perché il pesce non prende mai il raffreddore? Perché sta sempre in acqua e "
    "non si scopre.",
    "«Cameriere, c'è una mosca nel mio piatto.» «Normale, signore, il pesce è fresco.»",
    "Pierino torna da scuola: «Mamma, oggi ho preso dieci!» «In cosa?» «In condotta, "
    "però dieci.»",
    "Un tizio in farmacia: «Avete qualcosa per l'insonnia?» «Sì, questo.» "
    "«Funziona?» «Boh, io non lo uso mai.»",
    "Perché il caffè è meglio del sesso? Perché dopo non devi fumare e non devi "
    "chiamarlo il giorno dopo.",
    "«Dottore, mia moglie crede di essere un frigorifero.» «E da quanto?» «Da quando "
    "ha chiuso la porta e non parla più.»",
    "Un siciliano a Milano: «Scusi, per il Duomo?» «Sempre dritto.» «E chi si ferma?»",
    "Perché gli uomini amano le donne con il senso dell'umorismo? Perché così almeno "
    "una delle due ride.",
    "«Caro, mi trovi bella?» «Sì.» «E intelligente?» «Adesso non esageriamo.»",
    "Un prete in motorino viene fermato: «Patente e libretto.» «Guardi che sono un "
    "prete.» «E allora?» «E allora benedico la macchina.»",
    "Perché il matrimonio è come un assedio? Perché chi sta fuori vuole entrare e "
    "chi sta dentro vuole uscire.",
    "«Cameriere, il vino sa di tappo.» «Signore, è il tappo.»",
    "Un uomo al bar: «Un caffè e un bicchiere d'acqua.» «Per il caffè?» «No, per "
    "il bicchiere.»",
    "Perché a Napoli il mare è azzurro? Perché è tifoso.",
    "«Mamma, papà è caduto dalle scale!» «Si è fatto male?» «No, è caduto "
    "dall'ultimo gradino.»",
    "Un tizio al telefono: «Pronto, parlo con l'idraulico?» «Sì.» «Ho il lavandino "
    "otturato.» «E io che c'entro, mica l'ho otturato io.»",
    "Perché gli italiani scrivono le ricette? Perché non si fidano di chi cucina "
    "meglio di loro.",
    "«Dottore, ho perso la memoria.» «E da quando?» «Da quando? Da quando cosa?»",
    "Un uomo entra in banca: «Vorrei aprire un conto.» «Certo, quanto versa?» "
    "«Un litro.»",
    "Perché il gallo canta all'alba? Perché non ha il telefono e non può mettere "
    "la sveglia.",
    "«Caro, se morissi rifaresti il matrimonio?» «Con chi?» «Con te.» «Ah.»",
    "Perché i pesci non giocano a calcio? Perché hanno paura del portiere "
    "che è un polpo.",
    "Un tizio al ristorante: «Cameriere, questo vino è tappato.» «Ma è acqua.» "
    "«Appunto, è tappata.»",
]

_ULTIMA = [""]

class Add(StatesGroup):
    m3u = State()
    x_server = State()
    x_user = State()
    x_pass = State()
    s_portal = State()
    s_mac = State()
    confirm = State()
    bulk = State()

class SetTxt(StatesGroup):
    welcome = State()
    deny = State()
    not_member = State()
    consegna = State()
    richiesta = State()
    ok = State()
    ko = State()
    nolist = State()
    broken = State()
    privato = State()
    reclamo = State()
    minuti = State()
    punizione = State()
    pun_gruppo = State()
    pun_admin = State()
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
```
