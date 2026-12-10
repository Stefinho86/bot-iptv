"""Fascia oraria di silenzio.

Nella finestra impostata il bot non scrive nel gruppo, perché lì i messaggi
vengono cancellati dal bot di sicurezza. I ringraziamenti però vengono letti e
registrati lo stesso: la conferma parte in privato.
"""

import asyncio
import datetime as dt
import re
from zoneinfo import ZoneInfo

from aiogram.types import InlineKeyboardButton as B
from aiogram.types import InlineKeyboardMarkup as K

import db

ROMA = ZoneInfo("Europe/Rome")
ORA_RE = re.compile(r"^\s*(\d{1,2})(?:[:.,](\d{2}))?\s*$")

SCOPES = [
    ("sil_g_ringraziamenti", "Ringraziamenti nel gruppo"),
    ("sil_g_liste", "Liste richieste nel gruppo"),
    ("sil_g_barzellette", "Barzellette sul tag"),
    ("sil_g_conferme", "Conferme nel gruppo"),
    ("sil_p_libere", "Consegna liste in privato"),
    ("sil_p_liste", "Risposte alle richieste in privato"),
    ("sil_p_conferme", "Conferme in privato"),
    ("sil_n_avvisi", "Avvisi di ringraziamento mancante"),
    ("sil_n_punizioni", "Punizioni automatiche"),
]
CHIAVI = [k for k, _ in SCOPES]


def _minuti(testo):
    m = ORA_RE.match(testo or "")
    if not m:
        return None
    h = int(m.group(1))
    mi = int(m.group(2) or 0)
    if h > 23 or mi > 59:
        return None
    return h * 60 + mi


def hhmm(minuti):
    minuti %= 1440
    return f"{minuti // 60:02d}:{minuti % 60:02d}"


def normalizza(testo):
    m = _minuti(testo)
    return hhmm(m) if m is not None else None


def _valida(da, a):
    d, f = _minuti(da), _minuti(a)
    if d is None or f is None:
        return "Orario non valido, usa HH:MM."
    if d == f:
        return "Inizio e fine uguali: la fascia coprirebbe l'intera giornata."
    return ""


async def impostazioni():
    acceso = await db.get_int("silenzio_on") == 1
    da = normalizza(await db.get_setting("silenzio_da")) or "00:00"
    a = normalizza(await db.get_setting("silenzio_a")) or "07:00"
    return acceso, da, a


def _in_finestra(quando, da, a):
    d, f = _minuti(da), _minuti(a)
    if d is None or f is None:
        return False
    locale = quando.astimezone(ROMA)
    m = locale.hour * 60 + locale.minute
    if d == f:
        return True
    if d < f:
        return d <= m < f
    return m >= d or m < f


async def attiva(quando=None):
    acceso, da, a = await impostazioni()
    if not acceso:
        return False
    return _in_finestra(quando or dt.datetime.now(dt.timezone.utc), da, a)


async def in_finestra(momento=None):
    """True se adesso cade nella fascia attiva."""
    return await attiva(momento)


async def consenti(chiave):
    """True se l'azione è ammessa in questo momento."""
    if not await attiva():
        return True
    for nome in (chiave, f"sleep_{chiave}"):
        valore = await db.get_setting(nome)
        if valore not in (None, ""):
            return valore == "1"
    return True


async def silenzio():
    return await db.get_int("sil_totale") == 1


async def conferma_privato():
    if await silenzio():
        return False
    return await consenti("sil_p_conferme")


async def sospendi_punizioni():
    return await consenti("sil_n_punizioni")


async def attesa_riapertura():
    while await attiva():
        await asyncio.sleep(60)


def stato_breve(acceso, da, a):
    return f"ATTIVA {da}→{a}" if acceso else "SPENTA"


def _stato_esteso(acceso, da, a, adesso):
    if not acceso:
        return "⚪ Spenta — il bot risponde a qualsiasi ora."
    if _in_finestra(adesso, da, a):
        return f"🔴 IN CORSO ADESSO, fino alle {a}."
    return f"🟢 Impostata {da}–{a}, fuori orario."


async def kb():
    acceso, da, a = await impostazioni()
    adesso = dt.datetime.now(dt.timezone.utc)
    if not acceso:
        etichetta = "🔴 Fascia SPENTA — tocca per accendere"
    elif _in_finestra(adesso, da, a):
        etichetta = f"🔴 IN CORSO fino alle {a} — tocca per spegnere"
    else:
        etichetta = f"🟢 Fascia attiva {da}–{a} — tocca per spegnere"
    righe = [
        [B(text=etichetta, callback_data="o:toggle")],
        [B(text=f"🕐 Inizio: {da}", callback_data="o:da"),
         B(text=f"🕘 Fine: {a}", callback_data="o:a")],
    ]
    for chiave, etichetta_voce in SCOPES:
        si = await db.get_int(chiave) == 1
        righe.append([B(text=f"{'🟢' if si else '🔴'} {etichetta_voce}",
                        callback_data=f"o:f:{chiave}")])
    righe.append([B(text="⬅️ Indietro", callback_data="a:set")])
    righe.append([B(text="🏠 Menu", callback_data="a:menu")])
    return K(inline_keyboard=righe)


async def testo():
    acceso, da, a = await impostazioni()
    adesso = dt.datetime.now(dt.timezone.utc)
    ora = adesso.astimezone(ROMA).strftime("%H:%M")
    stato = _stato_esteso(acceso, da, a, adesso)
    righe = [
        "<b>🌙 Fascia silenzio</b>",
        "",
        f"{stato} Ora di Roma: <b>{ora}</b>.",
        "",
        "Dentro la finestra il bot non scrive nel gruppo, perché lì i messaggi",
        "vengono cancellati dal bot di sicurezza.",
    ]
    if await silenzio():
        righe += [
            "",
            "🔕 <b>SILENZIO TOTALE ATTIVO</b>: solo gli admin passano.",
            "Utenti senza liste né risposte, gli interruttori qui sotto",
            "restano salvati e tornano attivi quando lo togli.",
        ]
    righe += [
        "",
        "<b>Cosa resta sempre attivo</b>",
        "• i ringraziamenti vengono letti e registrati;",
        "• la conferma parte in privato;",
        "• chi chiede una lista riceve tutto in privato.",
        "",
        "Le voci qui sotto decidono cosa passa <b>durante</b> la fascia:",
        "🟢 ammesso · 🔴 bloccato.",
        "",
        f"Finestra: <code>{da}</code> → <code>{a}</code> (ora di Roma)",
    ]
    return "\n".join(righe)


async def salva(da, a):
    errore = _valida(da, a)
    if errore:
        return errore
    await db.set_setting("silenzio_da", da)
    await db.set_setting("silenzio_a", a)
    return ""
