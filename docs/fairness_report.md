# Adolatlilik (fairness) hisoboti: Credit Card Fraud Detection

## 1. Muhim cheklov
Asl ma'lumotda yosh va hudud ustunlari yo'q. Tahlil SUN'IY atributlar bilan bajarildi
(seed=42): "yosh" (<25 / >=25; kichik summali tranzaksiyalarda "<25" ulushi yuqoriroq
qilib yaratilgan) va "hudud" (Toshkent / Viloyat; summadan mustaqil, tasodifiy).
Natijalar haqiqiy mijozlarga ko'chirilmaydi, usulni namoyish qiladi.

## 2. Guruhlar (test to'plami)
| Atribut | Guruh | Tranzaksiya | Firibgarlik | Asosiy daraja |
| --- | --- | --- | --- | --- |
| Yosh | <25 | 14 772 | 24 | 0,162 % |
| Yosh | >=25 | 27 787 | 47 | 0,169 % |
| Hudud | Toshkent | 25 691 | 36 | 0,140 % |
| Hudud | Viloyat | 16 868 | 35 | 0,207 % |

## 3. Metrikalar (chegara 0,28, mitigatsiyasiz)
| Atribut | DPD | EOD | DI | Izoh |
| --- | --- | --- | --- | --- |
| Yosh | 0,0002 | 0,152 | 0,864 | TPR: 0,875 (<25) va 0,723 (>=25) |
| Hudud | 0,0007 | 0,050 | 0,636 | TPR 0,75 va 0,80, FPR teng (0,0002) |

## 4. Statistik ahamiyat
Fisher aniq testi: yosh bo'yicha TPR farqi p = 0,23, hudud bo'yicha p = 0,78.
Farqlar tasodifdan farq qilmaydi (p > 0,05); guruhlarda firibgarlik kam (24 va 47; 36 va 35).

## 5. Mitigatsiya (ThresholdOptimizer, equalized odds, yosh bo'yicha)
| Variant | Bloklandi | Precision | Recall | Zarar | Yosh EOD | Hudud DI |
| --- | --- | --- | --- | --- | --- | --- |
| Mitigatsiyasiz (chegara 0,28) | 63 | 0,873 | 0,775 | 3 291 | 0,152 | 0,636 |
| balanced_accuracy maqsadi | 4 056 | 0,016 | 0,930 | 20 675 | 0,106 | 0,982 |
| accuracy maqsadi | 56 | 0,911 | 0,718 | 3 584 | 0,174 | 0,657 |
Modelsiz zarar: 9 240,7. Zarar = o'tkazib yuborilgan firibgarlik summasi + 5 * noto'g'ri bloklashlar (5 - taxminiy qiymat).

## 6. Xulosa
- Mitigatsiya test'da adolatlilikni yaxshilamadi va xarajatni 9 % oshirdi (3 291 dan 3 584 gacha).
  balanced_accuracy variantida tizim ishlamaydigan bo'lib qoldi (4 056 ta bloklash).
- Shuning uchun ishlab chiqarishda mitigatsiyasiz model (chegara 0,28) qoldirildi.
- Hudud bo'yicha DI ning past chiqishi (0,636) model xatosi emas, guruhlar asosiy darajasi
  farqidan: TPR va FPR deyarli teng. Firibgarlik aniqlashda equalized odds mosroq mezon.
- Kichik namuna tufayli xulosalar ehtiyotkorlik bilan o'qilishi kerak.

## 7. Tushuntirish (SHAP)
Global muhimlik (o'rtacha |SHAP|, test): V4 0,671; V14 0,547; V12 0,341; V26 0,265;
V15 0,244; V11 0,228; log_amount 0,222; V19 0,220; V8 0,217; V16 0,203.
Bloklangan tranzaksiyalarning (ehtimol 0,994-0,999) lokal sabablari: har safar V14
(SHAP 5,96-6,52) asosiy omil, keyin V10 (2,5-3,1), V4 (2,6-3,3) yoki V12 (2,4-2,6).
Grafik: reports/shap_summary.png.
O'zimiz yaratgan log_amount (7-o'rin) va hour_sin (14-o'rin) eng muhim 15 ta ichida.
Cheklov: V1-V28 anonimlashtirilgan, shuning uchun "sabab"lar mijozga tushunarli matn bo'la olmaydi;
API javobida "reasons" maydoni xususiyat nomlarini beradi (masalan, V14, V10, V4).
