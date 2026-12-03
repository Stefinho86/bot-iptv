# services.py — _base

```
def _base(url):
    m = re.match(r"(https?://)([^/\s]+)", url)
    if not m:
        return url
    scheme, netloc = m.group(1), m.group(2)
    if "@" in netloc:
        u, h = netloc.split("@", 1)
        return scheme + u + h
    return scheme + netloc


```
