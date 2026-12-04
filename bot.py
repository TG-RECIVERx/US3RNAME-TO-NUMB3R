import datetime
import json
import os
import telebot

BOT_TOKEN = os.getenv("BOT_TOKEN", "8492459085:AAGy1qJvdnZIjmNG6oMqf7rto_2qO-xqzhc")
DB_FILE = "database.json"

bot = telebot.TeleBot(BOT_TOKEN)


def load_database():
    if not os.path.exists(DB_FILE):
        return []
    try:
        with open(DB_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def format_date(timestamp):
    try:
        ts = float(timestamp)
        if ts <= 0:
            return "Unknown"
        return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d")
    except (TypeError, ValueError, OSError):
        return "Unknown"


def format_record(item):
    user_id = item.get("id", "N/A")
    raw_phone = item.get("phone")
    phone = str(raw_phone).strip() if raw_phone not in (None, "", "None", "none") else "N/A"

    raw_name = item.get("name")
    name = str(raw_name).strip() if raw_name not in (None, "", "None", "none") else "No name"

    raw_username = item.get("username")
    username = (
        f"@{str(raw_username).strip().lstrip('@')}"
        if raw_username not in (None, "", "None", "none")
        else "No username"
    )

    date_str = format_date(item.get("date", 0))

    return (
        f"💬 **ID:** `{user_id}`\n"
        f"📞 **Phone:** `{phone}`\n"
        f"🕓 **Record:** {name} - {username}\n"
        f"📅 **Date:** {date_str}"
    )


@bot.message_handler(commands=["start", "help"])
def send_welcome(message):
    text = (
        "👋 **Search Bot Ready**\n\n"
        "ID, Username, অথবা Phone Number লিখে পাঠান—আমি ডেটাবেস থেকে তথ্য খুঁজে দেব।\n\n"
        "• `/stats` — মোট রেকর্ডের সংখ্যা দেখুন"
    )
    bot.reply_to(message, text, parse_mode="Markdown")


@bot.message_handler(commands=["stats"])
def send_stats(message):
    data = load_database()
    bot.reply_to(message, f"📊 মোট রেকর্ড: `{len(data)}`", parse_mode="Markdown")


@bot.message_handler(func=lambda m: True, content_types=["text", "photo", "video", "document", "sticker", "voice", "audio"])
def handle_search(message):
    if message.content_type != "text" or not message.text:
        bot.reply_to(message, "⚠️ দয়া করে শুধুমাত্র টেক্সট পাঠান।")
        return

    query = message.text.strip().lower().lstrip("@")
    if not query:
        bot.reply_to(message, "⚠️ খালি টেক্সট গ্রহণযোগ্য নয়।")
        return

    records = load_database()
    matches = []

    for item in records:
        item_id = str(item.get("id", "")).strip().lower()
        item_user = str(item.get("username", "")).strip().lstrip("@").lower()
        raw_phone = str(item.get("phone", "")).strip().lstrip("+").lower()

        candidates = {item_id}
        if item_user and item_user != "none":
            candidates.add(item_user)
        if raw_phone and raw_phone != "none":
            candidates.add(raw_phone)
            candidates.add(f"+{raw_phone}")

        if query in candidates:
            matches.append(format_record(item))

    if not matches:
        bot.reply_to(message, "❌ কোনো তথ্য পাওয়া যায়নি।")
        return

    # একাধিক ম্যাচ থাকলে আলাদা করে দেখানো (খুব বেশি হলে প্রথম ১০টি)
    if len(matches) > 10:
        response = "\n\n━━━━━━━━━━━━━━\n\n".join(matches[:10]) + f"\n\n📌 আরও `{len(matches) - 10}` টি ফলাফল রয়েছে।"
    else:
        response = "\n\n━━━━━━━━━━━━━━\n\n".join(matches)

    bot.reply_to(message, response, parse_mode="Markdown")


if __name__ == "__main__":
    print("Bot is running...")
    bot.infinity_polling(skip_pending=True)
