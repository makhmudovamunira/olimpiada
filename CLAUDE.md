# Olimpiada platformasi ("Yosh bilimdonlar MEGM")

Boshlang'ich sinf (1–4) o'quvchilari uchun onlayn olimpiada platformasi.

## Asosiy ma'lumotlar
- GitHub repo: https://github.com/makhmudovamunira/olimpiada (public, `main` branch, remote `origin`)
- Hosting: Render (foydalanuvchi Google orqali kirgan). `render.yaml` + `build.sh` tayyor.
- Ma'lumotlar bazasi: Neon (bepul PostgreSQL) — `DATABASE_URL` Render'da beriladi. Lokalda SQLite.
- Texnologiya: Python 3.13 + Django 5.2, whitenoise, gunicorn. Node.js kerak emas.
- Muloqot tili: o'zbekcha

## Foydalanuvchi haqida
- Dasturlashni endi o'rganyapti — tushuntirishlar oddiy va qisqa bo'lsin
- Akkaunt, parol va tasdiqlash kodlarini o'zi kiritadi

## Talablar (2026-12-01 kelishilgan) — BAJARILGAN
- Asosiy sahifa, login, ro'yxatdan o'tish (ism, familiya, sinf, maktab, hudud, telefon)
- Demo test — login talab qiladi, istalgancha qayta ishlanadi (migratsiyada 6 savol bilan yaratiladi)
- (3-bosqichda o'zgardi, pastga qarang) Olimpiada ochilmagan bo'lsa, kutayotgan o'quvchi sahifasi har 5 soniyada
  holatni tekshirib, o'zi yangilanadi.
- Savollar sonini savol tuzuvchi belgilaydi; har savolda 4 variant (A–D); ballni `ball_belgilash` huquqi bor admin belgilaydi
- Bir nechta admin: asosiy admin (superuser) boshqalarga huquq beradi. Tayyor guruhlar:
  "Savol tuzuvchi", "Ball belgilovchi", "Olimpiada boshqaruvchi", "Natijalarni ko'ruvchi"
- Javoblar har bosishda serverga saqlanadi; vaqt tugasa forma avtomatik yuboriladi

## 2-bosqich (2026-12-01) — BAJARILGAN
- Kirishda "O'quvchimisiz / O'qituvchimisiz?" tanlovi → keyin kirish/ro'yxat. O'ng yuqorida "🔐 Admin" tugmasi.
  Noto'g'ri rol bo'limidan kirishga urinsa — xato beradi. Yangi adminni faqat bosh admin qo'shadi.
- O'quvchi o'qituvchini tanlab so'rov yuboradi (TeacherRequest); o'qituvchi qabul qilsa User.oqituvchi bog'lanadi.
- Maktab — oddiy matn maydoni, boshqa narsaga bog'lanmagan (foydalanuvchi talabi).
- Bo'limlar: Materiallar (Taqdimotlar, Ish varaqlari, Baholash mezonlari — A4 chop etishga tayyor, 🖨 tugma),
  Video darslar (5 yo'nalish, YouTube embed), Reyting (o'quvchi/maktab/o'qituvchi — faqat tugagan olimpiadalar),
  Shaxsiy kabinet (yutuqlar tarixi), Sertifikat/Diplom (1–3-o'rin → diplom; chop etish/PDF), To'lov sahifasi.
- Foydalanuvchi 1–2-bo'limlar kerak emas dedi.
- Fayllar havola orqali (Render bepul diskida yuklangan fayllar o'chib ketadi).

## 3-bosqich (2026-12-07) — BAJARILGAN
- Video darslar: "Olimpiadaga tayyorgarlik" yo'nalishi olib tashlandi; "Fanlar bo'yicha" ichida fan tanlanadi
  (`FANLAR`: matematika, tanqidiy fikrlash, mantiqiy matematika, ona tili, o'qish savodxonligi, tabiiy fan,
  informatika, sun'iy intellekt, tarbiya) — sahifada fan tablari.
- Telefonda menyu ☰ tugmasi bilan chapdan chiqadigan yon panel.
- Olimpiada endi "admin BOSHLASH" emas: `boshlanish` (ochilish) va `deadline`. Har o'quvchi o'zi boshlagan paytdan
  `davomiyligi` daqiqa ishlaydi, lekin deadline'dan oshmaydi; deadline'dan keyin qatnashib bo'lmaydi.
  Admin action'lari: "hozir OCHISH" / "hozir YOPISH".
- Olimpiada rasmi admin'da yuklanadi va bazada saqlanadi (BinaryField, 2 MB gacha) — Render'da o'chib ketmaydi.
- Admin'da har olimpiada uchun 📊 Statistika sahifasi (`view_attempt` huquqi kerak).
- (2026-12-10) Savolga ham rasm yuklanadi (bazada, `/savol/<pk>/rasm/`); olimpiada ochilmaguncha faqat adminlar ko'radi.
  "Matematika olimpiadasi (2-sinf)" migratsiya 0007/0009 orqali yaratilgan (javoblar Claude tomonidan yechilgan).

## 4-bosqich (2026-12-10) — qo'lda to'lov + Telegram bot
- `Olympiad.narx` (0 = bepul). Pullik olimpiadada o'quvchi kartaga o'tkazib chek yuklaydi (`Tolov` modeli,
  `/olimpiada/<pk>/tolov/`); tasdiqlanmaguncha test boshlanmaydi. Karta: `TOLOV_KARTA` (settings, env bilan o'zgaradi).
- Chek Telegram botga keladi (✅ Tasdiqlash / ❌ Rad etish tugmalari) — `core/telegram.py`, webhook `/telegram/webhook/`
  (maxfiy kalit SECRET_KEY+tokendan). Render env: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_ADMIN_CHAT_ID`.
  `build.sh` har deployda `manage.py telegram_ulash` bilan webhook'ni o'rnatadi. Botga /start → chat ID'ni aytadi.
- Admin'da "To'lovlar" bo'limi: chekni ko'rish, tasdiqlash/rad etish action'lari (bot ishlamasa ham shu yerdan).
- Lokal sinov o'quvchisi login/paroli ham `lokal_admin.txt` da.

## 5-bosqich (2026-12-17) — "Yosh bilimdonlar MEGM" monitoring testlari
- `Olympiad.monitoring` — olimpiada emas, bilimni tekshirish testi: tugashi bilan o'rin statistikasi (faqat shu testni
  yechganlar ichida) va ballga qarab sertifikat (A'lo 85%+, Yaxshi 65%+, Qoniqarli 45%+). Diplom yo'q, umumiy reytingga kirmaydi.
- 12 ta test: 2–4-sinf × matematika, ingliz tili (10 000), ona tili, tabiiy fan (7 000). 20 savol, 39 ball (7×1, 7×2, 6×3),
  deadline 2026-12-25 23:59. Savollar `core/monitoring_savollari.py`, migratsiya 0014 yaratadi.

- (2026-12-18) Hamma monitoring testlari 10 000 so'm. 1-sinf uchun 1-test (matematika, ingliz, tabiiy; ona tili yo'q).
  2-test hamma sinflar uchun (15 ta): 2026-12-26 00:00 ochiladi, 2026-12-31 23:59 yopiladi. Savollar `core/monitoring_savollari_2.py`,
  migratsiya 0016. Ro'yxatdan o'tishda maktab/viloyat yo'q; telefon majburiy.
- (2026-12-17) Chek yuborilgach oyna chiqadi («Birozdan keyin tekshiring»); test faqat admin tasdiqlagandan keyin ochiladi
  (foydalanuvchi qarori: AI chek tekshiruvi hozircha yo'q). Sertifikat/diplom yangi dizaynda (SVG, cqw o'lchamlar).

- (2026-12-21) Har fandan bepul demo test (5 ta: matematika, ona tili, ingliz, tabiiy, informatika; 10 savol, sinfsiz),
  `/demo/` ro'yxat sahifasi. Informatika 2-testi 1–4-sinflar uchun (26–31-dekabr, 10 000). Materiallar → Taqdimotlar:
  5 fan × 4 sinf slaydlar (1-yarim yil mavzulari), slayd ko'rish sahifasi (`slayd.html`, Material.slaydmi).
  Ma'lumotlar: `core/demo_va_informatika.py`, `core/slaydlar.py`, migratsiya 0017.
- (2026-12-21) Chek rad etilsa sahifada «Chekingiz noto'g'ri… 📞 +998 97 213 40 77» xabari; telefon `ALOQA_TELEFON` (env), footer'da ham.
- (2026-12-24) Rus tili 1–4-sinf, 2 tadan test (`core/rus_tili.py`) va informatika 1-testi (`core/informatika_1.py`), migratsiya 0018,
  10 000 so'mdan. 1-testlar 24–31-dekabr, rus tili 2-testi 26–31-dekabr. Bular `QOSHIMCHA` lug'atida (TESTLAR'da emas).
  Rus tili PDF'lari `savollar/` papkasida. Foydalanuvchi talabi: savollar takrorlanmasin.

- (2026-12-24) Render pullik tarifga o'tkaziladi ($7/oy, `0.5c-512mb`, uxlamaydi) — tarifni foydalanuvchi panelda tanlaydi,
  shuning uchun `render.yaml` da `plan` yozilmaydi. AI chek tekshiruvi kerak emas (foydalanuvchi qarori).

- (2026-12-24) Bosh sahifada o'quvchi faqat o'z sinfi (va sinfsiz) testlarini ko'radi, boshqa sinfniki havola bilan ham ochilmaydi.
  O'qituvchi, admin va mehmonga «Hammasi / 1–4-sinf» tugmalari (`?sinf=`), tartib: sinf → nomi. To'lov kartasi yangilandi (…7012).

- (2026-12-26) Monitoring testlari 100 ballik: har savol 5 ball (demo va oddiy olimpiadalarga tegmaydi), eski natijalar qayta hisoblangan;
  muddati o'tgan 1-testlar 28-dekabr 23:59 gacha uzaytirilgan (migratsiya 0020). Deadline'dan keyin har testda eng yuqori 3 xil ball →
  1/2/3-darajali diplom, kamida 60 ball (`DIPLOM_ENG_KAM_BALL`, `Attempt.diplom_darajasi`, bir xil ball — bir xil daraja), qolganlarga sertifikat. Diplom egasiga kabinetda
  `Bildirishnoma` + menyuda 🔔; `Olympiad.diplomlarni_elon_qilish()` sahifa ochilganda ishlaydi (cron yo'q). Sertifikat medalida
  logotip (`static/core/logo.webp`), ball matnda.

## 6-bosqich (2026-12-30) — «Testlar bazasi»
- `/testlar-bazasi/`: har sinfda 15 ta mavzuli test (`Paket`), har testda 6 fan × 20 savol (har fan alohida `Olympiad`, `paket` FK, 100 ball,
  muddatsiz). Bitta 15 000 so'mlik to'lov (`Tolov.paket`) testning hamma fanini ochadi. 6 ta fani to'liq bo'lmagan test «Tez orada» — sotilmaydi.
- Qayta ishlash cheksiz: 1-natija `Attempt.asosiy=True` (sertifikat, o'rin, statistika shundan), mashq — bitta `asosiy=False` yozuv.
  `Attempt.objects` faqat asosiylarni beradi, hammasi — `Attempt.hammasi`.
- Savollar `core/testlar_bazasi/tNN_sS.py` da (NN — test, S — sinf); fayl qo'shilsa deployda `manage.py testlar_bazasi` bazaga qo'shadi,
  borini o'zgartirmaydi. **Hozir faqat 1-test «Koinot sayohati» yozilgan; 2–15-testlar yozilishi kerak** (mavzular `__init__.py` da).
  Savollar mavzuga bog'langan bo'lsin, eskilarini takrorlamasin.
- Demo: har kirganda 50 talik fonddan tasodifiy 10 ta savol (`Olympiad.demo_fondi`, `Attempt.savol_idlar`), 100 ballik. Fond — demoning o'z savollari +
  muddati tugagan monitoring testlari (o'quvchining sinfi); ochiq pullik testlar savoli tushmaydi. Qo'shimcha: `core/demo_fondi.py`.

## Keyinroq qilinadi
- Parolni SMS orqali tiklash (foydalanuvchi so'radi; SMS provayder shartnomasi kerak, telefon hozir ixtiyoriy maydon)
- Click, Payme orqali avtomatik to'lov va elektron chek (YaTT/MChJ shartnomasi kerak)

## Kod tuzilishi
- `config/` — sozlamalar, URL'lar; `core/` — modellar (User, Olympiad, Question, Attempt, Answer), views, admin, shablonlar
- Testlar: `.venv\Scripts\python.exe manage.py test core`
- Lokal server: `.venv\Scripts\python.exe manage.py runserver` → http://localhost:8000
- Lokal admin login/paroli `lokal_admin.txt` da (git'ga kirmaydi)
- Render'da asosiy admin: `build.sh` har deployda `manage.py asosiy_admin` ni ishga tushiradi — DJANGO_SUPERUSER_USERNAME/PASSWORD
  bo'yicha yaratadi yoki parolini yangilaydi (parol unutilsa — Render Environment'da o'zgartirish kifoya)

## Holat / keyingi qadamlar
1. [x] Loyiha yozildi, lokalda tekshirildi
2. [x] GitHub'ga push — Git Credential Manager orqali avtorizatsiya qilingan
3. [x] Neon bazasi yaratilgan (DATABASE_URL Render'da)
4. [x] Render Blueprint deploy: https://olimpiada-x3j1.onrender.com — `main`ga push qilinsa avtomatik deploy
