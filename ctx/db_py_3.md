# db.py — parte 3/12

```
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
    _pool = await asyncpg.create_pool(
        config.DATABASE_URL, min_size=1, max_size=5, ssl=False, command_timeout=30)
    async with _pool.acquire() as c:
        await c.execute(SCHEMA)
        await c.execute(
            "ALTER TABLE assignments ADD COLUMN IF NOT EXISTS thanks_deadline TIMESTAMPTZ")
        await c.execute(
            "ALTER TABLE assignments ADD COLUMN IF NOT EXISTS thanked_at TIMESTAMPTZ")
        await c.execute("ALTER TABLE lists ADD COLUMN IF NOT EXISTS scadenza TIMESTAMPTZ")
        for k, v in DEFAULTS.items():
            await c.execute(
                "INSERT INTO settings(key,value) VALUES($1,$2) ON CONFLICT(key) DO NOTHING",
                k, v)
        await c.execute(
            "UPDATE lists SET scadenza = added_at + (s.v::int || ' days')::interval "
            "FROM (SELECT value v FROM settings WHERE key='lista_validita_giorni') s "
            "WHERE lists.scadenza IS NULL AND s.v::int > 0")
        versione = await c.fetchval("SELECT value FROM settings WHERE key='ph_ver'")
        if (versione or "") != PHRASE_VER:
            for k in FRASI_CHIAVI:
                await c.execute(
                    "UPDATE settings SET value=$2 WHERE key=$1 AND value=$3",
                    k, DEFAULTS[k], VECCHIE_FRASI[k])
```
