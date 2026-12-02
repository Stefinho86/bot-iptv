# orario.py — parte 1/3

```
"""Fascia oraria di silenzio.

Nella finestra impostata il bot non scrive nel gruppo, perché lì i messaggi
vengono cancellati dal bot di sicurezza. I ringraziamenti però vengono letti e
registrati lo stesso: la conferma parte in privato.
"""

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


async def impostazioni():
    acceso = await db.get_int("silenzio_on") == 1
    da = normalizza(await db.get_setting("silenzio_da")) or "00:00"
    a = normalizza(await db.get_setting("silenzio_a")) or "07:00"
    return acceso, da, a

```
