# services.py — _mescola

```
def _mescola(urls, quanti):
    if not urls:
        return []
    c = list(urls)
    random.shuffle(c)
    return c[:quanti]


```
