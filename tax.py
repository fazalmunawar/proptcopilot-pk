"""Cost calculator. Rates are APPROXIMATE demo values - edit RATES / FEES to match
the current FBR / Punjab rules before real use. Math is plain Python, never the LLM."""

RATES = {
    # 236K = buyer advance tax on purchase, 236C = seller advance tax on sale
    "filer":      {"k": 0.015, "c": 0.03},
    "late_filer": {"k": 0.060, "c": 0.06},
    "non_filer":  {"k": 0.105, "c": 0.10},
}
FEES = {
    "stamp_duty": 0.01,      # % of price
    "transfer_fee": 0.01,    # society/registration, % of price
}
STATUS_UR = {"filer": "فائلر", "late_filer": "لیٹ فائلر", "non_filer": "نان فائلر"}


def pkr(x):
    return f"{int(round(x)):,}"


def breakdown(price, status="filer", buyer_comm_pct=1.0, seller_comm_pct=1.0):
    r = RATES.get(status, RATES["filer"])
    b = {
        "price": price,
        "status": status,
        "tax_236k": price * r["k"],
        "stamp_duty": price * FEES["stamp_duty"],
        "transfer_fee": price * FEES["transfer_fee"],
        "buyer_commission": price * buyer_comm_pct / 100,
        "seller_tax_236c": price * r["c"],          # paid by seller (info only)
        "seller_commission": price * seller_comm_pct / 100,
    }
    b["buyer_total"] = (b["price"] + b["tax_236k"] + b["stamp_duty"]
                        + b["transfer_fee"] + b["buyer_commission"])
    return b


def deal_sheet(plot, b):
    """Bilingual WhatsApp-ready deal sheet (numbers come from code)."""
    st = STATUS_UR.get(b["status"], b["status"])
    return (
        f"🏡 *{plot['society']} - {plot['block']}*\n"
        f"پلاٹ: {plot['size_marla']} مرلہ | Plot ID: {plot['id']}\n"
        f"{plot.get('notes', '')}\n\n"
        f"💰 قیمت / Price: Rs {pkr(b['price'])}\n"
        f"🧾 ٹیکس 236K ({st}): Rs {pkr(b['tax_236k'])}\n"
        f"📄 اسٹامپ ڈیوٹی / Stamp duty: Rs {pkr(b['stamp_duty'])}\n"
        f"🏛️ ٹرانسفر فیس / Transfer fee: Rs {pkr(b['transfer_fee'])}\n"
        f"🤝 کمیشن / Commission: Rs {pkr(b['buyer_commission'])}\n"
        f"━━━━━━━━━━\n"
        f"✅ *کل خرچ / Total: Rs {pkr(b['buyer_total'])}*\n\n"
        f"⚠️ اندازاً حساب ہے۔ حتمی ٹیکس کے لیے ٹیکس مشیر سے تصدیق کریں۔\n"
        f"Estimate only - confirm final taxes with your tax advisor."
    )
