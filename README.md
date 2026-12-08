# Kredit karta firibgarligini aniqlash: sun'iy intellektga asoslangan tizim

MIS2104 yakuniy loyihasi, 1-variant. Muallif: Alijonova Kamola Bobur qizi (TATU, 202-26 KIo').

Tizim kredit karta tranzaksiyasini real vaqtda baholaydi (tasdiqlash / bloklash), qaror sababini ko'rsatadi,
ish jarayonini kuzatadi (Prometheus, Grafana) va ma'lumotlar siljishini (drift) aniqlaydi.

## Natijalar (test to'plami)

| Ko'rsatkich | Qiymat |
|---|---|
| PR-AUC | 0.8166 |
| ROC-AUC | 0.9803 |
| Recall / Precision (chegara 0.28) | 0.775 / 0.873 |
| p95 kechikish (Locust, 100 foydalanuvchi) | 70 ms (mahalliy), 88 ms (Docker) |
| Testlar | 30 ta pytest, ruff toza |

## Tez ishga tushirish

```
docker compose -f docker/docker-compose.yml up -d --build
```

- API va Swagger: http://localhost:8000/docs (kalit: `X-API-Key: dev-key`)
- Prometheus: http://localhost:9090 | Grafana: http://localhost:3000 (admin/admin)
- Endpointlar: `POST /predict`, `POST /predict/batch`, `GET /health`, `GET /model/info`, `GET /metrics`

## Tekshirish

```
.venv\Scripts\python -m pytest -q
.venv\Scripts\python -m locust -f load/locustfile.py --headless -u 100 -r 20 -t 2m --host http://localhost:8000
.venv\Scripts\python -m src.monitoring.drift
.venv\Scripts\python -m src.monitoring.simulate_traffic
```

## Tuzilma

- `src/data`: yuklash, SHA-256, pandera tekshiruvi, bo'lish
- `src/models`: o'qitish, baholash, paketlash (MLflow Registry)
- `src/api`: FastAPI xizmati (xavfsizlik, tezlik limiti, metrikalar)
- `src/monitoring`: PSI/KS drift, Evidently hisoboti, trafik simulyatsiyasi
- `docker/`: Dockerfile, compose, Prometheus qoidalari, Grafana dashboard
- `docs/`: ma'lumot kartasi, model kartasi, adolatlilik, xavf reestri, qayta o'qitish siyosati, xavfsizlik
- `reports/`: yuk testi, drift hisobotlari, metrikalar

## Cheklovlar

- Ma'lumotlar anonimlashtirilgan (Kaggle creditcard.csv); yosh va hudud atributlari adolatlilik tahlili uchun sintetik.
- Docker Desktop'da p95 mahalliy ishga tushirishdan yuqori (CPU bo'lishiladi).
- Standart API kaliti `dev-key` faqat demo uchun; ishlab chiqarishda `FRAUD_API_KEY` o'zgartiriladi.
- Evidently pandas < 3 talab qiladi, shuning uchun alohida `.venv-evidently` muhitida ishlaydi.
