import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_CHAT_IDS = [int(id.strip()) for id in os.getenv("ADMIN_CHAT_IDS", "").split(",") if id.strip()]

# Google Sheets
GOOGLE_CREDENTIALS_FILE = "credentials.json"
SPREADSHEET_NAME = "Budac Products"

# Sheets Names
PRODUCTS_SHEET = "products"
ADMIN_STATE_SHEET = "admin_state"
CUSTOMER_STATE_SHEET = "customer_state"
ORDERS_SHEET = "orders"
