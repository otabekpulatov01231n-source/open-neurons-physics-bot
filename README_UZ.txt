OPEN NEURONS — MASALA YECHUVCHI TELEGRAM BOT

1. Kompyuterga Python 3.11 yoki yangiroq versiyasini o‘rnating.
2. Telegramda @BotFather ga kiring, /newbot yuboring va bot nomi/username yarating.
3. BotFather bergan tokenni .env fayliga TELEGRAM_BOT_TOKEN= qatoridan keyin yozing.
4. OpenAI platformasidan API kalit oling va .env fayliga OPENAI_API_KEY= qatoridan keyin yozing.
5. .env.example faylidan nusxa olib, nusxasini .env deb nomlang. Kalitlarni hech kimga yubormang.
6. Terminalda loyiha papkasiga kirib quyidagilarni bajaring:

   python -m venv .venv
   Windows: .venv\Scripts\activate
   macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   python bot.py

7. Telegramda yangi botingizni ochib /start yuboring.

Eslatma:
- Bot matn va rasm orqali fizika/matematika masalalarini qabul qiladi.
- OpenAI API ishlatilishi uchun API hisobida mablag‘/billing sozlangan bo‘lishi mumkin.
- Bot kompyuter yoki server ishlab turgan paytda ishlaydi. Doimiy ishlashi uchun VPS yoki boshqa hostingga joylash kerak.
- Telegram tokeni va OpenAI API kalitini chatga yoki ommaviy joyga yubormang.
