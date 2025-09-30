import requests
import schedule
import time
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Configuration
YOUR_EMAIL = "ian.white4207@gmail.com"
YOUR_PASSWORD = "ldpe njgn kuui vtex"
RECIPIENT_EMAIL = "ian.white4207@gmail.com"

COINGECKO_API = "https://api.coingecko.com/api/v3"

def get_small_cap_cryptos():
    try:
        url = f"{COINGECKO_API}/coins/markets"
        params = {
            'vs_currency': 'usd',
            'order': 'market_cap_desc',
            'per_page': 250,
            'page': 1,
            'sparkline': 'false',
            'price_change_percentage': '1h,24h,7d,30d'
        }
        response = requests.get(url, params=params, timeout=10)
        coins = response.json()
        small_caps = [c for c in coins if 100 <= c.get('market_cap_rank', 0) <= 500]
        return small_caps[:100]
    except Exception as e:
        print(f"Error fetching cryptos: {e}")
        return []

def calculate_momentum_score(coin):
    score = 0
    signals = []
    try:
        volume_24h = coin.get('total_volume', 0)
        market_cap = coin.get('market_cap', 1)
        volume_to_mcap = volume_24h / market_cap if market_cap > 0 else 0
        
        if volume_to_mcap > 0.5:
            score += 30
            signals.append(f"High volume/mcap ratio: {volume_to_mcap:.2f}")
        elif volume_to_mcap > 0.2:
            score += 15
            signals.append(f"Good volume: {volume_to_mcap:.2f}")
        
        price_change_1h = coin.get('price_change_percentage_1h_in_currency', 0) or 0
        price_change_24h = coin.get('price_change_percentage_24h_in_currency', 0) or 0
        price_change_7d = coin.get('price_change_percentage_7d_in_currency', 0) or 0
        
        if price_change_1h > 2 and price_change_24h > 5:
            score += 20
            signals.append(f"Strong uptrend: 1h:{price_change_1h:.1f}% 24h:{price_change_24h:.1f}%")
        
        if price_change_7d > 10:
            score += 20
            signals.append(f"Weekly momentum: {price_change_7d:.1f}%")
        elif price_change_7d > 0:
            score += 10
        
        mcap_millions = market_cap / 1_000_000
        if 1 < mcap_millions < 50:
            score += 20
            signals.append(f"Small cap gem: ${mcap_millions:.1f}M")
        elif 50 < mcap_millions < 200:
            score += 10
            signals.append(f"Mid-small cap: ${mcap_millions:.1f}M")
        
        if price_change_24h < 50:
            score += 10
        else:
            signals.append(f"Already pumped hard: {price_change_24h:.1f}%")
    except Exception as e:
        print(f"Error calculating score: {e}")
    return score, signals

def get_trending_coins():
    try:
        url = f"{COINGECKO_API}/search/trending"
        response = requests.get(url, timeout=10)
        data = response.json()
        return [item['item']['name'] for item in data.get('coins', [])[:5]]
    except:
        return []

def analyze_cryptos():
    print("Fetching crypto data...")
    coins = get_small_cap_cryptos()
    
    if not coins:
        return "Unable to fetch crypto data. Please try again later."
    
    scored_coins = []
    for coin in coins:
        score, signals = calculate_momentum_score(coin)
        if score > 30:
            scored_coins.append({'coin': coin, 'score': score, 'signals': signals})
    
    scored_coins.sort(key=lambda x: x['score'], reverse=True)
    trending = get_trending_coins()
    
    report = []
    report.append("=" * 70 + "\n")
    report.append("DAILY CRYPTO MOMENTUM ANALYSIS\n")
    report.append("=" * 70 + "\n\n")
    report.append(f"Date: {datetime.now().strftime('%A, %B %d, %Y')}\n")
    report.append(f"Time: {datetime.now().strftime('%I:%M %p')}\n")
    report.append(f"Coins Analyzed: {len(coins)}\n")
    report.append(f"High-Score Coins: {len(scored_coins)}\n\n")
    
    if trending:
        report.append("TRENDING NOW:\n")
        for i, t in enumerate(trending, 1):
            report.append(f"  {i}. {t}\n")
        report.append("\n")
    
    report.append(f"TOP {min(10, len(scored_coins))} COINS BY MOMENTUM:\n\n")
    
    if not scored_coins:
        report.append("No coins met the minimum criteria today.\n\n")
    else:
        for i, item in enumerate(scored_coins[:10], 1):
            coin = item['coin']
            score = item['score']
            signals = item['signals']
            
            report.append(f"{i}. {coin['symbol'].upper()} - {coin['name']}\n")
            report.append(f"   Score: {score}/100\n")
            report.append(f"   Rank: #{coin.get('market_cap_rank', 'N/A')}\n")
            report.append(f"   Price: ${coin.get('current_price', 0):.8f}\n")
            report.append(f"   Market Cap: ${coin.get('market_cap', 0):,.0f}\n")
            report.append(f"   Signals:\n")
            for signal in signals:
                report.append(f"      - {signal}\n")
            report.append(f"   Link: https://www.coingecko.com/en/coins/{coin.get('id', '')}\n\n")
    
    report.append("\n" + "=" * 70 + "\n")
    report.append("DISCLAIMER: This is NOT financial advice.\n")
    report.append("Crypto is extremely risky. Most traders lose money.\n")
    report.append("Only invest what you can afford to lose completely.\n")
    report.append("=" * 70 + "\n")
    
    return "".join(report)

def send_email(subject, body):
    try:
        msg = MIMEMultipart()
        msg['From'] = YOUR_EMAIL
        msg['To'] = RECIPIENT_EMAIL
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))
        
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(YOUR_EMAIL, YOUR_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        print(f"Email sent successfully at {datetime.now().strftime('%I:%M %p')}")
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def send_confirmation_email():
    subject = "Crypto Analyzer Setup Complete"
    body = "Your Crypto Momentum Analyzer is now active!\n\n"
    body += f"Date: {datetime.now().strftime('%A, %B %d, %Y')}\n"
    body += f"Time: {datetime.now().strftime('%I:%M %p')}\n"
    body += f"Sending reports to: {RECIPIENT_EMAIL}\n\n"
    body += "You'll receive your first full analysis tomorrow at 8:00 AM.\n"
    body += "Daily reports will arrive every morning at the same time.\n\n"
    body += "DISCLAIMER: This tool identifies momentum patterns.\n"
    body += "It cannot predict future price movements.\n"
    body += "Always do your own research before investing.\n"
    return send_email(subject, body)

def send_daily_analysis():
    print(f"\nGenerating daily crypto analysis...")
    print(f"Time: {datetime.now().strftime('%I:%M %p')}\n")
    analysis = analyze_cryptos()
    subject = f"Daily Crypto Momentum - {datetime.now().strftime('%b %d, %Y')}"
    if send_email(subject, analysis):
        print("Daily analysis sent successfully!")
    else:
        print("Failed to send daily analysis")

schedule.every().day.at("08:00").do(send_daily_analysis)

if __name__ == '__main__':
    print("\n" + "=" * 70)
    print("CRYPTO MOMENTUM ANALYZER STARTING UP")
    print("=" * 70 + "\n")
    
    print("Sending setup confirmation email...")
    if send_confirmation_email():
        print("Confirmation email sent! Check your inbox.\n")
    else:
        print("Could not send confirmation email.")
        print("Please check your Gmail settings and App Password.\n")
    
    print("-" * 70)
    print("SYSTEM INFORMATION")
    print("-" * 70)
    print(f"Configured email: {YOUR_EMAIL}")
    print(f"Recipient: {RECIPIENT_EMAIL}")
    print(f"Current time: {datetime.now().strftime('%I:%M %p')}")
    print(f"Next scheduled report: Tomorrow at 8:00 AM")
    print("-" * 70 + "\n")
    
    print("Scheduler is now active!")
    print("You'll receive daily reports at 8:00 AM\n")
    print("Press Ctrl+C to stop the analyzer\n")
    print("=" * 70 + "\n")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        print("\n\nCRYPTO ANALYZER STOPPED")
        print("Thanks for using Crypto Momentum Analyzer!")
        print("Stay safe and trade wisely!\n")