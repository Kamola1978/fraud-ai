# Ma'lumot oqimi (data flow)

Hujjat arxitektura sxemasidagi 1-2-qatlamlarni (ma'lumotlar va xususiyatlar)
batafsil tushuntiradi.

## Umumiy oqim

    creditcard.csv -> ingest -> validate -> takrorlarni olib tashlash
        -> split -> data/processed/*.parquet -> xususiyatlar (Pipeline) -> model

Hammasi bitta buyruq bilan ishga tushadi: `python -m src.data.make_dataset`

## Bosqichlar

| Bosqich | Kod | Chiqish | Nazorat |
|---|---|---|---|
| ingest | src/data/ingest.py | DataFrame (284 807 x 31) | SHA-256 saqlangan hash bilan solishtiriladi |
| validate | src/data/validate.py | tekshirilgan DataFrame | 7 ta pandera qoidasi, buzilsa SchemaErrors |
| takrorlar | src/data/validate.py | 283 726 qator | 1 081 ta takror olib tashlanadi |
| split | src/data/split.py | train / val / test | stratify=Class, random_state=42 |
| xususiyatlar | src/features/build.py | 31 ta xususiyat | scaler faqat train bilan o'rgatiladi |

## Ma'lumot hajmi

| Qism | Ulush | Qatorlar | Firibgar |
|---|---|---|---|
| train | 70% | 198 608 | 331 |
| val | 15% | 42 559 | 71 |
| test | 15% | 42 559 | 71 |

## Sifat va xavfsizlik qoidalari

- Xom fayl o'zgarmas: hash mos kelmasa, pipeline to'xtaydi.
- Test to'plami faqat yakuniy baholashda ishlatiladi.
- Scaler faqat train bilan o'rgatiladi (data leakage oldi olinadi).
- Natija takrorlanadi: bir xil kirish va seed bir xil bo'linish beradi.
- Kod testlar bilan himoyalangan: `python -m pytest tests -q`.

## Cheklovlar

- V1-V28 ustunlari anonim (PCA), shuning uchun xususiyatlar izohlanmaydi.
- Ma'lumot ikki kunlik (Yevropa kartalari), real tizimda drift kutiladi.
- Adolatlilik tahlilida sintetik atributlar ishlatilgan (docs/fairness_report.md).
