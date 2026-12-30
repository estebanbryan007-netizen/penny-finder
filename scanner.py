import json, os, re, hashlib
from pathlib import Path
from datetime import datetime, timezone
import requests
from bs4 import BeautifulSoup

PRODUCTS_FILE = Path("products.json")
STATE_FILE = Path("state.json")
HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}

def money(value):
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    s = str(value).strip().replace(",", "")
    m = re.search(r"\d+(?:\.\d{1,2})?", s)
    return float(m.group()) if m else None

def find_offer(obj):
    if isinstance(obj, list):
        for item in obj:
            result = find_offer(item)
            if result is not None:
                return result
    elif isinstance(obj, dict):
        if "offers" in obj:
            result = find_offer(obj["offers"])
            if result is not None:
                return result
        if "price" in obj:
            p = money(obj.get("price"))
            if p is not None:
                return p
        for value in obj.values():
            if isinstance(value, (dict, list)):
                result = find_offer(value)
                if result is not None:
                    return result
    return None

def extract_price(html):
    soup = BeautifulSoup(html, "html.parser")
    # Product structured data is usually the most reliable page-level signal.
    for tag in soup.find_all("script", type="application/ld+json"):
        try:
            price = find_offer(json.loads(tag.string or tag.get_text()))
            if price is not None:
                return price
        except Exception:
            pass

    selectors = [
        ("meta", {"property": "product:price:amount"}, "content"),
        ("meta", {"property": "og:price:amount"}, "content"),
        ("meta", {"itemprop": "price"}, "content"),
        ("meta", {"name": "twitter:data1"}, "content"),
    ]
    for tag_name, attrs, field in selectors:
        tag = soup.find(tag_name, attrs=attrs)
        if tag and tag.get(field):
            price = money(tag[field])
            if price is not None:
                return price

    # Last-resort common embedded price patterns.
    patterns = [
        r'"price"\s*:\s*"(\d+(?:\.\d{1,2})?)"',
        r'"currentPrice"\s*:\s*(\d+(?:\.\d{1,2})?)',
        r'"salePrice"\s*:\s*(\d+(?:\.\d{1,2})?)',
    ]
    for pattern in patterns:
        match = re.search(pattern, html)
        if match:
            return money(match.group(1))
    return None

def send_telegram(message):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        print("Telegram not configured; alert printed below.")
        print(message)
        return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    response = requests.post(url, data={"chat_id": chat_id, "text": message}, timeout=20)
    response.raise_for_status()

def main():
    products = json.loads(PRODUCTS_FILE.read_text())
    state = json.loads(STATE_FILE.read_text()) if STATE_FILE.exists() else {}
    for item in products:
        name, url = item["name"], item["url"]
        target = float(item.get("target_price", 1.00))
        try:
            response = requests.get(url, headers=HEADERS, timeout=30)
            response.raise_for_status()
            price = extract_price(response.text)
            if price is None:
                print(f"NO PRICE FOUND: {name} — page may block bots or hide price.")
                continue

            key = hashlib.sha256(url.encode()).hexdigest()
            old = state.get(key, {}).get("price")
            print(f"{name}: ${price:.2f} (previous: {old})")
            is_deal = price <= target
            dropped = old is not None and price < float(old)
            if is_deal and (old is None or float(old) > target):
                send_telegram(f"🚨 PENNY/LOW-PRICE ALERT\n{name}\nNow: ${price:.2f}\nTarget: ${target:.2f}\n{url}")
            elif dropped:
                send_telegram(f"📉 PRICE DROP\n{name}\nWas: ${float(old):.2f}\nNow: ${price:.2f}\n{url}")
            state[key] = {"price": price, "checked_at": datetime.now(timezone.utc).isoformat()}
        except Exception as exc:
            print(f"CHECK FAILED: {name}: {exc}")
    STATE_FILE.write_text(json.dumps(state, indent=2) + "\n")

if __name__ == "__main__":
    main()
