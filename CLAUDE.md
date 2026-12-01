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
- Olimpiada faqat admin "BOSHLASH" bosganda hamma uchun bir vaqtda boshlanadi; davomiylik tugagach avtomatik yopiladi.
  Kutayotgan o'quvchi sahifasi har 5 soniyada holatni tekshirib, o'zi yangilanadi.
- Savollar sonini savol tuzuvchi belgilaydi; har savolda 4 variant (A–D); ballni `ball_belgilash` huquqi bor admin belgilaydi
- Bir nechta admin: asosiy admin (superuser) boshqalarga huquq beradi. Tayyor guruhlar:
  "Savol tuzuvchi", "Ball belgilovchi", "Olimpiada boshqaruvchi", "Natijalarni ko'ruvchi"
- Javoblar har bosishda serverga saqlanadi; vaqt tugasa forma avtomatik yuboriladi

## Keyinroq qilinadi
- Qatnashish uchun to'lov (foydalanuvchi oxirida qilamiz dedi)

## Kod tuzilishi
- `config/` — sozlamalar, URL'lar; `core/` — modellar (User, Olympiad, Question, Attempt, Answer), views, admin, shablonlar
- Testlar: `.venv\Scripts\python.exe manage.py test core`
- Lokal server: `.venv\Scripts\python.exe manage.py runserver` → http://localhost:8000
- Lokal admin login/paroli `lokal_admin.txt` da (git'ga kirmaydi)

## Holat / keyingi qadamlar
1. [x] Loyiha yozildi, lokalda tekshirildi
2. [ ] GitHub'ga push (birinchi push'da foydalanuvchi brauzerda GitHub'ga ruxsat beradi)
3. [ ] Neon bazasini yaratish, ulanish manzilini olish
4. [ ] Render'da Blueprint orqali deploy (GitHub'ni Render'ga ulash kerak)
