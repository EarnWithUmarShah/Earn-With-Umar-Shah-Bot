# Telegram BTC Alert Bot

A python-based Telegram bot that checks the Bitcoin price every 60 seconds and sends alerts when the price moves up or down by $1000. It also provides daily trending coins and crypto news updates.

## Features
- Real-time BTC price checking via CoinGecko API.
- Live chart generation with `matplotlib` for every alert.
- Daily trending coins report.
- Crypto news updates every 6 hours.
- Fully asynchronous and error-resilient.

## How to Get Telegram Bot Token
1. Open Telegram and search for the **@BotFather** bot.
2. Send the `/newbot` command and follow the instructions to create a new bot.
3. Once created, BotFather will give you a **token** (e.g., `123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ`). Save this token.

## How to Get Channel ID
1. Create a new Channel in Telegram (or use an existing one).
2. **Add your bot as an Administrator** to the channel so it has permission to send messages.
3. To get the Channel ID:
   - For a public channel, you can simply use its username (e.g., `@MyCryptoChannel`).
   - For a private channel, you can use Telegram Web or forward a message to `@userinfobot` or `@GetIDs Bot` to get the numeric ID (it should look like `-1001234567890`).

## Installation

1. Make sure you have Python 3.8+ installed.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy the `.env.example` file to `.env`:
   ```bash
   cp .env.example .env
   ```
   *(On Windows Command Prompt, use `copy .env.example .env`)*
4. Open the `.env` file and replace the placeholder values with your actual `TELEGRAM_TOKEN` and `CHANNEL_ID`.

## How to Run Locally

Run the bot script:
```bash
python bot.py
```
You will see a "Bot Started!" message in your Telegram channel with the current BTC price.

## How to Deploy on Railway.app

1. Create a GitHub repository and push this project's code to it.
2. Go to [Railway.app](https://railway.app/) and create an account.
3. Click on **New Project** > **Deploy from GitHub repo**.
4. Select your repository.
5. Once the project is added, click on the service box, go to **Variables**, and add your environment variables:
   - `TELEGRAM_TOKEN`
   - `CHANNEL_ID`
6. Railway will automatically detect the `requirements.txt` and python files. If it asks for a start command, set it to:
   ```bash
   python bot.py
   ```
7. Your bot will deploy and start running 24/7 automatically.
