import os
import asyncio
import io
import logging
from datetime import datetime
import aiohttp
import matplotlib.pyplot as plt
from dotenv import load_dotenv
from telegram import Bot
from telegram.error import TelegramError

# Load environment variables
load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")

if not TELEGRAM_TOKEN or not CHANNEL_ID:
    raise ValueError("TELEGRAM_TOKEN and CHANNEL_ID must be set in .env file")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Constants
PRICE_THRESHOLD = 1000
CHECK_INTERVAL_SECONDS = 60
TRENDING_INTERVAL_SECONDS = 24 * 60 * 60
NEWS_INTERVAL_SECONDS = 6 * 60 * 60

# Global state
last_alerted_price = None

async def fetch_btc_price(session: aiohttp.ClientSession) -> float:
    url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"
    async with session.get(url) as response:
        response.raise_for_status()
        data = await response.json()
        return float(data["bitcoin"]["usd"])

async def fetch_btc_chart(session: aiohttp.ClientSession) -> io.BytesIO:
    url = "https://api.coingecko.com/api/v3/coins/bitcoin/market_chart?vs_currency=usd&days=1"
    async with session.get(url) as response:
        response.raise_for_status()
        data = await response.json()
        
        prices = data["prices"]
        times = [datetime.fromtimestamp(p[0] / 1000) for p in prices]
        values = [p[1] for p in prices]

        plt.figure(figsize=(10, 5))
        plt.plot(times, values, color="blue", linewidth=2)
        plt.title("Bitcoin (BTC) Price - Last 24 Hours")
        plt.xlabel("Time")
        plt.ylabel("Price (USD)")
        plt.grid(True, linestyle="--", alpha=0.7)
        plt.tight_layout()

        buf = io.BytesIO()
        plt.savefig(buf, format="png")
        buf.seek(0)
        plt.close()
        
        return buf

async def fetch_trending(session: aiohttp.ClientSession) -> str:
    url = "https://api.coingecko.com/api/v3/search/trending"
    async with session.get(url) as response:
        response.raise_for_status()
        data = await response.json()
        
        coins = data.get("coins", [])[:10]
        if not coins:
            return "No trending coins found at the moment."
            
        message = "🔥 Top 10 Trending Coins on CoinGecko:\n\n"
        for i, item in enumerate(coins, 1):
            coin = item["item"]
            message += f"{i}. {coin['name']} ({coin['symbol'].upper()}) - Rank: {coin.get('market_cap_rank', 'N/A')}\n"
            
        return message

async def fetch_news(session: aiohttp.ClientSession) -> str:
    # CoinGecko News API Endpoint
    url = "https://api.coingecko.com/api/v3/news"
    try:
        async with session.get(url) as response:
            response.raise_for_status()
            data = await response.json()
            
            news_items = data.get("data", [])[:5]
            if not news_items:
                return "📰 No recent crypto news found."
                
            message = "📰 Crypto News Summary:\n\n"
            for item in news_items:
                message += f"🔹 {item['title']}\n"
                
            return message
    except aiohttp.ClientResponseError as e:
        if e.status == 404:
            return "📰 News endpoint is currently unavailable on this CoinGecko API tier."
        raise e

async def check_price_loop(bot: Bot):
    global last_alerted_price
    
    headers = {"accept": "application/json"}
    
    async with aiohttp.ClientSession(headers=headers) as session:
        while True:
            try:
                current_price = await fetch_btc_price(session)
                
                if last_alerted_price is None:
                    last_alerted_price = current_price
                    logger.info(f"Initialized last_alerted_price to {last_alerted_price}")
                    
                    # Startup message
                    await bot.send_message(
                        chat_id=CHANNEL_ID,
                        text=f"🤖 Bot Started! Current BTC: ${current_price:,.2f}"
                    )
                else:
                    price_diff = current_price - last_alerted_price
                    
                    if price_diff >= PRICE_THRESHOLD:
                        # Price went up
                        chart_buf = await fetch_btc_chart(session)
                        message = f"BTC is UP: ${current_price:,.2f} 🟢"
                        await bot.send_photo(
                            chat_id=CHANNEL_ID,
                            photo=chart_buf,
                            caption=message
                        )
                        last_alerted_price = current_price
                        logger.info(f"Alert sent! New last_alerted_price: {last_alerted_price}")
                        
                    elif price_diff <= -PRICE_THRESHOLD:
                        # Price went down
                        chart_buf = await fetch_btc_chart(session)
                        message = f"BTC is DOWN: ${current_price:,.2f} 🔴"
                        await bot.send_photo(
                            chat_id=CHANNEL_ID,
                            photo=chart_buf,
                            caption=message
                        )
                        last_alerted_price = current_price
                        logger.info(f"Alert sent! New last_alerted_price: {last_alerted_price}")
                
                await asyncio.sleep(CHECK_INTERVAL_SECONDS)
                
            except Exception as e:
                logger.error(f"Error in price loop: {e}")
                await asyncio.sleep(30)

async def trending_loop(bot: Bot):
    headers = {"accept": "application/json"}
    async with aiohttp.ClientSession(headers=headers) as session:
        while True:
            try:
                # Wait before the first execution to avoid spamming on startup
                await asyncio.sleep(TRENDING_INTERVAL_SECONDS)
                message = await fetch_trending(session)
                await bot.send_message(chat_id=CHANNEL_ID, text=message)
            except Exception as e:
                logger.error(f"Error in trending loop: {e}")
                await asyncio.sleep(30)

async def news_loop(bot: Bot):
    headers = {"accept": "application/json"}
    async with aiohttp.ClientSession(headers=headers) as session:
        while True:
            try:
                # Wait before the first execution
                await asyncio.sleep(NEWS_INTERVAL_SECONDS)
                message = await fetch_news(session)
                await bot.send_message(chat_id=CHANNEL_ID, text=message)
            except Exception as e:
                logger.error(f"Error in news loop: {e}")
                await asyncio.sleep(30)

async def main():
    logger.info("Starting bot...")
    bot = Bot(token=TELEGRAM_TOKEN)
    
    async with bot:
        # Run all background loops concurrently
        await asyncio.gather(
            check_price_loop(bot),
            trending_loop(bot),
            news_loop(bot)
        )

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user.")
