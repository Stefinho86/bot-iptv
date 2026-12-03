# handlers.py — set_sil_da

```
@admin_router.message(SetTxt.sil_da)
async def set_sil_da(msg: Message, state: FSMContext):
    await _salva_orario(msg, state, "silenzio_da")

```
