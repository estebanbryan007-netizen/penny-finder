# Penny Finder Free

## Cost
$0 in API fees. No paid API key, subscription, or retailer login is needed.

## What it does
- Keeps a local watchlist for Amazon, Home Depot, and Target.
- Stores product URLs and a target price.
- Lets you record the current price you see on the retailer page.
- Flags prices at or below your target (default $0.01).
- Saves a local price history.

## Honest limitation
This is a free manual price tracker, not a live automatic scanner. Retailers do not provide unrestricted free public APIs for all product prices and local inventory, and automated scraping can be blocked or violate site terms. This version therefore does not claim to check live prices in the background or verify store stock.

## Run on a computer
1. Install Python 3.10 or newer.
2. Extract this ZIP and open a terminal in the folder.
3. Run:

```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell:
# .venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

4. Open the local URL printed by Streamlit (usually http://localhost:8501).

## iPhone
The app is not hosted publicly by this ZIP. To use it on an iPhone, it must be deployed to a hosting service or run on a computer on the same network. Hosting may have limits and may not keep the app awake. The ZIP itself is free.
