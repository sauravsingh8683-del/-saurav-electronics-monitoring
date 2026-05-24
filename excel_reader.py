import gspread
from google.cloud import bigquery
from google.oauth2 import service_account
from datetime import datetime
import uuid, time

SHEET_ID = "1nWcY11Gpg1CJSmfnfmWytZcrxKNQqjntWv-zWaJEZ-o"
CREDENTIALS_FILE = r"F:\saurav_project\credentials.json"
BQ_PROJECT = "saurav-electronics-497210"
BQ_TABLE = "saurav-electronics-497210.saurav_electronics.transactions"

creds = service_account.Credentials.from_service_account_file(
    CREDENTIALS_FILE,
    scopes=[
        "https://spreadsheets.google.com/feeds",
        "https://www.googleapis.com/auth/drive",
        "https://www.googleapis.com/auth/bigquery"
    ]
)

gc = gspread.authorize(creds)
bq = bigquery.Client(credentials=creds, project=BQ_PROJECT)
pushed_rows = set()

def push_to_bigquery(rows):
    errors = bq.insert_rows_json(BQ_TABLE, rows)
    if errors:
        print("Error:", errors)
    else:
        print(f"✅ {len(rows)} rows BigQuery mein gaye!")

def check_sheets():
    sheet = gc.open_by_key(SHEET_ID)
    new_rows = []
    for tab in sheet.worksheets():
        dukaan_name = tab.title
        try:
            records = tab.get_all_records()
        except Exception:
            continue
        for i, row in enumerate(records):
            row_key = f"{dukaan_name}_{i}_{row.get('Date')}"
            if row_key in pushed_rows:
                continue
            if row.get('Item_Name') and row.get('Price'):
                new_rows.append({
                    "transaction_id": str(uuid.uuid4()),
                    "date": str(row.get('Date', '')).strip(),
                    "dukaan": dukaan_name,
                    "item_name": str(row.get('Item_Name')),
                    "category": str(row.get('Category', '')),
                    "qty": int(row.get('Qty', 1)),
                    "price": float(row.get('Price', 0)),
                    "total_amount": float(row.get('Price', 0)) * int(row.get('Qty', 1)),
                    "payment_mode": str(row.get('Payment_Mode', 'Cash')),
                    "salesman": str(row.get('Salesman', '')),
                    "source": "excel",
                    "created_at": datetime.utcnow().isoformat()
                })
                pushed_rows.add(row_key)
    if new_rows:
        push_to_bigquery(new_rows)
    else:
        print("⏳ Koi naya data nahi...")

print("🚀 Saurav Electronics - Sheet Watcher Shuru!")
while True:
    try:
        check_sheets()
    except Exception as e:
        print(f"❌ Error: {e}")
    time.sleep(60)