import logging
import os
import requests
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters

# 1. Load environment variables from .env file
load_dotenv()

# Get tokens from environment variables
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
IMGBB_API_KEY = os.getenv("IMGBB_API_KEY")

# 2. Configure logging to see what's happening
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Answers the /start command."""
    await update.message.reply_text(
        "👋 **Hello! I'm your Image Upload Bot.**\n\n"
        "Send me any photo, and I will upload it to ImgBB and give you a public link!",
        parse_mode="Markdown"
    )

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    This function handles messages containing photos.
    It downloads the photo, uploads it to ImgBB, and returns the link.
    """
    # Notify the user that we are processing
    processing_msg = await update.message.reply_text("🚀 Processing your image... Please wait.")

    try:
        # Get the highest resolution version of the photo
        photo = update.message.photo[-1]
        
        # Download the photo file from Telegram
        file = await context.bot.get_file(photo.file_id)
        
        # We can download it into memory as bytes
        image_bytes = await file.download_as_bytearray()

        # 3. Upload to ImgBB using their API
        # URL: https://api.imgbb.com/1/upload
        # Params: key (API Key)
        # Body: image (file data)
        response = requests.post(
            "https://api.imgbb.com/1/upload",
            params={"key": IMGBB_API_KEY},
            files={"image": ("image.jpg", image_bytes)}
        )

        # Check if upload was successful
        if response.status_code == 200:
            data = response.json()
            image_url = data["data"]["url"] # This is the direct public link
            
            # 4. Send the link back to the user
            await processing_msg.edit_text(
                f"✅ **Success!** Your image is now public.\n\n"
                f"🔗 **Link:** {image_url}",
                parse_mode="Markdown"
            )
        else:
            await processing_msg.edit_text("❌ Failed to upload to ImgBB. Please check your API Key.")
            logging.error(f"ImgBB Error: {response.text}")

    except Exception as e:
        await processing_msg.edit_text(f"⚠️ An error occurred: {str(e)}")
        logging.error(f"Error handling photo: {e}")

if __name__ == '__main__':
    # 5. Initialize the Bot
    if not TELEGRAM_BOT_TOKEN or not IMGBB_API_KEY:
        print("❌ ERROR: TELEGRAM_BOT_TOKEN or IMGBB_API_KEY is missing in .env file!")
        exit(1)

    print("🤖 Telegram Image Bot is starting...")
    
    # Create the application and add the handler
    application = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Add handler for /start command
    from telegram.ext import CommandHandler
    application.add_handler(CommandHandler("start", start))
    
    # We only care about PHOTO messages
    photo_handler = MessageHandler(filters.PHOTO, handle_photo)
    application.add_handler(photo_handler)
    
    print("✅ Bot is online and waiting for images!")
    
    # Start the bot
    application.run_polling()
