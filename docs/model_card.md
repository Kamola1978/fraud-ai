# Model Card: fraud_detector 1.0.0

## 1. Umumiy ma'lumot

| Maydon | Qiymat |
|---|---|
| Nomi, versiya | fraud_detector, 1.0.0 (MLflow Registry, alias: production) |
| Turi | binar klassifikator (firibgarlik ehtimoli) |
| Algoritm | LightGBM, sklearn Pipeline ichida |
| Mas'ul | Alijonova Kamola Bobur qizi |
| Sana | 2026-12-07 |
| Fayllar | models/fraud_pipeline.joblib, threshold.json, model_info.json |

## 2. Maqsad va foydalanish chegaralari

Maqsad: bank kartasi tranzaksiyasi firibgar bo'lish ehtimolini baholash.
Qaror chegarasi (threshold) 0,28: ehtimol shundan yuqori bo'lsa, tranzaksiya
shubhali deb belgilanadi.

Foydalanish chegaralari:
- Faqat o'quv maqsadida. Haqiqiy bank qarorlari uchun yaroqsiz.
- Model qarorni yolg'iz qabul qilmaydi: shubhali tranzaksiya inson nazoratidan o'tishi kerak.
- Ma'lumot 2013-yil sentabrdagi ikki kunlik Yevropa kartalaridan olingan.
  Boshqa davr yoki mintaqa uchun natija kafolatlanmaydi.

## 3. O'quv ma'lumotlari

Manba: Kaggle "Credit Card Fraud Detection" (mlg-ulb/creditcardfraud).
Takrorlar olib tashlangandan keyin 283 726 qator, shundan 473 tasi firibgarlik.
Bo'lish (stratifikatsiyalangan, random_state=42):

| Qism | Qatorlar | Firibgarlik |
|---|---|---|
| train | 198 608 | 331 |
| val | 42 559 | 71 |
| test | 42 559 | 71 |

Batafsil: docs/data_card.md, docs/data_flow.md.

## 4. Model va xususiyatlar

Kirish: Time, V1-V28 (anonim PCA), Amount. Pipeline ichida 31 ta xususiyat hosil
bo'ladi: V1-V28, log_amount, hour_sin, hour_cos; hammasi StandardScaler bilan
o'lchanadi (faqat train'da o'rgatilgan).

Giperparametrlar (Optuna, 44 sinov, maqsad PR-AUC): n_estimators=344,
learning_rate=0,078, num_leaves=26, min_child_samples=146, reg_lambda=14,07,
colsample_bytree=0,768, subsample=0,816, scale_pos_weight=4,56.
Baseline: LogisticRegression (class_weight="balanced").

## 5. Baholash (test to'plami)

Threshold 0,28 val to'plamida zarar funksiyasi bo'yicha tanlangan (noto'g'ri
bloklash narxi 5 deb taxminiy qabul qilingan). Test faqat yakuniy baholashda ishlatilgan.

| Metrika | LightGBM | Baseline (LogReg) |
|---|---|---|
| PR-AUC | 0,817 | 0,681 |
| ROC-AUC | 0,980 | 0,961 |
| Recall @ FPR = 1 % | 0,873 | 0,873 |
| Brier | 0,0005 | 0,0230 |

Threshold 0,28 da (LightGBM): topilgan firibgarlik 55 / 71 (recall 0,775),
noto'g'ri bloklash 8 ta (precision 0,873, FPR 0,0002), o'tkazib yuborilgan 16 ta.
Test'da faqat 71 ta firibgarlik bor, shuning uchun 95 % ishonch oralig'i keng:
recall 0,665-0,856, precision 0,769-0,934 (Wilson usuli).

## 6. Adolatlilik (Ethical considerations)

Asl ma'lumotda yosh va hudud yo'q, shuning uchun tahlil sun'iy atributlar bilan
bajarilgan (docs/data_card.md, 6-bo'lim). Natijalar haqiqiy mijozlarga ko'chirilmaydi.

| Atribut | DPD | EOD | DI | Izoh |
|---|---|---|---|---|
| Yosh | 0,0002 | 0,152 | 0,864 | TPR 0,875 (<25) va 0,723 (>=25) |
| Hudud | 0,0007 | 0,050 | 0,636 | TPR 0,75 va 0,80, FPR teng |

Fisher testi: yosh bo'yicha TPR farqi p = 0,23, hudud bo'yicha p = 0,78. Farqlar
statistik ahamiyatli emas, lekin guruhlarda firibgarlik kam (24 va 47; 36 va 35).
Hudud bo'yicha DI ning past chiqishi (0,636) model xatosi emas: guruhlarning
asosiy darajasi farq qiladi (0,140 % va 0,207 %).

Mitigatsiya (ThresholdOptimizer, equalized odds) adolatlilikni yaxshilamadi va
zararni 9 % oshirdi (3 291 dan 3 584 gacha); balanced_accuracy variantida tizim
4 056 ta tranzaksiyani bloklab, ishlamay qoldi. Shuning uchun mitigatsiyasiz model
qoldirildi. Batafsil: docs/fairness_report.md.

## 7. Tushuntirish (SHAP)

Eng muhim xususiyatlar (o'rtacha |SHAP|, test): V4 0,671; V14 0,547; V12 0,341;
V26 0,265; V15 0,244. Hozircha V1-V28 anonim bo'lgani uchun "sabab"lar mijozga
tushunarli matn bo'la olmaydi; API javobidagi reasons maydoni xususiyat nomlarini
beradi. Grafik: reports/shap_summary.png.

## 8. Cheklovlar va xavflar

- Ma'lumot ikki kunlik, vaqt o'tishi bilan drift kutiladi (monitoring orqali kuzatiladi).
- V1-V28 anonim: xususiyatlarni biznes tilida izohlab bo'lmaydi.
- Noto'g'ri bloklash narxi taxminiy; haqiqiy narx bilan threshold qayta tanlanishi kerak.
- Sinov to'plami kichik (71 firibgarlik), natijalar ishonch oralig'i bilan o'qilishi kerak.
- Adolatlilik tahlili sun'iy atributlarga asoslangan.

## 9. Qayta baholash

Model drift aniqlanganda yoki har chorakda qayta baholanadi. Yangi versiya
adolatlilik va test shartlaridan o'tmasa, production'ga chiqarilmaydi.
