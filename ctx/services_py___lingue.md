# services.py — _lingue

```
def _lingue():
    global _LINGUE
    if _LINGUE is not None:
        return _LINGUE
    try:
        disp = set(pytesseract.get_languages(config=""))
    except Exception:
        disp = set()
    if "ita" in disp and "eng" in disp:
        _LINGUE = "ita+eng"
    elif "ita" in disp:
        _LINGUE = "ita"
    else:
        _LINGUE = "eng"
    return _LINGUE


```
