# Fraud-AI: kredit karta firibgarligini aniqlash tizimi

"Sun'iy intellektga asoslangan kompyuter tizimi" fani bo'yicha yakuniy loyiha
(1-variant). Tranzaksiya firibgar bo'lish ehtimolini baholaydigan ML tizimi.

Ma'lumot: Kaggle "Credit Card Fraud Detection" (284 807 tranzaksiya, 0,17% firibgarlik).

## O'rnatish va ishga tushirish

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt

1. `creditcard.csv` ni Kaggle'dan yuklab, `data/raw/` ga qo'ying.
2. Ma'lumot qatlamini ishga tushiring (tekshirish, takrorlarni olib tashlash, bo'lish):

       dvc repro

   (`dvc repro` faqat kirish o'zgargan bo'lsa qayta ishlaydi; to'g'ridan-to'g'ri:
   `python -m src.data.make_dataset`)

3. Testlar: `python -m pytest tests -q`

## Papkalar tuzilishi

    data/raw         xom ma'lumot (DVC nazoratida, gitga kirmaydi)
    data/processed   train / val / test (parquet, dvc repro natijasi)
    data/reference   drift uchun etalon taqsimot (rejada)
    src/config.py    loyiha yo'llari
    src/data/        ingest (SHA-256), validate (pandera), split, make_dataset
    src/features/    xususiyatlar va Pipeline
    models/          o'qitilgan model va threshold
    notebooks/       EDA, baseline, adolatlilik, paketlash
    docs/            Data Card, adolatlilik hisoboti
    reports/         grafiklar (SHAP)
    tests/           pytest testlari
    dvc.yaml         ma'lumot pipeline'i (DVC)
    .github/         CI: ruff + pytest
    docker/          konteynerlash (rejada)
    src/api, src/models, src/monitoring   keyingi qatlamlar (rejada)

## Ma'lumot qatlami

`ingest` CSV ni o'qiydi va SHA-256 hash bilan yaxlitligini nazorat qiladi,
`validate` 7 ta qoidani tekshiradi, takrorlar olib tashlanadi, `split`
stratifikatsiyalangan 70/15/15 bo'lish qiladi (random_state=42).
Natija har safar bir xil: eski daftar natijalari bilan solishtirilgan.

## Holati

Tayyor: ma'lumot, xususiyatlar, model, baholash, adolatlilik, testlar.
Rejada: API (FastAPI), Docker, monitoring. CI fayli yozilgan, repo GitHub'ga yuklangach ishlaydi.
