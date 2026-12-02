"""Minimal OCR service for the Module 3 lab: Tesseract (Arabic + English) behind one HTTP endpoint.

POST /ocr  (multipart form, field "file": a PNG or JPG; optional "lang", default "ara+eng", and "psm", default 4)
returns {"text", "confidence", "word_count", "lang"}; confidence is Tesseract's mean word
confidence, 0 to 100. If the OCR_TOKEN environment variable is set, requests must send it in
the "x-api-key" header.
"""
import io
import os

import pytesseract
from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from PIL import Image, ImageOps

app = FastAPI(title="Sahab OCR (training)")
TOKEN = os.environ.get("OCR_TOKEN")


@app.get("/")
def health():
    return {"status": "ok", "languages": pytesseract.get_languages(config="")}


@app.post("/ocr")
async def ocr(file: UploadFile = File(...), lang: str = Form("ara+eng"), psm: int = Form(4),
              x_api_key: str | None = Header(default=None)):
    if TOKEN and x_api_key != TOKEN:
        raise HTTPException(status_code=401, detail="Missing or wrong x-api-key")
    try:
        image = Image.open(io.BytesIO(await file.read()))
    except Exception:
        raise HTTPException(status_code=400, detail="File is not an image (send PNG or JPG)")
    image = ImageOps.exif_transpose(image).convert("L")

    config = f"--psm {psm}"  # 4 = one column of variable-size rows; keeps bill lines together
    data = pytesseract.image_to_data(image, lang=lang, config=config,
                                     output_type=pytesseract.Output.DICT)
    confidences = [float(c) for c, w in zip(data["conf"], data["text"])
                   if w.strip() and float(c) >= 0]
    text = pytesseract.image_to_string(image, lang=lang, config=config).strip()
    return {
        "text": text,
        "confidence": round(sum(confidences) / len(confidences), 1) if confidences else 0.0,
        "word_count": len(confidences),
        "lang": lang,
    }
