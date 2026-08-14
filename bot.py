import os
import requests
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
import asyncio

# ضع التوكن الخاص ببوت تلغرام هنا أو في متغيرات البيئة
BOT_TOKEN = "8628256032:AAGi2vslg9JxZlL-2V9X4zRHqrKDWSOS_Y8"
# سجل في موقع ocr.space واحصل على مفتاح مجاني وضعه هنا
OCR_API_KEY = "ocr.space"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# دالة إرسال الصورة إلى API الـ OCR لاستخراج موديل الجهاز
def extract_text_from_image(image_url):
    payload = {
        'url': image_url,
        'apikey': OCR_API_KEY,
        'language': 'eng', # أجهزة الشبكات تكون بالإنجليزية دائماً
        'isOverlayRequired': False
    }
    try:
        response = requests.post('https://ocr.space', data=payload)
        result = response.json()
        if result.get("OCRExitCode") == 1:
            parsed_text = result["ParsedResults"][0]["ParsedText"]
            return parsed_text
        return None
    except Exception as e:
        print(f"OCR Error: {e}")
        return None

# دالة البحث عن مواصفات أجهزة الشبكات والإلكترونيات
def fetch_device_specs(query):
    # تنظيف النص (أخذ أول سطرين أو الكلمات الرئيسية التي تشبه الموديلات)
    clean_query = " ".join(query.split()[:5]) # تركيز البحث على أول 5 كلمات لمنع التشتت
    
    # استخدام DuckDuckGo Instant Answer API (مجاني ومفتوح بدون حظر)
    search_url = f"https://duckduckgo.com{clean_query}+datasheet+specs&format=json"
    
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(search_url, headers=headers)
        data = response.json()
        
        # إذا وجد معلومات مباشرة (Abstract)
        if data.get("AbstractText"):
            return f"📋 **المواصفات المستخرجة:**\n\n{data['AbstractText']}\n\n🔗 لمزيد من التفاصيل: {data.get('AbstractURL')}"
        
        # حل بديل إذا لم يجد إجابة مباشرة: توجيه المستخدم برابط بحث دقيق
        google_link = f"https://google.com{clean_query}+pdf+specs+datasheet"
        return f"🔍 تم التعرف على الموديل: `{clean_query}`\n\nلم نجد خلاصة فورية، ولكن يمكنك تحميل كتيب المواصفات (Datasheet/PDF) مباشرة عبر الرابط التالي:\n🔗 {google_link}"
    except Exception as e:
        return f"عذراً، حدث خطأ أثناء البحث عن الموديل `{clean_query}`."

@dp.message(Command("start"))
async def start_cmd(message: types.Message):
    await message.reply("أهلاً بك! 🤖\nقم بتصوير ملصق البيانات الخلفي لجهاز الشبكات أو الإلكترونيات (بحيث يكون اسم الموديل واضحاً)، وسأقوم بجلب مواصفاته فوراً.")

@dp.message(F.photo)
async def process_image(message: types.Message):
    await message.reply("⏳ جاري تحميل الصورة ومعالجتها...")
    
    # الحصول على رابط الصورة مباشرة من سيرفرات تلغرام لإرساله للـ OCR
    photo_file = await bot.get_file(message.photo[-1].file_id)
    photo_url = f"https://telegram.org{BOT_TOKEN}/{photo_file.file_path}"
    
    # 1. استخراج النص
    detected_text = extract_text_from_image(photo_url)
    
    if not detected_text or detected_text.strip() == "":
        await message.reply("❌ لم أتمكن من قراءة النص داخل الصورة. تأكد من أن الإضاءة جيدة وأن الموديل مكتوب بشكل واضح.")
        return
    
    # 2. البحث عن المواصفات
    specs_result = fetch_device_specs(detected_text)
    
    # 3. إرسال النتيجة للمستخدم
    await message.reply(specs_result, parse_mode="Markdown")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
  
