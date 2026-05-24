import telebot
from google.cloud import bigquery
from google.oauth2 import service_account
from datetime import datetime
import uuid

# ====== CONFIG ======
BOT_TOKEN = "8934688865:AAEi3vWOmSR4kwfl4de9mUeHY3En6g25peg"
CREDENTIALS_FILE = r"F:\saurav_project\credentials.json"
BQ_PROJECT = "saurav-electronics-497210"
BQ_TABLE = "saurav-electronics-497210.saurav_electronics.transactions"
# ====================

creds = service_account.Credentials.from_service_account_file(
    CREDENTIALS_FILE,
    scopes=["https://www.googleapis.com/auth/bigquery"]
)
bq = bigquery.Client(credentials=creds, project=BQ_PROJECT)
bot = telebot.TeleBot(BOT_TOKEN)

def parse_message(text):
    parts = text.strip().split()
    if len(parts) >= 4:
        return {
            "category": parts[0],
            "item_name": parts[1],
            "price": float(parts[2]),
            "qty": int(parts[3]),
            "dukaan": parts[4] if len(parts) > 4 else "Unknown"
        }
    return None

@bot.message_handler(func=lambda m: True)
def handle_message(message):
    text = message.text
    data = parse_message(text)

    if data:
        row = {
            "transaction_id": str(uuid.uuid4()),
            "date": datetime.now().strftime("%Y-%m-%d"),
            "dukaan": data["dukaan"],
            "item_name": data["item_name"],
            "category": data["category"],
            "qty": data["qty"],
            "price": data["price"],
            "total_amount": data["price"] * data["qty"],
            "payment_mode": "Cash",
            "salesman": message.from_user.first_name,
            "source": "telegram",
            "created_at": datetime.utcnow().isoformat()
        }
        errors = bq.insert_rows_json(BQ_TABLE, [row])
        if errors:
            bot.reply_to(message, "❌ Error! Data save nahi hua.")
        else:
            bot.reply_to(message, f"✅ Sale recorded!\n🏪 {data['dukaan']}\n📦 {data['item_name']}\n💰 ₹{data['price']}")
    else:
        bot.reply_to(message, "❌ Format galat hai!\nSahi format: TV Samsung 45000 1 NehruPlace")

print("🚀 Telegram Bot Shuru!")
bot.polling()