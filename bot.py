import logging
import os
from flask import Flask
from threading import Thread
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, MessageHandler, filters, ContextTypes, CallbackQueryHandler

# --- DEINE DATEN ---
TOKEN = "8739835202:AAHizYWi7aDBqiXAIfNC0Kpo1RBKZHvMOYE"
CHANNEL_ID = "@testflohmarkt"
# -------------------

# 1. Kleiner Web-Server, damit Render den Bot nicht abschaltet
app_web = Flask('')

@app_web.route('/')
def home():
    return "Der Bot ist online!"

def run_web():
    app_web.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run_web)
    t.start()

logging.basicConfig(level=logging.INFO)

async def flohmarkt_copy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message and update.message.photo:
        photo = update.message.photo[-1].file_id
        text = update.message.caption if update.message.caption else "Keine Beschreibung"
        user = update.effective_user
        
        kanal_keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("📩 KONTAKT", url=f"tg://user?id={user.id}")]
        ])

        channel_msg = await context.bot.send_photo(
            chat_id=CHANNEL_ID,
            photo=photo,
            caption=f"{text}\n\n👤 Verkäufer: {user.first_name}",
            reply_markup=kanal_keyboard
        )

        gruppe_keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🗑️ Aus Kanal löschen", callback_data=f"del_{channel_msg.message_id}_{user.id}")]
        ])

        await update.message.reply_text("✅ Im Kanal gepostet!", reply_markup=gruppe_keyboard)

async def delete_button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id_clicking = query.from_user.id
    data_parts = query.data.split("_")
    channel_msg_id = int(data_parts[1])
    original_seller_id = int(data_parts[2])

    member = await context.bot.get_chat_member(update.effective_chat.id, user_id_clicking)
    is_admin = member.status in ['administrator', 'creator']

    if user_id_clicking == original_seller_id or is_admin:
        try:
            await context.bot.delete_message(chat_id=CHANNEL_ID, message_id=channel_msg_id)
            await query.edit_message_text(f"🗑️ Beitrag gelöscht durch {query.from_user.first_name}.")
        except:
            await query.edit_message_text("❌ Fehler beim Löschen.")
    else:
        await query.answer("🚫 Nur der Verkäufer oder ein Admin kann das löschen!", show_alert=True)

def main():
    # Starte den Web-Server im Hintergrund
    keep_alive()
    
    app = Application.builder().token(TOKEN).build()
    app.add_handler(MessageHandler(filters.PHOTO & ~filters.COMMAND, flohmarkt_copy))
    app.add_handler(CallbackQueryHandler(delete_button_handler))
    
    print("--- Cloud-Server läuft! ---")
    app.run_polling()

if __name__ == "__main__":
    main()