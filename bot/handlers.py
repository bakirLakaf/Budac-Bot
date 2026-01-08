from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.sheets import db
from bot.keyboards import *
from config import ADMIN_CHAT_IDS
import os


# ======================
# START COMMAND
# ======================
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """أمر /start"""
    chat_id = update.effective_chat.id

    if chat_id in ADMIN_CHAT_IDS:
        await update.message.reply_text(
            "مرحباً بك في لوحة التحكم الإدارية! 🎛️",
            reply_markup=admin_menu_keyboard()
        )
    else:
        await update.message.reply_text(
            "مرحباً بك في متجر Budac! 🛍️\n\n"
            "يمكنك تصفح المنتجات وطلب ما يناسبك.",
            reply_markup=customer_menu_keyboard()
        )


# ======================
# ADMIN: ADD PRODUCT
# ======================
async def start_add_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """بدء إضافة منتج"""
    query = update.callback_query
    await query.answer()

    chat_id = query.message.chat.id
    db.set_admin_state(chat_id, "add_name")

    await query.edit_message_text("أرسل اسم المنتج:")


async def handle_add_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """حفظ اسم المنتج"""
    chat_id = update.effective_chat.id
    product_name = update.message.text

    context.user_data['product_name'] = product_name
    db.set_admin_state(chat_id, "add_price")

    await update.message.reply_text("أرسل سعر المنتج (بالدينار):")


async def handle_add_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """حفظ سعر المنتج"""
    chat_id = update.effective_chat.id

    try:
        product_price = float(update.message.text)
        context.user_data['product_price'] = product_price
        db.set_admin_state(chat_id, "add_description")

        await update.message.reply_text("أرسل وصف المنتج:")
    except ValueError:
        await update.message.reply_text("❌ الرجاء إدخال رقم صحيح للسعر:")


async def handle_add_description(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """حفظ وصف المنتج"""
    chat_id = update.effective_chat.id
    product_description = update.message.text

    context.user_data['product_description'] = product_description
    db.set_admin_state(chat_id, "add_image")

    await update.message.reply_text("أرسل صورة المنتج:")


async def handle_add_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """حفظ صورة المنتج"""
    chat_id = update.effective_chat.id

    if update.message.photo:
        file_id = update.message.photo[-1].file_id
        file = await context.bot.get_file(file_id)

        # حفظ مؤقتاً
        file_path = f"temp_{chat_id}.jpg"
        await file.download_to_drive(file_path)

        context.user_data['product_image'] = file_path
        context.user_data['product_image_file_id'] = file_id

        db.set_admin_state(chat_id, "add_available")

        await update.message.reply_text(
            "اختر حالة توفر المنتج:",
            reply_markup=product_available_keyboard()
        )
    else:
        await update.message.reply_text("❌ الرجاء إرسال صورة:")


async def finish_add_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """إنهاء إضافة المنتج"""
    query = update.callback_query
    await query.answer()

    chat_id = query.message.chat.id
    available = "yes" if query.data == "available_yes" else "no"

    # استرجاع البيانات
    name = context.user_data.get('product_name')
    price = context.user_data.get('product_price')
    description = context.user_data.get('product_description')
    image_file_id = context.user_data.get('product_image_file_id')

    # حفظ في Sheets
    product_id = db.add_product(name, price, description, image_file_id, available)

    # حذف الملف المؤقت
    file_path = context.user_data.get('product_image')
    if file_path and os.path.exists(file_path):
        os.remove(file_path)

    # حذف البيانات المؤقتة
    context.user_data.clear()
    db.reset_admin_state(chat_id)

    await query.edit_message_text(
        f"✅ تم إضافة المنتج بنجاح!\n\n"
        f"*{name}*\n"
        f"💰 السعر: {price} دج\n"
        f"📄 {description}\n"
        f"📊 التوفر: {'متوفر' if available == 'yes' else 'غير متوفر'}",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🔙 رجوع للقائمة", callback_data="products")
        ]])
    )


# ======================
# ADMIN: VIEW PRODUCTS
# ======================
async def view_products(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض المنتجات"""
    query = update.callback_query
    await query.answer()

    products = db.get_all_products()

    if not products:
        await query.edit_message_text(
            "لا توجد منتجات حالياً.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔙 رجوع", callback_data="products")
            ]])
        )
        return

    message = "📋 *قائمة المنتجات:*\n\n"
    for p in products:
        status = "✅ متوفر" if p.get('available') == 'yes' else "❌ غير متوفر"
        message += f"*{p['name']}*\n"
        message += f"💰 السعر: {p['price']} دج\n"
        message += f"📄 {p.get('description', 'بدون وصف')}\n"
        message += f"📊 الحالة: {status}\n\n"

    await query.edit_message_text(
        message,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🔙 رجوع", callback_data="products")
        ]])
    )


# ======================
# ADMIN: EDIT PRODUCT
# ======================
async def show_edit_products_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض قائمة المنتجات للتعديل"""
    query = update.callback_query
    await query.answer()

    products = db.get_all_products()

    if not products:
        await query.edit_message_text(
            "لا توجد منتجات لتعديلها.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔙 رجوع", callback_data="products")
            ]])
        )
        return

    await query.edit_message_text(
        "اختر المنتج الذي تريد تعديله:",
        reply_markup=build_edit_products_list_keyboard(products)
    )


async def show_product_edit_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض قائمة خيارات التعديل"""
    query = update.callback_query
    await query.answer()

    product_id = query.data.split("_")[2]
    product = db.get_product_by_id(product_id)

    if not product:
        await query.edit_message_text("❌ المنتج غير موجود!")
        return

    message = f"*{product['name']}*\n\n"
    message += f"💰 السعر: {product['price']} دج\n"
    message += f"📄 {product.get('description', 'بدون وصف')}\n"
    message += f"📊 متوفر: {product.get('available', 'no')}\n\n"
    message += "اختر ما تريد تعديله:"

    await query.edit_message_text(
        message,
        parse_mode='Markdown',
        reply_markup=edit_product_menu_keyboard(product_id)
    )


async def start_edit_field(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """بدء تعديل حقل معين"""
    query = update.callback_query
    await query.answer()

    chat_id = query.message.chat.id
    data_parts = query.data.split("_")
    field = data_parts[2]  # name, price, description, image
    product_id = data_parts[3]

    db.set_admin_state(chat_id, f"edit_{field}", product_id)

    field_names = {
        'name': 'الاسم',
        'price': 'السعر',
        'description': 'الوصف',
        'image': 'الصورة'
    }

    await query.edit_message_text(f"أرسل {field_names[field]} الجديد:")


async def handle_edit_field(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة تعديل الحقل"""
    chat_id = update.effective_chat.id
    state_data = db.get_admin_state(chat_id)
    state = state_data.get('state')
    product_id = state_data.get('product_id')

    if state == "edit_name":
        new_value = update.message.text
        db.update_product(product_id, 'name', new_value)
        db.reset_admin_state(chat_id)

        await update.message.reply_text(
            "✅ تم تحديث اسم المنتج بنجاح!",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔙 رجوع", callback_data="edit_product")
            ]])
        )

    elif state == "edit_price":
        try:
            new_value = float(update.message.text)
            db.update_product(product_id, 'price', new_value)
            db.reset_admin_state(chat_id)

            await update.message.reply_text(
                "✅ تم تحديث سعر المنتج بنجاح!",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("🔙 رجوع", callback_data="edit_product")
                ]])
            )
        except ValueError:
            await update.message.reply_text("❌ الرجاء إدخال رقم صحيح:")

    elif state == "edit_description":
        new_value = update.message.text
        db.update_product(product_id, 'description', new_value)
        db.reset_admin_state(chat_id)

        await update.message.reply_text(
            "✅ تم تحديث وصف المنتج بنجاح!",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔙 رجوع", callback_data="edit_product")
            ]])
        )

    elif state == "edit_image":
        if update.message.photo:
            file_id = update.message.photo[-1].file_id
            db.update_product(product_id, 'image_url', file_id)
            db.reset_admin_state(chat_id)

            await update.message.reply_text(
                "✅ تم تحديث صورة المنتج بنجاح!",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("🔙 رجوع", callback_data="edit_product")
                ]])
            )
        else:
            await update.message.reply_text("❌ الرجاء إرسال صورة:")


# ======================
# ADMIN: DELETE PRODUCT
# ======================
async def show_delete_products_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض قائمة المنتجات للحذف"""
    query = update.callback_query
    await query.answer()


# ======================
# ADMIN: DELETE PRODUCT
# ======================
async def show_delete_products_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض قائمة المنتجات للحذف"""
    query = update.callback_query
    await query.answer()

    products = db.get_all_products()

    if not products:
        await query.edit_message_text(
            "لا توجد منتجات للحذف.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔙 رجوع", callback_data="products")
            ]])
        )
        return

    keyboard = []
    for p in products:
        keyboard.append([
            InlineKeyboardButton(
                f"🗑 {p['name']} - {p['price']} دج",
                callback_data=f"delete_confirm_{p['id']}"
            )
        ])
    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="products")])

    await query.edit_message_text(
        "اختر المنتج الذي تريد حذفه:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def confirm_delete_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """تأكيد حذف المنتج"""
    query = update.callback_query
    await query.answer()

    product_id = query.data.split("_")[2]
    product = db.get_product_by_id(product_id)

    if not product:
        await query.edit_message_text("❌ المنتج غير موجود!")
        return

    keyboard = [
        [
            InlineKeyboardButton("✅ نعم، احذف", callback_data=f"delete_yes_{product_id}"),
            InlineKeyboardButton("❌ لا، إلغاء", callback_data="delete_product")
        ]
    ]

    await query.edit_message_text(
        f"⚠️ هل أنت متأكد من حذف المنتج:\n\n*{product['name']}*?",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def delete_product(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """حذف المنتج"""
    query = update.callback_query
    await query.answer()

    product_id = query.data.split("_")[2]

    success = db.delete_product(product_id)

    if success:
        await query.edit_message_text(
            "✅ تم حذف المنتج بنجاح!",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔙 رجوع", callback_data="products")
            ]])
        )
    else:
        await query.edit_message_text(
            "❌ فشل حذف المنتج!",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔙 رجوع", callback_data="products")
            ]])
        )


# ======================
# ADMIN: VIEW ORDERS
# ======================
async def view_orders(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض الطلبات"""
    query = update.callback_query
    await query.answer()

    orders = db.get_all_orders()

    if not orders:
        await query.edit_message_text(
            "📦 لا توجد طلبات حالياً.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔙 رجوع", callback_data="back_to_menu")
            ]])
        )
        return

    message = "📦 *قائمة الطلبات:*\n\n"
    for idx, order in enumerate(orders, 1):
        message += f"{idx}. *الطلب #{order['id']}*\n"
        message += f"   👤 الزبون: {order['customer_name']}\n"
        message += f"   📞 الهاتف: {order['customer_phone']}\n"
        message += f"   🛒 المنتج: {order['product_name']}\n"
        message += f"   🔢 الكمية: {order['quantity']}\n"
        message += f"   💰 السعر: {order['total_price']} دج\n"
        message += f"   📊 الحالة: {order['status']}\n\n"

    await query.edit_message_text(
        message,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🔙 رجوع", callback_data="back_to_menu")
        ]])
    )


# ======================
# ADMIN: STATISTICS
# ======================
async def view_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض الإحصائيات"""
    query = update.callback_query
    await query.answer()

    products = db.get_all_products()
    orders = db.get_all_orders()

    total_products = len(products)
    total_orders = len(orders)

    # حساب إجمالي المبيعات
    total_revenue = sum(float(order.get('total_price', 0)) for order in orders)

    # حساب المنتجات المتوفرة
    available_products = sum(1 for p in products if p.get('available') == 'yes')

    message = "📊 *الإحصائيات:*\n\n"
    message += f"✅ عدد المنتجات: {total_products}\n"
    message += f"🟢 المنتجات المتوفرة: {available_products}\n"
    message += f"📦 عدد الطلبات: {total_orders}\n"
    message += f"💰 إجمالي المبيعات: {total_revenue:.2f} دج\n"

    await query.edit_message_text(
        message,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🔙 رجوع", callback_data="back_to_menu")
        ]])
    )


# ======================
# CUSTOMER: VIEW PRODUCTS
# ======================
async def customer_view_products(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض المنتجات للزبون"""
    query = update.callback_query
    await query.answer()

    products = db.get_all_products()

    # فلتر المنتجات المتوفرة فقط
    available_products = [p for p in products if p.get('available') == 'yes']

    if not available_products:
        await query.edit_message_text(
            "عذراً، لا توجد منتجات متوفرة حالياً.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔙 رجوع", callback_data="customer_menu")
            ]])
        )
        return

    keyboard = []
    for p in available_products:
        keyboard.append([
            InlineKeyboardButton(
                f"{p['name']} - {p['price']} دج",
                callback_data=f"view_product_{p['id']}"
            )
        ])
    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="customer_menu")])

    await query.edit_message_text(
        "اختر منتج لعرض التفاصيل:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def view_product_details(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض تفاصيل المنتج"""
    query = update.callback_query
    await query.answer()

    product_id = query.data.split("_")[2]
    product = db.get_product_by_id(product_id)

    if not product:
        await query.edit_message_text("❌ المنتج غير موجود!")
        return

    message = f"*{product['name']}*\n\n"
    message += f"💰 السعر: {product['price']} دج\n"
    message += f"📄 {product.get('description', 'بدون وصف')}\n"

    keyboard = [
        [InlineKeyboardButton("🛒 إضافة للسلة", callback_data=f"add_to_cart_{product_id}")],
        [InlineKeyboardButton("🔙 رجوع", callback_data="customer_products")]
    ]

    # إرسال الصورة إذا موجودة
    image_url = product.get('image_url')
    if image_url:
        try:
            await query.message.reply_photo(
                photo=image_url,
                caption=message,
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            await query.message.delete()
        except:
            await query.edit_message_text(
                message,
                parse_mode='Markdown',
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
    else:
        await query.edit_message_text(
            message,
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(keyboard)
        )


# ======================
# CUSTOMER: CART
# ======================
async def add_to_cart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """إضافة منتج للسلة"""
    query = update.callback_query
    await query.answer()

    chat_id = query.message.chat.id
    product_id = query.data.split("_")[3]

    # إنشاء أو تحديث السلة
    if 'cart' not in context.user_data:
        context.user_data['cart'] = {}

    cart = context.user_data['cart']

    if product_id in cart:
        cart[product_id] += 1
    else:
        cart[product_id] = 1

    product = db.get_product_by_id(product_id)

    await query.answer(f"✅ تمت إضافة {product['name']} للسلة!")

    keyboard = [
        [InlineKeyboardButton("🛒 عرض السلة", callback_data="view_cart")],
        [InlineKeyboardButton("🔙 متابعة التسوق", callback_data="customer_products")]
    ]

    await query.edit_message_text(
        f"✅ تمت إضافة *{product['name']}* للسلة!\n\n"
        f"الكمية الحالية: {cart[product_id]}",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def view_cart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """عرض السلة"""
    query = update.callback_query
    await query.answer()

    cart = context.user_data.get('cart', {})

    if not cart:
        await query.edit_message_text(
            "🛒 السلة فارغة!",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔙 رجوع", callback_data="customer_menu")
            ]])
        )
        return

    message = "🛒 *سلة التسوق:*\n\n"
    total = 0

    for product_id, quantity in cart.items():
        product = db.get_product_by_id(product_id)
        if product:
            price = float(product['price'])
            subtotal = price * quantity
            total += subtotal

            message += f"• *{product['name']}*\n"
            message += f"  💰 {price} دج × {quantity} = {subtotal} دج\n\n"

    message += f"\n💰 *المجموع الكلي: {total:.2f} دج*"

    keyboard = [
        [InlineKeyboardButton("✅ إتمام الطلب", callback_data="checkout")],
        [InlineKeyboardButton("🗑 إفراغ السلة", callback_data="clear_cart")],
        [InlineKeyboardButton("🔙 متابعة التسوق", callback_data="customer_products")]
    ]

    await query.edit_message_text(
        message,
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def clear_cart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """إفراغ السلة"""
    query = update.callback_query
    await query.answer()

    context.user_data['cart'] = {}

    await query.edit_message_text(
        "✅ تم إفراغ السلة!",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🔙 رجوع", callback_data="customer_menu")
        ]])
    )


# ======================
# CUSTOMER: CHECKOUT
# ======================
async def start_checkout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """بدء عملية الشراء"""
    query = update.callback_query
    await query.answer()

    chat_id = query.message.chat.id
    cart = context.user_data.get('cart', {})

    if not cart:
        await query.edit_message_text("❌ السلة فارغة!")
        return

    db.set_customer_state(chat_id, "checkout_name")

    await query.edit_message_text("أرسل اسمك الكامل:")


async def handle_checkout_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """حفظ اسم الزبون"""
    chat_id = update.effective_chat.id
    customer_name = update.message.text

    context.user_data['customer_name'] = customer_name
    db.set_customer_state(chat_id, "checkout_phone")

    await update.message.reply_text("أرسل رقم هاتفك:")


async def handle_checkout_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """حفظ رقم الهاتف"""
    chat_id = update.effective_chat.id
    customer_phone = update.message.text

    context.user_data['customer_phone']


async def handle_checkout_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """حفظ رقم الهاتف وإنهاء الطلب"""
    chat_id = update.effective_chat.id
    customer_phone = update.message.text

    context.user_data['customer_phone'] = customer_phone

    # إنشاء الطلبات
    cart = context.user_data.get('cart', {})
    customer_name = context.user_data.get('customer_name')

    total = 0
    order_ids = []

    for product_id, quantity in cart.items():
        product = db.get_product_by_id(product_id)
        if product:
            price = float(product['price'])
            total_price = price * quantity
            total += total_price

            # حفظ الطلب
            order_id = db.add_order(
                customer_name=customer_name,
                customer_phone=customer_phone,
                product_id=product_id,
                product_name=product['name'],
                quantity=quantity,
                total_price=total_price,
                status="pending"
            )
            order_ids.append(order_id)

    # إرسال إشعار للأدمن
    admin_message = f"🔔 *طلب جديد!*\n\n"
    admin_message += f"👤 الزبون: {customer_name}\n"
    admin_message += f"📞 الهاتف: {customer_phone}\n\n"
    admin_message += f"📦 المنتجات:\n"

    for product_id, quantity in cart.items():
        product = db.get_product_by_id(product_id)
        if product:
            admin_message += f"• {product['name']} × {quantity}\n"

    admin_message += f"\n💰 المجموع: {total:.2f} دج"

    for admin_id in ADMIN_CHAT_IDS:
        try:
            await context.bot.send_message(
                chat_id=admin_id,
                text=admin_message,
                parse_mode='Markdown'
            )
        except:
            pass

    # تنظيف البيانات
    context.user_data.clear()
    db.reset_customer_state(chat_id)

    # رسالة للزبون
    await update.message.reply_text(
        f"✅ *تم استلام طلبك بنجاح!*\n\n"
        f"رقم الطلب: #{order_ids[0]}\n"
        f"المجموع: {total:.2f} دج\n\n"
        f"سيتم التواصل معك قريباً. شكراً لك! 🙏",
        parse_mode='Markdown',
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🔙 العودة للقائمة", callback_data="customer_menu")
        ]])
    )


# ======================
# CALLBACK QUERY ROUTER
# ======================
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج الأزرار الرئيسي"""
    query = update.callback_query
    await query.answer()

    data = query.data
    chat_id = query.message.chat.id

    # Admin Menu
    if data == "products":
        await query.edit_message_text(
            "📦 قائمة المنتجات:",
            reply_markup=products_menu_keyboard()
        )

    elif data == "add_product":
        await start_add_product(update, context)

    elif data == "product_list":
        await view_products(update, context)

    elif data == "edit_product":
        await show_edit_products_list(update, context)

    elif data == "delete_product":
        await show_delete_products_list(update, context)

    elif data.startswith("show_product_"):
        await show_product_edit_menu(update, context)

    elif data.startswith("btn_edit_"):
        await start_edit_field(update, context)

    elif data.startswith("delete_confirm_"):
        await confirm_delete_product(update, context)

    elif data.startswith("delete_yes_"):
        await delete_product(update, context)

    elif data == "orders":
        await view_orders(update, context)

    elif data == "stats":
        await view_stats(update, context)

    elif data in ["available_yes", "available_no"]:
        state_data = db.get_admin_state(chat_id)
        if state_data.get('state') == "add_available":
            await finish_add_product(update, context)
        elif state_data.get('state') == "edit_available":
            # معالجة تعديل التوفر
            product_id = state_data.get('product_id')
            available = "yes" if data == "available_yes" else "no"
            db.update_product(product_id, 'available', available)
            db.reset_admin_state(chat_id)

            await query.edit_message_text(
                "✅ تم تحديث حالة التوفر بنجاح!",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("🔙 رجوع", callback_data="edit_product")
                ]])
            )

    # Customer Menu
    elif data == "customer_menu":
        await query.edit_message_text(
            "مرحباً بك في متجر Budac! 🛍️",
            reply_markup=customer_menu_keyboard()
        )

    elif data == "customer_products":
        await customer_view_products(update, context)

    elif data.startswith("view_product_"):
        await view_product_details(update, context)

    elif data.startswith("add_to_cart_"):
        await add_to_cart(update, context)

    elif data == "view_cart":
        await view_cart(update, context)

    elif data == "clear_cart":
        await clear_cart(update, context)

    elif data == "checkout":
        await start_checkout(update, context)

    # Back buttons
    elif data == "back_to_menu":
        if chat_id in ADMIN_CHAT_IDS:
            await query.edit_message_text(
                "مرحباً بك في لوحة التحكم الإدارية! 🎛️",
                reply_markup=admin_menu_keyboard()
            )
        else:
            await query.edit_message_text(
                "مرحباً بك في متجر Budac! 🛍️",
                reply_markup=customer_menu_keyboard()
            )


# ======================
# MESSAGE HANDLER
# ======================
async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج الرسائل النصية"""
    chat_id = update.effective_chat.id

    # معالجة حالات الأدمن
    if chat_id in ADMIN_CHAT_IDS:
        state_data = db.get_admin_state(chat_id)
        state = state_data.get('state')

        if state == "add_name":
            await handle_add_name(update, context)
        elif state == "add_price":
            await handle_add_price(update, context)
        elif state == "add_description":
            await handle_add_description(update, context)
        elif state == "add_image":
            await handle_add_image(update, context)
        elif state and state.startswith("edit_"):
            await handle_edit_field(update, context)

    # معالجة حالات الزبون
    else:
        state_data = db.get_customer_state(chat_id)
        state = state_data.get('state')

        if state == "checkout_name":
            await handle_checkout_name(update, context)
        elif state == "checkout_phone":
            await handle_checkout_phone(update, context)
