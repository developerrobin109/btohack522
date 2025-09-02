import asyncio
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

# 🟢 তোমার Bot Token এখানে বসাও
TOKEN = '8289902233:AAHXOtnUVJkLHKg4VsblPiIgX1dhuiPoAww'

# ইউজার স্টেট ধরে রাখবে
user_states = {}

# সাইট লিস্ট (স্পেসওয়ালা নাম কাজ করবে)
SITES = ['HGZY', '1XBET', 'MCW', 'BAJI LIVE', 'Nagad88']

# ✅ Prediction তৈরি করার ফাংশন (1.01x - 12.9x এর মধ্যে)
async def generate_prediction(site_name):
    value = round(random.uniform(1.01, 12.9), 2)
    return f"Prediction for {site_name}: {value}x"

# 🔘 /start কমান্ড
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton(site, callback_data=f'start_{site.replace(" ", "_")}')] for site in SITES]
    keyboard.append([InlineKeyboardButton("⏹ Stop All", callback_data='stop_all')])
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text('Choose a site to start prediction:', reply_markup=reply_markup)

# 🔁 Prediction loop
async def prediction_loop(update: Update, context: ContextTypes.DEFAULT_TYPE, site_name: str):
    user_id = update.effective_user.id
    user_state = user_states.setdefault(user_id, {})
    counter = user_state.get(f'{site_name}_counter', 0)

    while user_state.get(f'{site_name}_running', False):
        prediction = await generate_prediction(site_name)
        await context.bot.send_message(chat_id=update.effective_chat.id, text=prediction)

        counter += 1
        user_state[f'{site_name}_counter'] = counter

        if counter % 100 == 0:
            await context.bot.send_message(chat_id=update.effective_chat.id,
                                           text=f"🔥 Wow! 100 predictions done for {site_name}!")

        # ⏳ ৫ সেকেন্ড অপেক্ষা
        await asyncio.sleep(5)

    await context.bot.send_message(chat_id=update.effective_chat.id, text=f"⛔ Prediction stopped for {site_name}.")

# 🔘 বাটন হ্যান্ডলার
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = update.effective_user.id
    user_state = user_states.setdefault(user_id, {})
    data = query.data

    if data.startswith('start_'):
        site_key = data.split('_', 1)[1]
        site_display = site_key.replace('_', ' ')
        if not user_state.get(f'{site_key}_running', False):
            user_state[f'{site_key}_running'] = True
            context.application.create_task(prediction_loop(update, context, site_key))
            await query.edit_message_text(f"▶️ Started prediction for {site_display}.")
        else:
            await query.edit_message_text(f"⚠️ Prediction already running for {site_display}.")

    elif data == 'stop_all':
        for site in SITES:
            key = site.replace(' ', '_')
            user_state[f'{key}_running'] = False
        await query.edit_message_text("✅ Stopped all predictions.")

# 🔁 Main Bot Runner
if __name__ == '__main__':
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler('start', start))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("🤖 Bot is running...")
    app.run_polling()
