# handlers.py — _edit

```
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

```
