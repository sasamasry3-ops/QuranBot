import telebot
‎from telebot import types
‎import requests
‎import random
‎import os
‎import datetime
‎import json
‎
‎# ------------------- التوكن والمالك ------------------- #
‎TOKEN = os.environ.get("TOKEN")
‎ADMIN_ID = 123456789  # حط رقمك هنا
‎bot = telebot.TeleBot(TOKEN)
‎
‎USERS_FILE = "users.json"  # حفظ بيانات المستخدمين
‎
‎# ------------------ حفظ وقراءة المستخدمين ------------------ #
‎def load_users():
‎    if os.path.exists(USERS_FILE):
‎        with open(USERS_FILE, "r") as f:
‎            return json.load(f)
‎    return {}
‎
‎def save_users(users):
‎    with open(USERS_FILE, "w") as f:
‎        json.dump(users, f)
‎
‎def register_user(user_id):
‎    users = load_users()
‎    if str(user_id) not in users:
‎        users[str(user_id)] = {"last_juz": 0}
‎        save_users(users)
‎
‎# ------------------ القرآن ------------------ #
‎def random_ayah():
‎    r = requests.get("https://api.alquran.cloud/v1/ayah/random").json()
‎    ayah = r['data']['text']
‎    surah = r['data']['surah']['englishName']
‎    return f"📖 {ayah}\n\n🔹 {surah}"
‎
‎def get_surah(number):
‎    r = requests.get(f"https://api.alquran.cloud/v1/surah/{number}").json()
‎    name = r['data']['name']
‎    ayat = "\n".join([a['text'] for a in r['data']['ayahs']])
‎    return f"📖 سورة {name}\n\n{ayat[:3500]}"
‎
‎def get_surah_by_name(name):
‎    r = requests.get("https://api.alquran.cloud/v1/surah").json()
‎    for s in r['data']:
‎        if name in s['name']:
‎            return get_surah(s['number'])
‎    return "❌ لم يتم العثور على السورة"
‎
‎def next_juz(user_id):
‎    users = load_users()
‎    last = users[str(user_id)].get("last_juz", 0)
‎    juz = (last % 30) + 1
‎    r = requests.get(f"https://api.alquran.cloud/v1/juz/{juz}").json()
‎    ayat = "\n".join([a['text'] for a in r['data']['ayahs'][:10]])
‎    users[str(user_id)]["last_juz"] = juz
‎    save_users(users)
‎    return f"🕌 ورد اليوم - جزء {juz}\n\n{ayat}"
‎
‎# ------------------ الأحاديث ------------------ #
‎def random_hadith():
‎    book = random.choice(["bukhari", "muslim", "tirmidzi"])
‎    r = requests.get(f"https://api.hadith.sutanlab.id/books/{book}?range=1-300").json()
‎    h = random.choice(r['data']['hadiths'])
‎    return f"📜 حديث من {book}:\n\n{h['arab']}"
‎
‎# ------------------ الأذكار ------------------ #
‎azkar = [
‎"🌅 سبحان الله وبحمده سبحان الله العظيم",
‎"🌙 لا إله إلا الله وحده لا شريك له له الملك وله الحمد وهو على كل شيء قدير",
‎"🤲 اللهم صل وسلم على نبينا محمد"
‎]
‎
‎# ------------------ تلاوة صوتية ------------------ #
‎def surah_audio(number):
‎    # صوت الشيخ ماهر المعيقلي
‎    return f"https://server8.mp3quran.net/maher/{str(number).zfill(3)}.mp3"
‎
‎# ------------------ واجهة البوت ------------------ #
‎@bot.message_handler(commands=['start'])
‎def start(message):
‎    register_user(message.chat.id)
‎    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
‎    markup.row("📖 آية", "📜 حديث")
‎    markup.row("📚 سورة برقم", "🔎 سورة بالاسم")
‎    markup.row("🎧 استمع لسورة", "🕌 ورد اليوم")
‎    markup.row("🌅 ذكر")
‎    bot.send_message(message.chat.id, "🌿 مرحبًا بك في بوت القرآن المتكامل", reply_markup=markup)
‎
‎# ------------------ الرد على الأزرار ------------------ #
‎@bot.message_handler(func=lambda m: True)
‎def handle(message):
‎    register_user(message.chat.id)
‎    text = message.text
‎
‎    if text == "📖 آية":
‎        bot.send_message(message.chat.id, random_ayah())
‎
‎    elif text == "📜 حديث":
‎        bot.send_message(message.chat.id, random_hadith())
‎
‎    elif text == "🕌 ورد اليوم":
‎        bot.send_message(message.chat.id, next_juz(message.chat.id))
‎
‎    elif text == "🌅 ذكر":
‎        bot.send_message(message.chat.id, random.choice(azkar))
‎
‎    elif text == "📚 سورة برقم":
‎        msg = bot.send_message(message.chat.id, "اكتب رقم السورة (1-114)")
‎        bot.register_next_step_handler(msg, send_surah)
‎
‎    elif text == "🔎 سورة بالاسم":
‎        msg = bot.send_message(message.chat.id, "اكتب اسم السورة")
‎        bot.register_next_step_handler(msg, search_surah)
‎
‎    elif text == "🎧 استمع لسورة":
‎        msg = bot.send_message(message.chat.id, "اكتب رقم السورة للاستماع")
‎        bot.register_next_step_handler(msg, send_audio)
‎
‎# ------------------ الدوال المساعدة ------------------ #
‎def send_surah(message):
‎    try:
‎        num = int(message.text)
‎        if 1 <= num <= 114:
‎            bot.send_message(message.chat.id, get_surah(num))
‎        else:
‎            bot.send_message(message.chat.id, "❌ رقم غير صحيح")
‎    except:
‎        bot.send_message(message.chat.id, "❌ اكتب رقم فقط")
‎
‎def search_surah(message):
‎    bot.send_message(message.chat.id, get_surah_by_name(message.text))
‎
‎def send_audio(message):
‎    try:
‎        num = int(message.text)
‎        if 1 <= num <= 114:
‎            bot.send_audio(message.chat.id, surah_audio(num))
‎        else:
‎            bot.send_message(message.chat.id, "❌ رقم غير صحيح")
‎    except:
‎        bot.send_message(message.chat.id, "❌ اكتب رقم فقط")
‎
‎# ------------------ لوحة تحكم المالك ------------------ #
‎@bot.message_handler(commands=['admin'])
‎def admin_panel(message):
‎    if message.chat.id == ADMIN_ID:
‎        users = load_users()
‎        bot.send_message(message.chat.id, f"👑 لوحة التحكم\nعدد المستخدمين: {len(users)}\n\nلإرسال رسالة للجميع:\n/send نص الرسالة")
‎
‎@bot.message_handler(commands=['send'])
‎def broadcast(message):
‎    if message.chat.id == ADMIN_ID:
‎        msg = message.text.replace("/send ", "")
‎        users = load_users()
‎        for u in users:
‎            try:
‎                bot.send_message(u, msg)
‎            except:
‎                pass
‎        bot.send_message(message.chat.id, "✅ تم الإرسال للجميع")
‎
‎# ------------------ تشغيل البوت ------------------ #
‎print("🔥 البوت المطور شغال")
‎bot.infinity_polling()
‎
