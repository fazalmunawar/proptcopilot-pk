import urllib.parse

import streamlit as st

import agent
import store
from tax import STATUS_UR, breakdown, deal_sheet, pkr

st.set_page_config(page_title="PropCopilot PK", page_icon="🏡", layout="centered")
st.title("🏡 PropCopilot PK")
st.caption("AI property assistant - Lahore Motorway City (demo)")

tab_buyer, tab_agent, tab_calc = st.tabs(["💬 بائیر چیٹ", "➕ ایجنٹ: پلاٹ شامل کریں", "🧮 کیلکولیٹر"])

# ---------- Buyer chat (simulates the WhatsApp bot) ----------
with tab_buyer:
    st.write("یہی AI واٹس ایپ پر بائیر کو خود جواب دیتا ہے۔ مثال: *80 لاکھ میں 5 مرلہ پلاٹ، نان فائلر*")
    if "chat" not in st.session_state:
        st.session_state.chat = []
    for m in st.session_state.chat:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
    if q := st.chat_input("اپنا سوال لکھیں..."):
        hist = list(st.session_state.chat)
        st.session_state.chat.append({"role": "user", "content": q})
        with st.chat_message("user"):
            st.markdown(q)
        with st.chat_message("assistant"):
            ans = agent.reply(hist, q)
            st.markdown(ans)
        st.session_state.chat.append({"role": "assistant", "content": ans})
    if st.session_state.chat and st.session_state.chat[-1]["role"] == "assistant":
        link = "https://wa.me/?text=" + urllib.parse.quote(st.session_state.chat[-1]["content"])
        st.link_button("📲 واٹس ایپ پر بھیجیں", link)

# ---------- Agent: add plots ----------
with tab_agent:
    with st.form("add"):
        c1, c2 = st.columns(2)
        society = c1.text_input("سوسائٹی", "Motorway City Lahore")
        block = c2.text_input("بلاک", "Block A")
        size = c1.number_input("سائز (مرلہ)", 1, 100, 5)
        price = c2.number_input("قیمت (Rs)", 100000, 1_000_000_000, 6_500_000, step=100000)
        inst = st.text_input("اقساط / Installments", "25% down, 36 monthly")
        notes = st.text_input("نوٹس", "")
        if st.form_submit_button("محفوظ کریں"):
            pid = f"MC-{block[-1].upper()}-{len(store.load()) + 1:03d}"
            store.add({"id": pid, "society": society, "block": block, "size_marla": size,
                       "price": price, "notes": notes, "installment": inst})
            st.success(f"پلاٹ شامل ہو گیا: {pid}")
    st.dataframe(store.load(), use_container_width=True)

# ---------- Calculator ----------
with tab_calc:
    plots = store.load()
    sel = st.selectbox("پلاٹ", plots, format_func=lambda p: f"{p['id']} - {p['block']} - {p['size_marla']} مرلہ - Rs {pkr(p['price'])}")
    status = st.radio("ٹیکس سٹیٹس", list(STATUS_UR), format_func=STATUS_UR.get, horizontal=True)
    bc = st.slider("بائیر کمیشن %", 0.0, 3.0, 1.0, 0.25)
    b = breakdown(sel["price"], status, bc)
    sheet = deal_sheet(sel, b)
    st.metric("کل خرچ / Total", f"Rs {pkr(b['buyer_total'])}")
    st.code(sheet, language=None)
    st.link_button("📲 واٹس ایپ پر بھیجیں", "https://wa.me/?text=" + urllib.parse.quote(sheet))
