import streamlit as st
import sqlite3
from datetime import datetime, timezone
from urllib.parse import urlparse

DB = "penny_finder_free.db"
RETAILERS = ["Amazon", "Home Depot", "Target", "Other"]

def db():
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS products(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        retailer TEXT NOT NULL, title TEXT NOT NULL, url TEXT NOT NULL,
        target_price REAL NOT NULL, latest_price REAL,
        updated_at TEXT
    )""")
    con.execute("""CREATE TABLE IF NOT EXISTS price_log(
        id INTEGER PRIMARY KEY AUTOINCREMENT, product_id INTEGER,
        price REAL NOT NULL, checked_at TEXT NOT NULL
    )""")
    con.commit()
    return con

def valid_url(url):
    try:
        p = urlparse(url)
        return p.scheme in ("http", "https") and bool(p.netloc)
    except Exception:
        return False

st.set_page_config(page_title="Penny Finder Free", page_icon="🔴", layout="wide")
st.markdown("""
<style>
.stApp{background:#09090b;color:#fafafa}
[data-testid="stSidebar"]{background:#121216}
h1,h2,h3{color:#ff4b60}
div[data-testid="stMetric"]{background:#191115;border:1px solid #69202a;padding:12px;border-radius:12px}
.stButton>button{background:#b51e32;color:white;border:0;border-radius:9px}
</style>
""", unsafe_allow_html=True)

con = db()
st.title("🔴 PENNY FINDER FREE")
st.caption("Free product watchlist · Amazon · Home Depot · Target")
st.success("No paid API, no subscription, no API key. Your watchlist and price history stay in this app's local database.")
st.warning("This free edition does not secretly scrape retailer websites. You enter a price when you check a listing; the app tracks history and flags penny prices or target-price hits. Retailer stock and checkout prices must be confirmed on the retailer's site.")

with st.sidebar:
    st.header("Add a product")
    retailer = st.selectbox("Retailer", RETAILERS)
    title = st.text_input("Product name")
    url = st.text_input("Product URL")
    target = st.number_input("Alert me at or below ($)", min_value=0.01, value=0.01, step=0.01, format="%.2f")
    add = st.button("＋ Add to watchlist", use_container_width=True)
    if add:
        if not title.strip() or not valid_url(url.strip()):
            st.error("Enter a product name and a valid http(s) product URL.")
        else:
            con.execute("INSERT INTO products(retailer,title,url,target_price) VALUES(?,?,?,?)",
                        (retailer,title.strip(),url.strip(),float(target)))
            con.commit()
            st.success("Product added.")

products = con.execute("SELECT id,retailer,title,url,target_price,latest_price,updated_at FROM products ORDER BY id DESC").fetchall()
st.subheader("Your watchlist")
if not products:
    st.info("Add a product from the sidebar to start tracking it.")
else:
    for pid, retailer, title, url, target, latest, updated in products:
        with st.container(border=True):
            c1,c2 = st.columns([3,1])
            with c1:
                st.markdown(f"**{title}** · {retailer}")
                st.markdown(f"[Open retailer listing]({url})")
                st.caption(f"Alert threshold: ${target:.2f} · Last recorded: {('$'+format(latest,'.2f')) if latest is not None else 'Not recorded yet'}")
                if updated: st.caption("Last updated: "+updated)
            with c2:
                if latest is not None and latest <= target:
                    st.error("TARGET HIT")
                elif latest is not None and latest <= 0.01:
                    st.error("PENNY ITEM")
                else:
                    st.info("WATCHING")
            with st.form(f"price_{pid}"):
                price = st.number_input("Record current listed price ($)", min_value=0.0, value=float(latest or 0.01), step=0.01, format="%.2f", key=f"price_input_{pid}")
                submitted = st.form_submit_button("Save price check")
                if submitted:
                    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
                    con.execute("UPDATE products SET latest_price=?,updated_at=? WHERE id=?",(float(price),stamp,pid))
                    con.execute("INSERT INTO price_log(product_id,price,checked_at) VALUES(?,?,?)",(pid,float(price),stamp))
                    con.commit()
                    st.rerun()
            if latest is not None and latest <= target:
                st.success(f"Price alert: {title} is at or below your ${target:.2f} target. Verify checkout price and availability.")
            if st.button("Remove product", key=f"remove_{pid}", type="secondary"):
                con.execute("DELETE FROM products WHERE id=?",(pid,))
                con.execute("DELETE FROM price_log WHERE product_id=?",(pid,))
                con.commit()
                st.rerun()

st.divider()
st.subheader("Price history")
logs = con.execute("""SELECT p.title,p.retailer,l.price,l.checked_at
                      FROM price_log l JOIN products p ON p.id=l.product_id
                      ORDER BY l.id DESC LIMIT 200""").fetchall()
if logs:
    st.dataframe([{"Product":r[0],"Retailer":r[1],"Price":f"${r[2]:.2f}","Checked at":r[3]} for r in logs],
                 use_container_width=True, hide_index=True)
else:
    st.caption("Price checks you save will appear here.")

st.caption("Free edition v1.0 · No retailer account access · No automated checkout · No guarantee that a displayed price is honored.")
