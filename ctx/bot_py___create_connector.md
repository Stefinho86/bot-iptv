# bot.py — _create_connector

```
def _create_connector(self, *args, **kwargs):
    return make_connector(getattr(self, "_conn_proxy", None))


AiohttpSession.create_connector = _create_connector
AiohttpSession.proxy = property(
    lambda self: getattr(self, "_req_proxy", None),
    lambda self, v: setattr(self, "_req_proxy", v),
)


```
