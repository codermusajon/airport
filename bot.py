import asyncio
import logging
import sys
from typing import Optional

import aiosqlite
from aiogram import Bot, Dispatcher, F, html, types
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
import re


BOT_TOKEN = "8486657574:AAF2Ojg65Ux6DHKO4LRW6DzP1QkIu0dYCy8"
DB_FILE = "airport.db"
SQL_FILE = "airport.sql"
Admins = [7538515586, 852988358,7311478557]

logging.basicConfig(level=logging.INFO, stream=sys.stdout)

dp = Dispatcher()
db: Optional[aiosqlite.Connection] = None


# ============================
# DATABASE FUNCTIONS
# ============================

async def db_connect():
    global db
    db = await aiosqlite.connect(DB_FILE)
    db.row_factory = aiosqlite.Row


async def db_fetch(query, params=(), one=False):
    async with db.execute(query, params) as cursor:
        return await cursor.fetchone() if one else await cursor.fetchall()


async def db_execute(query, params=()):
    await db.execute(query, params)
    await db.commit()


async def init_db():
    try:
        await db.execute("SELECT 1 FROM flights LIMIT 1")
    except:
        with open(DB_FILE, "r", encoding="utf-8") as f:
            sql = f.read()

        sql = sql.replace("SERIAL PRIMARY KEY", "INTEGER PRIMARY KEY AUTOINCREMENT")
        sql = re.sub(r"--.*", "", sql)

        statements = [s.strip() for s in sql.split(";") if s.strip()]

        for s in statements:
            try:
                await db.execute(s)
            except Exception as e:
                print("SQL ERROR:", e, s[:50])

        await db.commit()


# ============================
# START COMMAND
# ============================

@dp.message(CommandStart())
async def start_cmd(message: Message):
    user = message.from_user

    passenger = await db_fetch(
        "SELECT id FROM passengers WHERE id = ?", (user.id,), one=True
    )

    if not passenger:
        await db_execute(
            "INSERT INTO passengers(id, telegram_id, username, first_name, last_name) VALUES(?,?, ?, ?, ?)",
            (user.id, user.id, user.username, user.first_name, user.last_name)
        )

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✈️Mavjud chiptalar✈️", callback_data="view_flights")]
        ]
    )
    if user.id in Admins:
        kb.inline_keyboard.append(
            [InlineKeyboardButton(text="👩🏻‍💻Admin panel👩🏻‍💻", callback_data="Admin_panel")]
        )

    await message.answer(
        f"Assalomu alaykum, <b>{user.first_name}</b>!\nAviakompaniya botiga xush kelibsiz.",
        parse_mode=ParseMode.HTML,
        reply_markup=kb
    )

@dp.callback_query(F.data == "Admin_panel")
async def admin_panel(callback: CallbackQuery):
    if callback.from_user.id not in Admins:
        return await callback.answer("🚫 Faqat adminlar uchun!", show_alert=True)

    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="👥Foydalanuvchilar👥", callback_data="userss")],
            [InlineKeyboardButton(text="✈️Parvozlar✈️", callback_data="view_flights")],
            [InlineKeyboardButton(text="➕Parvoz qo'shish➕", callback_data="add_flight")],
            [InlineKeyboardButton(text="✏️Parvoz tahrirlash✏️", callback_data="edit_flight")],
            [InlineKeyboardButton(text="❌Parvozni o'chirish❌", callback_data="delete_flight")],
            [InlineKeyboardButton(text="🏠Asosiy menyu🏠", callback_data="back_home")]
        ]
    )

    await callback.message.edit_text(
        "👩🏻‍💻 <b>Admin paneliga xush kelibsiz!</b>",
        parse_mode=ParseMode.HTML,
        reply_markup=kb
    )
@dp.callback_query(F.data == "back_home")
async def back_home(callback: CallbackQuery):
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✈️Mavjud chiptalar✈️", callback_data="view_flights")]
        ]
    )
    if callback.from_user.id in Admins:
        kb.inline_keyboard.append(
            [InlineKeyboardButton(text="👩🏻‍💻Admin panel👩🏻‍💻", callback_data="Admin_panel")]
        )

    await callback.message.edit_text(
        f"Assalomu alaykum, <b>{callback.from_user.first_name}</b>!\nAviakompaniya botiga xush kelibsiz.",
        parse_mode=ParseMode.HTML,
        reply_markup=kb
    )

@dp.callback_query(F.data == "edit_flight")
async def edit_flight(callback: CallbackQuery):
    if callback.from_user.id not in Admins:
        return await callback.answer("🚫 Faqat adminlar uchun!", show_alert=True)

    await callback.message.edit_text("Parvoz tahrirlash uchun quyidagi ma'lumotlarni yuboring:\n\n"
    "Format: /editflight Parvoz ID Parvoz raqami Qayerdan Qayerga Qancha\n\n")
@dp.message(Command(commands=["editflight"]))
async def editflight_cmd(message: Message):
    if message.from_user.id not in Admins:
        return await message.answer("🚫 Faqat adminlar uchun!")

    try:
        _, flight_id, flight_number, origin, destination, price = message.text.split(maxsplit=5)
        flight_id = int(flight_id)
        price = int(price)
        await db_execute(
            "UPDATE flights SET flight_number=?, origin=?, destination=?, price=? WHERE id=?",
            (flight_number, origin, destination, price, flight_id)
        )
        await message.answer("✅ Parvoz muvaffaqiyatli tahrirlandi!")
    except ValueError:
        return await message.answer("❌ Noto'g'ri format! Iltimos quyidagi formatda yuboring:\n"
                                    "/editflight Parvoz ID Parvoz raqami Qayerdan Qayerga Qancha")
@dp.message(Command(commands=["deleteflight"]))
async def deleteflight_cmd(message: Message):
    if message.from_user.id not in Admins:
        return await message.answer("🚫 Faqat adminlar uchun!")

    try:
        _, flight_id = message.text.split(maxsplit=1)
        flight_id = int(flight_id)
        await db_execute(
            "DELETE FROM flights WHERE id=?",
            (flight_id,)
        )
        await message.answer("✅ Parvoz muvaffaqiyatli o'chirildi!")
    except ValueError:
        return await message.answer("❌ Noto'g'ri format! Iltimos quyidagi formatda yuboring:\n"
                                    "/deleteflight Parvoz ID")

@dp.callback_query(F.data == "delete_flight")
async def delete_flight(callback: CallbackQuery):
    if callback.from_user.id not in Admins:
        return await callback.answer("🚫 Faqat adminlar uchun!", show_alert=True)

    await callback.message.edit_text("Parvozni o'chirish uchun quyidagi ma'lumotlarni yuboring:\n\n"
    "Format: /deleteflight Parvoz ID\n\n")
@dp.message(Command(commands=["addflight"]))
async def addflight_cmd(message: Message):
    if message.from_user.id not in Admins:
        return await message.answer("🚫 Faqat adminlar uchun!")

    try:
        _, flight_number, origin, destination, day,time, price= message.text.split()
        print(_, flight_number, origin, destination,day,time, price)
        price = int(price)
        await db_execute(
            "INSERT INTO flights(flight_number, origin, destination, departure_time, price) VALUES(?, ?, ?, ?, ?)",
            (flight_number, origin, destination, day+" "+time,price)
        )
        await message.answer("✅ Parvoz muvaffaqiyatli qo'shildi!")
    except ValueError as e:
        print(f"ValueError in addflight: {e}")
        return await message.answer("❌ Noto'g'ri format! Iltimos quyidagi formatda yuboring:\n"
                                    "/addflight Parvoz raqami Qayerdan Qayerga Vaqti Qancha")
    except Exception as e:
        print(f"Error adding flight: {e}")
        await message.answer(f"❌ Xato yuz berdi: {str(e)}")

@dp.callback_query(F.data == "add_flight")
async def add_flight(callback: CallbackQuery):
    if callback.from_user.id not in Admins:
        return await callback.answer("🚫 Faqat adminlar uchun!", show_alert=True)

    await callback.message.edit_text("Parvoz qo'shish uchun quyidagi ma'lumotlarni yuboring:\n\n"
    "Format: /addflight Parvoz raqami Qayerdan Qayerga Vaqti Qancha\n\n")

@dp.callback_query(F.data == "userss")
async def view_users(callback: CallbackQuery):
    if callback.from_user.id not in Admins:
        return await callback.answer("🚫 Faqat adminlar uchun!", show_alert=True)

    users = await db_fetch(
        "SELECT * FROM passengers"
    )

    if not users:
        return await callback.message.edit_text("Hozircha foydalanuvchilar yo‘q.")

    kb = InlineKeyboardBuilder()
    text = "<b>Ro'yxatdagi foydalanuvchilar:</b>\n\n"

    for u in users:
        kb.button(text=f"{u['first_name']} {u['last_name']} (ID: {u['telegram_id']})",
                  callback_data=f"user_info_{u['telegram_id']}")

        text += (
            f"👤 <b>{u['first_name']} {u['last_name']}</b>\n"
            f"ID: {u['telegram_id']}\n"
        )
    kb.button(text='🔙Orqaga', callback_data='Admin_panel')

    kb.adjust(1)

    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=kb.as_markup())

@dp.callback_query(F.data == "view_flights")
async def view_flights(callback: CallbackQuery):
    flights = await db_fetch(
        "SELECT * FROM flights"
    )

    if not flights:
        return await callback.message.edit_text("Hozircha parvozlar yo‘q.")

    kb = InlineKeyboardBuilder()
    text = "<b>Mavjud parvozlar:</b>\n\n"

    for f in flights:
        kb.button(text=f"{f['origin']} → {f['destination']} ({str(f['price'])} so‘m)",
                  callback_data=f"book_{f['id']}")

        text += (
            f"✈️ <b>{f['flight_number']}</b>\n"
            f"{f['origin']} → {f['destination']}\n"
            f"🕒 {f['departure_time']}\n"
            f"💰 {str(f['price'])[:-2]} so‘m\n\n"
        )

    kb.adjust(1)

    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=kb.as_markup())


# ============================
# BOOK FLIGHT
# ============================

@dp.callback_query(F.data.startswith("book_"))
async def book_flight(callback: CallbackQuery):
    flight_id = int(callback.data.split("_")[1])
    user = callback.from_user

    # ensure passenger exists
    passenger = await db_fetch("SELECT id FROM passengers WHERE id = ?", (user.id,), one=True)
    if not passenger:
        await db_execute(
            "INSERT INTO passengers(id, username, first_name, last_name) VALUES(?, ?, ?, ?)",
            (user.id, user.username, user.first_name, user.last_name)
        )

    flight = await db_fetch("SELECT * FROM flights WHERE id = ?", (flight_id,), one=True)
    if not flight:
        return await callback.answer("Flight not found", show_alert=True)

    # create booking
    await db_execute(
        "INSERT INTO bookings(passenger_id, flight_id) VALUES(?, ?)",
        (user.id, flight_id)
    )

    kb = InlineKeyboardBuilder()
    kb.button(text="💳 Click", callback_data="pay_click")
    kb.button(text="💳 Payme", callback_data="pay_payme")
    kb.button(text="💳 Paynet", callback_data="pay_paynet")
    kb.adjust(1)

    await callback.message.edit_text(
        f"✅ Chipta olish jarayoni boshlandi!\n\n"
        f"✈️ {flight['flight_number']}\n"
        f"{flight['origin']} → {flight['destination']}\n"
        f"🕒 {flight['departure_time']}\n\n"
        "To‘lov usulini tanlang:",
        reply_markup=kb.as_markup()
    )


# ============================
# PAYMENT SEND QR
# ============================
@dp.callback_query(F.data == "paid")
async def payment_confirm(callback: CallbackQuery):
    await callback.message.delete()
    await callback.message.answer("Iltimos skrenshot yuboring va javobni kuting. Rahmat!")
    await callback.answer()


@dp.callback_query(F.data.startswith("pay_"))
async def payment_method(callback: types.CallbackQuery):
    method = callback.data.split("_")[1]
    print(method)

    file_path = f"C:/Ismoil/airport/payments/{method}.jpg"
    butt = InlineKeyboardBuilder()
    butt.button(text="✅To‘lovni qildim✅", callback_data="paid")
    butt.button(text="❌Bekor qilish❌", callback_data="exitpay")
    butt.adjust(1)

    #try:
    photo = types.FSInputFile(file_path)
    await callback.message.answer_photo(
        photo=photo,
        caption="To‘lovni amalga oshirish uchun QR kodni skanerlang.",
        reply_markup=butt.as_markup()
        )                
    #except:
    #    await callback.message.answer("QR kod topilmadi.")
    

    await callback.answer()


@dp.callback_query(F.data == "exitpay")
async def exit_payment(callback: CallbackQuery):
    await callback.message.delete()
    await callback.answer()

async def get_admin_markup(user_id):
    kb = InlineKeyboardBuilder()
    kb.button(text="👤 Ma'lumot", callback_data=f"user_info_{user_id}")
    kb.button(text="✅ Tasdiqlash", callback_data=f"approve_{user_id}")
    kb.button(text="❌ Rad etish", callback_data=f"reject_{user_id}")
    kb.adjust(1)
    return kb.as_markup()
@dp.callback_query(lambda c: c.data.startswith("user_info_"))
async def show_user_info(callback: CallbackQuery):
    # Bu qism ham to'g'ri ishlaydi
    user_id = int(callback.data.split("_")[2])
    visitor = await db_fetch("SELECT * FROM passengers WHERE telegram_id =?", (str(user_id),), one=True)
    
    if not callback.from_user.id in Admins :
        return await callback.answer("🚫 Faqat adminlar uchun!", show_alert=True)
    
    if not visitor:
        return await callback.answer("❌ Foydalanuvchi topilmadi.", show_alert=True)

    info_text = (
        f"👤 <b>Foydalanuvchi ma'lumotlari</b>\n\n"
        f"<b>Ism:</b> {visitor['first_name']}\n"
        f"<b>Familiya:</b> {visitor['last_name']}\n"
        f"<b>ID:</b> {visitor['telegram_id']}\n"
    )

    await callback.message.reply(info_text, parse_mode="HTML") # edit_text o'rniga answer ishlatish to'g'riroq


@dp.message(F.photo)
async def resend_photo_with_markup(message: Message, bot: Bot):
    user_id = message.from_user.id
    
    photo_file = message.photo[-1]
    photo_file_id = photo_file.file_id
    
    caption_text = message.caption or "Rasmga izoh qo'shilmagan."
    
    full_caption = (
        f"***Yangi rasm!***\n"
        f"Yuboruvchi: {message.from_user.full_name} (ID: <code>{user_id}</code>)\n"
        f"--- IZOH ---\n"
        f"{caption_text}"
    )
    for admin_id in Admins:
        try:
            markup = await get_admin_markup(user_id)
            sent = await bot.send_photo(
                chat_id=admin_id,
                photo=photo_file_id,
                caption=full_caption,
                reply_markup=markup,
                parse_mode="HTML"
            )
            # persist mapping so we can update all admin copies later
            await db_execute(
                "CREATE TABLE IF NOT EXISTS admin_messages(admin_id INTEGER, message_id INTEGER, user_id INTEGER, caption TEXT)"
            )
            await db_execute(
                "INSERT INTO admin_messages(admin_id, message_id, user_id, caption) VALUES(?, ?, ?, ?)",
                (admin_id, sent.message_id, user_id, full_caption)
            )
        except Exception as e:
            print(f"Admin ID {admin_id} ga rasm yuborishda xato: {e}")

    await message.reply("✅ Rasmingiz administratorlarga yuborildi.")



@dp.callback_query(F.data.startswith("approve_"))
async def approve_photo(callback: CallbackQuery):
    if callback.from_user.id not in Admins:
        return await callback.answer("Faqat adminlar uchun!", show_alert=True)

    user_id = int(callback.data.split("_")[1])

    await db_execute("INSERT OR IGNORE INTO tasdiqlanganlar(id) VALUES (?)", (user_id,))

    approver_text = f"✅ TASDIQLADI: {callback.from_user.full_name} (ID: {callback.from_user.id})\n\n"

    # edit the caption on the clicked message first
    try:
        await callback.message.edit_caption(
            caption=approver_text + (callback.message.caption or ""),
            reply_markup=None
        )
    except Exception:
        pass

    # update all admin copies stored in admin_messages
    rows = await db_fetch("SELECT admin_id, message_id, caption FROM admin_messages WHERE user_id = ?", (user_id,))
    if rows:
        for r in rows:
            try:
                # r is a Row-like; support both mapping and tuple access
                orig_caption = r['caption'] if 'caption' in r.keys() else r[2]
                new_caption = approver_text + (orig_caption or "")
                await callback.bot.edit_message_caption(
                    chat_id=r['admin_id'],
                    message_id=r['message_id'],
                    caption=new_caption,
                    parse_mode="HTML",
                    reply_markup=None
                )
            except Exception as e:
                print(f"Failed to edit admin copy {r}: {e}")

        # remove stored records for this user
        await db_execute("DELETE FROM admin_messages WHERE user_id = ?", (user_id,))

    await callback.bot.send_message(user_id, "Rasmingiz tasdiqlandi.")
    await callback.answer("Tasdiqlandi!", show_alert=True)


@dp.callback_query(F.data.startswith("reject_"))
async def reject_photo(callback: CallbackQuery):
    if callback.from_user.id not in Admins:
        return await callback.answer("Faqat adminlar uchun!", show_alert=True)

    user_id = int(callback.data.split("_")[1])

    rejecter_text = f"❌ RAD ETILDI by {callback.from_user.full_name} (ID: {callback.from_user.id})\n\n"

    # edit clicked message
    try:
        await callback.message.edit_caption(
            caption=rejecter_text + (callback.message.caption or ""),
            reply_markup=None
        )
    except Exception:
        pass

    # update other admin copies
    rows = await db_fetch("SELECT admin_id, message_id, caption FROM admin_messages WHERE user_id = ?", (user_id,))
    if rows:
        for r in rows:
            try:
                orig_caption = r['caption'] if 'caption' in r.keys() else r[2]
                new_caption = rejecter_text + (orig_caption or "")
                await callback.bot.edit_message_caption(
                    chat_id=r['admin_id'],
                    message_id=r['message_id'],
                    caption=new_caption,
                    parse_mode="HTML",
                    reply_markup=None
                )
            except Exception as e:
                print(f"Failed to edit admin copy {r}: {e}")

        await db_execute("DELETE FROM admin_messages WHERE user_id = ?", (user_id,))

    # notify user
    try:
        await callback.bot.send_message(user_id, "Sizning rasm rad etildi.")
    except Exception:
        pass

    await callback.answer("Rad etildi!", show_alert=True)


# ============================
# RUN BOT
# ============================

async def main():
    await db_connect()
    await init_db()

    bot = Bot(BOT_TOKEN)
    await bot.delete_webhook(drop_pending_updates=True)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
