# Data Card: Credit Card Fraud Detection

## 1. Manba
Kaggle: "Credit Card Fraud Detection", muallif: Machine Learning Group - ULB (mlg-ulb).
Fayl: creditcard.csv. Yuklab olingan sana: 2026-11-01.
SHA-256: 76274b691b16a6c49d3f159c883398e03ccd6d1ee12d9d8ee38f4b4b98551a89

## 2. Litsenziya
Kaggle sahifasida: Database: Open Database License; Contents: Database Contents License.

## 3. Yig'ish usuli
Yevropa karta egalarining 2013-yil sentabr oyidagi 2 kunlik tranzaksiyalari.
Ma'lumot anonimlashtirilgan: V1-V28 ustunlari PCA natijasi. Faqat Time (soniya)
va Amount (summa) asl holida. Class: 0 - oddiy, 1 - firibgarlik.

## 4. Hajmi va tarkibi
- Dastlab: 284 807 qator, 31 ustun, 492 ta firibgarlik (0,172 %).
- 1081 ta takroriy qator olib tashlandi.
- Tozalangandan keyin: 283 726 qator, 473 ta firibgarlik (0,167 %).
- Bo'lish (stratifikatsiyalangan, random_state=42):
  train 198 608 (331), val 42 559 (71), test 42 559 (71).

## 5. Ma'lum kamchiliklar
- Kuchli nomutanosiblik: firibgarlik 0,17 %.
- Faqat 2 kunlik ma'lumot: mavsumiylik va uzoq muddatli o'zgarishlar yo'q.
- V1-V28 xususiyatlarini izohlab bo'lmaydi (PCA).
- Ma'lumot 2013-yilga oid, firibgarlik usullari o'zgargan bo'lishi mumkin.

## 6. Himoyalangan atributlar
Asl ma'lumotda mijoz yoshi guruhi va hudud ustunlari YO'Q (V1-V28 anonim PCA
xususiyatlari). Adolatlilik tahlili uchun ikkita SUN'IY atribut yaratilgan (seed=42):

- yosh: "<25" / ">=25"; kichik summali tranzaksiyalarda "<25" ulushi yuqoriroq
  qilib yaratilgan;
- hudud: "Toshkent" / "Viloyat"; summadan mustaqil, tasodifiy.

Atributlar modelga xususiyat sifatida berilmaydi, faqat guruhlar bo'yicha
baholash uchun saqlanadi. Natijalar haqiqiy mijozlarga ko'chirilmaydi, maqsad
usulni namoyish qilish. Tafsilotlar: docs/fairness_report.md (1-2-bo'limlar).

## 7. Foydalanish chegaralari
Faqat o'quv maqsadida. Haqiqiy bank qarorlari uchun yaroqsiz.
