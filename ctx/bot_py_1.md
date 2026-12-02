# bot.py — parte 1/3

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
```
