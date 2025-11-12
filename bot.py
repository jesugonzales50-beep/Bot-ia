import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from gtts import gTTS
from moviepy.editor import TextClip, AudioFileClip, CompositeVideoClip
from PIL import Image, ImageDraw, ImageFont

BOT_TOKEN = os.getenv("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🎬 Generar Clip IA", callback_data="clip")],
        [InlineKeyboardButton("🖼️ Generar Imagen IA", callback_data="imagen")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("👋 Hola, soy tu bot IA.\nElige una opción:", reply_markup=reply_markup)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "clip":
        await query.edit_message_text("🎥 Escribe el texto o prompt para tu video IA:")
        context.user_data["modo"] = "clip"

    elif query.data == "imagen":
        await query.edit_message_text("🖼️ Escribe el texto o prompt para tu imagen IA:")
        context.user_data["modo"] = "imagen"

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    modo = context.user_data.get("modo")

    if modo == "clip":
        prompt = update.message.text
        await update.message.reply_text("🎬 Generando video... espera un momento.")

        voz_path = "voz.mp3"
        tts = gTTS(prompt, lang="es")
        tts.save(voz_path)

        txt = TextClip(prompt, fontsize=70, color='white', size=(720, 1280), bg_color='black')
        txt = txt.set_duration(5)

        audio = AudioFileClip(voz_path)
        final = txt.set_audio(audio)

        final.write_videofile("video.mp4", fps=24, codec='libx264', audio_codec='aac')

        await update.message.reply_video(video=open("video.mp4", "rb"))
        os.remove("voz.mp3")
        os.remove("video.mp4")

    elif modo == "imagen":
        prompt = update.message.text
        await update.message.reply_text("🖼️ Generando imagen...")

        img = Image.new("RGB", (720, 1280), color=(20, 20, 20))
        draw = ImageDraw.Draw(img)
        font = ImageFont.load_default()
        draw.text((50, 600), prompt, fill=(255, 255, 255), font=font)
        img.save("imagen.jpg")

        await update.message.reply_photo(photo=open("imagen.jpg", "rb"))
        os.remove("imagen.jpg")

    else:
        await update.message.reply_text("⚙️ Usa /start para comenzar.")

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    print("✅ Bot en ejecución...")
    app.run_polling()

if __name__ == "__main__":
    main()
