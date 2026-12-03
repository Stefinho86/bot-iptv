# orario.py — hhmm

```
def hhmm(minuti):
    minuti %= 1440
    return f"{minuti // 60:02d}:{minuti % 60:02d}"


```
