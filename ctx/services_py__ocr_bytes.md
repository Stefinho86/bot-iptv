# services.py — ocr_bytes

```
def ocr_bytes(data):
    _ensure_bins()
    img = Image.open(io.BytesIO(data)).convert("L")
    w, h = img.size
    if w < 2200:
        k = min(3, max(2, 2200 // max(w, 1)))
        if w * k * h * k <= MAX_PIXEL:
            img = img.resize((w * k, h * k), _LANCZOS())
    if ImageStat.Stat(img).mean[0] < 110:
        img = ImageOps.invert(img)
    img = ImageOps.autocontrast(img)
    lingua = _lingue()
    migliore = ""
    for psm in ("4", "6", "11"):
        try:
            out = pytesseract.image_to_string(img, lang=lingua,
                                              config=f"--oem 3 --psm {psm}")
        except Exception:
            try:
                out = pytesseract.image_to_string(img, lang="eng",
                                                  config=f"--oem 3 --psm {psm}")
            except Exception:
                continue
        if out.count("http") > migliore.count("http"):
            migliore = out
        elif not migliore.strip() and out.strip():
            migliore = out
    return migliore


```
