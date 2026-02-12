import requests
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# --- CONFIG ---
ASSET = "bitcoin"  # use coingecko IDs: "bitcoin", "ethereum", etc.
VS_CURRENCY = "usd"
PERIOD_DAYS = 30  # number of days to fetch

def fetch_crypto_price(asset, days=30):
    """Fetch historical daily prices from Coingecko"""
    url = f"https://api.coingecko.com/api/v3/coins/{asset}/market_chart"
    params = {"vs_currency": VS_CURRENCY, "days": days, "interval": "daily"}
    r = requests.get(url, params=params)
    r.raise_for_status()
    data = r.json()
    if "prices" not in data or not data["prices"]:
        return None
    df = pd.DataFrame(data["prices"], columns=["timestamp", "Close"])
    df["Close"] = df["Close"].astype(float)
    df.set_index("timestamp", inplace=True)
    return df

def calculate_indicators(df):
    """Simple SMA20 and RSI calculation"""
    if df is None or df.empty:
        return df
    import ta
    df['SMA_20'] = ta.trend.sma_indicator(df['Close'], window=20)
    df['RSI'] = ta.momentum.RSIIndicator(df['Close']).rsi()
    return df

def fetch_news_sentiment(query):
    """Fetch headlines and compute sentiment"""
    print(f"[INFO] Fetching sentiment for {query}")
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        url = f"https://www.google.com/search?q={query}+crypto+news&tbm=nws"
        r = requests.get(url, headers=headers, timeout=10)
        r.raise_for_status()
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(r.text, "html.parser")
        headlines = [item.text for item in soup.select("div.BNeawe.vvjwJb.AP7Wnd")][:5]
        if not headlines:
            return "Neutral", []

        analyzer = SentimentIntensityAnalyzer()
        scores = [analyzer.polarity_scores(h)["compound"] for h in headlines]
        avg_score = sum(scores) / len(scores)
        sentiment = "Bullish" if avg_score > 0.2 else "Bearish" if avg_score < -0.2 else "Neutral"
        return sentiment, headlines
    except Exception as e:
        print(f"[WARN] Could not fetch news: {e}")
        return "Neutral", []

def decision_logic(df, sentiment):
    if df is None or df.empty:
        print("[WARN] Not enough market data to analyze")
        return

    close = df["Close"].iloc[-1]
    sma = df["SMA_20"].iloc[-1] if "SMA_20" in df.columns else close
    rsi = df["RSI"].iloc[-1] if "RSI" in df.columns else 50

    print("\n=== MARKET SENTIMENT REPORT ===")
    print(f"Asset: {ASSET}")
    print(f"Last Close: ${close:.2f}")
    print(f"SMA20: ${sma:.2f} → Price {'Above' if close > sma else 'Below'}")
    print(f"RSI: {rsi:.2f} → {'Overbought' if rsi > 70 else 'Oversold' if rsi < 30 else 'Neutral'}")
    print(f"News Sentiment: {sentiment}")

    if sentiment == "Bullish" and close > sma and rsi < 70:
        action = "BUY"
    elif sentiment == "Bearish" and close < sma and rsi > 30:
        action = "SELL"
    else:
        action = "HOLD"
    print(f"Recommended Action: {action}")

def main():
    df = fetch_crypto_price(ASSET, PERIOD_DAYS)
    df = calculate_indicators(df)

    sentiment, headlines = fetch_news_sentiment(ASSET)
    if headlines:
        print("\nTop Headlines:")
        for h in headlines:
            print(f"- {h}")
    else:
        print("\nNo recent news headlines found.")

    decision_logic(df, sentiment)

if __name__ == "__main__":
    main()
