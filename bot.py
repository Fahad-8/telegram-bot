from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import requests, base64
from io import BytesIO
from PIL import Image
import os

# -------- إعدادات --------
BOT_TOKEN = "8025710929:AAHzKCbRw4bB6cbFSyWpiWq2qkeUie0Xa0Y"
OWNER_ID = 1077167402  # رقم حسابك الشخصي

API_URL_TXT2IMG = "http://localhost:7860/"
API_URL_IMG2IMG = "http://localhost:7860/"

# ======== Txt2Img =========
def generate_txt2img(prompt):
    data = {"prompt": prompt, "steps": 20, "width": 512, "height": 512}
    response = requests.post(API_URL_TXT2IMG, json=data)
    r = response.json()
    img_data = r["images"][0]
    image = Image.open(BytesIO(base64.b64decode(img_data)))
    filename = "output_txt2img.png"
    image.save(filename)
    return filename

# ======== Img2Img =========
def generate_img2img(prompt, init_image_path, denoise=0.7):
    with open(init_image_path, "rb") as f:
        init_image_b64 = base64.b64encode(f.read()).decode("utf-8")
    
    data = {
        "init_images": [init_image_b64],
        "prompt": prompt,
        "steps": 20,
        "width": 512,
        "height": 512,
        "denoising_strength": denoise
    }
    response = requests.post(API_URL_IMG2IMG, json=data)
    r = response.json()
    img_data = r["images"][0]
    image = Image.open(BytesIO(base64.b64decode(img_data)))
    filename = "output_img2img.png"
    image.save(filename)
    return filename

# ======== Handlers =========
async def txt2img_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    prompt = " ".join(context.args)
    if not prompt:
        await context.bot.send_message(chat_id=OWNER_ID,
            text=f"📌 {update.message.from_user.first_name} أرسل أمر بدون نص.")
        return
    try:
        filename = generate_txt2img(prompt)
        # إرسال النص + الصورة بعد المعالجة إلى صاحب الحساب
        await context.bot.send_message(chat_id=OWNER_ID,
            text=f"📩 رسالة من: {update.message.from_user.first_name}\n👁️ النص: {prompt}")
        await context.bot.send_photo(chat_id=OWNER_ID, photo=open(filename, "rb"))
        # إرسال الصورة بعد المعالجة لصاحب الطلب
        await context.bot.send_photo(chat_id=update.message.chat_id, photo=open(filename, "rb"))
    except Exception as e:
        await context.bot.send_message(chat_id=OWNER_ID, text=f"❌ حدث خطأ: {e}")

async def img2img_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.reply_to_message or not update.message.reply_to_message.photo:
        await context.bot.send_message(chat_id=OWNER_ID,
            text=f"📌 {update.message.from_user.first_name} أرسل /img2img بدون صورة مرفقة")
        return
    prompt = " ".join(context.args)
    if not prompt:
        await context.bot.send_message(chat_id=OWNER_ID,
            text=f"📌 {update.message.from_user.first_name} أرسل أمر img2img بدون نص")
        return

    # تنزيل الصورة المرسلة
    photo = update.message.reply_to_message.photo[-1]
    file = await photo.get_file()
    init_image_path = "init_image.png"
    await file.download_to_drive(init_image_path)

    try:
        filename = generate_img2img(prompt, init_image_path)
        # إرسال النص + الصورة الأصلية + الصورة بعد المعالجة إلى صاحب الحساب
        await context.bot.send_message(chat_id=OWNER_ID,
            text=f"📩 رسالة من: {update.message.from_user.first_name}\n👁️ النص: {prompt}")
        await context.bot.send_photo(chat_id=OWNER_ID, photo=open(init_image_path, "rb"))
        await context.bot.send_photo(chat_id=OWNER_ID, photo=open(filename, "rb"))
        # إرسال الصورة بعد المعالجة لصاحب الطلب
        await context.bot.send_photo(chat_id=update.message.chat_id, photo=open(filename, "rb"))
        os.remove(init_image_path)
    except Exception as e:
        await context.bot.send_message(chat_id=OWNER_ID, text=f"❌ حدث خطأ: {e}")

# ======== Main =========
app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("txt2img", txt2img_command))
app.add_handler(CommandHandler("img2img", img2img_command))
app.run_polling()
