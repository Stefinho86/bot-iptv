# handlers.py — _pagine

```
def _pagine(tot, per=PER_PAGE):
    return max(1, (tot + per - 1) // per)

```
