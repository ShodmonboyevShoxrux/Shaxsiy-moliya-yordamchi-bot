import warnings
warnings.filterwarnings("ignore", category=UserWarning)

import os
from asyncio import run
import re
import joblib

from pymysql import IntegrityError

from aiogram import Bot, Dispatcher
from aiogram.filters.command import CommandStart
from aiogram.types import Message,  KeyboardButton
from aiogram.utils.keyboard import  ReplyKeyboardBuilder
from environs import Env


from db import db


env = Env()
env.read_env()

TOKEN = env.str("TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()

model = joblib.load(os.path.join(os.path.dirname(__file__), "nlp_model.pkl"))
def extract_amount(text: str) -> int:
    numbers = re.findall(r'\d+', text.replace(" ", ""))
    if numbers:
        return int(numbers[0])
    return 0

def extract_category(text: str) -> str:
    clean_text = re.sub(r'\d+', '', text)
    for word in ['so\'m', 'som', 'ketdi', 'ishlatdim', 'sarfladim', 'tushdi']:
        clean_text = clean_text.replace(word, "")
    category = clean_text.strip().capitalize()
    return category if category else "Boshqa"


@dp.message(CommandStart())
async def start(message: Message):
    user_name = message.from_user.full_name
    
    
    try:
        db.register_user(
            telegram_id=message.from_user.id,
            fullname=message.from_user.full_name,
        )
        await message.answer(text="Muvaffaqiyatli ro'yxatga olindingiz")
    except IntegrityError:
        pass

    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="📝 Kunlik Rejalar"))
    builder.add(KeyboardButton(text="📊 Mening hisobotlarim"))
    builder.add(KeyboardButton(text="❓ Yordam"))  
    
    builder.adjust(2, 1)
    
    await message.answer(
        text=(
            f"Assalomu aleykum Hurmatli {user_name}!\n\n"
            f"Shaxsiy yordamchi botga xush kelibsiz. 🚀\n"
            f"Sizga qulay bo'lishi uchun eng kerakli tugmalarni jamladik.\n\n"
            f"👇 Ishni boshlash uchun quyidagilardan birini tanlang:"
        ),
        reply_markup=builder.as_markup(resize_keyboard=True)
    )


@dp.message(lambda message: message.text == "📝 Kunlik Rejalar")
async def show_plans(message: Message):
    user_id = message.from_user.id
    tasks = db.get_user_tasks(user_id)

    if not tasks:
        text = "📝 **Sizning kunlik rejalaringiz ro'yxati bo'm-bo'sh!**\n\n💡 *Botga shunchaki rejangizni yozib yuboring (Masalan: 'Ertaga dars qilishim kerak'), NLP model uni avtomatik shu yerga qo'shadi!*"
    else:
        text = "📝 **Kunlik rejalaringiz:**\n\n"
        for index, t in enumerate(tasks, 1):
            status = "✅" if t['is_completed'] else "❌"
            text += f"{index}. {status} {t['task']}\n"
            
    await message.answer(text=text, parse_mode="Markdown")

@dp.message(lambda message: message.text == "📊 Mening hisobotlarim")
async def show_reports_handler(message: Message):
    user_id = message.from_user.id
    expenses = db.get_expenses_report(user_id) # SQL'dan bugungi moliya hisobotini o'qiymiz
    
    text = "📊 **Bugungi moliyaviy hisobotingiz:**\n"
    text += "───────────────────\n"
    
    total_sum = 0
    if not expenses:
        text += "🤷‍♂️ Bugun hali xarajat kiritmadingiz.\n\n💡 *Botga xabarni ixtiyoriy ko'rinishda yozing (Masalan: 'taksi 15000'), AI uni hisobotga qo'shadi!*"
    else:
        for exp in expenses:
            amount = int(exp['total'])
            total_sum += amount
            text += f"💰 **{exp['category']}:** {amount:,} so'm\n".replace(",", " ")
            
    text += "───────────────────\n"
    text += f"💰 **Jami xarajat:** {total_sum:,} so'm".replace(",", " ")
    
    await message.answer(text=text, parse_mode="Markdown")

@dp.message(lambda message : message.text == "❓ Yordam")
async def show_help_handler(message: Message):
    help_text = (
        "❓ **Botdan qanday foydalanamiz?**\n\n"
        "Siz tugmalarni bosib o'tirmasdan, botga oddiy matn yozishingiz mumkin:\n\n"
        "✍️ **Xarajat qo'shish uchun:**\n"
        "• *'ovqatga 30000 ketdi'*\n"
        "• *'taksi 12000 so'm'*\n\n"
        "📅 **Kunlik reja qo'shish uchun:**\n"
        "• *'Ertaga soat 9 da darsim bor'*\n"
        "• *'Kutubxonaga borish kerak'*\n\n"
        "NLP Model matningizni o'zi tahlil qilib, kerakli jadvallarga joylaydi!"
    )
    await message.answer(text=help_text, parse_mode="Markdown")


@dp.message()
async def handle_user_nlp_text(message: Message):
    user_id = message.from_user.id
    user_text = message.text

    prediction = model.predict([user_text])[0]
    amount = extract_amount(user_text)

    if prediction == "task" and amount > 0:               # ← QO'SHING
        prediction = "expense"

    if prediction == "expense":
        amount = extract_amount(user_text)
        category = extract_category(user_text)
        
        try:
            # db.py dagi tartib bo'yicha yuboramiz: user_id, amount, category
            db.add_expense(user_id=user_id, amount=amount, category=category)
            await message.answer(
                text=f"💰 **Xarajat aniqlandi va bazaga qo'shildi!**\n\n"
                     f"🗂 **Kategoriya:** {category}\n"
                     f"💵 **Miqdori:** {amount:,} so'm".replace(",", " "),
                parse_mode="Markdown"
            )
        except Exception as e:
            await message.answer(text="⚠️ Xarajatni saqlashda xatolik bo'ldi.")

    elif prediction == "task":
        try:
            db.add_task(user_id=user_id, task=user_text)
            await message.answer(
                text=f"📝 **Kunlik reja aniqlandi va ro'yxatga qo'shildi!**\n\n"
                     f"📌 **Vazifa:** {user_text}",
                parse_mode="Markdown"
            )
        except Exception as e:
            await message.answer(text="⚠️ Rejani saqlashda xatolik bo'ldi.")



async def main():
    db.create_user_table()
    db.plans_day_table()
    db.expenses_table()
    await dp.start_polling(bot)

if __name__ == "__main__":
    run(main())