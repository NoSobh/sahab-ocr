---
title: Sahab OCR
emoji: 📄
colorFrom: gray
colorTo: blue
sdk: docker
app_port: 7860
pinned: false
---

# Sahab OCR (training)

Tesseract OCR with Arabic and English, for the Module 3 agent lab. Fictional data only.

- `GET /` health check
- `POST /ocr` multipart form with `file` (PNG or JPG) and optional `lang` (default `ara+eng`).
  Returns `text`, `confidence` (0 to 100), `word_count`, `lang`.
- If the Space has a secret named `OCR_TOKEN`, send it in the `x-api-key` header.
