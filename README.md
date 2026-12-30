# Penny Finder — free scheduled price checker

This project checks **product URLs you add** for Amazon, Home Depot, and Target. It reads prices exposed in the product page's structured data or metadata, remembers the last price, and can send Telegram alerts for a target price or a price drop.

## Important limits
- This checks the exact product URLs you provide. It does **not** discover every penny item or clearance item across the stores.
- Retailers can block automated requests, change page markup, show location-specific prices, or hide prices. A failed/unknown price is not proof an item is unavailable.
- The GitHub Actions schedule is approximately every 15 minutes; scheduled runs can be delayed. It is not instant or guaranteed.
- Do not use this to bypass retailer access controls. If a page blocks requests, remove it or check it manually.

## Free setup
1. Create a free GitHub account and a **public** repository named `penny-finder`.
2. Upload all files and folders from this project, keeping `.github/workflows/scan.yml` in that exact folder.
3. Edit `products.json`. Replace each example URL with a real product page URL. Set `target_price` to the price that should trigger an alert (use `1.00` for a penny/near-free alert).
4. For Telegram alerts, create a bot with Telegram's official **@BotFather**, copy its bot token, and get your chat ID by messaging the bot and using Telegram's bot updates method. Add both as GitHub repository Actions secrets named `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`.
5. In the repository, open **Actions** and enable workflows. Choose **Penny Finder live scan** and click **Run workflow** to test it.
6. Leave the workflow enabled. It will attempt scheduled scans about every 15 minutes.

## Safety
Keep the Telegram token private. Never paste it into `products.json` or public code. Start with one or two product URLs and check the logged result before relying on alerts.
