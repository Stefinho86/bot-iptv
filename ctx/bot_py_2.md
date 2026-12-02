# bot.py — parte 2/6

```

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
```
