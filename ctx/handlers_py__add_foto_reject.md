# handlers.py — add_foto_reject

```
@admin_router.message(StateFilter(Add.m3u, Add.x_server, Add.x_user, Add.x_pass,
async def add_foto_reject(msg: Message):
    await msg.answer("Qui accetto solo testo o copia-incolla.\n"
                     "Per una foto o un file usa /aggiungi e scegli «Aggiungi foto/txt».",
                     reply_markup=kb.nav("a:add"))

```
