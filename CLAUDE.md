# Olimpiada platformasi ("Bilimdon")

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

## Keyinroq qilinadi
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
