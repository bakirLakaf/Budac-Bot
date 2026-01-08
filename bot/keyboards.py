from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def admin_menu_keyboard():
    """قائمة الأدمن الرئيسية"""
    keyboard = [
        [InlineKeyboardButton("📦 المنتجات", callback_data="products")],
        [InlineKeyboardButton("🛒 الطلبات", callback_data="orders")],
        [InlineKeyboardButton("📊 الإحصائيات", callback_data="stats")],
    ]
    return InlineKeyboardMarkup(keyboard)

def products_menu_keyboard():
    """قائمة المنتجات"""
    keyboard = [
        [InlineKeyboardButton("📋 عرض المنتجات", callback_data="product_list")],
        [InlineKeyboardButton("➕ إضافة منتج", callback_data="add_product")],
        [InlineKeyboardButton("✏️ تعديل منتج", callback_data="edit_product")],
        [InlineKeyboardButton("🗑 حذف منتج", callback_data="delete_product")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="back_to_menu")],
    ]
    return InlineKeyboardMarkup(keyboard)

def edit_product_menu_keyboard(product_id):
    """قائمة تعديل المنتج"""
    keyboard = [
        [InlineKeyboardButton("📝 الاسم", callback_data=f"btn_edit_name_{product_id}")],
        [InlineKeyboardButton("💰 السعر", callback_data=f"btn_edit_price_{product_id}")],
        [InlineKeyboardButton("📄 الوصف", callback_data=f"btn_edit_description_{product_id}")],
        [InlineKeyboardButton("🖼 الصورة", callback_data=f"btn_edit_image_{product_id}")],
        [InlineKeyboardButton("✅ التوفر", callback_data=f"btn_edit_available_{product_id}")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="edit_product")],
    ]
    return InlineKeyboardMarkup(keyboard)

def product_available_keyboard():
    """خيارات التوفر"""
    keyboard = [
        [InlineKeyboardButton("✅ متوفر", callback_data="available_yes")],
        [InlineKeyboardButton("❌ غير متوفر", callback_data="available_no")],
    ]
    return InlineKeyboardMarkup(keyboard)

def build_edit_products_list_keyboard(products):
    """قائمة المنتجات للتعديل"""
    keyboard = []
    for product in products:
        keyboard.append([
            InlineKeyboardButton(
                f"{product['name']} - {product['price']} دج",
                callback_data=f"show_product_{product['id']}"
            )
        ])
    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="products")])
    return InlineKeyboardMarkup(keyboard)

def customer_menu_keyboard():
    """قائمة الزبون الرئيسية"""
    keyboard = [
        [InlineKeyboardButton("🛍 المنتجات", callback_data="customer_products")],
        [InlineKeyboardButton("🛒 السلة", callback_data="view_cart")],
    ]
    return InlineKeyboardMarkup(keyboard)
