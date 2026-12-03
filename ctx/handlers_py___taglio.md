# handlers.py — _taglio

```
def _taglio(righe, page, per=PER_PAGE):
    pagine = _pagine(len(righe), per)
    page = max(0, min(int(page), pagine - 1))
    fetta = righe[page * per:(page + 1) * per]
    if not fetta and page > 0:
        page = 0
        fetta = righe[:per]
        pagine = _pagine(len(righe), per)
    return page, pagine, fetta

```
