from database.sheets import db
import traceback

try:
    print("🔍 جاري الاتصال بـ Google Sheets...")

    spreadsheet = db.spreadsheet
    print(f"✅ تم الاتصال بـ: {spreadsheet.title}")

    worksheets = spreadsheet.worksheets()
    print(f"\n📋 الـ Sheets الموجودة ({len(worksheets)}):")

    for idx, ws in enumerate(worksheets):
        # اطبع الاسم بالتفصيل
        print(f"\n   Sheet {idx}:")
        print(f"      العنوان: '{ws.title}'")
        print(f"      الطول: {len(ws.title)}")
        print(f"      الـ repr: {repr(ws.title)}")
        print(f"      الـ bytes: {ws.title.encode('utf-8')}")

    # جرب كل اسم
    print("\n🔍 جاري تجربة فتح الـ sheets...")
    for ws in worksheets:
        try:
            print(f"\n   محاولة فتح: '{ws.title}'")
            sheet = db.get_sheet(ws.title)
            print(f"   ✅ نجح! الـ sheet: {sheet.title}")

            # قراءة البيانات
            all_values = sheet.get_all_values()
            print(f"   📄 عدد الصفوف: {len(all_values)}")
            if all_values:
                print(f"   📄 أول صف: {all_values[0]}")

        except Exception as e:
            print(f"   ❌ فشل: {e}")

except Exception as e:
    print(f"\n❌ خطأ: {e}")
    traceback.print_exc()
