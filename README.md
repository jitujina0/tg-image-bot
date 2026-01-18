# Telegram Image Upload Bot

A simple Python bot that receives images via Telegram, uploads them to [ImgBB](https://api.imgbb.com/), and returns a public sharing link.

## Features
- Handles photo messages automatically.
- Uploads to ImgBB and gets a direct link.
- Friendly `/start` command.
- Built with `python-telegram-bot`.

## Setup
1. Clone the repository.
2. Create a `.env` file based on the template:
   ```env
   TELEGRAM_BOT_TOKEN=your_token_here
   IMGBB_API_KEY=your_key_here
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the bot:
   ```bash
   python bot.py
   ```
