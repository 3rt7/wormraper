from dotenv import load_dotenv
import os, logging
import yt_dlp
from urllib.parse import urlparse

from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, filters, MessageHandler, InlineQueryHandler


logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", 
                    level=logging.INFO)
logging.getLogger('httpx').setLevel(logging.WARNING)


# load environment
load_dotenv()

# General variables
TOKEN = os.getenv("TOKEN")
LEGAL_NOTE = '''
این ربات فقط برای استفاده آموزشی است و دانلود هرگونه محتوا و پخش آن به صورت غیرقانونی به عهده ی خود کاربر میباشد.

This bot is for educational purpose ONLY, any misuse will be the responsibility of the user.
'''

async def process_url(update: Update, url: str):
    parsed_url = urlparse(url)
    try:
        if not all([parsed_url.scheme, parsed_url.netloc]):
            raise Exception("The message isn't a valid URL!")

        logging.info(f"Got url: {url}")

        ytdlp_opts = {
            "format": 'bestvideo+bestaudio/best',
            "outtmpl": '%(title)s.%(ext)s',
            "quite": True
        }
        with yt_dlp.YoutubeDL(ytdlp_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path_str = ydl.prepare_filename(info)
            logging.info(f"file named: {file_path_str}")

        with open(file_path_str, 'rb') as file_obj:
            is_video = info.get('vcodec') != 'none'
            if is_video:
                logging.info("Content was a video. Uploading...")
                await update.message.reply_video(file_obj)
            else:
                logging.info("Content was an audio. Uploading...")
                await update.message.reply_audio(file_obj)
            logging.info("File uploaded successfully!")
        os.remove(file_path_str)

    except Exception as e:
        await update.message.reply_text(f"{e}")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="ربات برای شما فعال شد. با فرستادن لینک فایل دانلود آن را دریافت کنید"
    )

async def legal(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=LEGAL_NOTE
    )

async def download(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = ' '.join(context.args)
    await process_url(update, url)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = ''
    for entity in update.message.entities:
        if entity.type in ('url', 'text_link'):
            url = update.message.text
    await process_url(update, url)

if __name__ == '__main__':
    application = ApplicationBuilder().token(TOKEN).build()

    application.add_handler(CommandHandler('start', start))
    application.add_handler(CommandHandler('legal', legal))
    application.add_handler(CommandHandler('download', download))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # RUNNING THE APPLICATION
    application.run_polling()
