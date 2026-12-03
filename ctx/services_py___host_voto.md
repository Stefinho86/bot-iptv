# services.py — _host_voto

```
def _host_voto(text, host):
    parti = host.split(".")
    if len(parti) < 2:
        return host
    dominio = ".".join(parti[-2:])
    conta = {}
    pat = r"(?<![a-z0-9.\-@/])[a-z0-9][a-z0-9.\-]*\." + re.escape(dominio)
    for m in re.finditer(pat, text, re.I):
        h = m.group(0).lower().rstrip(".")
        conta[h] = conta.get(h, 0) + 1
    if not conta:
        return host
    return max(conta, key=conta.get)


```
