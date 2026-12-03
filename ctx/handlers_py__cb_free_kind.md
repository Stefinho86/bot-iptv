# handlers.py — cb_free_kind

```
@admin_router.callback_query(F.data.in_({"a:freem3u", "a:freextream",
async def cb_free_kind(cb: CallbackQuery):
    await cb.answer()
    kind = {"a:freem3u": "m3u", "a:freextream": "xtream",
            "a:freestalker": "stalker", "a:freeall": None}[cb.data]
    await _show_free(cb, kind, 0)

```
