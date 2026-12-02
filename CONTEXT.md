# Contesto bot-iptv
Commit: edcbf06332bf65577efa10fd08ecf97f8b4b367b

## bot.py

```
import asyncio
import logging
import os
import socket
import ssl
import traceback

import aiohttp
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode
from aiogram.types import BotCommand, BotCommandScopeDefault, BotCommandScopeChat, ErrorEvent
from aiohttp import web

import config
import db
from handlers import admin_router, anon_router, page_router, user_router

USER_CMDS = [
    BotCommand(command="lista", description="Ricevi una lista IPTV"),
    BotCommand(command="mio", description="La tua lista attuale"),
    BotCommand(command="start", description="Avvia"),
]
ADMIN_CMDS = USER_CMDS + [
    BotCommand(command="admin", description="Pannello admin"),
    BotCommand(command="orario", description="Fascia silenzio e cosa resta acceso"),
    BotCommand(command="stato", description="Diagnostica"),
    BotCommand(command="aggiungi", description="Aggiungi lista"),
    BotCommand(command="liberi", description="Liste libere"),
    BotCommand(command="assegnazioni", description="Storico assegnazioni"),
    BotCommand(command="revoca", description="Revoca un'assegnazione"),
    BotCommand(command="utenti", description="Cerca utente"),
    BotCommand(command="elenco", description="Elenco utenti"),
    BotCommand(command="bannati", description="Utenti bannati"),
    BotCommand(command="ban", description="Banna utente"),
    BotCommand(command="unban", description="Sblocca utente"),
    BotCommand(command="reset", description="Azzera cooldown"),
    BotCommand(command="admin_add", description="Aggiungi admin"),
    BotCommand(command="admin_del", description="Rimuovi admin"),
    BotCommand(command="cooldown", description="Imposta giorni"),
    BotCommand(command="setgroup", description="Imposta gruppo"),
    BotCommand(command="setlink", description="Imposta link gruppo"),
    BotCommand(command="verifica", description="Riverifica admin"),
    BotCommand(command="deverifica", description="Revoca verifica"),
    BotCommand(command="toggle", description="Accendi o spegni"),
    BotCommand(command="esporta", description="Esporta liste libere"),
    BotCommand(command="log", description="File di log"),
    BotCommand(command="comandi", description="Elenco comandi"),
]

TIMEOUT = 20


def make_connector(conn_proxy):
    if conn_proxy and conn_proxy.startswith("socks"):
        from aiohttp_socks import ProxyConnector
        return ProxyConnector.from_url(conn_proxy, ssl=ssl.create_default_context())
    return aiohttp.TCPConnector(family=socket.AF_INET, ssl=ssl.create_default_context())


def _create_connector(self, *args, **kwargs):
    return make_connector(getattr(self, "_conn_proxy", None))


AiohttpSession.create_connector = _create_connector
AiohttpSession.proxy = property(
    lambda self: getattr(self, "_req_proxy", None),
    lambda self, v: setattr(self, "_req_proxy", v),
)


def nuova_sessione(proxy, api=None):
    if api:
        from aiogram.client.telegram import TelegramAPIServer
        session = AiohttpSession(api=TelegramAPIServer.from_base(api), timeout=TIMEOUT)
    else:
        session = AiohttpSession(timeout=TIMEOUT)
    if proxy and proxy.startswith("socks"):
        session._conn_proxy = proxy
        session.proxy = None
    else:
        session._conn_proxy = None
        session.proxy = proxy
    return session


def _mask(url):
    if not url or "@" not in url:
        return url
    schema, resto = url.split("://", 1)
    cred, host = resto.split("@", 1)
    return f"{schema}://{cred.split(':')[0]}:***@{host}"


async def _health(_):
    return web.Response(text="ok")


async def start_health_once():
    port = os.getenv("PORT")
    if not port:
        return
    app = web.Application()
    app.router.add_get("/health", _health)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(port)).start()
    print(f"Health server su :{port}")


async def _errori(event: ErrorEvent):
    """aiogram 3 passa un ErrorEvent: dentro ci sono .update e .exception."""
    exception = getattr(event, "exception", None)
    update = getattr(event, "update", None)
    if exception is None:
        return True
    print(f"ERRORE HANDLER: {type(exception).__name__}: {exception}")
    traceback.print_exception(type(exception), exception, exception.__traceback__)
    testo = f"{type(exception).__name__}: {exception}"[:190]
    try:
        cb = getattr(update, "callback_query", None) if update else None
        if cb:
            await cb.answer(f"ERRORE {testo}", show_alert=True)
            return True
        msg = getattr(update, "message", None) if update else None
        if msg:
            await msg.answer(f"<b>ERRORE</b>\n<code>{testo}</code>")
    except Exception:
        pass
    return True


def build_dispatcher() -> Dispatcher:
    for r in (page_router, admin_router, anon_router, user_router):
        r._parent_router = None
    dp = Dispatcher()
    dp.include_router(page_router)
    dp.include_router(admin_router)
    dp.include_router(anon_router)
    dp.include_router(user_router)
    dp.errors.register(_errori)
    return dp


async def _get(url, proxy=None, etichetta=""):
    try:
        conn = make_connector(proxy)
        kw = {}
        if proxy and not proxy.startswith("socks"):
            kw["proxy"] = proxy
        async with aiohttp.ClientSession(
                connector=conn, timeout=aiohttp.ClientTimeout(total=20, connect=8)) as s:
            async with s.get(url, **kw) as r:
                corpo = (await r.text())[:90]
                print(f"   {etichetta}: HTTP {r.status} {corpo}")
                return r.status == 200
    except Exception as e:
        print(f"   {etichetta}: {type(e).__name__}")
        return False


async def _attendi_rete(bot) -> bool:
    for i in range(1, 4):
        try:
            me = await bot.me()
            print(f"Avviato come @{me.username}")
            return True
        except Exception as e:
            print(f"Telegram non raggiungibile ({type(e).__name__}), tentativo {i}/3")
            traceback.print_exc()
            await asyncio.sleep(5)
    return False


async def _registra_comandi(bot):
    for tentativo in range(1, 3):
        try:
            await bot.set_my_commands(USER_CMDS, scope=BotCommandScopeDefault())
            for uid in config.SUPER_ADMINS:
                try:
                    await bot.set_my_commands(ADMIN_CMDS, scope=BotCommandScopeChat(chat_id=uid))
                except Exception:
                    pass
            print("Comandi registrati")
            return
        except Exception as e:
            print(f"Comandi non registrati ({type(e).__name__})")
            await asyncio.sleep(15)


async def _avvisa_admin(bot):
    testo = ("♻️ <b>Nuova versione attiva</b>\n\n"
             "Il bot è stato aggiornato. Riapri il pannello con /admin: "
             "i pulsanti vecchi possono essere diversi.")
    destinatari = set(config.SUPER_ADMINS)
    for r in await db.all_admins():
        destinatari.add(r["user_id"])
    for uid in destinatari:
        try:
            await bot.send_message(uid, testo)
        except Exception:
            pass


async def avvisa_admin(bot, solo=None):
    testo = ("♻️ <b>Bot ricaricato</b>\n\n"
             "Comandi e pannello sono stati riallineati. Riapri con /admin.")
    destinatari = {solo} if solo else set(config.SUPER_ADMINS)
    if not solo:
        for r in await db.all_admins():
            destinatari.add(r["user_id"])
    for uid in destinatari:
        try:
            await bot.send_message(uid, testo)
        except Exception:
            pass


async def run_once():
    await db.init()

    api = (os.getenv("TELEGRAM_API") or "").strip().rstrip("/") or None
    proxy = (os.getenv("PROXY_URL") or "").strip() or None
    base = api or "https://api.telegram.org"
    getme = f"{base}/bot{config.BOT_TOKEN}/getMe"

    if api:
        print(f"Relay configurato: {api}")

    via_relay = via_direct = via_proxy = False

    if api:
        print("--- TEST R: relay ---")
        via_relay = await _get(getme, None, "telegram via relay")

    if not via_relay:
        print("--- TEST B: telegram diretto ---")
        via_direct = await _get(getme, None, "telegram diretto")

    if not via_relay and not via_direct and proxy:
        print(f"--- TEST C: proxy {_mask(proxy)} ---")
        via_proxy = await _get(getme, proxy, "telegram via proxy")

    if not (via_relay or via_direct or via_proxy):
        print("=== NESSUNA VIA VALIDA ===")
        if not api:
            print("Crea il relay Cloudflare e imposta TELEGRAM_API")
        await db.close()
        return

    if via_relay:
        print("Via scelta: relay")
        session = nuova_sessione(None, api)
        polling_timeout = 20
    elif via_direct:
        print("Via scelta: diretta")
        session = nuova_sessione(None)
        polling_timeout = 30
    else:
        print("Via scelta: proxy")
        session = nuova_sessione(proxy)
        polling_timeout = 30

    bot = Bot(config.BOT_TOKEN, session=session,
              default=DefaultBotProperties(parse_mode=ParseMode.HTML))

    if not await _attendi_rete(bot):
        try:
            await bot.session.close()
        except Exception:
            pass
        await db.close()
        return

    dp = build_dispatcher()
    try:
        await bot.delete_webhook(drop_pending_updates=True)
    except Exception as e:
        print(f"delete_webhook saltato: {type(e).__name__}")

    await _registra_comandi(bot)
    asyncio.create_task(_avvisa_admin(bot))
    print("POLLING ATTIVO")

    try:
        await dp.start_polling(bot, polling_timeout=polling_timeout)
    finally:
        try:
            await bot.session.close()
        except Exception:
            pass
        await db.close()


async def supervisor():
    logging.basicConfig(level=logging.INFO)
    await start_health_once()
    while True:
        try:
            await run_once()
        except Exception as e:
            print(f"Crash: {type(e).__name__}: {e}")
            traceback.print_exc()
        print("Nuovo tentativo tra 10 secondi")
        await asyncio.sleep(10)


if __name__ == "__main__":
    asyncio.run(supervisor())

```

## config.py

```
import os
import time
from pathlib import Path

TZ_NAME = os.environ.get("TZ_NAME", "Europe/Rome").strip() or "Europe/Rome"
os.environ["TZ"] = TZ_NAME
try:
    time.tzset()
except Exception:
    pass

try:
    from zoneinfo import ZoneInfo
    ZoneInfo(TZ_NAME)
except Exception as e:
    raise SystemExit(
        f"Fuso orario {TZ_NAME} non disponibile ({type(e).__name__}: {e}). "
        "Aggiungi 'tzdata' a requirements.txt oppure installa il pacchetto "
        "tzdata nell'immagine.")

BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()

SUPER_ADMINS = set()
for _voce in os.environ.get("SUPER_ADMINS", "").replace(" ", "").split(","):
    if not _voce:
        continue
    try:
        SUPER_ADMINS.add(int(_voce))
    except ValueError:
        print(f"SUPER_ADMINS: ignoro '{_voce}', non è un ID numerico")

try:
    GROUP_ID = int((os.environ.get("GROUP_ID", "0") or "0").strip() or 0)
except ValueError:
    GROUP_ID = 0

if GROUP_ID > 0:
    print(f"GROUP_ID={GROUP_ID} è positivo: gli ID dei gruppi sono negativi, "
          "controlla di non aver messo l'ID di un utente")

MEDIA_DIR = Path(os.environ.get("MEDIA_DIR", "/tmp/media"))
try:
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
except Exception as e:
    print(f"MEDIA_DIR non creabile ({type(e).__name__}: {e})")

FFMPEG = os.environ.get("FFMPEG_BIN", "ffmpeg")
PLAYWRIGHT_FALLBACK = False

if not BOT_TOKEN:
    raise SystemExit("Manca la variabile BOT_TOKEN")
if not DATABASE_URL:
    raise SystemExit("Manca la variabile DATABASE_URL")
if not SUPER_ADMINS:
    print("ATTENZIONE: SUPER_ADMINS è vuoto. Nessuno può aprire /admin "
          "finché non aggiungi un admin a mano nel database.")

```

## db.py

```
import datetime as dt
import json

import asyncpg

import config
from services import chiavi_lista

SCHEMA = """
CREATE TABLE IF NOT EXISTS admins(
  user_id BIGINT PRIMARY KEY, username TEXT, added_by BIGINT, added_at TIMESTAMPTZ NOT NULL);

CREATE TABLE IF NOT EXISTS admin_names(
  username TEXT PRIMARY KEY, added_by BIGINT, added_at TIMESTAMPTZ NOT NULL);

CREATE TABLE IF NOT EXISTS users(
  user_id BIGINT PRIMARY KEY, username TEXT, full_name TEXT, first_seen TIMESTAMPTZ NOT NULL,
  last_request TIMESTAMPTZ, next_available TIMESTAMPTZ,
  banned BOOLEAN NOT NULL DEFAULT FALSE, ban_reason TEXT);

CREATE TABLE IF NOT EXISTS lists(
  id SERIAL PRIMARY KEY, kind TEXT NOT NULL, payload JSONB NOT NULL, label TEXT,
  status TEXT NOT NULL DEFAULT 'free', added_by BIGINT, added_at TIMESTAMPTZ NOT NULL,
  tested BOOLEAN NOT NULL DEFAULT FALSE, test_ok BOOLEAN NOT NULL DEFAULT FALSE, test_note TEXT);

CREATE TABLE IF NOT EXISTS assignments(
  id SERIAL PRIMARY KEY, list_id INTEGER NOT NULL, user_id BIGINT NOT NULL,
  assigned_at TIMESTAMPTZ NOT NULL, expires_at TIMESTAMPTZ, revoked BOOLEAN NOT NULL DEFAULT FALSE,
  thanks_deadline TIMESTAMPTZ, thanked_at TIMESTAMPTZ);

CREATE TABLE IF NOT EXISTS anon_verified(
  chat_id BIGINT PRIMARY KEY, user_id BIGINT NOT NULL, verified_at TIMESTAMPTZ NOT NULL);

CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT);

CREATE TABLE IF NOT EXISTS logs(
  id SERIAL PRIMARY KEY, ts TIMESTAMPTZ NOT NULL, actor BIGINT, action TEXT NOT NULL, detail TEXT);

CREATE INDEX IF NOT EXISTS idx_lists_status ON lists(status);
CREATE INDEX IF NOT EXISTS idx_assign_user ON assignments(user_id);
CREATE INDEX IF NOT EXISTS idx_assign_when ON assignments(assigned_at DESC);
"""

DEFAULTS = {
    "cooldown_days": "7",
    "enabled": "1",
    "send_proof": "1",
    "max_attempts": "3",
    "anon_ttl_min": "120",
    "group_id": "0",
    "group_only": "1",
    "group_link": "",
    "thanks_min": "10",
    "silenzio_on": "0",
    "silenzio_da": "00:00",
    "silenzio_a": "07:00",
    "sil_totale": "0",
    "sil_g_liste": "1",
    "sil_g_ringraziamenti": "1",
    "sil_g_conferme": "1",
    "sil_g_barzellette": "0",
    "sil_p_libere": "1",
    "sil_p_liste": "1",
    "sil_p_conferme": "1",
    "sil_n_avvisi": "1",
    "sil_n_punizioni": "1",
    "punizione": "ammonizione",
    "pun_gruppo": ("⚠️ {user} — non hai rispettato il regolamento del gruppo: "
                   "non hai ringraziato entro {minuti} minuti.\n\n"
                   "Punizione prevista: <b>{punizione}</b>\n"
                   "La applica un admin."),
    "pun_admin": ("⚖️ <b>Punizione da applicare</b>\n\n"
                  "Utente: {name}\n"
                  "Username: {user}\n"
                  "ID: <code>{id}</code>\n"
                  "Lista: #{lista}\n"
                  "Motivo: nessun ringraziamento entro {minuti} minuti.\n\n"
                  "Da applicare: <b>{punizione}</b>\n"
                  "{quando}"),
    "joke_on": "1",
    "joke_api": "https://raw.githubusercontent.com/marchrius/Battute.json/master/battute.json",
    "joke_testo": "Coglionazzo! 😂❤️",
    "ph_privato": ("🍿 {name}, le liste le do <b>solo in privato</b>.\n"
                   "Aprimi qui sotto, premi START e te la mando subito. 😉"),
    "ph_reclamo": ("🔧 Ok {name}, la segno come <b>non funzionante</b>.\n\n"
                   "Mandami qui lo screenshot e un grazie taggando {bot}: così gli admin "
                   "la ritirano e te ne danno un'altra. 🙏"),
    "welcome": ("👋 Ciao {name}!\n\n"
                "Benvenuto nel canale liste. 🎬\n"
                "Premi il pulsante qui sotto per ricevere la tua lista IPTV: "
                "una ogni {days} giorni.\n\n"
                "🍿 Buona visione!"),
    "ph_consegna": ("🎁 <b>Ecco la tua lista, {name}!</b>\n"
                    "Se funziona come deve, fammelo sapere nel gruppo: "
                    "è l'unica prova che il lavoro è buono. 💪\n\n"
                    "🍿 Buona visione!"),
    "ph_richiesta": ("⏱ <b>{minuti} minuti di tempo</b>, {name}!\n\n"
                     "📸 Manda nel gruppo lo <b>screenshot</b> della lista che funziona "
                     "e un grazie, taggando {bot}.\n\n"
                     "🏆 Così gli admin sanno che la lista è valida e tu resti in regola.\n"
                     "❗ Se non lo fai in tempo, parte un avviso automatico."),
    "ph_ok": ("🙏 <b>Grazie {name}!</b>\n"
              "Ringraziamento registrato, sei un grande. ⭐"),
    "ph_ko": ("⏰ {name}, non ho visto il tuo ringraziamento nel gruppo.\n\n"
              "📸 Manda lo screenshot e un grazie taggando {bot}, così sistemi tutto. 🙏"),
    "deny_text": ("⏳ Hai già ricevuto una lista, {name}.\n"
                  "Potrai chiederne un'altra <b>{when}</b> (tra {left}). 🍿"),
    "not_member": ("⛔ Per usare il bot devi essere nel gruppo ufficiale.\n\n"
                   "👉 Entra qui: {link}\n"
                   "Poi riprova con /start. 🚀"),
    "no_lists": ("📭 Al momento non ci sono liste disponibili, {name}.\n"
                 "Riprova più tardi, sto rifornendo. ⏳"),
    "broken_all": ("🛠 Nessuna lista ha superato il test, {name}.\n"
                   "Avvisa un admin, ci stiamo lavorando. 🔧"),
}

VECCHIE_FRASI = {
    "welcome": ("Ciao {name}!\n\n"
                "Premi il pulsante per ricevere una lista IPTV. Una lista ogni {days} giorni."),
    "ph_consegna": ("Ecco la tua lista, {name}. Se funziona come deve, fammelo sapere nel "
                    "gruppo: è la nostra unica prova che il lavoro è buono. 🎬"),
    "ph_richiesta": ("⏱ <b>Hai {minuti} minuti</b> per ringraziare nel gruppo: manda lo "
                     "<b>screenshot</b> della lista che funziona e una frase di ringraziamento, "
                     "taggando {bot}.\n\nSe non lo fai in tempo, parto con un avviso "
                     "automatico agli admin."),
    "ph_ok": "🙏 Grazie {name}, ringraziamento registrato. Così si fa.",
    "ph_ko": ("⏱ Non ho visto il tuo ringraziamento nel gruppo, {name}. Manda lo screenshot "
              "e un grazie taggando {bot}, così gli admin sanno che la lista va bene."),
    "deny_text": ("Hai gia ricevuto una lista. Potrai richiederne un'altra <b>{when}</b> "
                  "(tra {left})."),
    "not_member": ("Per usare questo bot devi essere membro del gruppo ufficiale. "
                   "Entra nel gruppo, poi riprova con /start."),
    "no_lists": "Al momento non ci sono liste disponibili. Riprova piu tardi.",
    "broken_all": "Nessuna lista ha superato il test. Avvisa un admin.",
    "joke_testo": ("Coglionazzo! 😂❤️\n"
                   "Mi devi scrivere in privato se vuoi una lista! 🍿😉"),
}

FRASI_CHIAVI = list(VECCHIE_FRASI)

PHRASE_VER = "5"

VECCHIA_API = "https://italian-jokes.vercel.app/api/jokes"

NUOVA_API = "https://raw.githubusercontent.com/marchrius/Battute.json/master/battute.json"

_pool = None


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


async def init():
    global _pool
    _pool = await asyncpg.create_pool(config.DATABASE_URL, min_size=1, max_size=5,
                                      ssl=False, command_timeout=30)
    async with _pool.acquire() as c:
        await c.execute(SCHEMA)
        await c.execute("ALTER TABLE assignments ADD COLUMN IF NOT EXISTS thanks_deadline TIMESTAMPTZ")
        await c.execute("ALTER TABLE assignments ADD COLUMN IF NOT EXISTS thanked_at TIMESTAMPTZ")
        for k, v in DEFAULTS.items():
            await c.execute("INSERT INTO settings(key,value) VALUES($1,$2) "
                            "ON CONFLICT(key) DO NOTHING", k, v)
        versione = await c.fetchval("SELECT value FROM settings WHERE key='ph_ver'")
        if (versione or "") != PHRASE_VER:
            for k in FRASI_CHIAVI:
                if k not in DEFAULTS:
                    continue
                await c.execute("UPDATE settings SET value=$2 WHERE key=$1 AND value=$3",
                                k, DEFAULTS[k], VECCHIE_FRASI[k])
            await c.execute("INSERT INTO settings(key,value) VALUES('ph_ver',$1) "
                            "ON CONFLICT(key) DO UPDATE SET value=excluded.value", PHRASE_VER)
        await c.execute("UPDATE settings SET value=$2 WHERE key='joke_api' "
                        "AND (value='' OR value=$1)", VECCHIA_API, NUOVA_API)
        await c.execute("DELETE FROM settings WHERE key='warn_cmd'")


async def close():
    if _pool:
        await _pool.close()


async def log(actor, action, detail=""):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO logs(ts,actor,action,detail) VALUES($1,$2,$3,$4)",
                        now(), actor, action, detail)


async def all_logs(limit=3000):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT g.id, g.ts, g.actor, g.action, g.detail, u.username, u.full_name "
            "FROM logs g LEFT JOIN users u ON u.user_id = g.actor "
            "ORDER BY g.id DESC LIMIT $1", limit)


async def get_setting(key):
    async with _pool.acquire() as c:
        val = await c.fetchval("SELECT value FROM settings WHERE key=$1", key)
    return val if val is not None else DEFAULTS.get(key, "")


async def get_int(key):
    try:
        return int(await get_setting(key))
    except (TypeError, ValueError):
        return int(DEFAULTS.get(key, "0"))


async def get_group_id():
    raw = (await get_setting("group_id") or "").strip()
    if raw and raw != "0":
        try:
            return int(raw)
        except ValueError:
            pass
    return config.GROUP_ID


async def set_setting(key, value):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO settings(key,value) VALUES($1,$2) "
                        "ON CONFLICT(key) DO UPDATE SET value=excluded.value", key, value)


async def is_admin(uid, username=None):
    if uid in config.SUPER_ADMINS:
        return True
    async with _pool.acquire() as c:
        if await c.fetchval("SELECT 1 FROM admins WHERE user_id=$1", uid) is not None:
            return True
        if username:
            return await c.fetchval(
                "SELECT 1 FROM admin_names WHERE lower(username)=lower($1)", username) is not None
    return False


async def add_admin_name(username, by):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO admin_names(username,added_by,added_at) VALUES($1,$2,$3) "
                        "ON CONFLICT(username) DO NOTHING", username.lstrip("@"), by, now())


async def del_admin_name(username):
    async with _pool.acquire() as c:
        await c.execute("DELETE FROM admin_names WHERE lower(username)=lower($1)",
                        username.lstrip("@"))


async def list_admin_names():
    async with _pool.acquire() as c:
        return await c.fetch("SELECT username FROM admin_names ORDER BY added_at")


async def add_admin(uid, username, by):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO admins(user_id,username,added_by,added_at) VALUES($1,$2,$3,$4) "
                        "ON CONFLICT(user_id) DO NOTHING", uid, username, by, now())


async def del_admin(uid):
    async with _pool.acquire() as c:
        await c.execute("DELETE FROM admins WHERE user_id=$1", uid)


async def list_admins():
    async with _pool.acquire() as c:
        return await c.fetch("SELECT user_id, username FROM admins ORDER BY added_at")


async def set_anon_verified(chat_id, user_id):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO anon_verified(chat_id,user_id,verified_at) VALUES($1,$2,$3) "
                        "ON CONFLICT(chat_id) DO UPDATE SET user_id=excluded.user_id, "
                        "verified_at=excluded.verified_at", chat_id, user_id, now())


async def get_anon_verified(chat_id):
    async with _pool.acquire() as c:
        return await c.fetchval("SELECT user_id FROM anon_verified WHERE chat_id=$1", chat_id)


async def clear_anon_verified(chat_id):
    async with _pool.acquire() as c:
        await c.execute("DELETE FROM anon_verified WHERE chat_id=$1", chat_id)


async def clear_anon_by_user(uid):
    async with _pool.acquire() as c:
        await c.execute("DELETE FROM anon_verified WHERE user_id=$1", uid)


async def touch_user(uid, username, full_name):
    async with _pool.acquire() as c:
        await c.execute(
            "INSERT INTO users(user_id,username,full_name,first_seen) VALUES($1,$2,$3,$4) "
            "ON CONFLICT(user_id) DO UPDATE SET username=excluded.username, "
            "full_name=excluded.full_name", uid, username, full_name, now())
        if username:
            migrato = await c.fetchval(
                "DELETE FROM admin_names WHERE lower(username)=lower($1) RETURNING username",
                username)
            if migrato:
                await c.execute(
                    "INSERT INTO admins(user_id,username,added_at) VALUES($1,$2,$3) "
                    "ON CONFLICT(user_id) DO NOTHING", uid, username, now())


async def get_user(uid):
    async with _pool.acquire() as c:
        return await c.fetchrow("SELECT * FROM users WHERE user_id=$1", uid)


async def set_next(uid, when):
    async with _pool.acquire() as c:
        await c.execute("UPDATE users SET last_request=$1, next_available=$2 WHERE user_id=$3",
                        now(), when, uid)


async def clear_next(uid):
    async with _pool.acquire() as c:
        await c.execute("UPDATE users SET next_available=NULL WHERE user_id=$1", uid)


async def ban(uid, reason):
    async with _pool.acquire() as c:
        await c.execute("UPDATE users SET banned=TRUE, ban_reason=$1 WHERE user_id=$2", reason, uid)


async def unban(uid):
    async with _pool.acquire() as c:
        await c.execute("UPDATE users SET banned=FALSE, ban_reason=NULL WHERE user_id=$1", uid)


async def find_users(q):
    q2 = q.lstrip("@")
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT * FROM users WHERE user_id::text=$1 OR username ILIKE $2 LIMIT 10",
            q2, f"%{q2}%")


async def find_by_username(name):
    async with _pool.acquire() as c:
        return await c.fetchval("SELECT user_id FROM users WHERE username ILIKE $1 LIMIT 1", name)


async def ensure_user(uid):
    async with _pool.acquire() as c:
        await c.execute("INSERT INTO users(user_id,first_seen) VALUES($1,$2) "
                        "ON CONFLICT(user_id) DO NOTHING", uid, now())


async def add_list(kind, payload, label, by):
    async with _pool.acquire() as c:
        return await c.fetchval(
            "INSERT INTO lists(kind,payload,label,added_by,added_at) VALUES($1,$2,$3,$4,$5) RETURNING id",
            kind, json.dumps(payload, ensure_ascii=False), label, by, now())


async def lista_simile(kind, payload):
    chiavi = chiavi_lista(kind, payload)
    if not chiavi:
        return None
    async with _pool.acquire() as c:
        righe = await c.fetch(
            "SELECT id, kind, payload, status, label FROM lists WHERE kind=$1 ORDER BY id", kind)
    for r in righe:
        if chiavi & chiavi_lista(kind, json.loads(r["payload"])):
            return r
    return None


async def set_test(lid, ok, note):
    async with _pool.acquire() as c:
        await c.execute("UPDATE lists SET tested=TRUE, test_ok=$1, test_note=$2 WHERE id=$3",
                        ok, (note or "")[:400], lid)


async def free_count():
    async with _pool.acquire() as c:
        return await c.fetchval("SELECT COUNT(*) FROM lists WHERE status='free'")


async def random_free():
    async with _pool.acquire() as c:
        return await c.fetchrow("SELECT * FROM lists WHERE status='free' ORDER BY random() LIMIT 1")


async def random_free_ok():
    async with _pool.acquire() as c:
        return await c.fetchrow(
            "SELECT * FROM lists WHERE status='free' AND test_ok=TRUE ORDER BY random() LIMIT 1")


async def free_lists(limit=15):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT id,kind,label,added_at FROM lists WHERE status='free' ORDER BY id DESC LIMIT $1",
            limit)


async def payload_of(row):
    return json.loads(row["payload"])


async def assign(lid, uid, expires_at, thanks_deadline=None):
    """Prende la lista solo se è ancora libera. None se qualcuno l'ha già presa."""
    async with _pool.acquire() as c:
        async with c.transaction():
            preso = await c.fetchval(
                "UPDATE lists SET status='assigned' WHERE id=$1 AND status='free' RETURNING id", lid)
            if not preso:
                return None
            return await c.fetchval(
                "INSERT INTO assignments(list_id,user_id,assigned_at,expires_at,thanks_deadline) "
                "VALUES($1,$2,$3,$4,$5) RETURNING id",
                lid, uid, now(), expires_at, thanks_deadline)


async def get_assignment(aid):
    async with _pool.acquire() as c:
        return await c.fetchrow("SELECT * FROM assignments WHERE id=$1", aid)


async def pending_thanks(uid):
    async with _pool.acquire() as c:
        return await c.fetchrow(
            "SELECT a.*, l.kind FROM assignments a LEFT JOIN lists l ON l.id=a.list_id "
            "WHERE a.user_id=$1 AND a.revoked=FALSE AND a.thanked_at IS NULL "
            "AND a.thanks_deadline IS NOT NULL AND a.thanks_deadline > $2 "
            "ORDER BY a.id DESC LIMIT 1", uid, now())


async def ultima_non_ringraziata(uid):
    """Ultima consegna ancora senza ringraziamento, anche se il tempo è scaduto."""
    async with _pool.acquire() as c:
        return await c.fetchrow(
            "SELECT a.*, l.kind FROM assignments a LEFT JOIN lists l ON l.id=a.list_id "
            "WHERE a.user_id=$1 AND a.revoked=FALSE AND a.thanked_at IS NULL "
            "AND a.thanks_deadline IS NOT NULL ORDER BY a.id DESC LIMIT 1", uid)


async def mark_thanked(uid):
    async with _pool.acquire() as c:
        return await c.fetchval(
            "UPDATE assignments SET thanked_at=$2 WHERE id = ("
            "  SELECT id FROM assignments WHERE user_id=$1 AND revoked=FALSE "
            "  AND thanked_at IS NULL AND thanks_deadline IS NOT NULL "
            "  ORDER BY id DESC LIMIT 1) RETURNING id", uid, now())


async def set_thanked(aid, si):
    """Forzatura manuale: si=True registra il ringraziamento, si=False lo toglie."""
    async with _pool.acquire() as c:
        if si:
            await c.execute("UPDATE assignments SET thanked_at=$2, "
                            "thanks_deadline=COALESCE(thanks_deadline,$2) WHERE id=$1",
                            aid, now())
        else:
            await c.execute("UPDATE assignments SET thanked_at=NULL, "
                            "thanks_deadline=$2 WHERE id=$1",
                            aid, now() - dt.timedelta(minutes=1))


async def utenti_con_assegnazioni():
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT u.user_id, u.username, u.full_name, COUNT(a.id) AS tot "
            "FROM assignments a JOIN users u ON u.user_id=a.user_id "
            "GROUP BY u.user_id, u.username, u.full_name "
            "ORDER BY COALESCE(u.full_name, u.username)")


async def assegnazioni_utente(uid, limit=25):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT a.*, l.kind, l.label FROM assignments a "
            "LEFT JOIN lists l ON l.id=a.list_id WHERE a.user_id=$1 "
            "ORDER BY a.id DESC LIMIT $2", uid, limit)


async def last_assignment(uid):
    async with _pool.acquire() as c:
        return await c.fetchrow(
            "SELECT a.*, l.kind, l.label FROM assignments a JOIN lists l ON l.id=a.list_id "
            "WHERE a.user_id=$1 AND a.revoked=FALSE ORDER BY a.id DESC LIMIT 1", uid)


async def assignments(limit=20):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT a.*, l.kind, l.label, u.username, u.full_name FROM assignments a "
            "JOIN lists l ON l.id=a.list_id LEFT JOIN users u ON u.user_id=a.user_id "
            "ORDER BY a.id DESC LIMIT $1", limit)


async def count_assignments():
    async with _pool.acquire() as c:
        return await c.fetchval("SELECT COUNT(*) FROM assignments")


async def assignments_page(offset, limit):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT a.*, l.kind, l.label, u.username, u.full_name FROM assignments a "
            "JOIN lists l ON l.id=a.list_id LEFT JOIN users u ON u.user_id=a.user_id "
            "ORDER BY a.id DESC OFFSET $1 LIMIT $2", offset, limit)


async def assignments_stats():
    async with _pool.acquire() as c:
        r = await c.fetchrow(
            "SELECT "
            " COUNT(*) FILTER (WHERE thanked_at IS NOT NULL) AS si, "
            " COUNT(*) FILTER (WHERE revoked) AS rev, "
            " COUNT(*) FILTER (WHERE NOT revoked AND thanked_at IS NULL "
            "   AND thanks_deadline IS NOT NULL AND thanks_deadline <= now()) AS no, "
            " COUNT(*) FILTER (WHERE NOT revoked AND thanked_at IS NULL "
            "   AND thanks_deadline > now()) AS attesa "
            "FROM assignments")
    return dict(r)


async def revoke(aid):
    async with _pool.acquire() as c:
        async with c.transaction():
            row = await c.fetchrow("SELECT * FROM assignments WHERE id=$1", aid)
            if not row:
                return None
            await c.execute("UPDATE assignments SET revoked=TRUE WHERE id=$1", aid)
            await c.execute("UPDATE lists SET status='free' WHERE id=$1", row["list_id"])
            await c.execute("UPDATE users SET next_available=NULL WHERE user_id=$1", row["user_id"])
            return row


async def stats():
    async with _pool.acquire() as c:
        su = list(config.SUPER_ADMINS)
        out = {}
        out["free"] = await c.fetchval("SELECT COUNT(*) FROM lists WHERE status='free'")
        out["assigned"] = await c.fetchval("SELECT COUNT(*) FROM lists WHERE status='assigned'")
        out["banned"] = await c.fetchval("SELECT COUNT(*) FROM users WHERE banned=TRUE")
        out["super"] = len(su)
        out["admins"] = (await c.fetchval(
            "SELECT COUNT(*) FROM admins WHERE user_id <> ALL($1::bigint[])", su)
            + await c.fetchval("SELECT COUNT(*) FROM admin_names"))
        out["users"] = await c.fetchval(
            "SELECT COUNT(*) FROM users WHERE user_id <> ALL($1::bigint[]) "
            "AND user_id NOT IN (SELECT user_id FROM admins) "
            "AND (username IS NULL OR lower(username) NOT IN "
            "     (SELECT lower(username) FROM admin_names))", su)
        return out


async def all_free_payloads():
    async with _pool.acquire() as c:
        rows = await c.fetch("SELECT id,kind,payload,label,added_at FROM lists WHERE status='free'")
        return [{**dict(r), "added_at": r["added_at"].isoformat()} for r in rows]


# ---- elenchi utenti: righe vere, il taglio avviene in Python ----
async def all_users_list(escludi):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT user_id, username, full_name, banned FROM users "
            "WHERE user_id <> ALL($1::bigint[]) "
            "AND user_id NOT IN (SELECT user_id FROM admins) "
            "AND (username IS NULL OR lower(username) NOT IN "
            "     (SELECT lower(username) FROM admin_names)) "
            "ORDER BY first_seen DESC", list(escludi))


async def banned_users_list():
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT user_id, username, full_name, ban_reason FROM users "
            "WHERE banned = TRUE ORDER BY first_seen DESC")


async def all_users(offset, limit, escludi):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT user_id, username, full_name, banned FROM users "
            "WHERE user_id <> ALL($3::bigint[]) "
            "AND user_id NOT IN (SELECT user_id FROM admins) "
            "AND (username IS NULL OR lower(username) NOT IN "
            "     (SELECT lower(username) FROM admin_names)) "
            "ORDER BY first_seen DESC OFFSET $1 LIMIT $2",
            offset, limit, list(escludi))


async def count_users(escludi):
    async with _pool.acquire() as c:
        return await c.fetchval(
            "SELECT COUNT(*) FROM users WHERE user_id <> ALL($1::bigint[]) "
            "AND user_id NOT IN (SELECT user_id FROM admins) "
            "AND (username IS NULL OR lower(username) NOT IN "
            "     (SELECT lower(username) FROM admin_names))", list(escludi))


async def banned_users(offset, limit):
    async with _pool.acquire() as c:
        return await c.fetch(
            "SELECT user_id, username, full_name, ban_reason FROM users "
            "WHERE banned = TRUE ORDER BY first_seen DESC OFFSET $1 LIMIT $2", offset, limit)


async def count_banned():
    async with _pool.acquire() as c:
        return await c.fetchval("SELECT COUNT(*) FROM users WHERE banned = TRUE")


async def all_admins():
    async with _pool.acquire() as c:
        return await c.fetch("SELECT user_id, username FROM admins ORDER BY added_at")


async def get_list(lid):
    async with _pool.acquire() as c:
        return await c.fetchrow("SELECT * FROM lists WHERE id=$1", lid)


async def free_lists_kind(kind, offset, limit):
    async with _pool.acquire() as c:
        if kind:
            return await c.fetch(
                "SELECT * FROM lists WHERE status='free' AND kind=$1 "
                "ORDER BY id ASC OFFSET $2 LIMIT $3", kind, offset, limit)
        return await c.fetch(
            "SELECT * FROM lists WHERE status='free' ORDER BY id ASC OFFSET $1 LIMIT $2",
            offset, limit)


async def count_free_kind(kind):
    async with _pool.acquire() as c:
        if kind:
            return await c.fetchval("SELECT COUNT(*) FROM lists WHERE status='free' AND kind=$1", kind)
        return await c.fetchval("SELECT COUNT(*) FROM lists WHERE status='free'")


async def set_payload(lid, payload):
    async with _pool.acquire() as c:
        await c.execute("UPDATE lists SET payload=$1 WHERE id=$2",
                        json.dumps(payload, ensure_ascii=False), lid)


async def del_list(lid):
    async with _pool.acquire() as c:
        return await c.fetchval("DELETE FROM lists WHERE id=$1 AND status='free' RETURNING id",
                                int(lid))

```

## handlers.py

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
            pass
    return 0, None

def _nav_pagine(prefisso, page, pagine):
    return [
        InlineKeyboardButton(text="◀️",
                             callback_data=f"{prefisso}:{max(0, page - 1)}:{page}"),
        InlineKeyboardButton(text=f"pag. {page + 1}/{pagine}",
                             callback_data=f"{prefisso}:{page}:{page}"),
        InlineKeyboardButton(text="▶️",
                             callback_data=f"{prefisso}:{min(pagine - 1, page + 1)}:{page}"),
    ]

def _numeri_pagina(prefisso, page, pagine):
    if pagine < 2 or pagine > 6:
        return None
    return [InlineKeyboardButton(text=("•" if n == page else str(n + 1)),
                                 callback_data=f"{prefisso}:{n}:{page}")
            for n in range(pagine)]

def _coda_pagina():
    return [
        [InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:menu")],
        [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
    ]

def _chiusura(prefisso, page, pagine):
    righe = []
    numeri = _numeri_pagina(prefisso, page, pagine)
    if numeri:
        righe.append(numeri)
    righe.append(_nav_pagine(prefisso, page, pagine))
    righe += _coda_pagina()
    return righe

async def _mostra_utenti(msg, page, edit=True, cb=None, nota="", ok_testo=""):
    try:
        if msg is None:
            return await _esito(cb, RuntimeError("nessun messaggio"), nota, ok_testo)
        tutti = list(await db.all_users_list(config.SUPER_ADMINS))
        tot = len(tutti)
        if not tot:
            kbd = kb.nav("a:menu")
            errore = await _pubblica(msg, "Nessun utente normale registrato.",
                                     kbd, kbd, edit)
            return await _esito(cb, errore, nota, ok_testo)
        page, pagine, righe = _taglio(tutti, page)
        inizio = page * PER_PAGE
        con_url, senza_url, voci = [], [], []
        for scarto, r in enumerate(righe, 1):
            n = inizio + scarto
            bannato = bool(r["banned"])
            link = _link(r["user_id"], r["username"])
            azione = f"lb:{'unban' if bannato else 'ban'}:{r['user_id']}:{page}"
            segno = "♻️ " if bannato else "🚫"
            voci.append(_voce(n, r, bannato))
            con_url.append([
                InlineKeyboardButton(text=_etichetta_btn(n, r), url=link),
                InlineKeyboardButton(text=segno, callback_data=azione),
            ])
            senza_url.append([
                InlineKeyboardButton(text=_etichetta_btn(n, r), callback_data="a:noop"),
                InlineKeyboardButton(text=segno, callback_data=azione),
            ])
        coda = "" if pagine > 1 else "\nUnica pagina."
        testo = (f"👤 Utenti normali: <b>{tot}</b> · pagina {page + 1}/{pagine}{coda}\n"
                 f"Tocca il numero o il nome per aprire la chat.\n\n" + "\n".join(voci))
        errore = await _pubblica(
            msg, testo,
            InlineKeyboardMarkup(inline_keyboard=con_url + _chiusura("a:u", page, pagine)),
            InlineKeyboardMarkup(inline_keyboard=senza_url + _chiusura("a:u", page, pagine)),
            edit)
        await _esito(cb, errore, nota or f"Sei già a pagina {page + 1} di {pagine}",
                     ok_testo)
    except Exception as e:
        await _avvisa(cb, e)

async def _mostra_bannati(msg, page, edit=True, cb=None, nota="", ok_testo=""):
    try:
        if msg is None:
            return await _esito(cb, RuntimeError("nessun messaggio"), nota, ok_testo)
        tutti = list(await db.banned_users_list())
        tot = len(tutti)
        if not tot:
            kbd = kb.nav("a:menu")
            errore = await _pubblica(msg, "Nessun utente bannato.", kbd, kbd, edit)
            return await _esito(cb, errore, nota, ok_testo)
        page, pagine, righe = _taglio(tutti, page)
        inizio = page * PER_PAGE
        con_url, senza_url, voci = [], [], []
        for scarto, r in enumerate(righe, 1):
            n = inizio + scarto
            link = _link(r["user_id"], r["username"])
            azione = f"lb:unban:{r['user_id']}:{page}"
            voci.append(_voce(n, r, True, r["ban_reason"] or "senza motivo"))
            con_url.append([
                InlineKeyboardButton(text=_etichetta_btn(n, r), url=link),
                InlineKeyboardButton(text="♻️ ", callback_data=azione),
            ])
            senza_url.append([
                InlineKeyboardButton(text=_etichetta_btn(n, r), callback_data="a:noop"),
                InlineKeyboardButton(text="♻️ ", callback_data=azione),
            ])
        coda = "" if pagine > 1 else "\nUnica pagina."
        testo = (f"🚫 Utenti bannati: <b>{tot}</b> · pagina {page + 1}/{pagine}{coda}\n"
                 f"Tocca il numero o il nome per aprire la chat.\n\n" + "\n".join(voci))
        errore = await _pubblica(
            msg, testo,
            InlineKeyboardMarkup(inline_keyboard=con_url + _chiusura("a:n", page, pagine)),
            InlineKeyboardMarkup(inline_keyboard=senza_url + _chiusura("a:n", page, pagine)),
            edit)
        await _esito(cb, errore, nota or f"Sei già a pagina {page + 1} di {pagine}",
                     ok_testo)
    except Exception as e:
        await _avvisa(cb, e)

async def _apri_utenti(cb, page, corrente=None):
    if not await _sono_admin(cb):
        return
    nota = f"Sei già a pagina {page + 1}" if corrente is not None and page == corrente else ""
    await _mostra_utenti(cb.message, page, edit=True, cb=cb, nota=nota)

async def _apri_bannati(cb, page, corrente=None):
    if not await _sono_admin(cb):
        return
    nota = f"Sei già a pagina {page + 1}" if corrente is not None and page == corrente else ""
    await _mostra_bannati(cb.message, page, edit=True, cb=cb, nota=nota)

@page_router.callback_query(F.data == "a:noop")
@admin_router.callback_query(F.data == "a:noop")
async def cb_noop(cb: CallbackQuery):
    await _esito(cb, None)

@page_router.callback_query(F.data == "a:allusers")
@admin_router.callback_query(F.data == "a:allusers")
async def cb_allusers(cb: CallbackQuery):
    await _apri_utenti(cb, 0)

@page_router.callback_query(F.data.startswith("a:u:"))
@admin_router.callback_query(F.data.startswith("a:u:"))
async def cb_utenti_pagina(cb: CallbackQuery):
    pagina, corrente = _coppia(cb.data)
    await _apri_utenti(cb, pagina, corrente)

@page_router.callback_query(F.data.startswith("lu"))
@admin_router.callback_query(F.data.startswith("lu"))
async def cb_utenti_vecchio(cb: CallbackQuery):
    pagina, corrente = _coppia(cb.data)
    await _apri_utenti(cb, pagina, corrente)

@page_router.callback_query(F.data == "a:banned")
@admin_router.callback_query(F.data == "a:banned")
async def cb_banned(cb: CallbackQuery):
    await _apri_bannati(cb, 0)

@page_router.callback_query(F.data.startswith("a:n:"))
@admin_router.callback_query(F.data.startswith("a:n:"))
async def cb_bannati_pagina(cb: CallbackQuery):
    pagina, corrente = _coppia(cb.data)
    await _apri_bannati(cb, pagina, corrente)

@page_router.callback_query(F.data.startswith("lp"))
@admin_router.callback_query(F.data.startswith("lp"))
async def cb_bannati_vecchio(cb: CallbackQuery):
    pagina, corrente = _coppia(cb.data)
    await _apri_bannati(cb, pagina, corrente)

@page_router.callback_query(F.data.startswith("lb:"))
@admin_router.callback_query(F.data.startswith("lb:"))
async def cb_lista_ban(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":")
    if len(pezzi) < 4:
        return await cb.answer("Pulsante non valido", show_alert=True)
    azione, uid, page = pezzi[1], int(pezzi[2]), int(pezzi[3])
    await db.ensure_user(uid)
    if azione == "unban":
        await db.unban(uid)
        ok = "Sbloccato"
    else:
        await db.ban(uid, "deciso da admin")
        await db.log(cb.from_user.id, "ban", str(uid))
        ok = "Bannato"
    await _mostra_utenti(cb.message, page, edit=True, cb=cb, ok_testo=ok)

# ==================== RINGRAZIAMENTI MANUALI ====================
def _stato_thanks(r):
    if r["revoked"]:
        return "🚫 revocata"
    if r["thanked_at"]:
        return f"✅ ringraziato {_ora(r['thanked_at'], '%H:%M')}"
    if r["thanks_deadline"]:
        manca = (r["thanks_deadline"] - dt.datetime.now(dt.timezone.utc)).total_seconds()
        if manca > 0:
            return f"⏳ mancano {max(1, int(manca // 60))}m"
        return "❌ non ringraziato"
    return "—"

@admin_router.callback_query(F.data == "a:man")
async def cb_man(cb: CallbackQuery):
    await _man_utenti(cb, 0)

@admin_router.callback_query(F.data.startswith("a:man:"))
async def cb_man_pagina(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":")
    try:
        pagina = int(pezzi[2])
    except (IndexError, ValueError):
        pagina = 0
    await _man_utenti(cb, pagina)

async def _man_utenti(cb, page):
    try:
        tutti = list(await db.utenti_con_assegnazioni())
        if not tutti:
            await cb.answer()
            return await _edit(cb.message, "Nessuna assegnazione registrata.",
                               kb.nav("a:menu"))
        page, pagine, righe = _taglio(tutti, page, PER_PAGE_MAN)
        bottoni = []
        for r in righe:
            nome = _nome(r)
            if len(nome) > 18:
                nome = nome[:17] + "…"
            u = _pulisci_user(r["username"])
            utente = f"@{u}" if u else "no user"
            bottoni.append([InlineKeyboardButton(
                text=f"{nome} · {utente} · {r['tot']}",
                callback_data=f"a:manu:{r['user_id']}:{page}")])
        sinistra = f"a:man:{page - 1}:{page}" if page > 0 else "a:noop"
        destra = f"a:man:{page + 1}:{page}" if page + 1 < pagine else "a:noop"
        bottoni.append([
            InlineKeyboardButton(text="◀️ " if page > 0 else "·", callback_data=sinistra),
            InlineKeyboardButton(text=f"pag. {page + 1}/{pagine}", callback_data="a:noop"),
            InlineKeyboardButton(text="▶️ " if page + 1 < pagine else "·",
                                 callback_data=destra),
        ])
        bottoni.append([InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:menu")])
        bottoni.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
        await cb.answer()
        await _edit(cb.message,
                    f"<b>🖐 Ringraziamenti manuali</b>\n\n"
                    f"Utenti con liste: <b>{len(tutti)}</b> · pagina {page + 1}/{pagine}\n"
                    f"Scegli l'utente, poi la lista, poi lo stato.",
                    InlineKeyboardMarkup(inline_keyboard=bottoni))
    except Exception as e:
        await _avvisa(cb, e)

@admin_router.callback_query(F.data.startswith("a:manu:"))
async def cb_man_utente(cb: CallbackQuery):
    try:
        _, _, uid, page = cb.data.split(":")
        uid = int(uid)
        righe = await db.assegnazioni_utente(uid)
        utente = await db.get_user(uid)
        bottoni = []
        for r in righe:
            segno = _stato_thanks(r)[:2]
            bottoni.append([InlineKeyboardButton(
                text=f"{segno} #{r['id']} · {_ora(r['assigned_at'], '%d/%m %H:%M')} · "
                     f"L#{r['list_id']} {r['kind']}",
                callback_data=f"a:manl:{r['id']}:{uid}")])
        bottoni.append([InlineKeyboardButton(text="⬅️ Indietro",
                                             callback_data=f"a:man:{page}:{page}")])
        bottoni.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
        chi = _nome(utente) if utente else str(uid)
        await cb.answer()
        await _edit(cb.message,
                    f"<b>🖐 {_esc(chi)}</b> · ID <code>{uid}</code>\n\n"
                    f"Liste prese: <b>{len(righe)}</b>. Scegline una per cambiarne lo stato.",
                    InlineKeyboardMarkup(inline_keyboard=bottoni))
    except Exception as e:
        await _avvisa(cb, e)

@admin_router.callback_query(F.data.startswith("a:manl:"))
async def cb_man_lista(cb: CallbackQuery):
    try:
        _, _, aid, uid = cb.data.split(":")
        aid, uid = int(aid), int(uid)
        r = await db.get_assignment(aid)
        if not r:
            return await cb.answer("Assegnazione non trovata", show_alert=True)
        bottoni = [
            [InlineKeyboardButton(text="✅ SEGNA RINGRAZIATO",
                                 callback_data=f"a:manset:{aid}:1:{uid}")],
            [InlineKeyboardButton(text="❌ SEGNA NON RINGRAZIATO",
                                 callback_data=f"a:manset:{aid}:0:{uid}")],
            [InlineKeyboardButton(text="⬅️ Indietro", callback_data=f"a:manu:{uid}:0")],
            [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
        ]
        await cb.answer()
        await _edit(cb.message,
                    f"<b>Assegnazione #{aid}</b>\n\n"
                    f"Lista: L#{r['list_id']}\n"
                    f"Data: {_ora(r['assigned_at'])}\n"
                    f"Stato attuale: {_stato_thanks(r)}\n\n"
                    f"Scegli il nuovo stato.",
                    InlineKeyboardMarkup(inline_keyboard=bottoni))
    except Exception as e:
        await _avvisa(cb, e)

@admin_router.callback_query(F.data.startswith("a:manset:"))
async def cb_man_set(cb: CallbackQuery):
    try:
        _, _, aid, si, uid = cb.data.split(":")
        aid, uid, si = int(aid), int(uid), si == "1"
        await db.set_thanked(aid, si)
        await db.log(cb.from_user.id, "thanks_man",
                     f"assegnazione {aid} -> {'si' if si else 'no'}")
        r = await db.get_assignment(aid)
        bottoni = [
            [InlineKeyboardButton(text="✅ SEGNA RINGRAZIATO",
                                 callback_data=f"a:manset:{aid}:1:{uid}")],
            [InlineKeyboardButton(text="❌ SEGNA NON RINGRAZIATO",
                                 callback_data=f"a:manset:{aid}:0:{uid}")],
            [InlineKeyboardButton(text="⬅️ Indietro", callback_data=f"a:manu:{uid}:0")],
            [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
        ]
        await cb.answer("Ringraziato" if si else "Non ringraziato")
        await _edit(cb.message,
                    f"<b>Assegnazione #{aid}</b>\n\n"
                    f"Lista: L#{r['list_id']}\n"
                    f"Data: {_ora(r['assigned_at'])}\n"
                    f"Stato attuale: {_stato_thanks(r)}",
                    InlineKeyboardMarkup(inline_keyboard=bottoni))
    except Exception as e:
        await _avvisa(cb, e)

# ==================== VERIFICA ANONIMI ====================
async def _ask_verify(target, bot, edit=False):
    me = await bot.me()
    tok = kb.new_token(target.chat.id)
    url = f"https://t.me/{me.username}?start=verif_{tok}"
    kbd = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Verifica ora", url=url)],
        [InlineKeyboardButton(text="🔄 Ho verificato", callback_data="v:check")],
    ])
    testo = ("Stai scrivendo in <b>anonimo</b>, quindi non so chi sei.\n\n"
             "Premi «Verifica ora»: si apre la chat privata, premi START e la verifica "
             "si completa da sola. Vale in modo permanente finché resti admin.")
    if edit:
        await _edit(target, testo, kbd)
    else:
        await target.answer(testo, reply_markup=kbd)

@anon_router.callback_query(F.data == "v:check")
async def cb_check(cb: CallbackQuery):
    if await kb.anon_is_admin(cb.message.chat.id):
        await cb.answer("Verificato. Ripeti il comando.", show_alert=True)
    else:
        await cb.answer("Non ancora verificato. Premi «Verifica ora».", show_alert=True)

@anon_router.message(AnonUnverified(), F.text.startswith("/"))
async def anon_cmd(msg: Message, bot: Bot):
    await _ask_verify(msg, bot)

@anon_router.callback_query(AnonUnverified())
async def anon_cb(cb: CallbackQuery, bot: Bot):
    await cb.answer("Prima devi verificarti", show_alert=True)
    await _ask_verify(cb.message, bot, edit=True)

# ==================== UTENTE ====================
async def _welcome(msg):
    days = await db.get_int("cooldown_days")
    txt = _fmt(await db.get_setting("welcome"),
               name=msg.from_user.first_name or "utente", days=days)
    await msg.answer(txt, reply_markup=kb.user_kb(days))

@user_router.message(Command("ping"))
async def ping(msg: Message):
    await msg.answer(f"pong\nchat_id: <code>{msg.chat.id}</code>\ntipo chat: {msg.chat.type}")

@user_router.message(CommandStart(deep_link=True))
async def start_verify(msg: Message, command: CommandObject, bot: Bot):
    args = command.args or ""
    if not args.startswith("verif_"):
        return await start(msg, bot)
    chat_id = kb.pop_token(args[6:])
    if not chat_id:
        return await msg.answer("Link scaduto o non valido. Torna nel gruppo e riprova.")
    await db.touch_user(msg.from_user.id, msg.from_user.username, msg.from_user.full_name)
    if not await db.is_admin(msg.from_user.id, msg.from_user.username):
        return await msg.answer("Sei un utente Telegram valido, ma non risulti tra gli "
                                "amministratori del bot.")
    await db.set_anon_verified(chat_id, msg.from_user.id)
    if await db.get_group_id() == 0:
        await db.set_setting("group_id", str(chat_id))
    nome = msg.from_user.first_name or "un admin"
    try:
        await bot.send_message(chat_id,
            f'✅ <a href="tg://user?id={msg.from_user.id}">{nome}</a> '
            f"è verificato come amministratore.\n"
            f"Puoi ripetere il comando. Resta valido finché sei admin.")
    except Exception:
        pass
    await db.log(msg.from_user.id, "anon_verify", str(chat_id))
    await msg.answer("Verifica completata e permanente.\nTorna nel gruppo e ripeti il comando.")

@user_router.message(Command("start"))
async def start(msg: Message, bot: Bot):
    await db.touch_user(msg.from_user.id, msg.from_user.username, msg.from_user.full_name)
    if await kb.is_admin_event(msg):
        return await msg.answer(await _quadro(await db.stats()),
                                reply_markup=await kb.admin_menu())
    if not await kb.member_ok(bot, msg.from_user.id):
        return await msg.answer(await kb.not_member_text(),
                                reply_markup=await kb.join_kb())
    await _welcome(msg)

@user_router.message(Command("mio"))
async def mine(msg: Message):
    a = await db.last_assignment(msg.from_user.id)
    if not a:
        return await msg.answer("Non hai liste attive. Scrivi /lista per riceverne una.")
    left = a["expires_at"] - dt.datetime.now(dt.timezone.utc)
    if left.total_seconds() <= 0:
        return await msg.answer(f"La lista #{a['list_id']} è scaduta. "
                                f"Scrivi /lista per una nuova.")
    resto = ""
    if a["thanks_deadline"]:
        if a["thanked_at"]:
            resto = f"\nRingraziamento: ✅ registrato ({_ora(a['thanked_at'], '%H:%M')})"
        else:
            manca = a["thanks_deadline"] - dt.datetime.now(dt.timezone.utc)
            resto = (f"\nRingraziamento: ⏳ mancano {max(0, int(manca.total_seconds() // 60))} minuti"
                     if manca.total_seconds() > 0
                     else "\nRingraziamento: ❌ non registrato")
    await msg.answer(f"Lista #{a['list_id']} ({a['kind']}), scade "
                     f"{_ora(a['expires_at'])} (tra {_human(left)}){resto}")

@user_router.callback_query(F.data == "u:get")
async def cb_get(cb: CallbackQuery, bot: Bot):
    if cb.message.chat.type == "private":
        await cb.answer("Preparo la lista...")
        return await _avvio_consegna(cb.message, cb.from_user, bot,
                                     await kb.is_admin_cb(cb))
    if await _silenzio_totale() and not await kb.is_admin_cb(cb):
        return await cb.answer("Silenzio totale, riprova più tardi", show_alert=True)
    await cb.answer("Te la mando in privato")
    testo = _fmt(await db.get_setting("ph_privato"),
                 name=_esc(cb.from_user.first_name or "bello"))
    try:
        await bot.send_message(cb.from_user.id, testo,
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                InlineKeyboardButton(text="🎬 Ricevi la lista", callback_data="u:get")]]),
            link_preview_options=NO_PREVIEW)
    except Exception:
        try:
            await cb.message.answer(testo, reply_markup=_kbd_privato(await bot.me()),
                                    link_preview_options=NO_PREVIEW)
        except Exception:
            pass

@user_router.message(Ringrazia())
async def thanks(msg: Message, bot: Bot):
    if await _silenzio_totale():
        return
    row = await db.ultima_non_ringraziata(msg.from_user.id)
    if not row:
        return
    dorme = await orario.attiva()
    if dorme and not await orario.consenti("sil_g_ringraziamenti"):
        return
    aid = await db.mark_thanked(msg.from_user.id)
    if not aid:
        return
    await db.log(msg.from_user.id, "thanks", f"lista {row['list_id']}")
    nome = msg.from_user.first_name or "utente"
    testo = _fmt(await db.get_setting("ph_ok"),
                 name=_esc(nome), bot=await _bot_tag(bot))
    if dorme:
        if not await orario.consenti("sil_p_conferme"):
            return
        try:
            await bot.send_message(msg.from_user.id, testo,
                                   link_preview_options=NO_PREVIEW)
        except Exception:
            pass
        return
    try:
        await msg.reply(testo, link_preview_options=NO_PREVIEW)
    except Exception:
        pass

async def _avvio_consegna(msg: Message, user, bot: Bot, adm: bool):
    """Unico ingresso alle consegne. In privato applica le regole della fascia."""
    if msg.chat.type != "private":
        return await _vai_privato(msg, bot)
    if await _silenzio_totale() and not adm:
        return await msg.answer("🔕 Silenzio totale. Riprova più tardi.")
    if adm:
        return await deliver(msg, user, bot, adm)
    if await orario.attiva():
        _acceso, _da, a = await orario.impostazioni()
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
        return await msg.answer_photo(FSInputFile(path), caption=caption,
                                      link_preview_options=NO_PREVIEW)

    if await db.get_int("enabled") == 0 and not adm:
        return await _say("Bot momentaneamente spento. Riprova più tardi.")
    await db.touch_user(uid, user.username, user.full_name)
    u = await db.get_user(uid)
    if u and u["banned"]:
        return await _say(f"Sei bannato. Motivo: {u['ban_reason'] or 'non indicato'}")
    if not adm and not await kb.member_ok(bot, uid):
        return await _say(await kb.not_member_text(), await kb.join_kb())
    if uid in BUSY:
        return await _say("Sto già preparando la tua lista, attendi.")
    BUSY.add(uid)
    try:
        u = await db.get_user(uid)
        if u and u["banned"]:
            return await _say(f"Sei bannato. Motivo: {u['ban_reason'] or 'non indicato'}")

        days = await db.get_int("cooldown_days")
        if not adm and u and u["next_available"]:
            nxt = u["next_available"]
            if dt.datetime.now(dt.timezone.utc) < nxt:
                left = nxt - dt.datetime.now(dt.timezone.utc)
                txt = _fmt(await db.get_setting("deny_text"),
                           when=_ora(nxt, "%d/%m/%Y alle %H:%M"),
                           left=_human(left),
                           name=_esc(user.first_name or "utente"))
                return await _say(txt)

        if await db.free_count() == 0:
            return await _say(_fmt(await db.get_setting("no_lists"),
                                   name=_esc(user.first_name or "utente")))

        chosen = payload = shot = None
        for _ in range(await db.get_int("max_attempts")):
            row = await db.random_free_ok() or await db.random_free()
            if not row:
                break
            p = await db.payload_of(row)
            res = await test_list(row["kind"], p)
            await db.set_test(row["id"], res.ok, res.note)
            if res.ok:
                chosen, payload, shot = row, p, res.frame
                break

        if not chosen:
            return await _say(_fmt(await db.get_setting("broken_all"),
                                   name=_esc(user.first_name or "utente")))

        minuti = await db.get_int("thanks_min") or 10
        adesso = dt.datetime.now(dt.timezone.utc)
        exp = adesso + dt.timedelta(days=days)
        deadline = None if adm else adesso + dt.timedelta(minutes=minuti)
        aid = await db.assign(chosen["id"], uid, exp, deadline)
        if aid is None:
            return await _say("Errore interno nella consegna. Riprova più tardi.")
        if not adm:
            await db.set_next(uid, exp)
        await db.log(uid, "consegna", f"lista {chosen['id']}")

        nome = user.first_name or "utente"
        bot_tag = await _bot_tag(bot)
        frase = _fmt(await db.get_setting("ph_consegna"),
                     name=_esc(nome), days=days, bot=bot_tag)
        caption = (f"<b>La tua lista IPTV</b> (#{chosen['id']})\n\n"
                   f"{_payload_text(chosen['kind'], payload)}\n\n"
                   f"Prossima lista: <b>{_ora(exp)}</b>\n\n"
                   f"{frase}")
        if shot and await db.get_int("send_proof") == 1:
            await _foto(shot, caption)
            shot.unlink(missing_ok=True)
        else:
            await _say(caption)

        if deadline:
            avviso = _fmt(await db.get_setting("ph_richiesta"),
                          name=_esc(nome), minuti=minuti, bot=bot_tag,
                          group=(await db.get_setting("group_link") or ""))
            await _say(avviso, await kb.join_kb())
            asyncio.create_task(
                _controlla_ringraziamento(bot, uid, aid, minuti, nome, user.username))
    finally:
        BUSY.discard(uid)

# ==================== PANNELLO ====================
@admin_router.message(Command("admin"))
async def panel(msg: Message, state: FSMContext):
    await state.clear()
    await msg.answer(await _quadro(await db.stats()),
                     reply_markup=await kb.admin_menu())

@admin_router.message(Command("stato"))
async def stato_cmd(msg: Message, bot: Bot, state: FSMContext):
    await state.clear()
    await msg.answer(await _stato_text(msg, bot),
                     reply_markup=await kb.admin_menu())

@admin_router.callback_query(F.data == "a:stato")
async def cb_stato(cb: CallbackQuery, bot: Bot):
    await cb.answer()
    await _edit(cb.message, await _stato_text(cb.message, bot),
                await kb.admin_menu())

@admin_router.message(Command("comandi"))
async def comandi_cmd(msg: Message, state: FSMContext):
    await state.clear()
    await msg.answer(_comandi_text(), reply_markup=kb.nav("a:menu"))

@admin_router.message(Command("verifica"))
async def verifica_cmd(msg: Message, bot: Bot):
    await _ask_verify(msg, bot)

@admin_router.message(Command("deverifica"))
async def deverifica_cmd(msg: Message):
    await db.clear_anon_verified(msg.chat.id)
    await msg.answer("Verifica revocata per questa chat.",
                     reply_markup=await kb.admin_menu())

@admin_router.callback_query(F.data == "a:verify")
async def cb_verify(cb: CallbackQuery, bot: Bot):
    await cb.answer()
    await _ask_verify(cb.message, bot, edit=True)

@admin_router.callback_query(F.data == "a:menu")
async def cb_menu(cb: CallbackQuery, state: FSMContext):
    _pulisci(cb.from_user.id)
    await state.clear()
    await cb.answer()
    await _edit(cb.message, await _quadro(await db.stats()),
                await kb.admin_menu())

@admin_router.callback_query(F.data == "a:stats")
async def cb_stats(cb: CallbackQuery):
    await cb.answer()
    await _edit(cb.message, await _statistiche_text(), kb.nav("a:menu"))

@admin_router.callback_query(F.data == "a:comandi")
async def cb_comandi(cb: CallbackQuery):
    await cb.answer()
    await _edit(cb.message, _comandi_text(), kb.nav("a:menu"))

@admin_router.callback_query(F.data == "a:reload")
async def cb_reload(cb: CallbackQuery, bot: Bot):
    await cb.answer("Ricarico")
    from bot import avvisa_admin
    destinatario = None if cb.from_user.id == kb.ANON_ID else cb.from_user.id
    await avvisa_admin(bot, solo=destinatario)
    await _edit(cb.message, "Bot ricaricato.\n\nPannello:", await kb.admin_menu())

@admin_router.callback_query(F.data == "a:users")
async def cb_users(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="utenti")
    await _edit(cb.message, "Chi vuoi cercare? Mandami ID o @username." + HINT,
                kb.nav("a:menu"))

@admin_router.callback_query(F.data == "a:revoca")
async def cb_revoca(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="revoca")
    await _edit(cb.message, "Quale assegnazione vuoi revocare? Mandami il numero "
                            "(lo trovi in Assegnazioni)." + HINT, kb.nav("a:hist"))

@admin_router.callback_query(F.data == "a:reset")
async def cb_reset(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="reset")
    await _edit(cb.message, "A chi vuoi azzerare l'attesa? Mandami ID, @username "
                            "o inoltra un suo messaggio." + HINT, kb.nav("a:menu"))

@admin_router.callback_query(F.data == "a:admin_add")
async def cb_admin_add(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="admin_add")
    await _edit(cb.message, "Chi vuoi aggiungere come amministratore?\n\n"
                            "Mandami lo @username: funziona anche se non ha mai scritto al bot.\n"
                            "In alternativa l'ID numerico o un messaggio inoltrato." + HINT,
                kb.nav("a:menu"))

@admin_router.callback_query(F.data == "a:admin_del")
async def cb_admin_del(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="admin_del")
    await _edit(cb.message, "Chi vuoi rimuovere dagli amministratori? Mandami ID, @username "
                            "o inoltra un suo messaggio." + HINT, kb.nav("a:menu"))

@admin_router.callback_query(F.data == "a:toggle")
async def cb_toggle(cb: CallbackQuery):
    cur = await db.get_int("enabled")
    await db.set_setting("enabled", "0" if cur else "1")
    await cb.answer("Bot spento" if cur else "Bot attivo")
    await _edit(cb.message, await _quadro(await db.stats()), await kb.admin_menu())

# ==================== FASCIA SILENZIO ====================
async def _fascia_kbd():
    """Tastiera della fascia: quella di orario, più il pulsante del silenzio totale."""
    acceso, da, a = await orario.impostazioni()
    kbd = orario.kb(acceso, da, a)
    if inspect.isawaitable(kbd):
        kbd = await kbd
    totale = await db.get_int("sil_totale") == 1
    bottone = [InlineKeyboardButton(
        text=("🔕 Silenzio totale: ON — tocca per togliere"
              if totale else "🔔 Silenzio totale: OFF — tocca per attivare"),
        callback_data="o:totale")]
    righe = list(kbd.inline_keyboard)
    posizione = max(0, len(righe) - 2)
    righe.insert(posizione, bottone)
    return InlineKeyboardMarkup(inline_keyboard=righe)

async def _fascia_testo():
    base = orario.testo()
    if inspect.isawaitable(base):
        base = await base
    totale = await db.get_int("sil_totale") == 1
    stato = "ON — solo gli admin passano, liste e risposte sospese" if totale else "OFF"
    return base + f"\n\n🔕 <b>Silenzio totale: {stato}</b>"

async def _mostra_fascia(target, edit):
    testo = await _fascia_testo()
    kbd = await _fascia_kbd()
    if edit:
        await _edit(target, testo, kbd)
    else:
        await target.answer(testo, reply_markup=kbd)

@admin_router.message(Command("orario"))
async def orario_cmd(msg: Message, state: FSMContext):
    await state.clear()
    await _mostra_fascia(msg, edit=False)

@admin_router.callback_query(F.data == "a:orario")
async def cb_orario(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await cb.answer()
    await _mostra_fascia(cb.message, edit=True)

@admin_router.callback_query(F.data == "o:toggle")
async def cb_orario_toggle(cb: CallbackQuery):
    cur = await db.get_int("silenzio_on")
    await db.set_setting("silenzio_on", "0" if cur else "1")
    await db.log(cb.from_user.id, "silenzio", "spenta" if cur else "attivata")
    await cb.answer("Fascia spenta" if cur else "Fascia attivata")
    await _mostra_fascia(cb.message, edit=True)

@admin_router.callback_query(F.data == "o:totale")
async def cb_orario_totale(cb: CallbackQuery):
    cur = await db.get_int("sil_totale")
    await db.set_setting("sil_totale", "0" if cur else "1")
    await db.log(cb.from_user.id, "silenzio",
                 "totale spento" if cur else "totale attivato")
    await cb.answer("Silenzio totale spento" if cur else "Silenzio totale attivato")
    await _mostra_fascia(cb.message, edit=True)

@admin_router.message(Command("silenzio"))
async def silenzio_cmd(msg: Message, state: FSMContext):
    await state.clear()
    cur = await db.get_int("sil_totale")
    await db.set_setting("sil_totale", "0" if cur else "1")
    await db.log(msg.from_user.id, "silenzio",
                 "totale spento" if cur else "totale attivato")
    await msg.answer("🔔 Silenzio totale tolto: il bot risponde di nuovo a tutti."
                     if cur else
                     "🔕 Silenzio totale attivo: solo gli admin passano, "
                     "nessuna lista e nessuna risposta agli utenti.",
                     reply_markup=await kb.admin_menu())

@admin_router.callback_query(F.data == "o:da")
async def cb_orario_da(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    _acceso, da, _a = await orario.impostazioni()
    await state.set_state(SetTxt.sil_da)
    await _edit(cb.message, f"Inizio della fascia. Attuale: <b>{da}</b>\n\n"
                            f"Mandami l'ora nel formato <code>00:00</code> (ora di Roma)." + HINT,
                kb.nav("a:orario"))

@admin_router.callback_query(F.data == "o:a")
async def cb_orario_a(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    _acceso, _da, a = await orario.impostazioni()
    await state.set_state(SetTxt.sil_a)
    await _edit(cb.message, f"Fine della fascia. Attuale: <b>{a}</b>\n\n"
                            f"Mandami l'ora nel formato <code>07:00</code> (ora di Roma)." + HINT,
                kb.nav("a:orario"))

@admin_router.callback_query(F.data.startswith("o:f:"))
async def cb_orario_flag(cb: CallbackQuery):
    chiave = (cb.data or "").split(":", 2)[2]
    if chiave not in orario.CHIAVI:
        return await cb.answer("Voce sconosciuta", show_alert=True)
    cur = await db.get_int(chiave)
    await db.set_setting(chiave, "0" if cur else "1")
    await db.log(cb.from_user.id, "silenzio",
                 f"{chiave} {'spento' if cur else 'acceso'}")
    await cb.answer("Spento" if cur else "Acceso")
    await _mostra_fascia(cb.message, edit=True)

async def _salva_orario(msg, state, chiave):
    valore = orario.normalizza(msg.text or "")
    if not valore:
        return await msg.answer("Orario non valido. Formato: 00:00",
                                reply_markup=kb.nav("a:orario"))
    await db.set_setting(chiave, valore)
    await state.clear()
    acceso, da, a = await orario.impostazioni()
    avviso = orario._valida(da, a)
    testo = await _fascia_testo()
    if avviso:
        testo = f"⚠️ {avviso}\n\n{testo}"
    await msg.answer(testo, reply_markup=await _fascia_kbd())

@admin_router.message(SetTxt.sil_da)
async def set_sil_da(msg: Message, state: FSMContext):
    await _salva_orario(msg, state, "silenzio_da")

@admin_router.message(SetTxt.sil_a)
async def set_sil_a(msg: Message, state: FSMContext):
    await _salva_orario(msg, state, "silenzio_a")

# ==================== FRASI PER L'UTENTE ====================
FRASI = {
    "wel": ("👋 Benvenuto", SetTxt.welcome, "welcome", "{name} {days}",
            "nome dell'utente", "giorni di attesa"),
    "cons": ("🎬 Consegna lista", SetTxt.consegna, "ph_consegna", "{name} {days} {bot}",
             "nome dell'utente", "giorni", "@ del bot"),
    "rich": ("⏱ Richiesta ringraziamento", SetTxt.richiesta, "ph_richiesta",
             "{name} {minuti} {bot} {group}", "nome", "minuti a disposizione",
             "@ del bot", "link del gruppo"),
    "ok": ("🙏 Ringraziamento ricevuto", SetTxt.ok, "ph_ok", "{name} {bot}",
           "nome dell'utente", "@ del bot"),
    "ko": ("❌ Ringraziamento mancato", SetTxt.ko, "ph_ko", "{name} {bot}",
           "nome dell'utente", "@ del bot"),
    "deny": ("⏳ Rifiuto per attesa", SetTxt.deny, "deny_text", "{name} {when} {left}",
             "nome", "data e ora della prossima lista", "tempo che manca"),
    "blk": ("⛔ Blocco non membro", SetTxt.not_member, "not_member", "{link}",
            "link d'invito al gruppo"),
    "nolist": ("📭 Nessuna lista disponibile", SetTxt.nolist, "no_lists", "{name}",
               "nome dell'utente"),
    "broken": ("🛠 Liste tutte rotte", SetTxt.broken, "broken_all", "{name}",
               "nome dell'utente"),
    "priv": ("🍿 Invito in privato", SetTxt.privato, "ph_privato", "{name}",
             "nome dell'utente"),
    "recl": ("🔧 Reclamo lista rotta", SetTxt.reclamo, "ph_reclamo", "{name} {bot}",
             "nome dell'utente", "@ del bot"),
}

async def _frasi_kb():
    righe = [[InlineKeyboardButton(text=etichetta, callback_data=f"f:{chiave}")]
             for chiave, (etichetta, _s, _k, _p, *_r) in FRASI.items()]
    righe.append([InlineKeyboardButton(text="⏱ Minuti per ringraziare",
                                       callback_data="f:min")])
    righe.append([InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:set")])
    righe.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
    return InlineKeyboardMarkup(inline_keyboard=righe)

async def _frasi_text():
    righe = ["<b>✏️ Frasi per l'utente</b>", "",
             "Questi sono i testi che il bot manda agli utenti. Tocca una frase per "
             "riscriverla.", "",
             "<b>Che cosa sono i segnaposto</b>",
             "I segnaposto sono i pezzi tra graffe, per esempio <code>{name}</code>. "
             "Il bot li sostituisce da solo al momento dell'invio: tu scrivi "
             "<code>{name}</code> e l'utente legge il suo nome. Servono perché la stessa "
             "frase va bene per tutti. <b>Non vanno tradotti né cancellati</b>: se li "
             "togli, quell'informazione sparisce dalla frase.", "",
             "<b>Legenda</b>",
             "<code>{name}</code> → nome dell'utente",
             "<code>{bot}</code> → @ del bot",
             "<code>{days}</code> → giorni di attesa",
             "<code>{minuti}</code> → minuti per ringraziare",
             "<code>{group}</code> → link del gruppo",
             "<code>{when}</code> → data e ora della prossima lista",
             "<code>{left}</code> → tempo che manca",
             "<code>{link}</code> → link d'invito al gruppo", "",
             "Ogni frase accetta solo i suoi segnaposto: quelli elencati quando la apri. "
             "Una graffa scritta male o un segnaposto inesistente non blocca l'invio: "
             "resta stampato così com'è e te ne accorgi subito.", "",
             "Il messaggio di punizione per il ringraziamento mancante non è qui: si "
             "imposta da Impostazioni → ⚖️ Punizione mancato ringraziamento.", ""]
    for chiave, (etichetta, _s, _k, segnaposto, *_r) in FRASI.items():
        righe.append(f"{etichetta} → <code>{segnaposto}</code>")
    return "\n".join(righe)

@admin_router.callback_query(F.data == "a:frasi")
async def cb_frasi(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.clear()
    await _edit(cb.message, await _frasi_text(), await _frasi_kb())

@admin_router.callback_query(F.data.startswith("f:"))
async def cb_frase(cb: CallbackQuery, state: FSMContext):
    chiave = cb.data.split(":")[1]
    if chiave == "min":
        await cb.answer()
        attuale = await db.get_int("thanks_min")
        await state.set_state(SetTxt.minuti)
        await _edit(cb.message, f"Minuti a disposizione per ringraziare: <b>{attuale}</b>.\n\n"
                                f"Mandami il nuovo numero." + HINT, kb.nav("a:frasi"))
        return
    voce = FRASI.get(chiave)
    if not voce:
        return await cb.answer("Frase non valida", show_alert=True)
    etichetta, stato, setting, segnaposto, *significati = voce
    legenda = "\n".join(f"<code>{s}</code> → {m}"
                        for s, m in zip(segnaposto.split(), significati))
    await cb.answer()
    attuale = _esc(await db.get_setting(setting))
    await state.set_state(stato)
    await _edit(cb.message, f"<b>{etichetta}</b>\n\n<b>Attuale</b>\n{attuale}\n\n"
                            f"<b>Segnaposto che puoi usare</b>\n{legenda}\n\n"
                            f"Sono pezzi che il bot riempie da solo: lasciali tra graffe, "
                            f"spostali o togli quelli che non ti servono.\n"
                            f"Mandami il nuovo testo." + HINT, kb.nav("a:frasi"))

@admin_router.message(StateFilter(
    SetTxt.welcome, SetTxt.consegna, SetTxt.richiesta, SetTxt.ok, SetTxt.ko,
    SetTxt.deny, SetTxt.not_member, SetTxt.nolist, SetTxt.broken,
    SetTxt.privato, SetTxt.reclamo))
async def set_frase(msg: Message, state: FSMContext):
    stato = await state.get_state()
    setting = None
    for _chiave, (_e, s, k, *_r) in FRASI.items():
        if s.state == stato:
            setting = k
            break
    if not setting:
        await state.clear()
        return await msg.answer("Frase non riconosciuta, riapri le impostazioni.",
                                reply_markup=await kb.admin_menu())
    if not (msg.text or "").strip():
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:frasi"))
    await db.set_setting(setting, msg.html_text)
    await state.clear()
    await msg.answer("Frase aggiornata.", reply_markup=await _frasi_kb())

@admin_router.message(SetTxt.minuti)
async def set_minuti(msg: Message, state: FSMContext):
    n = (msg.text or "").strip()
    if not n.isdigit() or int(n) < 1:
        return await msg.answer("Serve un numero di minuti maggiore di zero.",
                                reply_markup=kb.nav("a:frasi"))
    await db.set_setting("thanks_min", n)
    await state.clear()
    await msg.answer(f"Tempo di ringraziamento impostato a {n} minuti.",
                     reply_markup=await _frasi_kb())

# ==================== PUNIZIONE MANCATO RINGRAZIAMENTO ====================
PUN_HINT = ("\n\nSegnaposto: <code>{user}</code> menzione dell'utente, <code>{name}</code> "
            "nome, <code>{id}</code> ID, <code>{minuti}</code> minuti, "
            "<code>{punizione}</code> punizione, <code>{lista}</code> numero lista, "
            "<code>{quando}</code> data e ora.")

async def _pun_text():
    punizione = _esc(await db.get_setting("punizione"))
    gruppo = await db.get_setting("pun_gruppo")
    admin = await db.get_setting("pun_admin")
    destinatari = set(config.SUPER_ADMINS)
    for r in await db.all_admins():
        destinatari.add(r["user_id"])
    return ("<b>⚖️ Punizione per mancato ringraziamento</b>\n\n"
            "Allo scadere dei minuti il bot non lancia comandi a bot esterni: avvisa nel "
            "gruppo l'utente e manda un privato a tutti gli admin e superadmin, che "
            "applicano la punizione a mano.\n\n"
            f"<b>Punizione impostata</b>\n{punizione}\n\n"
            f"<b>Messaggio nel gruppo</b>\n{gruppo}\n\n"
            f"<b>Messaggio agli admin</b>\n{admin}\n\n"
            f"Destinatari del privato: <b>{len(destinatari)}</b> admin e superadmin.")

async def _pun_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Cambia punizione", callback_data="pun:azione")],
        [InlineKeyboardButton(text="✏️ Messaggio nel gruppo", callback_data="pun:gruppo")],
        [InlineKeyboardButton(text="✏️ Messaggio agli admin", callback_data="pun:admin")],
        [InlineKeyboardButton(text="🧪 Prova messaggio admin", callback_data="pun:prova")],
        [InlineKeyboardButton(text="♻️ Ripristina predefiniti", callback_data="pun:reset")],
        [InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:set")],
        [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
    ])

@admin_router.callback_query(F.data == "a:pun")
async def cb_pun(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.clear()
    await _edit(cb.message, await _pun_text(), await _pun_kb())

@admin_router.callback_query(F.data.startswith("pun:"))
async def cb_pun_act(cb: CallbackQuery, state: FSMContext):
    cosa = cb.data.split(":")[1]
    if cosa == "azione":
        await cb.answer()
        attuale = _esc(await db.get_setting("punizione"))
        await state.set_state(SetTxt.punizione)
        return await _edit(cb.message, "Che punizione si applica a chi non ringrazia?\n\n"
                                       f"Attuale: <b>{attuale}</b>\n\n"
                                       "Testo libero e breve: ammonizione, muto 24 ore, ban, "
                                       "richiamo ufficiale... entra in entrambi i messaggi." + HINT,
                          kb.nav("a:pun"))
    if cosa == "gruppo":
        await cb.answer()
        await state.set_state(SetTxt.pun_gruppo)
        return await _edit(cb.message,
                           "Messaggio mandato <b>nel gruppo</b>, taggando l'utente."
                           + PUN_HINT + HINT, kb.nav("a:pun"))
    if cosa == "admin":
        await cb.answer()
        await state.set_state(SetTxt.pun_admin)
        return await _edit(cb.message,
                           "Messaggio mandato <b>in privato agli admin</b>."
                           + PUN_HINT + HINT, kb.nav("a:pun"))
    if cosa == "prova":
        minuti = await db.get_int("thanks_min")
        valori = {"user": "@prova", "name": "Mario Rossi", "id": 123456789,
                  "minuti": minuti,
                  "punizione": _esc(await db.get_setting("punizione")),
                  "lista": 42,
                  "quando": _ora(dt.datetime.now(dt.timezone.utc))}
        testo = _fmt(await db.get_setting("pun_admin"), **valori)
        if cb.from_user.id == kb.ANON_ID:
            destinatario = cb.message.chat.id
        else:
            destinatario = cb.from_user.id
        try:
            await cb.message.bot.send_message(destinatario, testo,
                                              link_preview_options=NO_PREVIEW)
            nota = ("Prova inviata qui nel gruppo (scrivi in anonimo)"
                    if cb.from_user.id == kb.ANON_ID else "Prova inviata in privato")
            await cb.answer(nota)
        except Exception as e:
            await cb.answer(f"Invio non riuscito: {type(e).__name__}", show_alert=True)
        return
    if cosa == "reset":
        for chiave in ("punizione", "pun_gruppo", "pun_admin"):
            await db.set_setting(chiave, db.DEFAULTS[chiave])
        await cb.answer("Predefiniti ripristinati")
        return await _edit(cb.message, await _pun_text(), await _pun_kb())
    await cb.answer("Azione sconosciuta", show_alert=True)

@admin_router.message(SetTxt.punizione)
async def set_punizione(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if not t:
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:pun"))
    if len(t) > 80:
        return await msg.answer("Tienilo sotto gli 80 caratteri: va dentro due frasi.",
                                reply_markup=kb.nav("a:pun"))
    await db.set_setting("punizione", t)
    await state.clear()
    await msg.answer(f"Punizione impostata: <b>{_esc(t)}</b>",
                     reply_markup=await _pun_kb())

@admin_router.message(SetTxt.pun_gruppo)
async def set_pun_gruppo(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if not t:
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:pun"))
    await db.set_setting("pun_gruppo", msg.html_text)
    await state.clear()
    await msg.answer("Messaggio per il gruppo aggiornato.", reply_markup=await _pun_kb())

@admin_router.message(SetTxt.pun_admin)
async def set_pun_admin(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if not t:
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:pun"))
    await db.set_setting("pun_admin", msg.html_text)
    await state.clear()
    await msg.answer("Messaggio per gli admin aggiornato.", reply_markup=await _pun_kb())

# ==================== BARZELLETTE (impostazioni) ====================
async def _joke_text():
    acceso = await db.get_int("joke_on")
    api = _esc(await db.get_setting("joke_api"))
    testo = _esc(await db.get_setting("joke_testo"))
    return ("<b>🤡 Barzellette sul tag</b>\n\n"
            "Quando il bot viene taggato nel gruppo per <b>chiedere una lista</b> risponde "
            "con una battuta e poi con la frase finale.\n"
            "Quando invece lo si tagga per ringraziare non parte nessuna barzelletta: "
            "lo decide il classificatore.\n\n"
            f"Stato: <b>{'ATTIVE' if acceso else 'SPENTE'}</b>\n"
            f"Riserva interna: <b>{len(BARZELLETTE)}</b> battute in italiano\n\n"
            f"<b>Frase finale</b>\n{testo}\n\n"
            f"<b>Servizio esterno</b>\n{api or 'nessuno (solo riserva interna)'}\n\n"
            "Servizio predefinito: archivio Battute.json su GitHub, in italiano. "
            "Se non risponde, il bot usa la riserva interna.")

async def _joke_kb():
    acceso = await db.get_int("joke_on")
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=("⛔ Spegni barzellette" if acceso else "✅ Accendi barzellette"),
                              callback_data="j:toggle")],
        [InlineKeyboardButton(text="✏️ Frase finale", callback_data="j:testo")],
        [InlineKeyboardButton(text="🌐 Servizio esterno", callback_data="j:api")],
        [InlineKeyboardButton(text="🎲 Prova ora", callback_data="j:prova")],
        [InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:set")],
        [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
    ])

@admin_router.callback_query(F.data == "a:joke")
async def cb_joke(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.clear()
    await _edit(cb.message, await _joke_text(), await _joke_kb())

@admin_router.callback_query(F.data.startswith("j:"))
async def cb_joke_act(cb: CallbackQuery, state: FSMContext):
    cosa = cb.data.split(":")[1]
    if cosa == "toggle":
        await cb.answer("Aggiornato")
        cur = await db.get_int("joke_on")
        await db.set_setting("joke_on", "0" if cur else "1")
        return await _edit(cb.message, await _joke_text(), await _joke_kb())
    if cosa == "prova":
        await cb.answer("Eccola")
        battuta = await _barzelletta()
        coda = _fmt(await db.get_setting("joke_testo"),
                    name=_esc(cb.from_user.first_name or "bello"))
        return await _edit(cb.message, f"{battuta}\n\n{coda}\n\n—————\n{await _joke_text()}",
                           await _joke_kb())
    if cosa == "testo":
        await cb.answer()
        await state.set_state(SetTxt.joke_testo)
        return await _edit(cb.message, "Mandami la frase finale della barzelletta.\n\n"
                                       "Segnaposto: <code>{name}</code> (nome di chi ha taggato)."
                                       + HINT, kb.nav("a:joke"))
    if cosa == "api":
        await cb.answer()
        await state.set_state(SetTxt.joke_api)
        return await _edit(cb.message,
                           "Mandami l'indirizzo di un servizio di battute <b>in italiano</b>, "
                           "oppure <code>-</code> per usare solo la riserva interna.\n\n"
                           "Formati accettati: campo <code>joke</code>, campo <code>jokes</code> "
                           "con elenco, o elenco diretto. Attuale predefinito: archivio "
                           "Battute.json." + HINT, kb.nav("a:joke"))
    await cb.answer("Azione sconosciuta", show_alert=True)

@admin_router.message(SetTxt.joke_testo)
async def set_joke_testo(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if not t:
        return await msg.answer("Serve un testo.", reply_markup=kb.nav("a:joke"))
    await db.set_setting("joke_testo", msg.html_text)
    await state.clear()
    await msg.answer("Frase finale aggiornata.", reply_markup=await _joke_kb())

@admin_router.message(SetTxt.joke_api)
async def set_joke_api(msg: Message, state: FSMContext):
    t = (msg.text or "").strip()
    if t and t != "-" and not t.startswith("http"):
        return await msg.answer("Serve un indirizzo che inizi con http, oppure <code>-</code>.",
                                reply_markup=kb.nav("a:joke"))
    await db.set_setting("joke_api", "" if t == "-" else t)
    await state.clear()
    await msg.answer("Servizio aggiornato." if t != "-" else "Uso solo la riserva interna.",
                     reply_markup=await _joke_kb())

# ==================== COMANDI ELENCO ====================
@admin_router.message(Command("elenco"))
async def elenco_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    pagina = int(p[1]) - 1 if len(p) > 1 and p[1].strip().isdigit() else 0
    await _mostra_utenti(msg, max(0, pagina), edit=False)

@admin_router.message(Command("bannati"))
async def bannati_cmd(msg: Message, state: FSMContext):
    await state.clear()
    await _mostra_bannati(msg, 0, edit=False)

# ==================== LOG ATTIVITA ====================
AZIONI = {
    "add": "lista aggiunta",
    "bulk_add": "import massivo",
    "del_lists": "liste eliminate",
    "consegna": "lista consegnata",
    "thanks": "ringraziamento ricevuto",
    "thanks_miss": "ringraziamento mancante",
    "thanks_man": "ringraziamento forzato",
    "reclamo": "reclamo in gruppo",
    "pun_notify": "avviso punizione",
    "revoca": "assegnazione revocata",
    "ban": "utente bannato",
    "admin_add": "admin aggiunto",
    "admin_add_name": "admin aggiunto per username",
    "admin_del": "admin rimosso",
    "admin_del_name": "admin rimosso per username",
    "anon_verify": "verifica admin anonimo",
    "silenzio": "fascia silenzio",
}

def _log_txt(righe):
    out = ["LOG ATTIVITA-LISTE PIAZZA ANDROID ITA", ""]
    for r in reversed(righe):
        quando = _ora(r["ts"])
        chi = f"@{r['username']}" if r["username"] else (r["full_name"] or str(r["actor"]))
        cosa = AZIONI.get(r["action"], r["action"])
        det = f" · {r['detail']}" if r["detail"] else ""
        out.append(f"{quando} · {chi} · {cosa}{det}")
    out.append("")
    out.append(f"Totale righe: {len(righe)}")
    return "\n".join(out)

async def _manda_log(target):
    righe = await db.all_logs()
    path = Path("/tmp/log_attivita.txt")
    path.write_text(_log_txt(righe), encoding="utf-8")
    await target.answer_document(FSInputFile(path),
                                 caption=f"Log attività: {len(righe)} righe")

@admin_router.message(Command("log"))
async def log_cmd(msg: Message):
    await _manda_log(msg)

@admin_router.callback_query(F.data == "a:log")
async def cb_log(cb: CallbackQuery):
    await cb.answer()
    await _manda_log(cb.message)


# ==================== INSERIMENTO LISTE ====================
@admin_router.message(Command("aggiungi"))
async def add_cmd(msg: Message, state: FSMContext):
    await state.clear()
    await msg.answer("Che tipo di lista vuoi inserire?", reply_markup=kb.kinds())

@admin_router.callback_query(F.data == "a:add")
async def cb_add(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.clear()
    await _edit(cb.message, "Che tipo di lista vuoi inserire?", kb.kinds())

PROMPT = {
    "m3u": (Add.m3u,
            "Mandami il link M3U.\n\n"
            "Va bene qualsiasi forma: <code>.m3u</code>, <code>.m3u8</code>, oppure "
            "<code>get.php?username=...&amp;password=...&amp;type=m3u_plus</code>.\n"
            "Puoi anche incollare più link, uno per riga."),
    "xtream": (Add.x_server,
               "Mandami indirizzo e porta del pannello.\n\n"
               "Esempio: <code>http://host:8080</code>\n"
               "Per più liste: indirizzo, utente e password, una lista ogni tre righe, "
               "separate da una riga vuota."),
    "stalker": (Add.s_portal,
                "Mandami indirizzo e porta del portale.\n\n"
                "Esempio: <code>http://host:8080/c/</code>\n"
                "Per più liste: portale e MAC, una lista ogni due righe, "
                "separate da una riga vuota."),
}

@admin_router.callback_query(F.data == "a:cancel")
async def add_cancel(cb: CallbackQuery, state: FSMContext):
    await cb.answer("Annullato")
    _pulisci(cb.from_user.id)
    await state.clear()
    await _edit(cb.message, await _quadro(await db.stats()), await kb.admin_menu())

@admin_router.callback_query(F.data.startswith("a:b:"))
async def cb_back(cb: CallbackQuery, state: FSMContext):
    dest = cb.data.split(":", 2)[2]
    await cb.answer("Indietro")
    if dest == "menu":
        _pulisci(cb.from_user.id)
        await state.clear()
        return await _edit(cb.message, await _quadro(await db.stats()),
                           await kb.admin_menu())
    if dest == "kinds":
        _pulisci(cb.from_user.id)
        await state.clear()
        return await _edit(cb.message, "Che tipo di lista vuoi inserire?", kb.kinds())
    if dest == "set":
        await state.clear()
        return await _edit(cb.message, "Impostazioni", await _settings_kb())
    if dest == "hist":
        await state.clear()
        return await _hist(cb.message, edit=True)
    if dest == "xserver":
        d = await state.get_data()
        d.pop("server", None)
        d.pop("username", None)
        await state.set_data(d)
        await state.set_state(Add.x_server)
        testo = ("Mandami indirizzo e porta del pannello.\n\n"
                 "Esempio: <code>http://host:8080</code>")
        return await _edit(cb.message, testo + HINT, kb.nav("a:add"))
    if dest == "xuser":
        d = await state.get_data()
        if not d.get("server"):
            await state.set_state(Add.x_server)
            testo = ("Prima l'indirizzo del pannello, poi l'utente.\n\n"
                     "Esempio: <code>http://host:8080</code>")
            return await _edit(cb.message, testo + HINT, kb.nav("a:add"))
        await state.set_state(Add.x_user)
        return await _edit(cb.message, "Ora l'utente." + HINT, kb.nav("a:b:xserver"))
    if dest == "sportal":
        d = await state.get_data()
        d.pop("portal", None)
        await state.set_data(d)
        await state.set_state(Add.s_portal)
        testo = ("Mandami indirizzo e porta del portale.\n\n"
                 "Esempio: <code>http://host:8080/c/</code>")
        return await _edit(cb.message, testo + HINT, kb.nav("a:add"))
    if dest in PROMPT:
        _pulisci(cb.from_user.id)
        passo, testo = PROMPT[dest]
        await state.update_data(kind=dest)
        await state.set_state(passo)
        return await _edit(cb.message, testo + HINT, kb.nav("a:add"))
    _pulisci(cb.from_user.id)
    await state.clear()
    await _edit(cb.message, "Che tipo di lista vuoi inserire?", kb.kinds())

@admin_router.callback_query(F.data.startswith("a:k:"))
async def cb_kind(cb: CallbackQuery, state: FSMContext):
    kind = cb.data.split(":")[2]
    if kind == "bulk":
        await cb.answer()
        await state.clear()
        await state.update_data(kind="bulk")
        await state.set_state(Add.bulk)
        await _edit(cb.message,
                    "Mandami il <b>file .txt</b>, uno <b>screenshot</b> con le liste nella "
                    "didascalia, oppure incolla il testo.\n"
                    "Riconosco Xtream, M3U e Stalker, scarto le copie e ti mostro cosa ho "
                    "trovato prima di salvare." + HINT, kb.nav("a:add"))
        return
    if kind not in PROMPT:
        await cb.answer("Scegli un tipo")
        return await _edit(cb.message, "Che tipo di lista vuoi inserire?", kb.kinds())
    await cb.answer()
    await state.clear()
    await state.update_data(kind=kind)
    passo, testo = PROMPT[kind]
    await state.set_state(passo)
    await _edit(cb.message, testo + HINT, kb.nav("a:add"))

async def _ask_confirm(target, state: FSMContext, item):
    cid = uuid.uuid4().hex[:10]
    item["uid"] = target.from_user.id
    TMP[cid] = item
    await state.update_data(kind=item["kind"])
    await state.set_state(Add.confirm)
    indietro = f"a:b:{item['kind']}"
    dup = await db.lista_simile(item["kind"], item["payload"])
    if dup:
        vecchio = {"kind": dup["kind"], "payload": json.loads(dup["payload"])}
        stato = {"free": "libera", "assigned": "già assegnata"}.get(dup["status"],
                                                                    dup["status"])
        text = (f"⚠️ <b>Attenzione: lista già presente</b>\n\n"
                f"Corrisponde alla lista <b>#{dup['id']}</b> ({stato}):\n"
                f"{preview(vecchio)}\n\n"
                f"──────────\n\n<b>Stai inserendo:</b>\n{preview(item)}\n\n"
                f"La aggiungo lo stesso?")
        kbd = kb.doppione(cid, indietro)
    else:
        text = f"Confermi questo inserimento?\n\n{preview(item)}"
        kbd = kb.confirm(cid, indietro)
    if isinstance(target, CallbackQuery):
        await target.answer()
        await _edit(target.message, text, kbd)
    else:
        await target.answer(text, reply_markup=kbd)

async def _mostra_multiplo(target, state: FSMContext, kind, items):
    cid = uuid.uuid4().hex[:10]
    MULTI[cid] = {"items": items, "kind": kind, "uid": target.from_user.id}
    await state.update_data(kind=kind)
    await state.set_state(Add.confirm)
    mostra = items[:MAX_ANTEPRIMA]
    righe = "\n\n".join(_bulk_line(n, it) for n, it in enumerate(mostra, 1))
    extra = f"\n\n… e altre {len(items) - MAX_ANTEPRIMA}" if len(items) > MAX_ANTEPRIMA else ""
    testo = (f"Ho riconosciuto <b>{len(items)}</b> liste separate:\n\n{righe}{extra}\n\n"
             f"Sono corrette? Se confermi le salvo tutte, altrimenti rimandamele.")
    if isinstance(target, CallbackQuery):
        await target.answer()
        await _edit(target.message, testo, kb.multiplo(cid, f"a:b:{kind}"))
    else:
        await target.answer(testo, reply_markup=kb.multiplo(cid, f"a:b:{kind}"))

@admin_router.message(Add.m3u, F.text)
async def add_m3u(msg: Message, state: FSMContext):
    fatte = _parse_m3u(msg.text)
    if len(fatte) > 1:
        return await _mostra_multiplo(msg, state, "m3u", fatte)
    if len(fatte) == 1:
        return await _ask_confirm(msg, state, fatte[0])
    await msg.answer("Serve un link che inizi con http. Riprova o /annulla.",
                     reply_markup=kb.nav("a:add"))

@admin_router.message(Add.x_server, F.text)
async def add_x_server(msg: Message, state: FSMContext):
    testo = msg.text or ""
    fatte = _parse_xtream(testo)
    if len(fatte) > 1:
        return await _mostra_multiplo(msg, state, "xtream", fatte)
    if len(fatte) == 1:
        return await _ask_confirm(msg, state, fatte[0])
    s = testo.strip()
    if not s.startswith("http"):
        s = "http://" + s
    if not re.match(r"^https?://[^\s/]+", s):
        return await msg.answer("Indirizzo non valido. Esempio: http://host:8080",
                                reply_markup=kb.nav("a:add"))
    await state.update_data(server=s.rstrip("/"))
    await state.set_state(Add.x_user)
    await msg.answer("Ora l'utente.", reply_markup=kb.nav("a:b:xserver"))

@admin_router.message(Add.x_user, F.text)
async def add_x_user(msg: Message, state: FSMContext):
    u = (msg.text or "").strip()
    if not u or " " in u:
        return await msg.answer("Utente non valido: niente spazi.",
                                reply_markup=kb.nav("a:b:xserver"))
    await state.update_data(username=u)
    await state.set_state(Add.x_pass)
    await msg.answer("Ora la password.", reply_markup=kb.nav("a:b:xuser"))

@admin_router.message(Add.x_pass, F.text)
async def add_x_pass(msg: Message, state: FSMContext):
    p = (msg.text or "").strip()
    if not p or " " in p:
        return await msg.answer("Password non valida: niente spazi.",
                                reply_markup=kb.nav("a:b:xuser"))
    d = await state.get_data()
    if not d.get("server") or not d.get("username"):
        await state.set_state(Add.x_server)
        return await msg.answer("Dati incompleti: rimandami indirizzo, utente e password.",
                                reply_markup=kb.nav("a:add"))
    item = {"kind": "xtream", "label": d["server"],
            "payload": {"server": d["server"], "username": d["username"],
                        "password": p}}
    await _ask_confirm(msg, state, item)

@admin_router.message(Add.s_portal, F.text)
async def add_s_portal(msg: Message, state: FSMContext):
    testo = msg.text or ""
    fatte = _parse_stalker(testo)
    if len(fatte) > 1:
        return await _mostra_multiplo(msg, state, "stalker", fatte)
    if len(fatte) == 1:
        return await _ask_confirm(msg, state, fatte[0])
    s = testo.strip()
    if not s.startswith("http"):
        s = "http://" + s
    if not re.match(r"^https?://[^\s/]+", s):
        return await msg.answer("Indirizzo non valido. Esempio: http://host:8080/c/",
                                reply_markup=kb.nav("a:add"))
    await state.update_data(portal=s.rstrip("/"))
    await state.set_state(Add.s_mac)
    await msg.answer("Ora il MAC address.\n\nEsempio: <code>00:1A:79:12:34:56</code>",
                     reply_markup=kb.nav("a:b:sportal"))

@admin_router.message(Add.s_mac, F.text)
async def add_s_mac(msg: Message, state: FSMContext):
    m = (msg.text or "").strip().upper().replace("-", ":")
    if not MAC_RE.match(m):
        return await msg.answer("MAC non valido. Formato: 00:1A:79:12:34:56",
                                reply_markup=kb.nav("a:b:sportal"))
    d = await state.get_data()
    if not d.get("portal"):
        await state.set_state(Add.s_portal)
        return await msg.answer("Dati incompleti: rimandami portale e MAC.",
                                reply_markup=kb.nav("a:add"))
    item = {"kind": "stalker", "label": d["portal"],
            "payload": {"portal": d["portal"], "mac": m}}
    await _ask_confirm(msg, state, item)

@admin_router.message(StateFilter(Add.m3u, Add.x_server, Add.x_user, Add.x_pass,
                                  Add.s_portal, Add.s_mac, Add.confirm), F.photo)
async def add_foto_reject(msg: Message):
    await msg.answer("Qui accetto solo testo o copia-incolla.\n"
                     "Per una foto o un file usa /aggiungi e scegli «Aggiungi foto/txt».",
                     reply_markup=kb.nav("a:add"))

@admin_router.message(Add.confirm, F.text)
async def confirm_text(msg: Message, state: FSMContext):
    kind = (await state.get_data()).get("kind")
    testo = msg.text or ""
    if kind == "xtream":
        fatte = _parse_xtream(testo)
    elif kind == "stalker":
        fatte = _parse_stalker(testo)
    elif kind == "m3u":
        fatte = _parse_m3u(testo)
    else:
        fatte = _parse_m3u(testo) + _parse_xtream(testo) + _parse_stalker(testo)
    if not fatte:
        return await msg.answer("Non ho riconosciuto liste. Rimandamele oppure /annulla.",
                                reply_markup=kb.nav("a:add"))
    if len(fatte) == 1:
        return await _ask_confirm(msg, state, fatte[0])
    await _mostra_multiplo(msg, state, kind or fatte[0]["kind"], fatte)

@admin_router.callback_query(F.data.startswith("a:mok:"))
async def multi_ok(cb: CallbackQuery, state: FSMContext):
    cid = cb.data.split(":")[2]
    d = MULTI.pop(cid, None)
    await state.clear()
    if not d:
        return await cb.answer("Elenco scaduto, rimanda le liste", show_alert=True)
    await cb.answer()
    await _edit(cb.message, f"Salvo {len(d['items'])} liste...")
    ids = []
    for it in d["items"]:
        lid = await db.add_list(it["kind"], it["payload"],
                                it.get("label") or "-", cb.from_user.id)
        ids.append(lid)
    await db.log(cb.from_user.id, "bulk_add", str(len(ids)))
    await _edit(cb.message, f"Salvate {len(ids)} liste. Test in corso...")
    asyncio.create_task(_bulk_test(cb.message, ids))

@admin_router.callback_query(F.data.startswith("a:mredo:"))
async def multi_redo(cb: CallbackQuery, state: FSMContext):
    cid = cb.data.split(":")[2]
    d = MULTI.pop(cid, None)
    if not d:
        return await cb.answer("Elenco scaduto", show_alert=True)
    kind = d["kind"]
    if kind not in PROMPT:
        await cb.answer("Scegli un tipo")
        await state.clear()
        return await _edit(cb.message, "Che tipo di lista vuoi inserire?", kb.kinds())
    await cb.answer("Rimanda le liste")
    passo, testo = PROMPT[kind]
    await state.update_data(kind=kind)
    await state.set_state(passo)
    await _edit(cb.message, testo + HINT, kb.nav("a:add"))

@admin_router.callback_query(F.data.startswith("a:ok:"))
async def add_confirm(cb: CallbackQuery, state: FSMContext):
    cid = cb.data.split(":")[2]
    item = TMP.get(cid)
    if not item:
        await state.clear()
        return await cb.answer("Anteprima scaduta, rifai l'inserimento", show_alert=True)
    await cb.answer()
    await _edit(cb.message, "Sto testando la lista, attendi...")
    res = await test_list(item["kind"], item["payload"])
    if res.frame:
        res.frame.unlink(missing_ok=True)
    if res.ok:
        TMP.pop(cid, None)
        await state.clear()
        lid = await db.add_list(item["kind"], item["payload"],
                                item.get("label") or "-", cb.from_user.id)
        await db.set_test(lid, True, res.note)
        await db.log(cb.from_user.id, "add", f"{lid} {item['kind']}")
        return await _edit(cb.message,
                           f"Salvata-lista #{lid} ({item['kind']}).\nTest superato.",
                           await kb.admin_menu())
    # test fallito: si resta in Add.confirm, così puoi rimandare la lista o forzare
    await state.update_data(kind=item["kind"])
    await state.set_state(Add.confirm)
    await _edit(cb.message,
                f"Test <b>non superato</b>: {res.note}\n\n{preview(item)}\n\n"
                f"Vuoi inserirla ugualmente?",
                kb.force(cid, f"a:b:{item['kind']}"))

@admin_router.callback_query(F.data.startswith("a:force:"))
async def add_force(cb: CallbackQuery, state: FSMContext):
    cid = cb.data.split(":")[2]
    item = TMP.pop(cid, None)
    if not item:
        await state.clear()
        return await cb.answer("Anteprima scaduta", show_alert=True)
    await cb.answer()
    await state.clear()
    lid = await db.add_list(item["kind"], item["payload"],
                            item.get("label") or "-", cb.from_user.id)
    await db.set_test(lid, False, "inserita senza test superato")
    await db.log(cb.from_user.id, "add", f"{lid} {item['kind']} forzata")
    await _edit(cb.message,
                f"Salvata ugualmente-lista #{lid} ({item['kind']}).",
                await kb.admin_menu())

# ---- import massivo da txt ----
def _bulk_line(n, it):
    p = it["payload"]
    if it["kind"] == "xtream":
        return (f"{n}. <b>XT</b>\n"
                f"user: <code>{p['username']}</code>\n"
                f"pass: <code>{p['password']}</code>\n"
                f"<code>{p['server']}</code>")
    if it["kind"] == "stalker":
        return f"{n}. <b>ST</b> <code>{p['mac']}</code> · <code>{p['portal']}</code>"
    return f"{n}. <b>M3U</b>\n<code>{p['url']}</code>"

BULK_PER_PAGE = 10

def _bulk_summary(cid):
    d = BULK[cid]
    items = d["items"]
    per_tipo = {}
    for it in items:
        per_tipo[it["kind"]] = per_tipo.get(it["kind"], 0) + 1
    righe = "\n".join(f"• {k}: {v}" for k, v in sorted(per_tipo.items()))
    anteprima = "\n".join(_bulk_line(n, it) for n, it in enumerate(items[:10], 1))
    extra = f"\n… e altre {len(items) - 10}" if len(items) > 10 else ""
    dup = f" ({d['dup']} duplicate scartate)" if d.get("dup") else ""
    gia = ""
    if d.get("dub"):
        gia = (f"\n⚠️ <b>{len(d['dub'])}</b> risultano già in archivio: sono "
               f"deselezionate, riattivabili da «Scegli quali».")
    testo = (f"Ho letto il contenuto e riconosciuto <b>{len(items)}</b> liste valide{dup}:\n"
             f"{righe}\n\n<b>Anteprima</b>\n{anteprima}{extra}{gia}\n\n"
             f"Posso salvarle tutte, oppure scegli tu quali tenere.")
    kbd = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"✅ SALVA TUTTE ({len(items)})",
                              callback_data=f"a:bok:{cid}")],
        [InlineKeyboardButton(text="☑️ SCEGLI QUALI", callback_data=f"a:bsel:{cid}")],
        [InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:add")],
        [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
        [InlineKeyboardButton(text="❌ Annulla", callback_data="a:cancel")],
    ])
    return testo, kbd

def _bulk_page(cid, page):
    d = BULK[cid]
    items = d["items"]
    sel = d["sel"]
    dub = d.get("dub") or set()
    pagine = max(1, (len(items) - 1) // BULK_PER_PAGE + 1)
    page = max(0, min(page, pagine - 1))
    inizio = page * BULK_PER_PAGE
    righe = []
    for i in range(inizio, min(inizio + BULK_PER_PAGE, len(items))):
        segno = "🔁 " if i in dub else ""
        righe.append(segno + _bulk_line(i + 1, items[i]))
    testo = (f"<b>Scegli quali salvare</b> — pagina {page + 1}/{pagine}\n"
             f"Selezionate: {len(sel)} su {len(items)}\n"
             f"🔁 = già presente in archivio\n\n" + "\n".join(righe))
    kbd = []
    for i in range(inizio, min(inizio + BULK_PER_PAGE, len(items))):
        kbd.append([InlineKeyboardButton(text=("✅ " if i in sel else "⬜ ") + str(i + 1),
                                         callback_data=f"a:btg:{cid}:{i}:{page}")])
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"a:bpg:{cid}:{page - 1}"))
    nav.append(InlineKeyboardButton(text=f"{page + 1}/{pagine}", callback_data="a:noop"))
    if (page + 1) * BULK_PER_PAGE < len(items):
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"a:bpg:{cid}:{page + 1}"))
    kbd.append(nav)
    kbd.append([InlineKeyboardButton(text=f"💾 SALVA SELEZIONATE ({len(sel)})",
                                     callback_data=f"a:bok:{cid}")])
    kbd.append([InlineKeyboardButton(text="⬅️ Riepilogo", callback_data=f"a:ball:{cid}")])
    kbd.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
    return testo, InlineKeyboardMarkup(inline_keyboard=kbd)

@admin_router.message(Add.bulk, F.document | F.photo | F.text)
async def bulk_input(msg: Message, state: FSMContext):
    testo = ""
    if msg.document:
        nome = (msg.document.file_name or "").lower()
        if not nome.endswith((".txt", ".m3u", ".m3u8")):
            return await msg.answer("Mandami un file .txt, .m3u o .m3u8",
                                    reply_markup=kb.nav("a:add"))
        buf = io.BytesIO()
        await msg.bot.download(msg.document, destination=buf)
        testo = buf.getvalue().decode("utf-8", errors="ignore")
    elif msg.photo:
        buf = io.BytesIO()
        await msg.bot.download(msg.photo[-1], destination=buf)
        try:
            letto = await asyncio.to_thread(ocr_bytes, buf.getvalue())
        except Exception as e:
            return await msg.answer(
                f"OCR in errore: {type(e).__name__}: {e}\n"
                f"binario: {shutil.which('tesseract')}", reply_markup=kb.nav("a:add"))
        testo = (msg.caption or "") + "\n" + letto
        if not letto.strip() and not (msg.caption or "").strip():
            return await msg.answer("Ho ricevuto la foto ma non ci ho letto niente. "
                                    "Prova a mandarla come .txt o più dritta.",
                                    reply_markup=kb.nav("a:add"))
    else:
        testo = msg.text or ""

    grezzi = detect_many(testo)
    if not grezzi:
        return await msg.answer("Non ho trovato nessuna lista riconoscibile. Riprova o /annulla.",
                                reply_markup=kb.nav("a:add"))

    visti, items, dup = set(), [], 0
    for it in grezzi:
        p = it["payload"]
        chiave = (it["kind"], p.get("server"), p.get("url"), p.get("portal"),
                  p.get("username"), p.get("password"), p.get("mac"))
        if chiave in visti:
            dup += 1
            continue
        visti.add(chiave)
        items.append(it)

    gia = set()
    for i, it in enumerate(items):
        if await db.lista_simile(it["kind"], it["payload"]):
            gia.add(i)

    cid = uuid.uuid4().hex[:10]
    BULK[cid] = {"items": items, "sel": set(range(len(items))) - gia,
                 "dup": dup, "dub": gia, "uid": msg.from_user.id}
    await state.set_state(Add.confirm)
    testo_rip, kbd = _bulk_summary(cid)
    await msg.answer(testo_rip, reply_markup=kbd)

@admin_router.callback_query(F.data.startswith("a:bsel:"))
async def bulk_sel(cb: CallbackQuery):
    cid = cb.data.split(":")[2]
    await cb.answer()
    if cid not in BULK:
        return await cb.answer("Riepilogo scaduto", show_alert=True)
    testo, kbd = _bulk_page(cid, 0)
    await _mostra(cb, testo, kbd)

@admin_router.callback_query(F.data.startswith("a:bpg:"))
async def bulk_page(cb: CallbackQuery):
    _, _, cid, page = cb.data.split(":")
    await cb.answer()
    if cid not in BULK:
        return await cb.answer("Riepilogo scaduto", show_alert=True)
    testo, kbd = _bulk_page(cid, int(page))
    await _mostra(cb, testo, kbd)

@admin_router.callback_query(F.data.startswith("a:btg:"))
async def bulk_toggle(cb: CallbackQuery):
    _, _, cid, idx, page = cb.data.split(":")
    await cb.answer()
    d = BULK.get(cid)
    if not d:
        return await cb.answer("Riepilogo scaduto", show_alert=True)
    i = int(idx)
    if i in d["sel"]:
        d["sel"].discard(i)
    else:
        d["sel"].add(i)
    testo, kbd = _bulk_page(cid, int(page))
    await _mostra(cb, testo, kbd)

@admin_router.callback_query(F.data.startswith("a:ball:"))
async def bulk_back(cb: CallbackQuery):
    cid = cb.data.split(":")[2]
    await cb.answer()
    if cid not in BULK:
        return await cb.answer("Riepilogo scaduto", show_alert=True)
    testo, kbd = _bulk_summary(cid)
    await _mostra(cb, testo, kbd)

async def _bulk_test(msg, ids):
    ok = ko = 0
    for n, lid in enumerate(ids, 1):
        row = await db.get_list(lid)
        p = await db.payload_of(row)
        res = await test_list(row["kind"], p)
        await db.set_test(lid, res.ok, res.note)
        if res.ok:
            ok += 1
            await db.set_payload(lid, p)
        else:
            ko += 1
        if n % 10 == 0:
            try:
                await msg.edit_text(f"Test {n}/{len(ids)} — superati {ok}, falliti {ko}")
            except Exception:
                pass
    fine = (f"Test finito: {ok} superati, {ko} non superati su {len(ids)}.\n"
            f"Restano tutte in uso.")
    try:
        await msg.edit_text(fine, reply_markup=await kb.admin_menu())
    except Exception:
        try:
            await msg.answer(fine, reply_markup=await kb.admin_menu())
        except Exception:
            pass

@admin_router.callback_query(F.data.startswith("a:bok:"))
async def bulk_confirm(cb: CallbackQuery, state: FSMContext):
    cid = cb.data.split(":")[2]
    d = BULK.pop(cid, None)
    await state.clear()
    if not d:
        return await cb.answer("Riepilogo scaduto", show_alert=True)
    scelte = [d["items"][i] for i in sorted(d["sel"])]
    if not scelte:
        BULK[cid] = d
        return await cb.answer("Non hai selezionato nessuna lista", show_alert=True)
    await cb.answer()
    await _edit(cb.message, f"Salvo {len(scelte)} liste...")
    ids = []
    for it in scelte:
        lid = await db.add_list(it["kind"], it["payload"],
                                it.get("label") or "-", cb.from_user.id)
        ids.append(lid)
    await db.log(cb.from_user.id, "bulk_add", str(len(ids)))
    await _edit(cb.message, f"Salvate {len(ids)} liste. Test in corso...")
    asyncio.create_task(_bulk_test(cb.message, ids))

@admin_router.message(Command("annulla"))
async def cancel_cmd(msg: Message, state: FSMContext):
    _pulisci(msg.from_user.id)
    await state.clear()
    await msg.answer("Operazione annullata.", reply_markup=await kb.admin_menu())


# ==================== LISTE E STORICO ====================
@admin_router.message(Command("liberi"))
async def free_cmd(msg: Message, state: FSMContext):
    await state.clear()
    rows = await db.free_lists()
    if not rows:
        return await msg.answer("Nessuna lista libera. Inseriscine una con /aggiungi.",
                                reply_markup=await kb.admin_menu())
    txt = "\n".join(f"#{r['id']} · {r['kind']} · {r['label'] or '-'}" for r in rows)
    await msg.answer(f"Liste libere:\n\n{txt}", reply_markup=await kb.admin_menu())

@admin_router.callback_query(F.data == "a:free")
async def cb_free(cb: CallbackQuery):
    await cb.answer()
    await _edit(cb.message, "Quali liste libere vuoi vedere?", kb.free_kinds())

async def _show_free(cb, kind, page):
    per_page = 5
    tot = await db.count_free_kind(kind)
    if not tot:
        await _mostra(cb, "Nessuna lista libera di questo tipo.",
                      await kb.admin_menu())
        return
    pagine = max(1, (tot - 1) // per_page + 1)
    page = max(0, min(page, pagine - 1))
    inizio = page * per_page
    righe = await db.free_lists_kind(kind, inizio, per_page)
    sel = DSEL.setdefault(cb.from_user.id, set())
    blocchi, bottoni = [], []
    for n, r in enumerate(righe, inizio + 1):
        p = await db.payload_of(r)
        if r["kind"] == "xtream":
            corpo = (f"<b>#{n}</b> · XTREAM · user <code>{p['username']}</code> · "
                     f"pass <code>{p['password']}</code>\n<code>{p['server']}</code>")
            etichetta = p.get("username") or "xtream"
        elif r["kind"] == "stalker":
            corpo = (f"<b>#{n}</b> · STALKER · MAC <code>{p['mac']}</code>\n"
                     f"<code>{p['portal']}</code>")
            etichetta = p.get("mac") or "stalker"
        else:
            corpo = f"<b>#{n}</b> · M3U\n<code>{p['url']}</code>"
            etichetta = p.get("url") or "m3u"
        blocchi.append(corpo)
        segno = "✅" if r["id"] in sel else "🗑"
        bottoni.append([InlineKeyboardButton(
            text=f"{segno} #{n} {etichetta[:24]}",
            callback_data=f"a:dtg:{r['id']}:{kind or 'all'}:{page}")])
    nav = []
    nav.append(InlineKeyboardButton(
        text="◀️" if page > 0 else "·",
        callback_data=f"a:fp:{kind or 'all'}:{max(0, page - 1)}"))
    nav.append(InlineKeyboardButton(text=f"{page + 1}/{pagine}", callback_data="a:noop"))
    nav.append(InlineKeyboardButton(
        text="▶️" if (page + 1) * per_page < tot else "·",
        callback_data=f"a:fp:{kind or 'all'}:{min(pagine - 1, page + 1)}"))
    coda = []
    if sel:
        coda.append([InlineKeyboardButton(
            text=f"🗑 ELIMINA SELEZIONATE ({len(sel)})",
            callback_data=f"a:ddel:{kind or 'all'}:{page}")])
    coda.append([InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:free")])
    coda.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
    await _mostra(cb, "\n\n".join(blocchi),
                  InlineKeyboardMarkup(inline_keyboard=[nav] + bottoni + coda))

@admin_router.callback_query(F.data.in_({"a:freem3u", "a:freextream",
                                         "a:freestalker", "a:freeall"}))
async def cb_free_kind(cb: CallbackQuery):
    await cb.answer()
    kind = {"a:freem3u": "m3u", "a:freextream": "xtream",
            "a:freestalker": "stalker", "a:freeall": None}[cb.data]
    await _show_free(cb, kind, 0)

@admin_router.callback_query(F.data.startswith("a:fp:"))
async def cb_free_page(cb: CallbackQuery):
    await cb.answer()
    _, _, k, page = cb.data.split(":")
    await _show_free(cb, None if k == "all" else k, int(page))

@admin_router.callback_query(F.data.startswith("a:dtg:"))
async def cb_del_toggle(cb: CallbackQuery):
    await cb.answer()
    _, _, lid, kind, page = cb.data.split(":")
    sel = DSEL.setdefault(cb.from_user.id, set())
    if int(lid) in sel:
        sel.discard(int(lid))
    else:
        sel.add(int(lid))
    await _show_free(cb, None if kind == "all" else kind, int(page))

@admin_router.callback_query(F.data.startswith("a:ddel:"))
async def cb_del_selected(cb: CallbackQuery):
    _, _, kind, page = cb.data.split(":")
    sel = DSEL.get(cb.from_user.id, set())
    if not sel:
        return await cb.answer("Nessuna lista selezionata", show_alert=True)
    await cb.answer()
    fatte = 0
    for lid in list(sel):
        if await db.del_list(lid):
            fatte += 1
    DSEL[cb.from_user.id] = set()
    await db.log(cb.from_user.id, "del_lists", str(fatte))
    await _edit(cb.message, f"🗑 Eliminate {fatte} liste.\n\nPannello:",
                await kb.admin_menu())

@admin_router.message(Command("assegnazioni"))
async def hist_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    pagina = int(p[1]) - 1 if len(p) > 1 and p[1].strip().isdigit() else 0
    await _hist(msg, page=max(0, pagina))

@admin_router.callback_query(F.data == "a:hist")
async def cb_hist(cb: CallbackQuery):
    await cb.answer()
    await _hist(cb.message, edit=True)

@admin_router.callback_query(F.data.startswith("a:hist:"))
async def cb_hist_page(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":")
    try:
        pagina = int(pezzi[2])
    except (IndexError, ValueError):
        pagina = 0
    await cb.answer()
    await _hist(cb.message, edit=True, page=pagina)

async def _hist(target, edit=False, page=0):
    tot = await db.count_assignments()
    if not tot:
        testo = "Nessuna assegnazione registrata."
        kbd = kb.nav("a:menu")
        if edit:
            return await _edit(target, testo, kbd)
        return await target.answer(testo, reply_markup=kbd)
    pagine = max(1, (tot - 1) // PER_PAGE_HIST + 1)
    page = max(0, min(int(page), pagine - 1))
    fetta = await db.assignments_page(page * PER_PAGE_HIST, PER_PAGE_HIST)
    inizio = page * PER_PAGE_HIST
    st = await db.assignments_stats()
    blocchi = []
    for scarto, r in enumerate(fetta, 1):
        n = inizio + scarto
        who = f"@{r['username']}" if r["username"] else (
            _nome(r) if r["full_name"] else str(r["user_id"]))
        if len(who) > 20:
            who = who[:19] + "…"
        when = _ora(r["assigned_at"], "%d/%m %H:%M")
        blocchi.append(f"<b>#{r['id']}</b> · {when}\n"
                       f"L#{r['list_id']} · <i>{_esc(r['kind'] or '?')}</i> · {_esc(who)}\n"
                       f"→ {_stato_thanks(r)}")
    bottoni = []
    for r in fetta:
        if r["revoked"]:
            continue
        bottoni.append([InlineKeyboardButton(text=f"↩️ Revoca #{r['id']}",
                                             callback_data=f"a:rev:{r['id']}:{page}")])
    nav = [
        InlineKeyboardButton(text="◀️" if page > 0 else "·",
                             callback_data=f"a:hist:{max(0, page - 1)}"),
        InlineKeyboardButton(text=f"pag. {page + 1}/{pagine}", callback_data="a:noop"),
        InlineKeyboardButton(text="▶️" if page + 1 < pagine else "·",
                             callback_data=f"a:hist:{min(pagine - 1, page + 1)}"),
    ]
    bottoni.append(nav)
    bottoni.append([InlineKeyboardButton(text="🖐 Ringraziamenti",
                                         callback_data="a:man")])
    bottoni.append([InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:menu")])
    bottoni.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
    testo = (f"<b>📤 Assegnazioni</b> · {tot} totali · pagina {page + 1}/{pagine}\n"
             f"✅ {st['si']} · ⏳ {st['attesa']} · ❌ {st['no']} · 🚫 {st['rev']}\n"
             f"──────────\n\n" + "\n\n".join(blocchi))
    kbd = InlineKeyboardMarkup(inline_keyboard=bottoni)
    if edit:
        return await _edit(target, testo, kbd)
    await target.answer(testo, reply_markup=kbd)

@admin_router.callback_query(F.data.startswith("a:rev:"))
async def revoke_cb(cb: CallbackQuery):
    pezzi = (cb.data or "").split(":")
    try:
        aid = int(pezzi[2])
        page = int(pezzi[3])
    except (IndexError, ValueError):
        aid, page = int(pezzi[2]), 0
    row = await db.revoke(aid)
    await cb.answer("Revocata" if row else "Non trovata")
    if row:
        await db.log(cb.from_user.id, "revoca", str(row["id"]))
    await _hist(cb.message, edit=True, page=page)

@admin_router.message(Command("revoca"))
async def revoca_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        row = await db.revoke(int(p[1])) if p[1].isdigit() else None
        return await msg.answer("Revocata." if row else "ID assegnazione non valido.",
                                reply_markup=await kb.admin_menu())
    await state.set_state(Ask.wait)
    await state.update_data(action="revoca")
    await msg.answer("Quale assegnazione vuoi revocare? Mandami il numero "
                     "(lo trovi con /assegnazioni)." + HINT, reply_markup=kb.nav("a:hist"))

# ==================== UTENTI ====================
@admin_router.message(Command("utenti"))
async def users_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        return await _show_users(msg, p[1])
    await state.set_state(Ask.wait)
    await state.update_data(action="utenti")
    await msg.answer("Chi vuoi cercare? Mandami ID o @username." + HINT,
                     reply_markup=kb.nav("a:menu"))

async def _show_users(msg, q):
    rows = await db.find_users(q)
    if not rows:
        return await msg.answer("Nessun utente trovato.",
                                reply_markup=kb.nav("a:menu"))
    for r in rows:
        await msg.answer(
            f"<b>{_esc(_nome(r))}</b> · {_esc(_utente(r))} · <code>{r['user_id']}</code>\n"
            f"bannato: {'si' if r['banned'] else 'no'} · prossima: "
            f"{_ora(r['next_available']) if r['next_available'] else '-'}",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [kb.open_row(r["user_id"], r["username"])],
                kb.user_row(r["user_id"], bool(r["banned"])),
                [InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:menu")],
                [InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")],
            ]))

@admin_router.callback_query(F.data.startswith("u:ban:"))
async def cb_ban(cb: CallbackQuery):
    uid = int(cb.data.split(":")[2])
    await cb.answer("Bannato")
    await db.ensure_user(uid)
    await db.ban(uid, "deciso da admin")
    await db.log(cb.from_user.id, "ban", str(uid))
    await cb.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(
        inline_keyboard=[[kb.open_row(uid)], kb.user_row(uid, True),
                          [InlineKeyboardButton(text="🏠 Menu",
                                                callback_data="a:menu")]]))

@admin_router.callback_query(F.data.startswith("u:unban:"))
async def cb_unban(cb: CallbackQuery):
    uid = int(cb.data.split(":")[2])
    await cb.answer("Sbloccato")
    await db.unban(uid)
    await cb.message.edit_reply_markup(reply_markup=InlineKeyboardMarkup(
        inline_keyboard=[[kb.open_row(uid)], kb.user_row(uid, False),
                          [InlineKeyboardButton(text="🏠 Menu",
                                                callback_data="a:menu")]]))

@admin_router.message(Command("ban"))
async def ban_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=2)
    if len(p) > 1:
        uid = await resolve_uid(msg.bot, p[1])
        if not uid:
            return await _need_target(msg)
        await db.ensure_user(uid)
        await db.ban(uid, p[2] if len(p) > 2 else "deciso da admin")
        await db.log(msg.from_user.id, "ban", str(uid))
        return await msg.answer(f"Utente {uid} bannato.",
                                reply_markup=await kb.admin_menu())
    await state.set_state(Ask.wait)
    await state.update_data(action="ban")
    await msg.answer("Chi vuoi bannare? Mandami ID, @username o inoltra un suo messaggio."
                     + HINT, reply_markup=kb.nav("a:menu"))

@admin_router.message(Command("unban"))
async def unban_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        uid = await resolve_uid(msg.bot, p[1])
        if not uid:
            return await _need_target(msg)
        await db.unban(uid)
        return await msg.answer(f"Utente {uid} sbloccato.",
                                reply_markup=await kb.admin_menu())
    await state.set_state(Ask.wait)
    await state.update_data(action="unban")
    await msg.answer("Chi vuoi sbloccare? Mandami ID, @username o inoltra un suo messaggio."
                     + HINT, reply_markup=kb.nav("a:menu"))

@admin_router.message(Command("reset"))
async def reset_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        uid = await resolve_uid(msg.bot, p[1])
        if not uid:
            return await _need_target(msg)
        await db.clear_next(uid)
        return await msg.answer(f"Attesa azzerata per {uid}.",
                                reply_markup=await kb.admin_menu())
    await state.set_state(Ask.wait)
    await state.update_data(action="reset")
    await msg.answer("A chi vuoi azzerare l'attesa? Mandami ID, @username "
                     "o inoltra un suo messaggio." + HINT, reply_markup=kb.nav("a:menu"))

# ==================== AMMINISTRATORI ====================
async def _add_by(msg, raw):
    uid = await resolve_uid(msg.bot, raw)
    nome = raw.strip().lstrip("@").strip()
    if uid:
        await db.add_admin(uid, nome or None, msg.from_user.id)
        await db.log(msg.from_user.id, "admin_add", str(uid))
        return await msg.answer(f"{uid} ora è amministratore.",
                                reply_markup=await kb.admin_menu())
    if not nome or " " in nome:
        return await _need_target(msg)
    await db.add_admin_name(nome, msg.from_user.id)
    await db.log(msg.from_user.id, "admin_add_name", nome)
    await msg.answer(f"@{nome} ora è amministratore, senza bisogno di ID.\n\n"
                     f"Funziona appena scrive al bot o nel gruppo. "
                     f"Se cambia username va riaggiunto.",
                     reply_markup=await kb.admin_menu())

async def _del_by(msg, raw):
    uid = await resolve_uid(msg.bot, raw)
    nome = raw.strip().lstrip("@").strip()
    fatto = False
    if uid:
        await db.del_admin(uid)
        await db.clear_anon_by_user(uid)
        fatto = True
    if nome and " " not in nome:
        await db.del_admin_name(nome)
        fatto = True
    if not fatto:
        return await _need_target(msg)
    await db.log(msg.from_user.id, "admin_del", str(uid or nome))
    await msg.answer(f"{uid or '@' + nome} non è più amministratore.",
                     reply_markup=await kb.admin_menu())

@admin_router.message(Command("admin_add"))
async def admin_add(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        return await _add_by(msg, p[1])
    await state.set_state(Ask.wait)
    await state.update_data(action="admin_add")
    await msg.answer("Chi vuoi aggiungere come amministratore?\n\n"
                     "Mandami lo @username: funziona anche se non ha mai scritto al bot.\n"
                     "In alternativa l'ID numerico o un messaggio inoltrato." + HINT,
                     reply_markup=kb.nav("a:menu"))

@admin_router.message(Command("admin_del"))
async def admin_del(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        return await _del_by(msg, p[1])
    await state.set_state(Ask.wait)
    await state.update_data(action="admin_del")
    await msg.answer("Chi vuoi rimuovere dagli amministratori? Mandami ID, @username "
                     "o inoltra un suo messaggio." + HINT, reply_markup=kb.nav("a:menu"))

async def _show_admins(cb):
    righe = await db.all_admins()
    nomi = await db.list_admin_names()
    proprietari = sorted(config.SUPER_ADMINS)
    altri = [r for r in righe if r["user_id"] not in config.SUPER_ADMINS]
    tastiera = []
    for uid in proprietari:
        tastiera.append([
            InlineKeyboardButton(text=f"👑 {uid}", url=f"tg://user?id={uid}"),
            InlineKeyboardButton(text="proprietario", callback_data="a:noop"),
        ])
    for r in altri:
        nome = (_pulisci_user(r["username"]) or "no username")[:9]
        tastiera.append([
            InlineKeyboardButton(text=f"🛡 {nome} · {r['user_id']}",
                                 url=_link(r["user_id"], r["username"])),
            InlineKeyboardButton(text="Rimuovi",
                                 callback_data=f"a:rmadmin:{r['user_id']}"),
        ])
    for r in nomi:
        nome = _pulisci_user(r["username"])[:18]
        tastiera.append([
            InlineKeyboardButton(text=f"🛡 @{nome}", url=f"https://t.me/{nome}"),
            InlineKeyboardButton(text="Rimuovi",
                                 callback_data=f"a:rmname:{nome}"),
        ])
    tastiera.append([InlineKeyboardButton(text="⬅️ Indietro", callback_data="a:menu")])
    tastiera.append([InlineKeyboardButton(text="🏠 Menu", callback_data="a:menu")])
    await _mostra(cb, f"👑 Proprietario: {len(proprietari)} · "
                      f"🛡 Admin: {len(altri) + len(nomi)}",
                  InlineKeyboardMarkup(inline_keyboard=tastiera))

@admin_router.callback_query(F.data == "a:alladmins")
async def cb_alladmins(cb: CallbackQuery):
    await cb.answer()
    await _show_admins(cb)

@admin_router.callback_query(F.data.startswith("a:rmadmin:"))
async def cb_rmadmin(cb: CallbackQuery):
    uid = int(cb.data.split(":")[2])
    await cb.answer("Rimosso")
    await db.del_admin(uid)
    await db.clear_anon_by_user(uid)
    await db.log(cb.from_user.id, "admin_del", str(uid))
    await _show_admins(cb)

@admin_router.callback_query(F.data.startswith("a:rmname:"))
async def cb_rmname(cb: CallbackQuery):
    nome = cb.data.split(":", 2)[2]
    await cb.answer("Rimosso")
    await db.del_admin_name(nome)
    await db.log(cb.from_user.id, "admin_del_name", nome)
    await _show_admins(cb)


# ==================== IMPOSTAZIONI ====================
@admin_router.message(Command("cooldown"))
async def cooldown_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        if not p[1].isdigit():
            return await msg.answer("Serve un numero di giorni, per esempio /cooldown 7",
                                    reply_markup=kb.nav("a:set"))
        await db.set_setting("cooldown_days", p[1])
        return await msg.answer(f"Attesa impostata a {p[1]} giorni.",
                                reply_markup=await kb.admin_menu())
    attuale = await db.get_int("cooldown_days")
    await state.set_state(Ask.wait)
    await state.update_data(action="cooldown")
    await msg.answer(f"L'attesa è impostata a <b>{attuale} giorni</b>.\n\n"
                     f"Da quanti giorni la vuoi? Mandami un numero." + HINT,
                     reply_markup=kb.nav("a:set"))

@admin_router.message(Command("setgroup"))
async def setgroup_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        gid = p[1].strip()
        await db.set_setting("group_id", gid)
        return await msg.answer(f"Gruppo impostato: <code>{gid}</code>",
                                reply_markup=await kb.admin_menu())
    if msg.chat.type != "private":
        await db.set_setting("group_id", str(msg.chat.id))
        return await msg.answer(f"Gruppo impostato: <code>{msg.chat.id}</code>\n"
                                f"Ora solo i membri possono usare il bot.",
                                reply_markup=await kb.admin_menu())
    await state.set_state(Ask.wait)
    await state.update_data(action="setgroup")
    await msg.answer("Mandami l'ID del gruppo (inizia con -100). In alternativa scrivi "
                     "/setgroup dentro il gruppo." + HINT, reply_markup=kb.nav("a:set"))

@admin_router.message(Command("setlink"))
async def setlink_cmd(msg: Message, state: FSMContext):
    await state.clear()
    p = msg.text.split(maxsplit=1)
    if len(p) > 1:
        await db.set_setting("group_link", p[1].strip())
        return await msg.answer("Link salvato.", reply_markup=await kb.admin_menu())
    await state.set_state(Ask.wait)
    await state.update_data(action="setlink")
    await msg.answer("Mandami il link d'invito del gruppo (https://t.me/+...)." + HINT,
                     reply_markup=kb.nav("a:set"))

@admin_router.message(Command("toggle"))
async def toggle_cmd(msg: Message, state: FSMContext):
    await state.clear()
    cur = await db.get_int("enabled")
    await db.set_setting("enabled", "0" if cur else "1")
    await msg.answer("Bot spento. Nessuno riceverà liste." if cur else "Bot attivo.",
                     reply_markup=await kb.admin_menu())

async def _settings_kb():
    acceso, da, a = await orario.impostazioni()
    fascia = orario.stato_breve(acceso, da, a)
    if await _silenzio_totale():
        fascia = "🔕 silenzio totale"
    return kb.settings_kb(await db.get_int("cooldown_days"),
                          await db.get_int("send_proof"),
                          await db.get_int("enabled"),
                          await db.get_int("group_only"),
                          await db.get_setting("group_id"),
                          fascia)

@admin_router.callback_query(F.data == "a:set")
async def cb_set(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.clear()
    await _edit(cb.message, "Impostazioni", await _settings_kb())

@admin_router.callback_query(F.data == "s:proof")
async def s_proof(cb: CallbackQuery):
    await cb.answer("Foto di prova")
    cur = await db.get_int("send_proof")
    await db.set_setting("send_proof", "0" if cur else "1")
    await cb.message.edit_reply_markup(reply_markup=await _settings_kb())

@admin_router.callback_query(F.data == "s:gonly")
async def s_gonly(cb: CallbackQuery):
    await cb.answer("Filtro gruppo")
    cur = await db.get_int("group_only")
    await db.set_setting("group_only", "0" if cur else "1")
    await cb.message.edit_reply_markup(reply_markup=await _settings_kb())

@admin_router.callback_query(F.data == "s:toggle")
async def s_toggle(cb: CallbackQuery):
    cur = await db.get_int("enabled")
    await db.set_setting("enabled", "0" if cur else "1")
    await cb.answer("Bot spento" if cur else "Bot attivo")
    await cb.message.edit_reply_markup(reply_markup=await _settings_kb())

@admin_router.callback_query(F.data == "s:cool")
async def s_cool(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    attuale = await db.get_int("cooldown_days")
    await state.set_state(Ask.wait)
    await state.update_data(action="cooldown")
    await _edit(cb.message, f"L'attesa è impostata a <b>{attuale} giorni</b>.\n\n"
                            f"Da quanti giorni la vuoi?" + HINT, kb.nav("a:set"))

@admin_router.callback_query(F.data == "s:group")
async def s_group(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="setgroup")
    await _edit(cb.message, "Mandami l'ID del gruppo (inizia con -100). In alternativa scrivi "
                            "/setgroup dentro il gruppo." + HINT, kb.nav("a:set"))

@admin_router.callback_query(F.data == "s:link")
async def s_link(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    await state.set_state(Ask.wait)
    await state.update_data(action="setlink")
    await _edit(cb.message, "Mandami il link d'invito del gruppo (https://t.me/+...)." + HINT,
                kb.nav("a:set"))

# ==================== ESPORTA ====================
@admin_router.message(Command("esporta"))
async def export_cmd(msg: Message, state: FSMContext):
    await state.clear()
    data = await db.all_free_payloads()
    if not data:
        return await msg.answer("Nessuna lista libera da esportare.",
                                reply_markup=await kb.admin_menu())
    path = Path("/tmp/export.json")
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    await msg.answer_document(FSInputFile(path), reply_markup=await kb.admin_menu())

@admin_router.callback_query(F.data == "a:exp")
async def cb_exp(cb: CallbackQuery):
    data = await db.all_free_payloads()
    if not data:
        return await cb.answer("Nessuna lista libera", show_alert=True)
    await cb.answer()
    path = Path("/tmp/export.json")
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    await cb.message.answer_document(FSInputFile(path))

# ==================== INSERIMENTO LIBERO ====================
@admin_router.message(StateFilter(None), F.chat.type == "private",
                      NotCommand(), F.text | F.photo)
async def freeform(msg: Message, state: FSMContext):
    text = msg.text or msg.caption or ""
    item = detect(text)
    if item:
        await _ask_confirm(msg, state, item)

# ==================== RISPOSTE AI PROMPT ====================
@admin_router.message(Ask.wait, F.text | F.photo)
async def ask_input(msg: Message, state: FSMContext):
    action = (await state.get_data()).get("action")
    raw = msg.text or msg.caption or ""

    if action == "cooldown":
        if not raw.strip().isdigit():
            return await msg.answer("Serve un numero. Riprova o scrivi /annulla.",
                                    reply_markup=kb.nav("a:set"))
        await db.set_setting("cooldown_days", raw.strip())
        await state.clear()
        return await msg.answer(f"Attesa impostata a {raw.strip()} giorni.",
                                reply_markup=await kb.admin_menu())

    if action == "setlink":
        if not raw.strip().startswith("http"):
            return await msg.answer("Serve un link che inizi con http. Riprova o scrivi /annulla.",
                                    reply_markup=kb.nav("a:set"))
        await db.set_setting("group_link", raw.strip())
        await state.clear()
        return await msg.answer("Link salvato.", reply_markup=await kb.admin_menu())

    if action == "setgroup":
        await db.set_setting("group_id", raw.strip())
        await state.clear()
        return await msg.answer(f"Gruppo impostato: <code>{raw.strip()}</code>",
                                reply_markup=await kb.admin_menu())

    if action == "utenti":
        await state.clear()
        return await _show_users(msg, raw.strip())

    if action == "revoca":
        if not raw.strip().isdigit():
            return await msg.answer("Serve il numero dell'assegnazione. Riprova o scrivi /annulla.",
                                    reply_markup=kb.nav("a:hist"))
        row = await db.revoke(int(raw.strip()))
        await state.clear()
        return await msg.answer("Assegnazione revocata." if row else "Assegnazione non trovata.",
                                reply_markup=await kb.admin_menu())

    if action == "admin_add":
        await state.clear()
        return await _add_by(msg, raw)

    if action == "admin_del":
        await state.clear()
        return await _del_by(msg, raw)

    uid = await _target(msg, raw)
    if not uid:
        return await _need_target(msg)
    await db.ensure_user(uid)

    if action == "ban":
        await db.ban(uid, "deciso da admin")
        await db.log(msg.from_user.id, "ban", str(uid))
        testo = f"Utente {uid} bannato."
    elif action == "unban":
        await db.unban(uid)
        testo = f"Utente {uid} sbloccato."
    elif action == "reset":
        await db.clear_next(uid)
        testo = f"Attesa azzerata per {uid}."
    else:
        await state.clear()
        return await msg.answer("Azione sconosciuta, riprova.",
                                reply_markup=await kb.admin_menu())

    await state.clear()
    await msg.answer(testo, reply_markup=await kb.admin_menu())

# ==================== PARACADUTE ====================
@admin_router.callback_query(F.data.startswith("a:"))
async def cb_fallback_a(cb: CallbackQuery):
    await cb.answer("Azione non disponibile, riapri il pannello con /admin")

@admin_router.callback_query(F.data.startswith("s:"))
async def cb_fallback_s(cb: CallbackQuery):
    await cb.answer("Azione non disponibile, riapri le impostazioni con /admin")

@admin_router.callback_query(F.data.startswith("o:"))
async def cb_fallback_o(cb: CallbackQuery):
    await cb.answer("Voce non disponibile, riapri con /orario")

```

## orario.py

```
import datetime as dt
import re

from zoneinfo import ZoneInfo

from aiogram.types import InlineKeyboardMarkup as K, InlineKeyboardButton as B

import db

ROMA = ZoneInfo("Europe/Rome")
ORARIO_RE = re.compile(r"^([01]?\d|2[0-3])[:.,]?([0-5]\d)$")

SCOPES = [
    ("gruppo", "Nel gruppo", [
        ("sil_g_liste", "Rispondere alle richieste di lista"),
        ("sil_g_ringraziamenti", "Registrare i ringraziamenti"),
        ("sil_g_conferme", "Conferme brevi (saluti, grazie)"),
        ("sil_g_barzellette", "Barzellette sul tag"),
    ]),
    ("privato", "In privato con il bot", [
        ("sil_p_libere", "L'utente può scrivere al bot"),
        ("sil_p_liste", "Consegnare liste in privato"),
        ("sil_p_conferme", "Conferme in privato"),
    ]),
    ("notifiche", "Notifiche automatiche", [
        ("sil_n_avvisi", "Solleciti e avvisi"),
        ("sil_n_punizioni", "Avvisi di punizione"),
    ]),
]

CHIAVI = [k for _s, _t, voci in SCOPES for k, _e in voci]


def normalizza(valore):
    m = ORARIO_RE.match((valore or "").strip())
    if not m:
        return None
    return f"{int(m.group(1)):02d}:{int(m.group(2)):02d}"


def _minuti(ora):
    h, m = ora.split(":")
    return int(h) * 60 + int(m)


def _valida(da, a):
    if da == a:
        return "Inizio e fine coincidono: la fascia non si applica."
    return ""


async def impostazioni():
    acceso = await db.get_int("silenzio_on")
    da = normalizza(await db.get_setting("silenzio_da")) or "00:00"
    a = normalizza(await db.get_setting("silenzio_a")) or "07:00"
    return acceso, da, a


async def attiva():
    if await db.get_int("silenzio_on") == 0:
        return False
    _acceso, da, a = await impostazioni()
    if _valida(da, a):
        return False
    ora = dt.datetime.now(ROMA).strftime("%H:%M")
    if _minuti(da) <= _minuti(a):
        return _minuti(da) <= _minuti(ora) < _minuti(a)
    return _minuti(ora) >= _minuti(da) or _minuti(ora) < _minuti(a)


async def consenti(chiave):
    if not await attiva():
        return True
    return await db.get_int(chiave) == 1


def stato_breve(acceso, da, a):
    if not acceso:
        return "🔴 Fascia spenta"
    return f"🟢 Fascia {da}–{a}"


async def testo():
    acceso, da, a = await impostazioni()
    avviso = _valida(da, a)
    righe = ["<b>🌙 Fascia silenzio</b>", ""]
    if acceso:
        righe.append(f"Stato: <b>🟢 ATTIVA</b> — dalle <b>{da}</b> alle <b>{a}</b> (ora di Roma)")
    else:
        righe.append(f"Stato: <b>🔴 SPENTA</b> — orario memorizzato {da}–{a}")
    if avviso:
        righe.append(f"⚠️ {avviso}")
    righe += [
        "",
        "Nel gruppo il bot <b>non consegna mai le liste</b>: chi chiede riceve la barzelletta "
        "e il pulsante per la chat privata. Le consegne avvengono solo in privato, quindi "
        "queste voci riguardano solo il comportamento durante la fascia.",
        "",
        "<b>Cosa resta acceso durante la fascia</b>",
        "Tocca una voce: verde = attivo, rosso = bloccato. Le voci fuori fascia non "
        "cambiano niente, il bot lavora normalmente.",
    ]
    for _s, titolo, voci in SCOPES:
        righe.append("")
        righe.append(f"<b>{titolo}</b>")
        for chiave, etichetta in voci:
            on = await db.get_int(chiave) == 1
            righe.append(f"{'🟢' if on else '🔴'} {etichetta}")
    return "\n".join(righe)


async def kb(acceso, da, a):
    righe = [
        [B(text=(f"🟢 Fascia ATTIVA {da}–{a}" if acceso else "🔴 Fascia SPENTA"),
           callback_data="o:toggle")],
        [B(text=f"🕛 Inizio: {da}", callback_data="o:da"),
         B(text=f"🕖 Fine: {a}", callback_data="o:a")],
    ]
    for _s, titolo, voci in SCOPES:
        for chiave, etichetta in voci:
            on = await db.get_int(chiave) == 1
            righe.append([B(text=f"{'🟢' if on else '🔴'} {etichetta}",
                            callback_data=f"o:f:{chiave}")])
    righe.append([B(text="⬅️ Indietro", callback_data="a:set")])
    righe.append([B(text="🏠 Menu", callback_data="a:menu")])
    return K(inline_keyboard=righe)

```

## classificatore.py

```
import re

GRAZIE = re.compile(r"\b(grazie|grazie mille|ringrazi\w*|ringraziam\w*|ti ringrazio|"
                    r"grz|thx|thanks)\b", re.I)
BONTA = re.compile(r"\b(funziona|funzionante|funge|ottima|ottimo|perfetta|perfetto|"
                   r"liscio|va bene|tutto ok|tutto bene|top|grande|grandissimo|"
                   r"grandissima|figata|spettacolo|mitico|mitica|una bomba|"
                   r"alla grande|consigliata|consigliato|sei un grande|bravo|brava)\b",
                   re.I)
GENTILE = re.compile(r"\b(gentile|gentilissimo|gentilissima|molto gentile)\b", re.I)
CONFERMA = re.compile(r"\b(ecco|eccola|eccolo|eccomi|arrivata|arrivato|"
                      r"ricevuta|ricevuto)\b", re.I)
SALUTO = re.compile(r"\b(ciao|salve|buongiorno|buonasera|buon pomeriggio|buondì|"
                    r"hey|ehi|ola)\b", re.I)
RICHIESTA = re.compile(r"\b(lista|liste|link|m3u|iptv|posso|vorrei|mi dai|mi mandi|"
                       r"mandi|serve|avrei|dammi|consegna|nuova)\b", re.I)
ALTRA = re.compile(r"\b(altra|altro|nuova|nuovo|ancora|seconda|riprovo|rifaccio)\b",
                   re.I)
NEGAZIONE = re.compile(r"\b(non funziona|non funzionano|non va|non vanno|non parte|"
                       r"non si vede|non si sente|non carica|non apre|non si apre|"
                       r"non gira|buona a niente|schifo|rotto|rotta|rotte|errore|"
                       r"errori|problema|problemi|scaduta|scaduto|scadute|bloccata|"
                       r"bloccato|si blocca|si impalla|schermo nero|buffer\w*|"
                       r"lenta|pessima|penosa|lista morta|liste morte)\b", re.I)
EMOJI_OK = re.compile("[🙏❤🔥👏💪😍🥰👍⭐✅]")
EMOJI_KO = re.compile("[😡🤬👎💩❌😤]")


def contiene_grazie(testo):
    """Esposta per handlers: dice se nella frase c'è un grazie anche quando
    l'esito è 'reclamo' (es. 'grazie ma non funziona')."""
    return bool(GRAZIE.search(testo or "") or CONFERMA.search(testo or ""))


def risposta_al_bot(msg, bot):
    rip = getattr(msg, "reply_to_message", None)
    if not rip:
        return False
    autore = getattr(rip, "from_user", None)
    return bool(autore and autore.id == bot.id)


async def classifica(msg, bot, testo, ha_attesa):
    """Restituisce ringraziamento, reclamo, saluto, richiesta o ambiguo.

    ha_attesa dice se l'utente ha una consegna col ringraziamento ancora
    aperto: senza quel dato "grazie" non significa niente.

    Ordine delle priorità, quando c'è un'attesa aperta:
    1. foto o file -> ringraziamento (è lo screenshot)
    2. negazione o emoji negativa -> reclamo (vince su tutto)
    3. "grazie"/"eccola"/emoji positiva senza richiesta di un'altra lista
       -> ringraziamento
    4. richiesta di lista -> richiesta
    5. complimento o "gentile" -> ringraziamento
    6. saluto -> saluto

    Nota sul caso misto: "grazie ma non funziona" -> reclamo, ma
    contiene_grazie() torna True. Handlers deve registrare comunque il
    ringraziamento per non far scattare la punizione.
    """

    t = (testo or "").strip()

    if getattr(msg, "photo", None) or getattr(msg, "document", None):
        return "ringraziamento" if ha_attesa else "richiesta"

    if not t:
        return "ambiguo"

    grazie = bool(GRAZIE.search(t))
    bonta = bool(BONTA.search(t))
    gentile = bool(GENTILE.search(t))
    conferma = bool(CONFERMA.search(t))
    saluto = bool(SALUTO.search(t))
    richiesta = bool(RICHIESTA.search(t))
    altra = bool(ALTRA.search(t))
    negazione = bool(NEGAZIONE.search(t))
    eok = bool(EMOJI_OK.search(t))
    eko = bool(EMOJI_KO.search(t))

    if ha_attesa:
        if negazione or (eko and not eok):
            return "reclamo"
        if (grazie or conferma) and not (altra and richiesta):
            return "ringraziamento"
        if eok and not richiesta:
            return "ringraziamento"
        if richiesta:
            return "richiesta"
        if bonta or gentile:
            return "ringraziamento"
        if saluto:
            return "saluto"
        return "ambiguo"

    if eko and not eok:
        return "reclamo"
    if negazione and not (grazie or bonta):
        return "richiesta"
    if richiesta:
        return "richiesta"
    if grazie or conferma or eok:
        return "ringraziamento"
    if bonta or gentile:
        return "ringraziamento"
    if saluto and not risposta_al_bot(msg, bot):
        return "saluto"
    return "ambiguo"

```

## utils.py

```
import re
import time

from aiogram.filters import BaseFilter
from aiogram.types import Message
from aiogram.types import InlineKeyboardMarkup as K, InlineKeyboardButton as B

import classificatore
import db

ANON_ID = 1087968824

_TOKEN_TTL = 600
_TOKENS = {}


def new_token(chat_id):
    import secrets
    adesso = time.time()
    for t, (_cid, exp) in list(_TOKENS.items()):
        if exp <= adesso:
            _TOKENS.pop(t, None)
    t = secrets.token_urlsafe(9)
    _TOKENS[t] = (chat_id, adesso + _TOKEN_TTL)
    return t


def pop_token(t):
    item = _TOKENS.pop(t, None)
    if not item:
        return None
    chat_id, exp = item
    return chat_id if exp > time.time() else None


def _event_parts(event):
    msg = event if isinstance(event, Message) else getattr(event, "message", None)
    user = getattr(event, "from_user", None)
    sc = getattr(msg, "sender_chat", None) if msg else None
    chat = getattr(msg, "chat", None) if msg else None
    return user, sc, chat


async def anon_is_admin(chat_id) -> bool:
    try:
        uid = await db.get_anon_verified(chat_id)
        if not uid:
            return False
        return await db.is_admin(uid)
    except Exception as e:
        print(f"anon_is_admin: {type(e).__name__}: {e}")
        return False


class IsAdmin(BaseFilter):
    async def __call__(self, event) -> bool:
        try:
            user, sc, chat = _event_parts(event)
            if not user:
                return False
            if user.id == ANON_ID:
                if not sc:
                    return False
                return await anon_is_admin(sc.id)
            return await db.is_admin(user.id, user.username)
        except Exception as e:
            print(f"IsAdmin: {type(e).__name__}: {e}")
            return False


class AnonUnverified(BaseFilter):
    async def __call__(self, event) -> bool:
        try:
            user, sc, chat = _event_parts(event)
            if not user or user.id != ANON_ID or not sc:
                return False
            gid = await db.get_group_id()
            if gid and sc.id != gid:
                return False
            return not await anon_is_admin(sc.id)
        except Exception:
            return False


async def is_admin_event(event) -> bool:
    return await IsAdmin()(event)


async def is_admin_cb(cb) -> bool:
    try:
        if cb.from_user.id == ANON_ID:
            if not cb.message:
                return False
            return await anon_is_admin(cb.message.chat.id)
        return await db.is_admin(cb.from_user.id, cb.from_user.username)
    except Exception as e:
        print(f"is_admin_cb: {type(e).__name__}: {e}")
        return False


class Trigger(BaseFilter):
    """Il bot è chiamato: tag esplicito, risposta a un suo messaggio, o chat
    privata. Guarda sia entities sia caption_entities, e non esplode su
    inoltri da canale o admin anonimi."""

    async def __call__(self, message: Message, bot) -> bool:
        if message.chat.type == "private":
            return True

        rip = getattr(message, "reply_to_message", None)
        autore = getattr(rip, "from_user", None) if rip else None
        if autore is not None and autore.id == bot.id:
            return True

        testo = message.text or message.caption or ""
        ent = list(getattr(message, "entities", None) or [])
        ent += list(getattr(message, "caption_entities", None) or [])
        if not ent or not testo:
            return False

        try:
            mio = (await bot.me()).username.lower()
        except Exception:
            return False

        for e in ent:
            if e.type != "mention":
                continue
            frag = testo[e.offset:e.offset + e.length].lstrip("@").lower()
            if frag == mio:
                return True
        return False


class NotCommand(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        t = message.text or message.caption or ""
        return not t.startswith("/")


class Ringrazia(BaseFilter):
    """Messaggio di ringraziamento vero. Le precondizioni sono le stesse di
    prima, ma la decisione finale la prende il classificatore: così un
    "ciao @bot mi dai una lista" non viene scambiato per un grazie.

    Usa ultima_non_ringraziata, non pending_thanks: così vale anche il grazie
    arrivato dopo la scadenza, che pending_thanks scarterebbe."""

    async def __call__(self, message: Message, bot) -> bool:
        try:
            if message.chat.type not in ("group", "supergroup"):
                return False
            user = message.from_user
            if not user or user.is_bot:
                return False
            gid = await db.get_group_id()
            if not gid or message.chat.id != gid:
                return False
            if await db.is_admin(user.id, user.username):
                return False
            if not await db.ultima_non_ringraziata(user.id):
                return False
            testo = message.text or message.caption or ""
            return await classificatore.classifica(message, bot, testo, True) == "ringraziamento"
        except Exception as e:
            print(f"Ringrazia: {type(e).__name__}: {e}")
            return False


def _nav(back):
    return [[B(text="⬅️ Indietro", callback_data=back)],
            [B(text="🏠 Menu", callback_data="a:menu")]]


def nav(back):
    return K(inline_keyboard=_nav(back))


def user_kb(days=None):
    return K(inline_keyboard=[[B(text="Ricevi una lista", callback_data="u:get")]])


async def admin_menu():
    enabled = await db.get_int("enabled")
    return K(inline_keyboard=[
        [B(text="🎬 Ricevi una lista", callback_data="u:get")],
        [B(text="➕ Aggiungi lista", callback_data="a:add")],
        [B(text="📋 Liste libere", callback_data="a:free"), B(text="📤 Assegnazioni", callback_data="a:hist")],
        [B(text="👤 Cerca utente", callback_data="a:users"), B(text="↩️ Revoca", callback_data="a:revoca")],
        [B(text="📇 Elenco utenti", callback_data="lu:0"), B(text="🛡 Elenco admin", callback_data="a:alladmins")],
        [B(text="🚫 Utenti bannati", callback_data="lp:0")],
        [B(text="🖐 Ringraziamenti manuali", callback_data="a:man")],
        [B(text="➕ Aggiungi admin", callback_data="a:admin_add"), B(text="🗑 Rimuovi admin", callback_data="a:admin_del")],
        [B(text="🔁 Reset attesa", callback_data="a:reset"), B(text="⏳ Cooldown", callback_data="s:cool")],
        [B(text="⚙️ Impostazioni", callback_data="a:set"), B(text="📊 Statistiche", callback_data="a:stats")],
        [B(text="📦 Esporta", callback_data="a:exp"), B(text="📄 Log attività", callback_data="a:log")],
        [B(text="📖 Comandi", callback_data="a:comandi"), B(text="♻️ Ricarica bot", callback_data="a:reload")],
        [B(text="🔐 Riverifica admin", callback_data="a:verify"), B(text="🩺 Stato", callback_data="a:stato")],
        [B(text=("⚡ Bot ATTIVO — tocca per spegnere" if enabled
                 else "⛔ Bot SPENTO — tocca per accendere"),
           callback_data="a:toggle")],
    ])


def free_kinds():
    return K(inline_keyboard=[
        [B(text="🔗 Solo M3U", callback_data="a:freem3u")],
        [B(text="🌐 Solo Xtream", callback_data="a:freextream")],
        [B(text="📡 Solo Stalker", callback_data="a:freestalker")],
        [B(text="📚 Tutte", callback_data="a:freeall")],
        [B(text="⬅️ Indietro", callback_data="a:menu")],
        [B(text="🏠 Menu", callback_data="a:menu")],
    ])


def kinds():
    return K(inline_keyboard=[
        [B(text="🔗 Link M3U", callback_data="a:k:m3u")],
        [B(text="🌐 Xtream Codes", callback_data="a:k:xtream")],
        [B(text="📡 Stalker Portal", callback_data="a:k:stalker")],
        [B(text="📷 Aggiungi foto/txt", callback_data="a:k:bulk")],
        [B(text="⬅️ Indietro", callback_data="a:menu")],
        [B(text="🏠 Menu", callback_data="a:menu")],
    ])


def confirm(cid, back="a:add"):
    return K(inline_keyboard=[
        [B(text="🧪 TESTA E SALVA", callback_data=f"a:ok:{cid}")],
        [B(text="⬅️ Indietro", callback_data=back)],
        [B(text="🏠 Menu", callback_data="a:menu")],
        [B(text="❌ Annulla", callback_data="a:cancel")],
    ])


def doppione(cid, back="a:add"):
    return K(inline_keyboard=[
        [B(text="✅ AGGIUNGI COMUNQUE", callback_data=f"a:ok:{cid}")],
        [B(text="⬅️ Indietro", callback_data=back)],
        [B(text="🏠 Menu", callback_data="a:menu")],
        [B(text="❌ Annulla", callback_data="a:cancel")],
    ])


def force(cid, back="a:add"):
    return K(inline_keyboard=[
        [B(text="✅ INSERISCI UGUALMENTE", callback_data=f"a:force:{cid}")],
        [B(text="⬅️ Indietro", callback_data=back)],
        [B(text="🏠 Menu", callback_data="a:menu")],
        [B(text="❌ Annulla", callback_data="a:cancel")],
    ])


def multiplo(cid, back="a:add"):
    return K(inline_keyboard=[
        [B(text="✅ CONFERMA", callback_data=f"a:mok:{cid}")],
        [B(text="🔁 RICOMINCIA", callback_data=f"a:mredo:{cid}")],
        [B(text="⬅️ Indietro", callback_data=back)],
        [B(text="🏠 Menu", callback_data="a:menu")],
        [B(text="❌ Annulla", callback_data="a:cancel")],
    ])


def back():
    return K(inline_keyboard=[[B(text="⬅️ Indietro", callback_data="a:menu")],
                              [B(text="🏠 Menu", callback_data="a:menu")]])


def settings_kb(cooldown, proof, enabled, gonly, group_id, fascia):
    gid = group_id if group_id and group_id != "0" else "non impostato"
    return K(inline_keyboard=[
        [B(text=f"⏳ Attesa: {cooldown} giorni", callback_data="s:cool")],
        [B(text=f"👥 Gruppo: {gid}", callback_data="s:group")],
        [B(text="🔗 Link d'invito", callback_data="s:link")],
        [B(text=f"🖼 Foto di prova: {'ON' if proof else 'OFF'}", callback_data="s:proof")],
        [B(text=f"🚦 Filtro gruppo: {'ON' if gonly else 'OFF'}", callback_data="s:gonly")],
        [B(text=("⚡ Bot: ATTIVO" if enabled else "⛔ Bot: SPENTO"), callback_data="s:toggle")],
        [B(text=f"🌙 {fascia}", callback_data="a:orario")],
        [B(text="✏️ Frasi per l'utente", callback_data="a:frasi")],
        [B(text="⚖️ Punizione mancato ringraziamento", callback_data="a:pun")],
        [B(text="🤡 Barzellette sul tag", callback_data="a:joke")],
        [B(text="⬅️ Indietro", callback_data="a:menu")],
        [B(text="🏠 Menu", callback_data="a:menu")],
    ])


def user_row(uid, banned):
    return [B(text=("✅ Sblocca" if banned else "🚫 Banna"),
              callback_data=f"u:{'unban' if banned else 'ban'}:{uid}")]


def chat_url(uid, username=None):
    n = re.sub(r"[-9A-Za-z_]", "", username or "")[:32]
    if n:
        return f"https://t.me/{n}"
    return f"tg://user?id={uid}"


def open_row(uid, username=None):
    return B(text="💬 Apri chat", url=chat_url(uid, username))


async def member_ok(bot, uid):
    if await db.get_int("group_only") == 0:
        return True
    gid = await db.get_group_id()
    if gid == 0:
        print("member_ok: group_id non impostato, filtro gruppo ignorato")
        return True
    m = None
    for _ in range(2):
        try:
            m = await bot.get_chat_member(gid, uid)
            break
        except Exception as e:
            print(f"member_ok: {type(e).__name__}: {e}")
    if m is None:
        return True
    if m.status in ("creator", "administrator", "member"):
        return True
    return bool(m.status == "restricted" and getattr(m, "is_member", False))


async def not_member_text():
    txt = await db.get_setting("not_member")
    link = (await db.get_setting("group_link") or "").strip()
    out = txt.replace("{link}", link).strip()
    if link and link not in txt:
        out += f"\n\n{link}"
    return out


async def join_kb():
    link = (await db.get_setting("group_link") or "").strip()
    if not link:
        return None
    return K(inline_keyboard=[[B(text="Entra nel gruppo", url=link)]])

```

## services.py

```
import asyncio
import io
import json
import os
import random
import re
import shutil
import subprocess
import uuid

import aiohttp
import pytesseract
from PIL import Image, ImageOps, ImageStat

import config

MAC = re.compile(r"\b(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}\b")
URL = re.compile(r"https?://[^\s<>\"']+")
HOST = re.compile(r"\b((?:[a-z0-9](?:[a-z0-9\-]*[a-z0-9])?\.)+[a-z]{2,})(?::(\d{2,5}))?\b", re.I)
KV_U = re.compile(r"(?:username|user|login|utente|usr)\s*[:=]\s*([^\s&,;\"']+)", re.I)
KV_P = re.compile(r"(?:password|pass|pwd|senha|clave)\s*[:=]\s*([^\s&,;\"']+)", re.I)
PAIR = re.compile(r"^\s*([A-Za-z0-9._\-]{2,40})\s*[:/|]\s*([^\s]{2,40})\s*$", re.M)
CLEAN = re.compile(r"^(?:user(?:name)?|login|pass(?:word)?|pwd|utente)\s*[:=]\s*", re.I)
M3U_EXT = re.compile(r"\.m3u8?(?:$|[?#])", re.I)

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
HEAD = {"User-Agent": UA, "Accept": "*/*"}

TEST_BUDGET = int(os.environ.get("TEST_BUDGET", "75") or 75)
MAX_PIXEL = 24_000_000

_BINS_OK = False
_LINGUE = None


def _LANCZOS():
    return getattr(getattr(Image, "Resampling", Image), "LANCZOS")


def _ensure_bins():
    """Solo controllo: nessuna installazione a runtime (blocca l'event loop
    e in un container non-root fallisce comunque)."""
    global _BINS_OK
    if _BINS_OK:
        return
    _BINS_OK = True
    manca = [p for p in ("tesseract", "ffmpeg") if not shutil.which(p)]
    if not manca:
        return
    print("mancano:", manca)
    if os.environ.get("AUTO_INSTALL", "").strip() in ("1", "true", "yes"):
        pacchetti = [{"tesseract": "tesseract-ocr", "ffmpeg": "ffmpeg"}[p] for p in manca]
        try:
            subprocess.run(["apt-get", "update", "-qq"], timeout=180)
            subprocess.run(["apt-get", "install", "-y", "-qq", *pacchetti,
                            "tesseract-ocr-ita", "tesseract-ocr-eng"], timeout=420)
        except Exception as e:
            print("installazione fallita:", e)
    print("ffmpeg:", shutil.which("ffmpeg"), "tesseract:", shutil.which("tesseract"))


def _lingue():
    global _LINGUE
    if _LINGUE is not None:
        return _LINGUE
    try:
        disp = set(pytesseract.get_languages(config=""))
    except Exception:
        disp = set()
    if "ita" in disp and "eng" in disp:
        _LINGUE = "ita+eng"
    elif "ita" in disp:
        _LINGUE = "ita"
    else:
        _LINGUE = "eng"
    return _LINGUE


def ocr_bytes(data):
    _ensure_bins()
    img = Image.open(io.BytesIO(data)).convert("L")
    w, h = img.size
    if w < 2200:
        k = min(3, max(2, 2200 // max(w, 1)))
        if w * k * h * k <= MAX_PIXEL:
            img = img.resize((w * k, h * k), _LANCZOS())
    if ImageStat.Stat(img).mean[0] < 110:
        img = ImageOps.invert(img)
    img = ImageOps.autocontrast(img)
    lingua = _lingue()
    migliore = ""
    for psm in ("4", "6", "11"):
        try:
            out = pytesseract.image_to_string(img, lang=lingua,
                                              config=f"--oem 3 --psm {psm}")
        except Exception:
            try:
                out = pytesseract.image_to_string(img, lang="eng",
                                                  config=f"--oem 3 --psm {psm}")
            except Exception:
                continue
        if out.count("http") > migliore.count("http"):
            migliore = out
        elif not migliore.strip() and out.strip():
            migliore = out
    return migliore


def _base(url):
    m = re.match(r"(https?://)([^/\s]+)", url)
    if not m:
        return url
    scheme, netloc = m.group(1), m.group(2)
    if "@" in netloc:
        u, h = netloc.split("@", 1)
        return scheme + u + h
    return scheme + netloc


def _xtream(host, user, pwd):
    port = host.group(2)
    server = f"http://{host.group(1)}" + (f":{port}" if port else ":8080")
    return {"kind": "xtream", "label": host.group(1),
            "payload": {"server": server, "username": user, "password": pwd}}


def detect(text):
    if not text:
        return None
    text = text.strip()
    mac = MAC.search(text)
    host = HOST.search(text)

    if mac and host:
        port = host.group(2)
        portal = f"http://{host.group(1)}" + (f":{port}" if port else "")
        return {"kind": "stalker", "label": host.group(1),
                "payload": {"portal": portal, "mac": mac.group(0).upper()}}

    url = URL.search(text)
    if url:
        u = url.group(0).rstrip(".,;)")
        low = u.lower()
        qu = re.search(r"[?&]username=([^&\s]+)", u)
        qp = re.search(r"[?&]password=([^&\s]+)", u)
        if qu and qp and ("type=m3u" in low or M3U_EXT.search(low) or "output=" in low):
            return {"kind": "m3u", "label": _base(u), "payload": {"url": u}}
        if qu and qp:
            return {"kind": "xtream", "label": _base(u),
                    "payload": {"server": _base(u), "username": qu.group(1),
                                "password": qp.group(1)}}
        if "/c/" in low or "portal.php" in low or "stalker" in low:
            if not mac:
                return None
            return {"kind": "stalker", "label": _base(u),
                    "payload": {"portal": _base(u), "mac": mac.group(0).upper()}}
        if M3U_EXT.search(low) or "get.php" in low or "type=m3u" in low:
            return {"kind": "m3u", "label": _base(u), "payload": {"url": u}}

    if host:
        ku, kp = KV_U.search(text), KV_P.search(text)
        if ku and kp:
            return _xtream(host, ku.group(1), kp.group(1))
        lines = [CLEAN.sub("", l).strip() for l in text.splitlines()]
        lines = [l for l in lines if l]
        if len(lines) == 2 and all(" " not in l for l in lines):
            return _xtream(host, lines[0], lines[1])
        m = PAIR.search(text)
        if m:
            return _xtream(host, m.group(1), m.group(2))
    return None


def preview(item):
    p = item["payload"]
    if item["kind"] == "xtream":
        return (f"Tipo: Xtream Codes\nServer: <code>{p['server']}</code>\n"
                f"Utente: <code>{p['username']}</code>\nPassword: <code>{p['password']}</code>")
    if item["kind"] == "stalker":
        return (f"Tipo: Stalker Portal\nPortal: <code>{p['portal']}</code>\n"
                f"MAC: <code>{p['mac']}</code>")
    return f"Tipo: M3U\nURL: <code>{p['url']}</code>"


# ---------- confronto doppioni ----------
def _host_norm(valore):
    s = (valore or "").strip().lower()
    s = re.sub(r"^[a-z]+://", "", s)
    s = s.split("/")[0]
    if "@" in s:
        s = s.split("@", 1)[1]
    s = s.split(":")[0]
    return s.strip(".")


def _url_norm(u):
    s = (u or "").strip().lower()
    s = re.sub(r"^[a-z]+://", "", s).rstrip("/")
    host, _, resto = s.partition("/")
    host = host.split(":")[0]
    if "@" in host:
        host = host.split("@", 1)[1]
    utente = password = ""
    for parte in re.split(r"[?&]", resto):
        if parte.startswith("username="):
            utente = parte.split("=", 1)[1]
        elif parte.startswith("password="):
            password = parte.split("=", 1)[1]
    return f"{host}|{resto.split('?')[0]}|{utente}|{password}"


def chiavi_lista(kind, p):
    out = set()
    if kind == "xtream":
        h = _host_norm(p.get("server"))
        u = (p.get("username") or "").strip().lower()
        w = (p.get("password") or "").strip().lower()
        if h and u:
            out.add(f"xt|{h}|{u}")
        if u and w:
            out.add(f"xp|{u}|{w}")
    elif kind == "stalker":
        h = _host_norm(p.get("portal"))
        m = (p.get("mac") or "").replace("-", ":").upper()
        if h and m:
            out.add(f"sp|{h}|{m}")
        elif m:
            out.add(f"sm|{m}")
    else:
        u = _url_norm(p.get("url"))
        if u.strip("|"):
            out.add("m3u|" + u)
    return out


class Result:
    def __init__(self, ok, note="", frame=None, info=""):
        self.ok, self.note, self.frame, self.info = ok, note, frame, info


def _out():
    return config.MEDIA_DIR / f"{uuid.uuid4().hex}.jpg"


async def grab_frame(url, timeout=20):
    out = _out()
    cmd = [config.FFMPEG, "-y", "-loglevel", "error", "-user_agent", UA,
           "-rw_timeout", "10000000", "-probesize", "500000",
           "-analyzeduration", "1200000",
           "-i", url, "-frames:v", "1", "-vf", "scale=720:-2", "-q:v", "3", str(out)]
    proc = None
    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE)
        try:
            await asyncio.wait_for(proc.communicate(), timeout=timeout)
        except asyncio.TimeoutError:
            raise
    except FileNotFoundError:
        return None
    except (asyncio.TimeoutError, asyncio.CancelledError) as e:
        if proc is not None:
            try:
                proc.kill()
                await asyncio.shield(proc.wait())
            except Exception:
                pass
        out.unlink(missing_ok=True)
        if isinstance(e, asyncio.CancelledError):
            raise
        return None
    except Exception:
        if proc is not None:
            try:
                proc.kill()
            except Exception:
                pass
        out.unlink(missing_ok=True)
        return None
    if out.exists() and out.stat().st_size > 4000:
        return out
    out.unlink(missing_ok=True)
    return None


async def _primo_frame(urls, blocchi=3):
    for i in range(0, len(urls), blocchi):
        gruppo = urls[i:i + blocchi]
        esiti = await asyncio.gather(*(grab_frame(u) for u in gruppo),
                                     return_exceptions=True)
        buoni = [f for f in esiti if f and not isinstance(f, Exception)]
        if buoni:
            for f in buoni[1:]:
                f.unlink(missing_ok=True)
            return buoni[0]
    return None


def _mescola(urls, quanti):
    if not urls:
        return []
    c = list(urls)
    random.shuffle(c)
    return c[:quanti]


async def _get(session, url, headers=None, timeout=20):
    h = {**HEAD, **(headers or {})}
    async with session.get(url, headers=h, ssl=False, allow_redirects=True,
                           timeout=aiohttp.ClientTimeout(total=timeout)) as r:
        return r.status, await r.text(errors="ignore")


def _canali_m3u(corpo):
    urls = []
    for riga in corpo.splitlines():
        riga = riga.strip()
        if riga.startswith(("http://", "https://")):
            urls.append(riga)
    return urls


async def _test_m3u(session, p):
    try:
        st, body = await _get(session, p["url"], timeout=25)
    except Exception as e:
        return Result(False, f"connessione: {type(e).__name__}")
    if st >= 400:
        return Result(False, f"HTTP {st}")
    urls = _canali_m3u(body)
    if not urls:
        return Result(False, "playlist vuota o non valida")
    f = await _primo_frame(_mescola(urls, 9))
    if f:
        return Result(True, "ok", f, f"{len(urls)} canali")
    return Result(False, "nessuno stream riproducibile")


def _pwd_varianti(pwd):
    v = [pwd]
    for a, b in (("0", "o"), ("o", "0"), ("1", "l"), ("l", "1")):
        x = pwd.replace(a, b)
        if x != pwd and x not in v:
            v.append(x)
    for x in list(v):
        if x.endswith(".") and (x[:-1] + "0") not in v:
            v.append(x[:-1] + "0")
        if x.endswith("0") and (x[:-1] + ".") not in v:
            v.append(x[:-1] + ".")
    return v[:4]


async def _api_xtream(session, srv, user, pwd, azione=None):
    q = f"username={user}&password={pwd}"
    if azione:
        q += f"&action={azione}"
    return await _get(session, f"{srv}/player_api.php?{q}", timeout=20)


async def _test_xtream(session, p):
    ultimo = "host non raggiungibile"
    buono = None
    for srv in [p["server"], *(p.get("alts") or [])]:
        for pwd in _pwd_varianti(p["password"]):
            try:
                st, body = await _api_xtream(session, srv, p["username"], pwd)
            except Exception as e:
                ultimo = f"{type(e).__name__} su {srv}"
                continue
            if st >= 400:
                ultimo = f"HTTP {st} su {srv}"
                continue
            try:
                j = json.loads(body)
            except Exception:
                ultimo = f"risposta non valida da {srv}"
                continue
            ui = j.get("user_info") or {}
            if ui.get("auth") in (0, False):
                ultimo = "credenziali rifiutate"
                continue
            if str(ui.get("status", "")).lower() not in ("active", "1", "true"):
                ultimo = f"stato {ui.get('status')}"
                continue
            buono = (srv, pwd, ui)
            break
        if buono:
            break
    if not buono:
        return Result(False, ultimo)

    base, p["password"], ui = buono
    info = f"scadenza {ui.get('exp_date') or '-'}"

    ids = []
    try:
        st, body = await _api_xtream(session, base, p["username"], p["password"],
                                     "get_live_streams")
        for c in json.loads(body) or []:
            sid = c.get("stream_id") or c.get("id")
            if sid:
                ids.append(sid)
    except Exception:
        ids = []

    urls = []
    for sid in _mescola(ids, 6):
        for ext in ("m3u8", "ts"):
            urls.append(f"{base}/live/{p['username']}/{p['password']}/{sid}.{ext}")
    if urls:
        f = await _primo_frame(urls)
        if f:
            return Result(True, "ok", f, info)

    try:
        st, corpo = await _get(
            session, f"{base}/get.php?username={p['username']}&password={p['password']}"
                     f"&type=m3u_plus&output=m3u8", timeout=30)
    except Exception as e:
        return Result(False, f"connessione: {type(e).__name__}", info=info)
    if st < 400:
        f = await _primo_frame(_mescola(_canali_m3u(corpo), 9))
        if f:
            return Result(True, "ok", f, info)
    return Result(False, "nessun canale riproducibile", info=info)


async def _test_stalker(session, p):
    if not p.get("mac"):
        return Result(False, "MAC mancante")
    base = p["portal"].rstrip("/")
    ck = {"Cookie": f"mac={p['mac']}; stb_lang=en; timezone=Europe/Rome"}
    try:
        st, body = await _get(
            session,
            f"{base}/server/load.php?type=stb&action=handshake&token=&JsHttpRequest=1-xml",
            ck)
    except Exception as e:
        return Result(False, f"connessione: {type(e).__name__}")
    try:
        tok = (json.loads(body).get("js") or {}).get("token")
    except Exception:
        tok = None
    if not tok:
        return Result(False, "handshake fallito")
    ck["Authorization"] = f"Bearer {tok}"
    try:
        st, body = await _get(
            session,
            f"{base}/server/load.php?type=itv&action=get_all_channels&JsHttpRequest=1-xml",
            ck, 30)
    except Exception as e:
        return Result(False, f"connessione: {type(e).__name__}")
    try:
        chans = (json.loads(body).get("js") or {}).get("data") or []
    except Exception:
        chans = []
    if not chans:
        return Result(False, "nessun canale nell'elenco")
    urls = [f"{base}/play/live.php?mac={p['mac']}&stream={c.get('id')}&extension=m3u8"
            for c in _mescola(chans, 6)]
    f = await _primo_frame(urls)
    if f:
        return Result(True, "ok", f, f"{len(chans)} canali")
    return Result(False, "nessun canale riproducibile")


async def test_list(kind, payload):
    try:
        _ensure_bins()
    except Exception:
        pass
    try:
        conn = aiohttp.TCPConnector(force_close=True, limit=8)
        async with aiohttp.ClientSession(connector=conn) as s:
            if kind == "xtream":
                coro = _test_xtream(s, payload)
            elif kind == "stalker":
                coro = _test_stalker(s, payload)
            else:
                coro = _test_m3u(s, payload)
            return await asyncio.wait_for(coro, timeout=TEST_BUDGET)
    except asyncio.TimeoutError:
        return Result(False, f"tempo scaduto ({TEST_BUDGET}s)")
    except Exception as e:
        return Result(False, f"errore: {type(e).__name__}")


GETPHP = re.compile(r"https?://[^\s<>\"']*?/get\.php\?[^\s<>\"']*?username=([^&\s]+)"
                    r"[^\s<>\"']*?password=([^&\s]+)", re.I)


def _host_voto(text, host):
    parti = host.split(".")
    if len(parti) < 2:
        return host
    dominio = ".".join(parti[-2:])
    conta = {}
    pat = r"(?<![a-z0-9.\-@/])[a-z0-9][a-z0-9.\-]*\." + re.escape(dominio)
    for m in re.finditer(pat, text, re.I):
        h = m.group(0).lower().rstrip(".")
        conta[h] = conta.get(h, 0) + 1
    if not conta:
        return host
    return max(conta, key=conta.get)


def detect_many(text):
    if not text:
        return []
    items, seen = [], set()

    def add(it):
        p = it["payload"]
        key = "|".join([it["kind"], str(p.get("server", "")), str(p.get("url", "")),
                        str(p.get("portal", "")), str(p.get("username", "")),
                        str(p.get("password", "")), str(p.get("mac", ""))])
        if key in seen:
            return
        seen.add(key)
        items.append(it)

    for m in GETPHP.finditer(text):
        raw = m.group(0)
        user = m.group(1).rstrip(".,;:)]'\"")
        pwd = m.group(2).rstrip(".,;:)]'\"")
        alts = []
        net = re.match(r"(https?://)([^/\s]+)", raw)
        if net:
            scheme, netloc = net.group(1), net.group(2)
            if ":" in netloc:
                host, port = netloc.rpartition(":")[0], netloc.rpartition(":")[2]
            else:
                host, port = netloc, ""
            host = _host_voto(text, host.rsplit("@", 1)[-1])
            server = f"{scheme}{host}" + (f":{port}" if port else "")
            if "@" in netloc:
                alts.append(f"{scheme}{netloc.split('@', 1)[1]}")
        else:
            server = _base(raw)
        add({"kind": "xtream", "label": f"{server} · {user}",
             "payload": {"server": server, "username": user,
                         "password": pwd, "alts": alts}})

    for m in URL.finditer(text):
        u = m.group(0).rstrip(".,;)")
        low = u.lower()
        if "get.php" in low:
            continue
        if M3U_EXT.search(low):
            add({"kind": "m3u", "label": _base(u), "payload": {"url": u}})
        elif "/c/" in low or "portal.php" in low:
            it = {"kind": "stalker", "label": _base(u),
                  "payload": {"portal": _base(u), "mac": ""}}
            it["_pos"] = m.start()
            add(it)

    mac_pos = [(m.start(), m.group(0).upper()) for m in MAC.finditer(text)]
    usati = set()
    for it in items:
        if it["kind"] != "stalker" or it["payload"].get("mac"):
            it.pop("_pos", None)
            continue
        pos = it.pop("_pos", None)
        if pos is None:
            continue
        candidati = [(abs(pos - mp), i, mm) for i, (mp, mm) in enumerate(mac_pos)
                     if i not in usati]
        if candidati:
            _, i, mm = min(candidati)
            usati.add(i)
            it["payload"]["mac"] = mm

    senza_mac = [i for i in items if i["kind"] == "stalker" and not i["payload"]["mac"]]
    if senza_mac:
        print(f"detect_many: {len(senza_mac)} portali scartati, MAC non trovato")
    return [i for i in items if i["kind"] != "stalker" or i["payload"]["mac"]]

```

## requirements.txt

```
aiogram==3.13.1
asyncpg==0.29.0
aiohttp==3.10.5
aiohttp-socks==0.9.0
pillow
pytesseract
tzdata

```

## Dockerfile

```
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    MEDIA_DIR=/tmp/media \
    TZ=Europe/Rome

RUN apt-get update && apt-get install -y --no-install-recommends \
        ffmpeg ca-certificates curl tesseract-ocr tesseract-ocr-eng tzdata \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN mkdir -p /tmp/media

CMD ["python", "bot.py"]

```