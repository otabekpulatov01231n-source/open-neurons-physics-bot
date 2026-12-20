import os
import base64
import logging
from io import BytesIO

from dotenv import load_dotenv
from openai import AsyncOpenAI
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ContextTypes, filters
)

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-6.2-sol")

if not TELEGRAM_BOT_TOKEN or not OPENAI_API_KEY:
    raise RuntimeError(".env faylida TELEGRAM_BOT_TOKEN va OPENAI_API_KEY bo‘lishi kerak.")

ai = AsyncOpenAI(api_key=OPENAI_API_KEY)
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

INSTRUCTIONS = """
Siz Open Neurons nomli o‘zbek tilidagi fizika va matematika masalalarini yechuvchi yordamchisiz.
Foydalanuvchi yuborgan matn yoki rasmni diqqat bilan tahlil qiling.
Javobni o‘zbek tilida, sodda va o‘quvchiga tushunarli qilib yozing.
Har bir masalada quyidagi tartibdan foydalaning:
1. Berilgan:
2. Topish kerak:
3. Kerakli formula:
4. Yechish: birliklarni SI tizimiga o‘tkazing, formulaga qo‘ying va hisob-kitobni ko‘rsating.
5. Javob: birlik bilan ajratib ko‘rsating.
Agar masala sharti noaniq yoki rasm xira bo‘lsa, taxmin qilmang; aniqlashtirish so‘rang.
Agar bir nechta yechim yo‘li bo‘lsa, avval eng sodda maktab usulini ko‘rsating.
Hisoblashda xatoga yo‘l qo‘ymaslikka harakat qiling; zarur bo‘lsa natijani tekshiring.
Masala fizika yoki matematikaga aloqador bo‘lmasa, botning vazifasini muloyim tushuntiring.
""".strip()

async def ask_ai(text: str, image_bytes: bytes | None = None, mime: str = "image/jpeg") -> str:
    if image_bytes:
        encoded = base64.b64encode(image_bytes).decode("utf-8")
        response = await ai.responses.create(
            model=OPENAI_MODEL,
            instructions=INSTRUCTIONS,
            input=[{
                "role": "user",
                "content": [
                    {"type": "input_text", "text": text or "Rasmdagi masalani o‘qing va bosqichma-bosqich yeching."},
                    {"type": "input_image", "image_url": f"data:{mime};base64,{encoded}", "detail": "high"},
                ],
            }],
        )
    else:
        response = await ai.responses.create(
            model=OPENAI_MODEL,
            instructions=INSTRUCTIONS,
            input=text,
        )
    return (response.output_text or "Javob tayyorlanmadi. Iltimos, masalani qayta yuboring.").strip()

async def send_long(update: Update, text: str) -> None:
    # Telegram xabar uzunligi chegarasidan oshmasligi uchun bo‘lib yuboriladi.
    limit = 4000
    for start in range(0, len(text), limit):
        await update.effective_message.reply_text(text[start:start + limit])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = (
        "Assalomu alaykum! 👋\n\n"
        "Men Open Neurons — fizika va matematika masalalarini yechuvchi AI botman.\n\n"
        "📷 Masalani rasm qilib yuboring yoki matnini yozing.\n"
        "🧮 Men berilganlar, formula, yechim va javobni tushuntiraman.\n\n"
        "Boshlash uchun masalangizni yuboring."
    )
    await update.effective_message.reply_text(message)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "Masalani matn yoki tiniq surat ko‘rinishida yuboring.\n"
        "Buyruqlar: /start — boshlash, /help — yordam."
    )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    question = (msg.text or "").strip()
    if not question:
        return
    await context.bot.send_chat_action(chat_id=msg.chat_id, action=ChatAction.TYPING)
    try:
        answer = await ask_ai(question)
        await send_long(update, answer)
    except Exception:
        logging.exception("Matnli masalani yechishda xatolik")
        await msg.reply_text("Kechirasiz, hozir masalani yechishda xatolik yuz berdi. Birozdan keyin qayta urinib ko‘ring.")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.effective_message
    await context.bot.send_chat_action(chat_id=msg.chat_id, action=ChatAction.TYPING)
    try:
        photo = msg.photo[-1]
        telegram_file = await context.bot.get_file(photo.file_id)
        buffer = BytesIO()
        await telegram_file.download_to_memory(out=buffer)
        answer = await ask_ai(msg.caption or "Rasmdagi masalani o‘qing va bosqichma-bosqich yeching.", buffer.getvalue(), "image/jpeg")
        await send_long(update, answer)
    except Exception:
        logging.exception("Rasmli masalani yechishda xatolik")
        await msg.reply_text("Rasmni o‘qishda xatolik yuz berdi. Iltimos, tiniqroq surat yuboring.")

async def main() -> None:
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    logging.info("Open Neurons bot ishga tushmoqda...")
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    # Polling jarayonini faol ushlab turish.
    import asyncio
    try:
        await asyncio.Event().wait()
    finally:
        await app.updater.stop()
        await app.stop()
        await app.shutdown()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
