from telegram import InlineKeyboardButton, InlineKeyboardMarkup
import os
from datetime import datetime


def format_price(price):
    """تنسيق السعر مع فواصل"""
    try:
        price = float(price)
        return f"{price:,.2f}".replace(",", " ")
    except:
        return str(price)


def format_date(date_string=None):
    """تنسيق التاريخ"""
    if date_string is None:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return date_string


def is_valid_phone(phone):
    """التحقق من صحة رقم الهاتف الجزائري"""
    import re
    # أرقام الجزائر: 05, 06, 07 + 8 أرقام
    pattern = r'^(05|06|07)\d{8}$'
    return bool(re.match(pattern, str(phone).replace(" ", "")))


def clean_phone(phone):
    """تنظيف رقم الهاتف"""
    return str(phone).replace(" ", "").replace("-", "").replace("+213", "0")


def generate_order_id():
    """إنشاء رقم طلب فريد"""
    return f"ORD{datetime.now().strftime('%Y%m%d%H%M%S')}"


def create_pagination_keyboard(items, page, items_per_page, callback_prefix):
    """إنشاء لوحة مفاتيح مع صفحات"""
    keyboard = []

    start = page * items_per_page
    end = start + items_per_page

    for item in items[start:end]:
        keyboard.append([InlineKeyboardButton(
            item.get('name', 'عنصر'),
            callback_data=f"{callback_prefix}_{item.get('id', 0)}"
        )])

    # أزرار التنقل
    nav_buttons = []
    if page > 0:
        nav_buttons.append(InlineKeyboardButton("◀️ السابق", callback_data=f"page_{callback_prefix}_{page - 1}"))
    if end < len(items):
        nav_buttons.append(InlineKeyboardButton("التالي ▶️", callback_data=f"page_{callback_prefix}_{page + 1}"))

    if nav_buttons:
        keyboard.append(nav_buttons)

    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back")])

    return InlineKeyboardMarkup(keyboard)


def truncate_text(text, max_length=100):
    """اختصار النص الطويل"""
    if len(text) > max_length:
        return text[:max_length] + "..."
    return text


def calculate_total(cart, db):
    """حساب المجموع الكلي للسلة"""
    total = 0
    for product_id, quantity in cart.items():
        product = db.get_product_by_id(product_id)
        if product:
            price = float(product.get('price', 0))
            total += price * quantity
    return total


def format_cart_message(cart, db):
    """تنسيق رسالة السلة"""
    if not cart:
        return "🛒 السلة فارغة!"

    message = "🛒 *سلة التسوق:*\n\n"
    total = 0

    for product_id, quantity in cart.items():
        product = db.get_product_by_id(product_id)
        if product:
            price = float(product.get('price', 0))
            subtotal = price * quantity
            total += subtotal

            message += f"• *{product['name']}*\n"
            message += f"  💰 {format_price(price)} دج × {quantity} = {format_price(subtotal)} دج\n\n"

    message += f"\n💰 *المجموع الكلي: {format_price(total)} دج*"

    return message


def validate_product_data(name, price, description):
    """التحقق من صحة بيانات المنتج"""
    errors = []

    if not name or len(name.strip()) < 2:
        errors.append("الاسم يجب أن يكون على الأقل حرفين")

    try:
        price_float = float(price)
        if price_float <= 0:
            errors.append("السعر يجب أن يكون أكبر من صفر")
    except:
        errors.append("السعر يجب أن يكون رقماً صحيحاً")

    if not description or len(description.strip()) < 5:
        errors.append("الوصف يجب أن يكون على الأقل 5 أحرف")

    return errors


def send_notification_to_admins(context, message, admin_ids):
    """إرسال إشعار لجميع الأدمن"""
    for admin_id in admin_ids:
        try:
            context.bot.send_message(
                chat_id=admin_id,
                text=message,
                parse_mode='Markdown'
            )
        except Exception as e:
            print(f"Error sending notification to {admin_id}: {e}")
