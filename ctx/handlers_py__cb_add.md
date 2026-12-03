# handlers.py — cb_add

```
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

```
