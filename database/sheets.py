import gspread
from oauth2client.service_account import ServiceAccountCredentials
from config import GOOGLE_CREDENTIALS_FILE, SPREADSHEET_NAME


class GoogleSheetDB:
    def __init__(self):
        scope = [
            "https://spreadsheets.google.com/feeds",
            "https://www.googleapis.com/auth/drive"
        ]
        creds = ServiceAccountCredentials.from_json_keyfile_name(
            GOOGLE_CREDENTIALS_FILE, scope
        )
        self.client = gspread.authorize(creds)
        self.spreadsheet = self.client.open(SPREADSHEET_NAME)

    def get_sheet(self, sheet_name):
        return self.spreadsheet.worksheet(sheet_name)

    # Products Methods
    def get_all_products(self):
        sheet = self.get_sheet("products")
        return sheet.get_all_records()

    def get_product_by_id(self, product_id):
        sheet = self.get_sheet("products")
        products = sheet.get_all_records()
        for product in products:
            if product['id'] == int(product_id):
                return product
        return None

    def add_product(self, name, price, description, image_url, available):
        sheet = self.get_sheet("products")
        products = sheet.get_all_records()
        new_id = len(products) + 1
        sheet.append_row([new_id, name, price, description, image_url, available])
        return new_id

    def update_product(self, product_id, field, value):
        sheet = self.get_sheet("products")
        cell = sheet.find(str(product_id))
        if cell:
            col_map = {
                'name': 2, 'price': 3, 'description': 4,
                'image': 5, 'available': 6
            }
            sheet.update_cell(cell.row, col_map[field], value)
            return True
        return False

    # Admin State Methods
    def get_admin_state(self, chat_id):
        sheet = self.get_sheet("admin_state")
        try:
            cell = sheet.find(str(chat_id))
            if cell:
                row = sheet.row_values(cell.row)
                return {
                    'chat_id': row[0],
                    'state': row[1] if len(row) > 1 else None,
                    'product_id': row[2] if len(row) > 2 else None
                }
        except:
            pass
        return {'chat_id': chat_id, 'state': None, 'product_id': None}

    def set_admin_state(self, chat_id, state, product_id=None):
        sheet = self.get_sheet("admin_state")
        try:
            cell = sheet.find(str(chat_id))
            if cell:
                sheet.update_cell(cell.row, 2, state)
                if product_id:
                    sheet.update_cell(cell.row, 3, product_id)
            else:
                sheet.append_row([chat_id, state, product_id or ''])
        except:
            sheet.append_row([chat_id, state, product_id or ''])

    def reset_admin_state(self, chat_id):
        self.set_admin_state(chat_id, '', '')

    # Orders Methods
    def get_all_orders(self):
        sheet = self.get_sheet("orders")
        return sheet.get_all_records()

    def add_order(self, customer_name, customer_phone, product_id,
                  product_name, quantity, total_price, status="pending"):
        sheet = self.get_sheet("orders")
        orders = sheet.get_all_records()
        new_id = len(orders) + 1
        sheet.append_row([
            new_id, customer_name, customer_phone, product_id,
            product_name, quantity, total_price, status
        ])
        return new_id


db = GoogleSheetDB()


# أضف هذه الدوال في نهاية الملف

def delete_product(self, product_id):
    """حذف منتج"""
    sheet = self.get_sheet("products")
    try:
        cell = sheet.find(str(product_id))
        if cell:
            sheet.delete_rows(cell.row)
            return True
    except:
        pass
    return False


def get_customer_state(self, chat_id):
    """الحصول على حالة الزبون"""
    sheet = self.get_sheet("customer_state")
    try:
        cell = sheet.find(str(chat_id))
        if cell:
            row = sheet.row_values(cell.row)
            return {
                'chat_id': row[0],
                'state': row[1] if len(row) > 1 else None
            }
    except:
        pass
    return {'chat_id': chat_id, 'state': None}


def set_customer_state(self, chat_id, state):
    """تعيين حالة الزبون"""
    sheet = self.get_sheet("customer_state")
    try:
        cell = sheet.find(str(chat_id))
        if cell:
            sheet.update_cell(cell.row, 2, state)
        else:
            sheet.append_row([chat_id, state])
    except:
        sheet.append_row([chat_id, state])


def reset_customer_state(self, chat_id):
    """إعادة تعيين حالة الزبون"""
    self.set_customer_state(chat_id, '')
