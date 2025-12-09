import requests
from datetime import datetime

# Telegram Configuration
TELEGRAM_BOT_TOKEN = "8504022022:AAGWPurms1GYMT2CUyVllj0iq3X_cs_juts"
TELEGRAM_CHAT_ID = "1363607770"

def send_telegram_message(message: str) -> bool:
    """Send a message via Telegram bot"""
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message,
            "parse_mode": "HTML"
        }
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        print("✅ Telegram message sent successfully!")
        return True
    except Exception as e:
        print(f"❌ Failed to send Telegram message: {e}")
        return False

if __name__ == "__main__":
    print("Testing Telegram notification...\n")
    
    # Sample trade closed message
    test_message = (
        f"🔔 <b>Trade Closed - TEST</b>\n\n"
        f"📊 <b>Asset:</b> AAPL\n"
        f"💰 <b>Profit:</b> 2.50% ($5.75)\n"
        f"📈 <b>Entry Price:</b> $150.25\n"
        f"📉 <b>Exit Price:</b> $154.00\n"
        f"🔢 <b>Quantity:</b> 1.5000\n"
        f"⏰ <b>Time:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )
    
    send_telegram_message(test_message)
