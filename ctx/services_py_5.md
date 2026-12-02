# services.py — parte 5/10

```

def _out():
    return config.MEDIA_DIR / f"{uuid.uuid4().hex}.jpg"


async def grab_frame(url, timeout=20):
    out = _out()
    cmd = [config.FFMPEG, "-y", "-loglevel", "error", "-user_agent", UA,
           "-rw_timeout", "10000000", "-probesize", "500000",
           "-analyzeduration", "1200000",
           "-i", url, "-frames:v", "1", "-vf", "scale=720:-2", "-q:v", "3", str(out)]
    proc = None
    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE)
        try:
            await asyncio.wait_for(proc.communicate(), timeout=timeout)
        except asyncio.TimeoutError:
            raise
    except FileNotFoundError:
        return None
    except (asyncio.TimeoutError, asyncio.CancelledError) as e:
        if proc is not None:
            try:
                proc.kill()
                await asyncio.shield(proc.wait())
            except Exception:
                pass
        out.unlink(missing_ok=True)
        if isinstance(e, asyncio.CancelledError):
            raise
        return None
    except Exception:
        if proc is not None:
            try:
                proc.kill()
            except Exception:
                pass
        out.unlink(missing_ok=True)
        return None
    if out.exists() and out.stat().st_size > 4000:
        return out
    out.unlink(missing_ok=True)
    return None


async def _primo_frame(urls, blocchi=3):
    for i in range(0, len(urls), blocchi):
        gruppo = urls[i:i + blocchi]
        esiti = await asyncio.gather(*(grab_frame(u) for u in gruppo),
                                     return_exceptions=True)
        buoni = [f for f in esiti if f and not isinstance(f, Exception)]
        if buoni:
            for f in buoni[1:]:
                f.unlink(missing_ok=True)
            return buoni[0]
    return None


def _mescola(urls, quanti):
```
