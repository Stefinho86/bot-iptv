# bot.py — supervisor

```
async def supervisor():
    logging.basicConfig(level=logging.INFO)
    await start_health_once()
    while True:
        try:
            await run_once()
        except Exception as e:
            print(f"Crash: {type(e).__name__}: {e}")
            traceback.print_exc()
        print("Nuovo tentativo tra 10 secondi")
        await asyncio.sleep(10)


if __name__ == "__main__":
    asyncio.run(supervisor())
```
