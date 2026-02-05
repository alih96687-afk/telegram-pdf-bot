import os
import uuid
from PIL import Image
from telegram.ext import Updater, MessageHandler, Filters

TOKEN = os.environ.get("8003545781:AAFCQL8fqiQh5wv5WIdoQ-oF-A-iu5FrXoE")

# نخزن صور كل مستخدم هنا
user_images = {}

# ============ ضغط الصورة ============
def compress_image(input_path):
    img = Image.open(input_path)
    img = img.convert("RGB")

    compressed_path = input_path.replace(".jpg", "_c.jpg")

    img.save(compressed_path, optimize=True, quality=60)
    return compressed_path


# ============ استقبال الصور ============
def handle_photo(update, context):
    user_id = update.message.from_user.id

    # إنشاء مجلد خاص لكل مستخدم
    folder = f"files/{user_id}"
    os.makedirs(folder, exist_ok=True)

    photo = update.message.photo[-1]
    file = photo.get_file()

    # اسم خاص للصورة
    filename = f"{uuid.uuid4()}.jpg"
    path = os.path.join(folder, filename)

    file.download(path)

    # ضغط الصورة
    compressed = compress_image(path)

    # حفظ الصورة ضمن قائمة المستخدم فقط
    if user_id not in user_images:
        user_images[user_id] = []

    user_images[user_id].append(compressed)

    update.message.reply_text("✅ تم حفظ الصورة. ارسل المزيد أو اكتب /pdf للتحويل.")


# ============ تحويل الصور إلى PDF ============
def make_pdf(update, context):
    user_id = update.message.from_user.id

    if user_id not in user_images or len(user_images[user_id]) == 0:
        update.message.reply_text("❌ ماكو صور محفوظة.")
        return

    images = user_images[user_id]

    folder = f"files/{user_id}"
    output_pdf = os.path.join(folder, "result.pdf")

    img_list = [Image.open(img).convert("RGB") for img in images]

    first = img_list[0]
    rest = img_list[1:]

    first.save(output_pdf, save_all=True, append_images=rest)

    # حجم الملف
    size_mb = os.path.getsize(output_pdf) / (1024 * 1024)

    if size_mb > 45:
        update.message.reply_text("❌ الملف كبير جدًا، قلل عدد الصور.")
        return

    update.message.reply_document(open(output_pdf, "rb"))

    # تنظيف بعد الإرسال
    user_images[user_id] = []

    update.message.reply_text("✅ تم التحويل بنجاح.")


# ============ تشغيل البوت ============
def main():
    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(MessageHandler(Filters.photo, handle_photo))
    dp.add_handler(MessageHandler(Filters.command & Filters.regex("pdf"), make_pdf))

    updater.start_polling()
    updater.idle()


if __name__ == "__main__":
    main()
