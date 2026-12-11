import streamlit as st
import psycopg2
import pandas as pd
import numpy as np
import io
import os
import random
import hashlib
import smtplib
import urllib.parse
from email.mime.text import MIMEText
from datetime import datetime, timezone, timedelta
from fpdf import FPDF

st.set_page_config(
    page_title="Jaguar System TZ",
    page_icon="🐆",
    layout="wide",
    initial_sidebar_state="expanded"
)

DATABASE_URL = os.environ.get("DATABASE_URL") or st.secrets["DATABASE_URL"]
SENDER_EMAIL = os.environ.get("SENDER_EMAIL") or st.secrets["SENDER_EMAIL"]
SENDER_PASSWORD = os.environ.get("SENDER_PASSWORD") or st.secrets["SENDER_PASSWORD"]

def get_conn():
    return psycopg2.connect(DATABASE_URL, connect_timeout=10)

def soma_jedwali(cur, query, params=()):
    cur.execute(query, params)
    safu = [desc[0] for desc in cur.description]
    data = cur.fetchall()
    return pd.DataFrame(data, columns=safu)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def soma_kiasi(maandishi):
    try:
        safi = str(maandishi).replace(",", "").strip()
        return float(safi) if safi else 0.0
    except ValueError:
        return 0.0

def tuma_otp_email(recipient_email, otp_code):
    try:
        msg = MIMEText(f"Jaguar System TZ Security Code (OTP): {otp_code}\n\nUse this code to reset your password.")
        msg["Subject"] = "Jaguar System TZ - Password Reset OTP"
        msg["From"] = SENDER_EMAIL
        msg["To"] = recipient_email
        with smtplib.SMTP_SSL("https://gmail.com", 465) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD.replace(" ", ""))
            server.sendmail(SENDER_EMAIL, recipient_email, msg.as_string())
        return True
    except Exception as e:
        return str(e)

def safisha_pdf(text):
    return str(text).encode("latin-1", "replace").decode("latin-1")

def tengeneza_risiti_pdf(duka, risiti, muda_kamili, mteja, simu, bidhaa, idadi, jumla, lipwa, deni, hali):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, safisha_pdf(duka.upper()), ln=True, align="C")
    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 8, safisha_pdf(f"Receipt No: {risiti} | {muda_kamili}"), ln=True, align="C")
    pdf.ln(5)
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, safisha_pdf(f"Customer: {mteja} ({simu})"), ln=True)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(90, 8, "Product", 1)
    pdf.cell(30, 8, "Qty", 1)
    pdf.cell(70, 8, "Total Amount", 1, ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.cell(90, 8, safisha_pdf(bidhaa), 1)
    pdf.cell(30, 8, str(idadi), 1)
    pdf.cell(70, 8, f"{jumla:,.0f}", 1, ln=True)
    pdf.ln(5)
    pdf.cell(0, 8, f"Amount Paid: {lipwa:,.0f} | Remaining Balance: {deni:,.0f}", ln=True)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, f"Payment Status: {hali}", ln=True)
    return bytes(pdf.output(dest="S").encode("latin-1"))

def badili_kuwa_excel(df):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Business_Report")
    return output.getvalue()

def tengeneza_link_whatsapp(simu, ujumbe):
    namba = "".join(filter(str.isdigit, str(simu)))
    if namba.startswith("0"):
        namba = "255" + namba[1:]
    elif len(namba) == 9:
        namba = "255" + namba
    if len(namba) >= 11:
        return f"https://wa.me{namba}?text={urllib.parse.quote(ujumbe)}"
    return None

def hesabuJumlaBei(beiKuuzia, idadi): return float(beiKuuzia * idadi)
def hesabuFaida(beiKuuzia, beiKununua, idadi): return float((beiKuuzia - beiKununua) * idadi)
def hesabuDeni(jumlaBei, kiasiKilicholipwa):
    d = round(float(jumlaBei) - float(kiasiKilicholipwa), 2)
    return 0.0 if d <= 0 else float(d)
def hesabuFaidaKuu(faidaGhafi, jumlaMatumizi): return float(faidaGhafi - jumlaMatumizi)

LANG = {
    "English": {
        "btn_reg": "📝 Register (New User)", "btn_log": "🔐 Sign In (Already have an account)",
        "reset_tab": "🔑 Forgot Password (OTP)", "user": "Username", "pass": "Password", "login_btn": "Sign In",
        "shop_name": "Business / Shop Name", "email": "Email Address", "conf_pass": "Confirm Password",
        "signup_btn": "Create Account", "reg_ok": "✅ Account created successfully! Please Sign In now.",
        "login_err": "Invalid Username or Password!", "fill_all": "Please fill in all fields!",
        "pass_err": "Passwords do not match!", "logout": "🚪 Logout", "menu_suf": "NAVIGATION MENU",
        "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "time_w": "Time",
        "theme_lbl": "Theme", "themes": ["🌙 Dark Theme", "☀️ White Theme", "📱 Device Theme"],
        "help_btn": "❓ Help & User Guide", "help_title": "📖 Jaguar System TZ - Complete User Guide",
        "help_intro": "Welcome! Below is a complete guide on how every section of your business system works:",
        "help_items": [
            ("1. Make a Sale & PDF Receipt", "Select a product from stock, enter quantity and customer details, choose Full or Partial payment, and generate a downloadable PDF receipt and WhatsApp SMS."),
            ("2. Add / Restock Product", "Register brand-new products with buying/selling prices or add new stock to existing items (automatically calculates average unit cost)."),
            ("3. Stock & Capital Valuation", "View your current inventory value, old vs. newly added stock, and expected profit."),
            ("4. Customers, Debts & Payment Logs", "Track all customer transactions, paid amounts, and remaining balances, and export to Excel."),
            ("5. Pay Customer Debt & Send SMS", "Record debt repayments from customers and send instant confirmation via SMS or WhatsApp."),
            ("6. Debt Reminder SMS", "View all debtors with due dates and send one-click WhatsApp payment reminders."),
            ("7. Record Daily Expenses", "Log daily shop expenses (rent, transport, electricity) so they are deducted from gross profit."),
            ("8. Capital, Daily Profit & Cost Report", "See total invested capital, today's sales, cost of goods sold, expenses, and net profit."),
            ("9. AI Market Prediction & Signals", "View top-selling products, 7-day and 30-day sales/profit forecasts, and profit trend signals.")
        ],
        "tour_btn": "🧭 Restart Guiding Tour",
        "tour_title": "🎉 Welcome to Jaguar System TZ! Quick Guiding Tour",
        "tour_steps": [
            ("Step 1 of 4: Left Navigation Menu", "Use the left sidebar menu at any time to switch between Sales, Stock, Debts, Expenses, Reports, and AI Predictions."),
            ("Step 2 of 4: Language & Theme (Top Right)", "At the top right corner, you can switch between 6 languages and choose Dark, White, or your Device's automatic theme."),
            ("Step 3 of 4: Start by Adding Stock (Menu 2)", "Before making your first sale, open '2. Add / Restock Product' on the left to enter your shop products, buying prices, and selling prices."),
            ("Step 4 of 4: Help & Logout (Bottom Left)", "Need assistance anytime? Click 'Help & User Guide' at the bottom left above the 'Logout' button. You are ready to begin!")
        ],
        "tour_next": "Next ➡️", "tour_prev": "⬅️ Back", "tour_done": "✅ Finish Tour & Start", "tour_skip": "Skip Tour",
        "send_otp": "📩 Send OTP", "otp_sent": "OTP Sent to your email!", "reset_btn": "✅ Reset Password",
        "menus": [
            "1. Make a Sale & PDF Receipt", "2. Add / Restock Product", "3. Stock & Capital Valuation (Old vs New)",
            "4. Customers, Debts & Payment Logs", "5. Pay Customer Debt & Send SMS", "6. Debt Reminder SMS",
            "7. Record Daily Expenses", "8. Capital, Daily Profit & Product Cost Report", "9. AI Market Prediction & Signals"
        ],
        "no_stock": "No products in stock. Add products first in Menu 2!", "sel_prod": "Select Product",
        "price": "Price", "avail": "Available", "qty": "Quantity", "total": "Total",
        "cust": "Customer Name", "phone": "Phone Number", "pay_type": "Payment Type",
        "full_pay": "Full Payment (Paid)", "part_pay": "Credit / Partial Payment",
        "amt_paid": "Amount Paid Now", "due_dt": "Due Date (DD/MM/YYYY)",
        "btn_sale": "✅ Complete Sale & Generate PDF", "overpay": "Amount paid cannot exceed total amount!",
        "sale_ok": "Sale Completed!", "dl_pdf": "📄 Download Receipt (PDF)",
        "stk_act": "Select Stock Action:", "new_p": "🆕 New Product", "restk": "🔄 Restock Existing Product",
        "p_name": "Product Name", "buy_p": "Buying Price (Unit Cost)", "sell_p": "Selling Price",
        "init_q": "Initial Stock Quantity", "save_p": "💾 Save New Product & Capital",
        "add_q": "Quantity to Add", "new_buy": "New Buying Price (leave blank if unchanged)",
        "save_rstk": "🔄 Save Restock", "dl_xl": "📥 Download Report (Excel)",
        "no_debt": "🎉 All customers have cleared their debts!", "sel_rec": "Select Customer Receipt",
        "rem_debt": "Remaining Debt", "pay_debt": "✅ Confirm Debt Payment & Generate SMS",
        "exp_desc": "Expense Description", "exp_amt": "Amount Spent", "save_exp": "💾 Save Daily Expense",
        "rec_exp": "📋 Recent Daily Expenses", "cap_ov": "💼 Capital & Today's Financial Overview",
        "tot_cap": "Total Invested Capital", "cur_stk": "Current Stock Value", "cogs": "Sold Goods Cost (COGS)",
        "td_sales": "Today's Sales", "td_cogs": "Today's Goods Cost", "td_exp": "Today's Expenses", "td_prof": "Today's Net Profit",
        "d_prod": "📦 Daily Cost & Profit Per Product", "top_p": "🔥 Top Selling Products",
        "fcast": "🔮 Next 30 Days Market Forecast", "n7": "Next 7 Days Sales", "n30": "Next 30 Days Sales",
        "n30_p": "Next 30 Days Profit", "sig": "📈 Profit Trend Signals"
    },
    "Kiswahili": {
        "btn_reg": "📝 Jisajili (Mtumiaji Mpya)", "btn_log": "🔐 Ingia (Tayari una akaunti)",
        "reset_tab": "🔑 Sahau Password (OTP)", "user": "Username", "pass": "Password", "login_btn": "Ingia Kwenye Akaunti",
        "shop_name": "Jina la Biashara / Duka", "email": "Barua Pepe (Email)", "conf_pass": "Thibitisha Password",
        "signup_btn": "Fungua Akaunti", "reg_ok": "✅ Akaunti imefunguliwa kikamilifu! Tafadhali ingia sasa.",
        "login_err": "Username au Password si sahihi!", "fill_all": "Tafadhali jaza nafasi zote!",
        "pass_err": "Password hazifanani!", "logout": "🚪 Toka (Logout)", "menu_suf": "ORODHA YA MENU",
        "days": ["Jumatatu", "Jumanne", "Jumatano", "Alhamisi", "Ijumaa", "Jumamosi", "Jumapili"], "time_w": "Saa",
        "theme_lbl": "Mwonekano (Theme)", "themes": ["🌙 Dark Theme (Giza)", "☀️ White Theme (Nyeupe)", "📱 Theme ya Kifaa (Device)"],
        "help_btn": "❓ Msaada & Mwongozo (Help)", "help_title": "📖 Jaguar System TZ - Mwongozo Kamili wa Matumizi",
        "help_intro": "Karibu! Hapa chini ni maelekezo ya kina ya jinsi kila sehemu ya mfumo wako inavyofanya kazi:",
        "help_items": [
            ("1. Fanya Mauzo & Risiti ya PDF", "Chagua bidhaa iliyopo kwenye stock, jaza idadi na taarifa za mteja, chagua malipo kamili au mkopo, kisha pakua risiti ya PDF au tuma ujumbe WhatsApp."),
            ("2. Ongeza Bidhaa / Stock Mpya", "Sajili bidhaa mpya kabisa pamoja na bei ya kununua na kuuza, au ongeza mzigo mpya kwenye bidhaa zilizopo."),
            ("3. Mtaji & Stock (Ya Zamani vs Mpya)", "Angalia thamani ya mzigo wako uliopo dukani, mzigo wa zamani dhidi ya mpya, na faida inayotarajiwa."),
            ("4. Wateja, Madeni & Muda wa Malipo", "Fuatilia miamala yote ya wateja, kiasi walicholipa na madeni yaliyobaki, na pakua ripoti ya Excel."),
            ("5. Lipa Deni la Mteja & Tuma SMS", "Pokea marejesho ya madeni kutoka kwa wateja wanaodaiwa na uwatumie risiti ya uthibitisho kwa SMS au WhatsApp."),
            ("6. SMS za Ukumbusho", "Ona orodha ya wadaiwa wote na tarehe zao za kulipa, kisha uwatumie ujumbe wa ukumbusho WhatsApp kwa kubofya mara moja."),
            ("7. Rekodi Matumizi ya Kila Siku", "Andika matumizi yote ya duka (kodi, nauli, umeme) ili yakatwe kwenye faida ghafi na kupata faida halisi."),
            ("8. Ripoti ya Mtaji, Faida & Gharama", "Ona jumla ya mtaji uliowekwa, mauzo ya leo, gharama ya bidhaa zilizouzwa, matumizi, na faida halisi ya leo."),
            ("9. Utabiri wa Soko & Dalili za Faida", "Ona bidhaa zinazouzika zaidi, utabiri wa mauzo na faida kwa siku 7 na 30 zijazo, na mwelekeo wa biashara.")
        ],
        "tour_btn": "🧭 Rudia Mwongozo wa Kwanza (Tour)",
        "tour_title": "🎉 Karibu Jaguar System TZ! Mwongozo wa Haraka",
        "tour_steps": [
            ("Hatua ya 1 kati ya 4: Menu Kuu Upande wa Kushoto", "Tumia orodha iliyopo upande wa kushoto muda wowote kubadili kati ya Mauzo, Stock, Madeni, Matumizi, Ripoti, na Utabiri wa AI."),
            ("Hatua ya 2 kati ya 4: Lugha na Mwonekano (Juu Kulia)", "Upande wa juu kulia unaweza kubadili kati ya lugha 6 na kuchagua rangi ya mfumo (Dark, White, au Theme ya simu/kompyuta yako)."),
            ("Hatua ya 3 kati ya 4: Anza kwa Kuweka Bidhaa (Menu 2)", "Kabla ya kufanya mauzo ya kwanza, fungua '2. Ongeza Bidhaa / Stock Mpya' kushoto ili kusajili bidhaa zako na bei zake."),
            ("Hatua ya 4 kati ya 4: Msaada na Kutoka (Chini Kushoto)", "Ukikwama popote, bofya 'Msaada & Mwongozo (Help)' chini kushoto juu ya kitufe cha 'Toka (Logout)'. Sasa uko tayari!")
        ],
        "tour_next": "Mbele ➡️", "tour_prev": "⬅️ Nyuma", "tour_done": "✅ Maliza Mwongozo & Anza", "tour_skip": "Ruka Mwongozo",
        "send_otp": "📩 Tuma OTP", "otp_sent": "Namba ya siri (OTP) imetumwa kwenye email yako!", "reset_btn": "✅ Badili Password",
        "menus": [
            "1. Fanya Mauzo & Risiti ya PDF", "2. Ongeza Bidhaa / Stock Mpya", "3. Mtaji & Stock (Ya Zamani vs Mpya)",
            "4. Wateja, Madeni & Muda wa Malipo", "5. Lipa Deni la Mteja & Tuma SMS", "6. SMS za Ukumbusho",
            "7. Rekodi Matumizi ya Kila Siku", "8. Ripoti ya Mtaji, Faida & Gharama za Bidhaa", "9. Utabiri wa Soko & Dalili za Faida"
        ],
        "no_stock": "Hakuna bidhaa kwenye stock. Ongeza bidhaa kwanza kwenye Menu 2!", "sel_prod": "Chagua Bidhaa",
        "price": "Bei", "avail": "Zilizopo", "qty": "Idadi", "total": "Jumla",
        "cust": "Jina la Mteja", "phone": "Namba ya Simu", "pay_type": "Aina ya Malipo",
        "full_pay": "Malipo Kamili (Paid)", "part_pay": "Mkopo / Malipo Nusu",
        "amt_paid": "Kiasi Kilicholipwa Sasa", "due_dt": "Tarehe ya Kulipa Deni (DD/MM/YYYY)",
        "btn_sale": "✅ Kamilisha Mauzo & Tengeneza PDF", "overpay": "Kiasi kilicholipwa hakiwezi kuzidi jumla ya bei!",
        "sale_ok": "Mauzo Yamekamilika!", "dl_pdf": "📄 Pakua Risiti (PDF)",
        "stk_act": "Chagua Aina ya Stock:", "new_p": "🆕 Bidhaa Mpya Kabisa", "restk": "🔄 Ongeza Mzigo Kwenye Bidhaa Iliyopo",
        "p_name": "Jina la Bidhaa", "buy_p": "Bei ya Kununua", "sell_p": "Bei ya Kuuzia",
        "init_q": "Idadi ya Stock ya Awali", "save_p": "💾 Hifadhi Bidhaa Mpya & Mtaji",
        "add_q": "Idadi ya Stock Mpya Unayoongeza", "new_buy": "Bei Mpya ya Kununua (acha tupu kama haijabadilika)",
        "save_rstk": "🔄 Hifadhi Stock Mpya", "dl_xl": "📥 Pakua Ripoti (Excel)",
        "no_debt": "🎉 Wateja wote wamelipa madeni yao!", "sel_rec": "Chagua Risiti ya Mteja",
        "rem_debt": "Deni Lililobaki", "pay_debt": "✅ Thibitisha Malipo ya Deni & Tuma SMS",
        "exp_desc": "Maelezo ya Matumizi", "exp_amt": "Kiasi Kilichotumika", "save_exp": "💾 Hifadhi Matumizi ya Leo",
        "rec_exp": "📋 Matumizi ya Hivi Karibuni", "cap_ov": "💼 Muhtasari wa Mtaji na Fedha za Leo",
        "tot_cap": "Mtaji Wote Uliowekwa", "cur_stk": "Thamani ya Stock Iliyopo", "cogs": "Gharama ya Bidhaa Zilizouzwa",
        "td_sales": "Mauzo ya Leo", "td_cogs": "Gharama ya Bidhaa za Leo", "td_exp": "Matumizi ya Leo", "td_prof": "Faida Halisi ya Leo",
        "d_prod": "📦 Gharama na Faida ya Kila Bidhaa Kwa Siku", "top_p": "🔥 Bidhaa Zinazouzika Zaidi",
        "fcast": "🔮 Utabiri wa Soko Kwa Siku 30 Zijazo", "n7": "Mauzo Siku 7 Zijazo", "n30": "Mauzo Siku 30 Zijazo",
        "n30_p": "Faida Siku 30 Zijazo", "sig": "📈 Dalili za Mwelekeo wa Faida"
    },
        "हिन्दी (Hindi)": {
        "btn_reg": "📝 नया खाता बनाएं (नया उपयोगकर्ता)", "btn_log": "🔐 लॉगिन (पहले से खाता है)",
        "reset_tab": "🔑 पासवर्ड रीसेट (OTP)", "user": "यूज़रनेम", "pass": "पासवर्ड", "login_btn": "लॉगिन करें",
        "shop_name": "दुकान का नाम", "email": "ईमेल", "conf_pass": "पासवर्ड की पुष्टि करें",
        "signup_btn": "खाता बनाएं", "reg_ok": "✅ खाता सफलतापूर्वक बन गया! कृपया अब लॉगिन करें।",
        "login_err": "अमान्य यूज़रनेम या पासवर्ड!", "fill_all": "कृपया सभी फ़ील्ड भरें!",
        "pass_err": "पासवर्ड मेल नहीं खाते!", "logout": "🚪 लॉगआउट", "menu_suf": "मुख्य मेनू",
        "days": ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"], "time_w": "समय",
        "theme_lbl": "थीम", "themes": ["🌙 डार्क थीम", "☀️ व्हाइट थीम", "📱 डिवाइस थीम"],
        "help_btn": "❓ सहायता और गाइड (Help)", "help_title": "📖 Jaguar System TZ - पूर्ण उपयोगकर्ता मार्गदर्शिका",
        "help_intro": "स्वागत है! नीचे आपके व्यवसाय सिस्टम के प्रत्येक भाग के काम करने का तरीका दिया गया है:",
        "help_items": [
            ("1. बिक्री और PDF रसीद", "स्टॉक से उत्पाद चुनें, मात्रा और ग्राहक विवरण दर्ज करें, पूर्ण या आंशिक भुगतान चुनें, और PDF रसीद या WhatsApp संदेश भेजें।"),
            ("2. नया स्टॉक जोड़ें", "खरीद और बिक्री मूल्य के साथ नए उत्पाद जोड़ें या मौजूदा उत्पादों में नया स्टॉक जोड़ें।"),
            ("3. पूंजी और स्टॉक मूल्यांकन", "अपने वर्तमान स्टॉक का मूल्य, पुराना बनाम नया स्टॉक, और अपेक्षित लाभ देखें।"),
            ("4. ग्राहक और उधार विवरण", "सभी ग्राहक लेनदेन, भुगतान की गई राशि और शेष उधार को ट्रैक करें और Excel में डाउनलोड करें।"),
            ("5. उधार चुकाएं और SMS", "ग्राहकों से उधार भुगतान दर्ज करें और SMS या WhatsApp द्वारा तुरंत पुष्टि भेजें।"),
            ("6. उधार SMS रिमाइंडर", "देय तिथियों के साथ सभी उधारकर्ताओं को देखें और एक क्लिक में WhatsApp रिमाइंडर भेजें।"),
            ("7. दैनिक खर्च दर्ज करें", "दैनिक दुकान के खर्च (किराया, बिजली, परिवहन) दर्ज करें ताकि शुद्ध लाभ की गणना हो सके।"),
            ("8. पूंजी, दैनिक लाभ और लागत रिपोर्ट", "कुल निवेशित पूंजी, आज की बिक्री, बेचे गए माल की लागत, खर्च और आज का शुद्ध लाभ देखें।"),
            ("9. AI बाजार भविष्यवाणी", "सबसे अधिक बिकने वाले उत्पाद, 7 और 30 दिनों की बिक्री/लाभ का पूर्वानुमान और लाभ के संकेत देखें।")
        ],
        "tour_btn": "🧭 गाइडिंग टूर फिर से शुरू करें",
        "tour_title": "🎉 Jaguar System TZ में आपका स्वागत है! त्वरित गाइड",
        "tour_steps": [
            ("चरण 1/4: बायां नेविगेशन मेनू", "बिक्री, स्टॉक, उधार, खर्च, रिपोर्ट और AI भविष्यवाणी के बीच स्विच करने के लिए बाएं साइडबार मेनू का उपयोग करें।"),
            ("चरण 2/4: भाषा और थीम (ऊपर दाएं)", "ऊपरी दाएं कोने में, आप 6 भाषाओं के बीच स्विच कर सकते हैं और डार्क, व्हाइट या डिवाइस थीम चुन सकते हैं।"),
            ("चरण 3/4: स्टॉक जोड़ने से शुरुआत करें (मेनू 2)", "अपनी पहली बिक्री करने से पहले, अपने उत्पादों और कीमतों को दर्ज करने के लिए बाईं ओर '2. नया स्टॉक जोड़ें' खोलें।"),
            ("चरण 4/4: सहायता और लॉगआउट (नीचे बाएं)", "किसी भी समय सहायता चाहिए? 'लॉगआउट' बटन के ठीक ऊपर नीचे बाईं ओर 'सहायता और गाइड' पर क्लिक करें।")
        ],
        "tour_next": "आगे ➡️", "tour_prev": "⬅️ पीछे", "tour_done": "✅ टूर पूरा करें और शुरू करें", "tour_skip": "टूर छोड़ें",
        "send_otp": "📩 OTP भेजें", "otp_sent": "आपके ईमेल पर OTP भेज दिया गया है!", "reset_btn": "✅ पासवर्ड रीसेट करें",
        "menus": [
            "1. बिक्री और PDF रसीद", "2. नया स्टॉक जोड़ें", "3. पूंजी और स्टॉक (पुराना बनाम नया)",
            "4. ग्राहक और उधार विवरण", "5. उधार चुकाएं और SMS", "6. उधार SMS",
            "7. दैनिक खर्च दर्ज करें", "8. पूंजी, दैनिक लाभ और उत्पाद लागत रिपोर्ट", "9. AI बाजार भविष्यवाणी"
        ],
        "no_stock": "स्टॉक में कोई उत्पाद नहीं है। पहले मेनू 2 में उत्पाद जोड़ें!", "sel_prod": "उत्पाद चुनें",
        "price": "कीमत", "avail": "उपलब्ध", "qty": "मात्रा", "total": "कुल",
        "cust": "ग्राहक का नाम", "phone": "फ़ोन नंबर", "pay_type": "भुगतान प्रकार",
        "full_pay": "पूर्ण भुगतान (Paid)", "part_pay": "उधार / आंशिक भुगतान",
        "amt_paid": "अभी भुगतान की गई राशि", "due_dt": "देय तिथि (DD/MM/YYYY)",
        "btn_sale": "✅ बिक्री पूरी करें और PDF बनाएं", "overpay": "भुगतान राशि कुल राशि से अधिक नहीं हो सकती!",
        "sale_ok": "बिक्री पूरी हुई!", "dl_pdf": "📄 रसीद डाउनलोड करें (PDF)",
        "stk_act": "स्टॉक विकल्प चुनें:", "new_p": "🆕 नया उत्पाद", "restk": "🔄 मौजूदा उत्पाद में स्टॉक जोड़ें",
        "p_name": "उत्पाद का नाम", "buy_p": "खरीद मूल्य", "sell_p": "बिक्री मूल्य",
        "init_q": "प्रारंभिक स्टॉक मात्रा", "save_p": "💾 नया उत्पाद और पूंजी सहेजें",
        "add_q": "जोड़ने के लिए मात्रा", "new_buy": "नया खरीद मूल्य (अपरिवर्तित होने पर खाली छोड़ें)",
        "save_rstk": "🔄 स्टॉक अपडेट सहेजें", "dl_xl": "📥 रिपोर्ट डाउनलोड करें (Excel)",
        "no_debt": "🎉 सभी ग्राहकों ने अपना उधार चुका दिया है!", "sel_rec": "ग्राहक रसीद चुनें",
        "rem_debt": "शेष उधार", "pay_debt": "✅ उधार भुगतान की पुष्टि करें और SMS भेजें",
        "exp_desc": "खर्च का विवरण", "exp_amt": "खर्च की गई राशि", "save_exp": "💾 दैनिक खर्च सहेजें",
        "rec_exp": "📋 हाल के दैनिक खर्च", "cap_ov": "💼 पूंजी और आज का वित्तीय विवरण",
        "tot_cap": "कुल निवेशित पूंजी", "cur_stk": "वर्तमान स्टॉक मूल्य", "cogs": "बेचे गए माल की लागत (COGS)",
        "td_sales": "आज की बिक्री", "td_cogs": "आज के माल की लागत", "td_exp": "आज का खर्च", "td_prof": "आज का शुद्ध लाभ",
        "d_prod": "📦 प्रति उत्पाद दैनिक लागत और लाभ", "top_p": "🔥 सर्वाधिक बिकने वाले उत्पाद",
        "fcast": "🔮 अगले 30 दिनों का बाजार पूर्वानुमान", "n7": "अगले 7 दिनों की बिक्री", "n30": "अगले 30 दिनों की बिक्री",
        "n30_p": "अगले 30 दिनों का लाभ", "sig": "📈 लाभ प्रवृत्ति संकेत"
    },
    "العربية (Arabic)": {
        "btn_reg": "📝 إنشاء حساب (مستخدم جديد)", "btn_log": "🔐 تسجيل الدخول (لديك حساب بالفعل)",
        "reset_tab": "🔑 استعادة كلمة المرور (OTP)", "user": "اسم المستخدم", "pass": "كلمة المرور", "login_btn": "تسجيل الدخول",
        "shop_name": "اسم المتجر", "email": "البريد الإلكتروني", "conf_pass": "تأكيد كلمة المرور",
        "signup_btn": "إنشاء حساب", "reg_ok": "✅ تم إنشاء الحساب بنجاح! يرجى تسجيل الدخول الآن.",
        "login_err": "اسم المستخدم أو كلمة المرور غير صحيحة!", "fill_all": "يرجى ملء جميع الحقول!",
        "pass_err": "كلمات المرور غير متطابقة!", "logout": "🚪 خروج", "menu_suf": "القائمة الرئيسية",
        "days": ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"], "time_w": "الوقت",
        "theme_lbl": "المظهر", "themes": ["🌙 المظهر الداكن", "☀️ المظهر الفاتح", "📱 مظهر الجهاز"],
        "help_btn": "❓ المساعدة والدليل (Help)", "help_title": "📖 Jaguar System TZ - دليل المستخدم الكامل",
        "help_intro": "مرحبًا بك! فيما يلي شرح كامل لكيفية عمل كل قسم في نظام عملك:",
        "help_items": [
            ("1. المبيعات وإيصال PDF", "اختر منتجًا من المخزون، وأدخل الكمية وبيانات العميل، واختر الدفع الكامل أو الجزئي، وأنشئ إيصال PDF أو رسالة واتساب."),
            ("2. إضافة أو تجديد المخزون", "سجّل منتجات جديدة بأسعار الشراء والبيع أو أضف مخزونًا جديدًا للمنتجات الحالية."),
            ("3. رأس المال والمخزون", "اعرض قيمة مخزونك الحالي، والمخزون القديم مقابل الجديد، والربح المتوقع."),
            ("4. العملاء وسجل الدفعات", "تتبع جميع معاملات العملاء والمبالغ المدفوعة والديون المتبقية وقم بتصديرها إلى Excel."),
            ("5. سداد دين وإرسال SMS", "سجّل مدفوعات الديون من العملاء وأرسل تأكيدًا فوريًا عبر الرسائل القصيرة أو واتساب."),
            ("6. رسائل تذكير الديون", "اعرض جميع المدينين وتواريخ الاستحقاق وأرسل تذكيرات الدفع عبر واتساب بنقرة واحدة."),
            ("7. المصروفات اليومية", "سجّل مصروفات المتجر اليومية (الإيجار، الكهرباء، النقل) لخصمها من إجمالي الربح."),
            ("8. تقرير رأس المال والأرباح والتكلفة", "اطلع على إجمالي رأس المال المستثمر ومبيعات اليوم وتكلفة البضائع والمصروفات وصافي الربح."),
            ("9. توقعات السوق والربح بالذكاء الاصطناعي", "اعرض المنتجات الأكثر مبيعًا وتوقعات المبيعات والأرباح لـ 7 و30 يومًا القادمة.")
        ],
        "tour_btn": "🧭 إعادة الجولة الإرشادية",
        "tour_title": "🎉 مرحبًا بك في Jaguar System TZ! جولة سريعة",
        "tour_steps": [
            ("الخطوة 1 من 4: قائمة التنقل اليسرى", "استخدم القائمة الجانبية اليسرى في أي وقت للتنقل بين المبيعات والمخزون والديون والمصروفات والتقارير."),
            ("الخطوة 2 من 4: اللغة والمظهر (أعلى اليمين)", "في الزاوية العلوية اليمنى، يمكنك التبديل بين 6 لغات واختيار المظهر الداكن أو الفاتح أو مظهر جهازك."),
            ("الخطوة 3 من 4: ابدأ بإضافة المخزون (القائمة 2)", "قبل إجراء أول عملية بيع، افتح '2. إضافة أو تجديد المخزون' على اليسار لإدخال منتجاتك وأسعارها."),
            ("الخطوة 4 من 4: المساعدة والخروج (أسفل اليسار)", "هل تحتاج إلى مساعدة؟ انقر على 'المساعدة والدليل' في أسفل اليسار فوق زر 'خروج'. أنت جاهز للبدء!")
        ],
        "tour_next": "التالي ➡️", "tour_prev": "⬅️ السابق", "tour_done": "✅ إنهاء الجولة والبدء", "tour_skip": "تخطي الجولة",
        "send_otp": "📩 إرسال رمز OTP", "otp_sent": "تم إرسال الرمز إلى بريدك الإلكتروني!", "reset_btn": "✅ إعادة تعيين كلمة المرور",
        "menus": [
            "1. المبيعات وإيصال PDF", "2. إضافة أو تجديد المخزون", "3. رأس المال والمخزون (القديم والجديد)",
            "4. العملاء وسجل الدفعات", "5. سداد دين وإرسال SMS", "6. رسائل تذكير",
            "7. المصروفات اليومية", "8. تقرير رأس المال والأرباح وتكلفة المنتجات", "9. توقعات السوق والربح"
        ],
        "no_stock": "لا توجد منتجات في المخزون. أضف المنتجات أولاً في القائمة 2!", "sel_prod": "اختر المنتج",
        "price": "السعر", "avail": "المتاح", "qty": "الكمية", "total": "المجموع",
        "cust": "اسم العميل", "phone": "رقم الهاتف", "pay_type": "نوع الدفع",
        "full_pay": "دفع كامل (Paid)", "part_pay": "آجل / دفع جزئي",
        "amt_paid": "المبلغ المدفوع الآن", "due_dt": "تاريخ الاستحقاق (DD/MM/YYYY)",
        "btn_sale": "✅ إتمام البيع وإنشاء PDF", "overpay": "لا يمكن أن يتجاوز المبلغ المدفوع المبلغ الإجمالي!",
        "sale_ok": "تم البيع بنجاح!", "dl_pdf": "📄 تحميل الإيصال (PDF)",
        "stk_act": "اختر نوع المخزون:", "new_p": "🆕 منتج جديد", "restk": "🔄 تجديد مخزون منتج حالي",
        "p_name": "اسم المنتج", "buy_p": "سعر الشراء", "sell_p": "سعر البيع",
        "init_q": "الكمية الأولية", "save_p": "💾 حفظ المنتج الجديد",
        "add_q": "الكمية المراد إضافتها", "new_buy": "سعر الشراء الجديد (اتركه فارغًا إذا لم يتغير)",
        "save_rstk": "🔄 حفظ التجديد", "dl_xl": "📥 تحميل التقرير (Excel)",
        "no_debt": "🎉 جميع العملاء سددوا ديونهم!", "sel_rec": "اختر إيصال العميل",
        "rem_debt": "الدين المتبقي", "pay_debt": "✅ تأكيد سداد الدين وإرسال SMS",
        "exp_desc": "وصف المصروف", "exp_amt": "المبلغ المنفق", "save_exp": "💾 حفظ المصروف اليومي",
        "rec_exp": "📋 المصروفات اليومية الأخيرة", "cap_ov": "💼 نظرة عامة على رأس المال والمالية اليوم",
        "tot_cap": "إجمالي رأس المال المستثمر", "cur_stk": "قيمة المخزون الحالي", "cogs": "تكلفة البضائع المباعة",
        "td_sales": "مبيعات اليوم", "td_cogs": "تكلفة بضائع اليوم", "td_exp": "مصروفات اليوم", "td_prof": "صافي ربح اليوم",
        "d_prod": "📦 التكلفة والربح اليومي لكل منتج", "top_p": "🔥 المنتجات الأكثر مبيعًا",
        "fcast": "🔮 توقعات السوق لـ 30 يومًا القادمة", "n7": "مبيعات 7 أيام القادمة", "n30": "مبيعات 30 يومًا القادمة",
        "n30_p": "أرباح 30 يومًا القادمة", "sig": "📈 إشارات اتجاه الربح"
    },
    "中文 (Chinese)": {
        "btn_reg": "📝 注册（新用户）", "btn_log": "🔐 登录（已有账号）",
        "reset_tab": "🔑 重置密码 (OTP)", "user": "用户名", "pass": "密码", "login_btn": "登录系统",
        "shop_name": "商店名称", "email": "电子邮箱", "conf_pass": "确认密码",
        "signup_btn": "创建账号", "reg_ok": "✅ 账号创建成功！请立即登录。",
        "login_err": "用户名或密码错误！", "fill_all": "请填写所有字段！",
        "pass_err": "两次输入的密码不一致！", "logout": "🚪 退出登录", "menu_suf": "功能菜单",
        "days": ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"], "time_w": "时间",
        "theme_lbl": "主题", "themes": ["🌙 深色主题", "☀️ 浅色主题", "📱 跟随设备主题"],
        "help_btn": "❓ 帮助与使用指南", "help_title": "📖 Jaguar System TZ - 完整使用指南",
        "help_intro": "欢迎使用！以下是本商业系统各个功能模块的详细说明：",
        "help_items": [
            ("1. 销售与PDF小票", "从库存中选择商品，输入数量和客户信息，选择全额或部分付款，生成可下载的PDF小票和WhatsApp通知。"),
            ("2. 添加新商品/补货", "录入全新商品的进价和售价，或为现有商品补充新库存（自动计算平均成本）。"),
            ("3. 资本与库存评估", "查看当前库存总价值、旧库存与新补货对比以及预期利润。"),
            ("4. 客户欠款与付款记录", "追踪所有客户交易、已付金额和剩余欠款，并支持导出Excel报表。"),
            ("5. 客户还款与短信", "记录客户还款金额，并通过短信或WhatsApp发送即时收款确认。"),
            ("6. 催款短信提醒", "查看所有欠款客户及还款日期，一键发送WhatsApp催款提醒。"),
            ("7. 记录每日支出", "记录店铺日常开支（房租、水电、运费等），自动从毛利润中扣除。"),
            ("8. 资本、每日利润与成本报表", "查看总投入资本、今日销售额、已售商品成本、今日支出及净利润。"),
            ("9. AI市场与利润预测", "查看热销商品排行、未来7天和30天销售额与利润预测以及趋势信号。")
        ],
        "tour_btn": "🧭 重新开始新手引导",
        "tour_title": "🎉 欢迎使用 Jaguar System TZ！快速操作引导",
        "tour_steps": [
            ("第 1/4 步：左侧导航菜单", "随时使用左侧边栏菜单在销售、库存、欠款、支出、报表和AI预测之间切换。"),
            ("第 2/4 步：语言与主题（右上角）", "在页面右上角，您可以切换6种语言，并选择深色、浅色或跟随设备的主题。"),
            ("第 3/4 步：从添加库存开始（菜单 2）", "在进行第一笔销售前，请先点击左侧“2. 添加新商品/补货”录入您的商品和价格。"),
            ("第 4/4 步：帮助与退出（左下角）", "随时需要帮助？点击左下角“退出登录”按钮上方的“帮助与使用指南”。现在开始吧！")
        ],
        "tour_next": "下一步 ➡️", "tour_prev": "⬅️ 上一步", "tour_done": "✅ 完成引导并开始", "tour_skip": "跳过引导",
        "send_otp": "📩 发送验证码 (OTP)", "otp_sent": "验证码已发送至您的邮箱！", "reset_btn": "✅ 重置密码",
        "menus": [
            "1. 销售与PDF小票", "2. 添加新商品/补货", "3. 资本与库存对比(旧库存vs新库存)",
            "4. 客户欠款与付款记录", "5. 客户还款与短信", "6. 催款短信",
            "7. 记录每日支出", "8. 资本、每日利润与商品成本报表", "9. AI市场与利润预测"
        ],
        "no_stock": "库存暂无商品，请先在菜单2中添加商品！", "sel_prod": "选择商品",
        "price": "单价", "avail": "可用库存", "qty": "数量", "total": "总计",
        "cust": "客户姓名", "phone": "电话号码", "pay_type": "付款方式",
        "full_pay": "全额付款 (Paid)", "part_pay": "赊账 / 部分付款",
        "amt_paid": "本次实付金额", "due_dt": "还款日期 (DD/MM/YYYY)",
        "btn_sale": "✅ 完成销售并生成PDF", "overpay": "实付金额不能超过总金额！",
        "sale_ok": "销售已完成！", "dl_pdf": "📄 下载小票 (PDF)",
        "stk_act": "选择库存操作：", "new_p": "🆕 添加全新商品", "restk": "🔄 现有商品补货",
        "p_name": "商品名称", "buy_p": "进货单价", "sell_p": "销售单价",
        "init_q": "初始库存数量", "save_p": "💾 保存新商品与资本",
        "add_q": "新增补货数量", "new_buy": "新进货单价（若未变动请留空）",
        "save_rstk": "🔄 保存补货", "dl_xl": "📥 下载报表 (Excel)",
        "no_debt": "🎉 所有客户已结清欠款！", "sel_rec": "选择客户小票",
        "rem_debt": "剩余欠款", "pay_debt": "✅ 确认还款并生成短信",
        "exp_desc": "支出说明", "exp_amt": "支出金额", "save_exp": "💾 保存今日支出",
        "rec_exp": "📋 近期每日支出", "cap_ov": "💼 资本与今日财务概览",
        "tot_cap": "总投入资本", "cur_stk": "当前库存价值", "cogs": "已售商品成本 (COGS)",
        "td_sales": "今日销售额", "td_cogs": "今日商品成本", "td_exp": "今日支出", "td_prof": "今日净利润",
        "d_prod": "📦 每日各商品成本与利润", "top_p": "🔥 热销商品排行",
        "fcast": "🔮 未来30天市场预测", "n7": "未来7天预计销售额", "n30": "未来30天预计销售额",
        "n30_p": "未来30天预计利润", "sig": "📈 利润趋势信号"
    },
    "Français (French)": {
        "btn_reg": "📝 S'inscrire (Nouvel utilisateur)", "btn_log": "🔐 Connexion (Déjà un compte)",
        "reset_tab": "🔑 Mot de passe oublié (OTP)", "user": "Utilisateur", "pass": "Mot de passe", "login_btn": "Se connecter",
        "shop_name": "Nom de la Boutique", "email": "Email", "conf_pass": "Confirmer le mot de passe",
        "signup_btn": "Créer un compte", "reg_ok": "✅ Compte créé avec succès ! Veuillez vous connecter.",
        "login_err": "Nom d'utilisateur ou mot de passe invalide !", "fill_all": "Veuillez remplir tous les champs !",
        "pass_err": "Les mots de passe ne correspondent pas !", "logout": "🚪 Déconnexion", "menu_suf": "MENU PRINCIPAL",
        "days": ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"], "time_w": "Heure",
        "theme_lbl": "Thème", "themes": ["🌙 Thème Sombre", "☀️ Thème Clair", "📱 Thème de l'appareil"],
        "help_btn": "❓ Aide & Guide (Help)", "help_title": "📖 Jaguar System TZ - Guide Complet d'Utilisation",
        "help_intro": "Bienvenue ! Voici comment fonctionne chaque section de votre système de gestion :",
        "help_items": [
            ("1. Vente & Reçu PDF", "Sélectionnez un produit en stock, entrez la quantité et le client, choisissez le paiement intégral ou partiel, et générez un reçu PDF ou SMS WhatsApp."),
            ("2. Ajouter / Réapprovisionner Stock", "Enregistrez de nouveaux produits avec prix d'achat/vente ou ajoutez du stock aux articles existants."),
            ("3. Capital & Stock", "Consultez la valeur actuelle de votre stock, l'ancien vs le nouveau stock, et le bénéfice attendu."),
            ("4. Clients, Dettes & Horodatage", "Suivez toutes les transactions clients, les montants payés et les soldes restants, et exportez vers Excel."),
            ("5. Payer Dette & Envoyer SMS", "Enregistrez les remboursements de dettes des clients et envoyez une confirmation instantanée par SMS ou WhatsApp."),
            ("6. SMS Rappel", "Affichez tous les débiteurs avec les dates d'échéance et envoyez des rappels WhatsApp en un clic."),
            ("7. Dépenses Quotidiennes", "Enregistrez les dépenses quotidiennes de la boutique (loyer, électricité, transport) pour calculer le bénéfice net."),
            ("8. Rapport Capital, Profits & Coûts", "Visualisez le capital total investi, les ventes du jour, le coût des marchandises vendues, les dépenses et le bénéfice net."),
            ("9. Prédiction Marché IA", "Découvrez les produits les plus vendus, les prévisions sur 7 et 30 jours, et les tendances de profit.")
        ],
        "tour_btn": "🧭 Relancer la visite guidée",
        "tour_title": "🎉 Bienvenue sur Jaguar System TZ ! Visite Rapide",
        "tour_steps": [
            ("Étape 1 sur 4 : Menu de navigation à gauche", "Utilisez le menu latéral gauche à tout moment pour naviguer entre les Ventes, le Stock, les Dettes, les Dépenses et les Rapports."),
            ("Étape 2 sur 4 : Langue et Thème (En haut à droite)", "Dans le coin supérieur droit, changez parmi 6 langues et choisissez le thème Sombre, Clair ou celui de votre appareil."),
            ("Étape 3 sur 4 : Commencez par ajouter du stock (Menu 2)", "Avant votre première vente, ouvrez '2. Ajouter / Réapprovisionner Stock' à gauche pour enregistrer vos produits."),
            ("Étape 4 sur 4 : Aide et Déconnexion (En bas à gauche)", "Besoin d'aide ? Cliquez sur 'Aide & Guide' en bas à gauche juste au-dessus du bouton 'Déconnexion'. Vous êtes prêt !")
        ],
        "tour_next": "Suivant ➡️", "tour_prev": "⬅️ Retour", "tour_done": "✅ Terminer & Commencer", "tour_skip": "Passer la visite",
        "send_otp": "📩 Envoyer OTP", "otp_sent": "Code OTP envoyé à votre adresse email !", "reset_btn": "✅ Réinitialiser le mot de passe",
        "menus": [
            "1. Vente & Reçu PDF", "2. Ajouter / Réapprovisionner Stock", "3. Capital & Stock (Ancien vs Nouveau)",
            "4. Clients, Dettes & Horodatage", "5. Payer Dette & Envoyer SMS", "6. SMS Rappel",
            "7. Dépenses Quotidiennes", "8. Rapport Capital, Profits & Coûts Produits", "9. Prédiction Marché IA"
        ],
        "no_stock": "Aucun produit en stock. Ajoutez d'abord des produits dans le Menu 2 !", "sel_prod": "Sélectionner un produit",
        "price": "Prix", "avail": "Disponible", "qty": "Quantité", "total": "Total",
        "cust": "Nom du client", "phone": "Numéro de téléphone", "pay_type": "Type de paiement",
        "full_pay": "Paiement intégral (Paid)", "part_pay": "Crédit / Paiement partiel",
        "amt_paid": "Montant payé maintenant", "due_dt": "Date d'échéance (DD/MM/YYYY)",
        "btn_sale": "✅ Terminer la vente & Générer PDF", "overpay": "Le montant payé ne peut pas dépasser le total !",
        "sale_ok": "Vente terminée !", "dl_pdf": "📄 Télécharger le reçu (PDF)",
        "stk_act": "Choisir l'action de stock :", "new_p": "🆕 Nouveau produit", "restk": "🔄 Réapprovisionner un produit",
        "p_name": "Nom du produit", "buy_p": "Prix d'achat", "sell_p": "Prix de vente",
        "init_q": "Quantité initiale", "save_p": "💾 Enregistrer le produit",
        "add_q": "Quantité à ajouter", "new_buy": "Nouveau prix d'achat (laisser vide si inchangé)",
        "save_rstk": "🔄 Enregistrer le réapprovisionnement", "dl_xl": "📥 Télécharger le rapport (Excel)",
        "no_debt": "🎉 Tous les clients ont réglé leurs dettes !", "sel_rec": "Sélectionner le reçu client",
        "rem_debt": "Dette restante", "pay_debt": "✅ Confirmer le paiement & Envoyer SMS",
        "exp_desc": "Description de la dépense", "exp_amt": "Montant dépensé", "save_exp": "💾 Enregistrer la dépense",
        "rec_exp": "📋 Dépenses quotidiennes récentes", "cap_ov": "💼 Aperçu du capital et des finances d'aujourd'hui",
        "tot_cap": "Capital total investi", "cur_stk": "Valeur du stock actuel", "cogs": "Coût des marchandises vendues",
        "td_sales": "Ventes d'aujourd'hui", "td_cogs": "Coût des marchandises aujourd'hui", "td_exp": "Dépenses d'aujourd'hui", "td_prof": "Bénéfice net d'aujourd'hui",
        "d_prod": "📦 Coût et bénéfice quotidiens par produit", "top_p": "🔥 Produits les plus vendus",
        "fcast": "🔮 Prévisions du marché sur 30 jours", "n7": "Ventes prévues (7 jours)", "n30": "Ventes prévues (30 jours)",
        "n30_p": "Bénéfice prévu (30 jours)", "sig": "📈 Signaux de tendance des bénéfices"
    }
}
# --- SESSION STATES ---
if "lang" not in st.session_state:
    st.session_state.lang = "English"
if "theme_idx" not in st.session_state:
    st.session_state.theme_idx = 0
if "user_id" not in st.session_state:
    st.session_state.user_id = None
    st.session_state.jina_duka = ""
    st.session_state.username = ""
if "auth_page" not in st.session_state:
    st.session_state.auth_page = None
if "active_menu" not in st.session_state:
    st.session_state.active_menu = 0
if "show_help" not in st.session_state:
    st.session_state.show_help = False
if "show_tour" not in st.session_state:
    st.session_state.show_tour = False
if "tour_step" not in st.session_state:
    st.session_state.tour_step = 0
if "is_new_account" not in st.session_state:
    st.session_state.is_new_account = False

T = LANG[st.session_state.lang]

def pata_wakati_tz():
    tz_eat = timezone(timedelta(hours=3))
    sasa = datetime.now(tz_eat)
    siku = T["days"][sasa.weekday()]
    tarehe = sasa.strftime("%d/%m/%Y")
    saa = sasa.strftime("%H:%M:%S")
    return siku, tarehe, f"{siku}, {tarehe} | {T['time_w']} {saa}"

siku_leo, tarehe_leo, muda_kamili = pata_wakati_tz()

# --- TOP RIGHT CONTROLS: LANGUAGE (6) & THEME (DARK / WHITE / DEVICE) ---
sp_left, top_right_col = st.columns([2.2, 1.8])
with top_right_col:
    tr_lang, tr_theme = st.columns(2)
    with tr_lang:
        sel_lang = st.selectbox(
            "🌐 Language",
            list(LANG.keys()),
            index=list(LANG.keys()).index(st.session_state.lang),
            label_visibility="collapsed"
        )
        if sel_lang != st.session_state.lang:
            st.session_state.lang = sel_lang
            st.rerun()
    with tr_theme:
        sel_theme = st.selectbox(
            "🎨 Theme",
            range(len(T["themes"])),
            index=st.session_state.theme_idx,
            format_func=lambda i: T["themes"][i],
            label_visibility="collapsed"
        )
        if sel_theme != st.session_state.theme_idx:
            st.session_state.theme_idx = sel_theme
            st.rerun()

T = LANG[st.session_state.lang]

# --- DYNAMIC THEME CSS (0: DARK, 1: WHITE, 2: DEVICE/SYSTEM) ---
dark_vars = """
    --bg-app: linear-gradient(135deg, #111827 0%, #1F2937 50%, #374151 100%);
    --bg-card: #000000;
    --bg-sidebar: #050505;
    --text-main: #FFFFFF;
    --text-muted: #CBD5E1;
    --border-card: #334155;
    --accent: #F59E0B;
    --gold-txt: #FFD700;
    --input-bg: #000000;
    --hover-bg: #1F2937;
"""

light_vars = """
    --bg-app: linear-gradient(135deg, #F1F5F9 0%, #E2E8F0 50%, #CBD5E1 100%);
    --bg-card: #FFFFFF;
    --bg-sidebar: #F8FAFC;
    --text-main: #0F172A;
    --text-muted: #475569;
    --border-card: #CBD5E1;
    --accent: #D97706;
    --gold-txt: #B45309;
    --input-bg: #FFFFFF;
    --hover-bg: #F1F5F9;
"""

if st.session_state.theme_idx == 0:
    theme_css = f":root {{ {dark_vars} }}"
elif st.session_state.theme_idx == 1:
    theme_css = f":root {{ {light_vars} }}"
else:
    theme_css = f"""
    :root {{ {light_vars} }}
    @media (prefers-color-scheme: dark) {{
        :root {{ {dark_vars} }}
    }}
    """

st.markdown(f"""
<style>
    {theme_css}
    @keyframes wakaZima {{
        0%, 100% {{ opacity: 1; text-shadow: 0 0 8px currentColor; }}
        50%      {{ opacity: 0.45; text-shadow: none; }}
    }}
    .jgr-let {{ display: inline-block; font-size: 13px; font-weight: 900; letter-spacing: 1px; animation: wakaZima 1.6s infinite ease-in-out; }}
    .stApp {{
        background: var(--bg-app) !important;
        color: var(--text-main) !important;
    }}
    [data-testid="stDecoration"], [data-testid="stToolbar"], .stAppDeployButton, #MainMenu {{
        display: none !important;
    }}
    [data-testid="stHeader"] {{
        background: transparent !important;
    }}
    [data-testid="stSidebar"] {{
        background-color: var(--bg-sidebar) !important;
        border-right: 2px solid var(--accent) !important;
    }}
    [data-testid="stSidebar"] * {{
        color: var(--text-main) !important;
    }}
    .stButton > button, [data-testid="stSidebar"] button, [data-testid="stDownloadButton"] > button {{
        background-color: var(--bg-card) !important;
        color: var(--text-main) !important;
        border: 1.5px solid var(--accent) !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
    }}
    .stButton > button:hover, [data-testid="stSidebar"] button:hover {{
        background-color: var(--hover-bg) !important;
        border-color: var(--gold-txt) !important;
    }}
    [data-testid="stMainBlockContainer"] {{
        max-width: 960px !important;
        margin: 0.5rem auto !important;
        background-color: var(--bg-card) !important;
        border: 1.5px solid var(--border-card) !important;
        border-radius: 18px !important;
        padding: 1.4rem 1.6rem !important;
        box-shadow: 0 12px 35px rgba(0, 0, 0, 0.25) !important;
    }}
    [data-testid="stMainBlockContainer"] * {{
        color: var(--text-main) !important;
    }}
    input, textarea {{
        background-color: var(--input-bg) !important;
        color: var(--text-main) !important;
        border: 1.5px solid var(--border-card) !important;
    }}
    [data-testid="stAlert"], [data-testid="stAlert"] > div {{
        background-color: var(--bg-card) !important;
        border: 1.5px solid var(--accent) !important;
        border-radius: 10px !important;
    }}
    [data-testid="stAlert"] p, [data-testid="stAlert"] span, [data-testid="stAlert"] div {{
        color: var(--gold-txt) !important;
        font-weight: 700 !important;
    }}
    div[data-baseweb="select"] > div,
    div[data-baseweb="select"] > div > div,
    [data-testid="stSelectbox"] div[role="button"] {{
        background-color: var(--input-bg) !important;
        color: var(--text-main) !important;
        border: 1.5px solid var(--accent) !important;
        border-radius: 8px !important;
    }}
    div[data-baseweb="select"] svg,
    [data-testid="stSelectbox"] svg {{
        fill: var(--gold-txt) !important;
        color: var(--gold-txt) !important;
    }}
    ul[data-baseweb="menu"],
    ul[data-baseweb="menu"] li {{
        background-color: var(--bg-card) !important;
        color: var(--text-main) !important;
    }}
    ul[data-baseweb="menu"] li:hover {{
        background-color: var(--hover-bg) !important;
        color: var(--gold-txt) !important;
    }}
    [data-testid="stNumberInput"] button {{
        background-color: var(--bg-card) !important;
        color: var(--gold-txt) !important;
        border: 1px solid var(--accent) !important;
    }}
    @keyframes tembeaBannerSafi {{
        0%   {{ transform: translateX(100%); }}
        100% {{ transform: translateX(-100%); }}
    }}
    .shop-center-banner {{
        width: 100%;
        overflow: hidden;
        white-space: nowrap;
        background: var(--bg-card);
        border: 2px solid var(--accent);
        border-radius: 12px;
        padding: 12px 0;
        margin-bottom: 16px;
        text-align: center;
    }}
    .shop-center-text {{
        display: inline-block;
        font-size: 24px;
        font-weight: 900;
        letter-spacing: 2px;
        color: var(--gold-txt) !important;
        filter: none !important;
        -webkit-filter: none !important;
        animation: tembeaBannerSafi 14s linear infinite;
    }}
</style>
""", unsafe_allow_html=True)

def onyesha_powered_by():
    st.markdown("""
    <div style="display:inline-flex; align-items:center; gap:6px; padding:6px 12px; border-radius:10px; background:#000000; border:1px solid #f59e0b; margin-bottom:8px;">
        <span style="font-size:16px;">🐆</span>
        <div>
            <div style="font-size:9px; color:#cbd5e1 !important; font-weight:700; letter-spacing:1px;">POWERED BY</div>
            <div>
                <span class="jgr-let" style="color:#FF3B30 !important; animation-delay:0.0s;">J</span>
                <span class="jgr-let" style="color:#FF9500 !important; animation-delay:0.1s;">A</span>
                <span class="jgr-let" style="color:#FFCC00 !important; animation-delay:0.2s;">G</span>
                <span class="jgr-let" style="color:#34C759 !important; animation-delay:0.3s;">U</span>
                <span class="jgr-let" style="color:#00C7BE !important; animation-delay:0.4s;">A</span>
                <span class="jgr-let" style="color:#32ADE6 !important; animation-delay:0.5s;">R</span>
                <span style="display:inline-block; width:4px;"></span>
                <span class="jgr-let" style="color:#007AFF !important; animation-delay:0.6s;">S</span>
                <span class="jgr-let" style="color:#5856D6 !important; animation-delay:0.7s;">Y</span>
                <span class="jgr-let" style="color:#AF52DE !important; animation-delay:0.8s;">S</span>
                <span class="jgr-let" style="color:#FF2D55 !important; animation-delay:0.9s;">T</span>
                <span class="jgr-let" style="color:#FFD60A !important; animation-delay:1.0s;">E</span>
                <span class="jgr-let" style="color:#30D158 !important; animation-delay:1.1s;">M</span>
                <span style="display:inline-block; width:4px;"></span>
                <span class="jgr-let" style="color:#38BDF8 !important; animation-delay:1.2s;">T</span>
                <span class="jgr-let" style="color:#F472B6 !important; animation-delay:1.3s;">Z</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

with st.sidebar:
    onyesha_powered_by()
if st.session_state.user_id is None:
    st.caption(f"🕒 {muda_kamili} (EAT)")

    if st.session_state.auth_page is None:
        c1, c2 = st.columns(2)
        with c1:
            if st.button(T["btn_reg"], use_container_width=True):
                st.session_state.auth_page = "Register"
                st.rerun()
        with c2:
            if st.button(T["btn_log"], use_container_width=True):
                st.session_state.auth_page = "Sign In"
                st.rerun()

    elif st.session_state.auth_page == "Register":
        if st.button(T["btn_log"]):
            st.session_state.auth_page = "Sign In"
            st.rerun()
        st.subheader(T["btn_reg"])
        d_new = st.text_input(T["shop_name"])
        e_new = st.text_input(T["email"])
        u_new = st.text_input(T["user"], key="r_user")
        p_new = st.text_input(T["pass"], type="password", key="r_pass")
        p_cnf = st.text_input(T["conf_pass"], type="password")
        if st.button(T["signup_btn"], use_container_width=True):
            if not d_new or not e_new or not u_new or not p_new:
                st.warning(T["fill_all"])
            elif p_new != p_cnf:
                st.error(T["pass_err"])
            else:
                try:
                    conn = get_conn()
                    cur = conn.cursor()
                    cur.execute(
                        "INSERT INTO watumiaji (jina_duka, email, username, password_hash) VALUES (%s, %s, %s, %s)",
                        (d_new.strip(), e_new.strip(), u_new.strip(), hash_password(p_new))
                    )
                    conn.commit()
                    cur.close()
                    conn.close()
                    st.session_state.reg_ok = True
                    st.session_state.is_new_account = True
                    st.session_state.auth_page = "Sign In"
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    elif st.session_state.auth_page == "Sign In":
        top1, top2 = st.columns(2)
        with top1:
            if st.button(T["btn_reg"]):
                st.session_state.auth_page = "Register"
                st.rerun()
        with top2:
            if st.button(T["reset_tab"]):
                st.session_state.auth_page = "Reset"
                st.rerun()

        if st.session_state.get("reg_ok"):
            st.success(T["reg_ok"])
            st.session_state.reg_ok = False

        st.subheader(T["btn_log"])
        u_in = st.text_input(T["user"], key="l_user")
        p_in = st.text_input(T["pass"], type="password", key="l_pass")
        if st.button(T["login_btn"], use_container_width=True):
            conn = get_conn()
            try:
                cur = conn.cursor()
                cur.execute(
                    "SELECT id, jina_duka, username FROM watumiaji WHERE username = %s AND password_hash = %s",
                    (u_in.strip(), hash_password(p_in))
                )
                row = cur.fetchone()
            finally:
                cur.close()
                conn.close()

            if row:
                st.session_state.user_id, st.session_state.jina_duka, st.session_state.username = row[0], row[1], row[2]
                if st.session_state.get("is_new_account"):
                    st.session_state.show_tour = True
                    st.session_state.tour_step = 0
                    st.session_state.is_new_account = False
                st.rerun()
            else:
                st.error(T["login_err"])

    elif st.session_state.auth_page == "Reset":
        if st.button(T["btn_log"]):
            st.session_state.auth_page = "Sign In"
            st.rerun()
        st.subheader(T["reset_tab"])
        reset_email = st.text_input(T["email"])
        if st.button(T["send_otp"]):
            conn = get_conn()
            try:
                cur = conn.cursor()
                cur.execute("SELECT id FROM watumiaji WHERE email = %s", (reset_email.strip(),))
                if cur.fetchone():
                    otp = str(random.randint(100000, 999999))
                    cur.execute("UPDATE watumiaji SET otp_code = %s WHERE email = %s", (otp, reset_email.strip()))
                    conn.commit()
                    res = tuma_otp_email(reset_email.strip(), otp)
                    st.success(T["otp_sent"]) if res is True else st.warning(f"OTP: {otp}")
                else:
                    st.error(T["login_err"])
            finally:
                cur.close()
                conn.close()

        otp_in = st.text_input("OTP")
        new_p = st.text_input(T["pass"], type="password")
        if st.button(T["reset_btn"]):
            conn = get_conn()
            try:
                cur = conn.cursor()
                cur.execute("SELECT id FROM watumiaji WHERE email = %s AND otp_code = %s", (reset_email.strip(), otp_in.strip()))
                if cur.fetchone() and new_p:
                    cur.execute(
                        "UPDATE watumiaji SET password_hash = %s, otp_code = NULL WHERE email = %s",
                        (hash_password(new_p), reset_email.strip())
                    )
                    conn.commit()
                    st.session_state.reg_ok = True
                    st.session_state.auth_page = "Sign In"
                    st.rerun()
                else:
                    st.error(T["login_err"])
            finally:
                cur.close()
                conn.close()

if st.session_state.user_id is not None:
    uid = st.session_state.user_id
    duka_bg = st.session_state.jina_duka.upper()

    # --- LEFT SIDEBAR: MENU 1-9, HELP (ABOVE LOGOUT), LOGOUT (BOTTOM) ---
    with st.sidebar:
        st.caption(f"🕒 {muda_kamili}")
        st.markdown(f"**📌 {T['menu_suf']}**")
        for i, m_label in enumerate(T["menus"]):
            btn_type = "primary" if (not st.session_state.show_help and st.session_state.active_menu == i) else "secondary"
            if st.button(m_label, key=f"nav_menu_{i}", use_container_width=True, type=btn_type):
                st.session_state.active_menu = i
                st.session_state.show_help = False
                st.rerun()

        st.divider()
        # Help Option juu kidogo ya Logout upande wa kushoto
        if st.button(T["help_btn"], key="side_help_btn", use_container_width=True):
            st.session_state.show_help = True
            st.rerun()

        # Logout Button chini upande wa kushoto
        if st.button(T["logout"], key="side_logout_btn", use_container_width=True):
            st.session_state.user_id = None
            st.session_state.jina_duka = ""
            st.session_state.username = ""
            st.session_state.auth_page = None
            st.session_state.show_help = False
            st.session_state.show_tour = False
            st.rerun()

    # --- TOP CENTER: JINA LA BIASHARA LINALOTEMBEA BILA BLUR ---
    st.markdown(f"""
    <div class="shop-center-banner">
        <div class="shop-center-text">🏪 {duka_bg} &nbsp;&nbsp;•&nbsp;&nbsp; 🏪 {duka_bg}</div>
    </div>
    """, unsafe_allow_html=True)

    # --- GUIDING TOUR KWA MTUMIAJI MPYA ---
    if st.session_state.show_tour:
        steps = T["tour_steps"]
        curr = st.session_state.tour_step
        st.info(f"### {T['tour_title']}\n\n**{steps[curr][0]}**\n\n{steps[curr][1]}")
        tc1, tc2, tc3 = st.columns([1, 1, 1])
        with tc1:
            if curr > 0:
                if st.button(T["tour_prev"], use_container_width=True):
                    st.session_state.tour_step -= 1
                    st.rerun()
        with tc2:
            if curr < len(steps) - 1:
                if st.button(T["tour_next"], use_container_width=True):
                    st.session_state.tour_step += 1
                    st.rerun()
            else:
                if st.button(T["tour_done"], use_container_width=True):
                    st.session_state.show_tour = False
                    st.rerun()
        with tc3:
            if st.button(T["tour_skip"], use_container_width=True):
                st.session_state.show_tour = False
                st.rerun()
        st.divider()

    # --- HELP & USER GUIDE PAGE ---
    if st.session_state.show_help:
        st.header(T["help_title"])
        st.write(T["help_intro"])
        if st.button(T["tour_btn"]):
            st.session_state.show_help = False
            st.session_state.show_tour = True
            st.session_state.tour_step = 0
            st.rerun()
        st.divider()
        for title_h, desc_h in T["help_items"]:
            with st.expander(f"**{title_h}**", expanded=True):
                st.write(desc_h)
    else:
        menu_idx = st.session_state.active_menu
        conn = get_conn()
        try:
            cur = conn.cursor()

            # --- MENU 1: SALES & PDF RECEIPT ---
            if menu_idx == 0:
                st.header(T["menus"][0])
                df_stock = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s AND idadi_stock > 0", (uid,))
                if df_stock.empty:
                    st.info(T["no_stock"])
                else:
                    chaguo = st.selectbox(T["sel_prod"], df_stock["kodi"] + " - " + df_stock["jina"])
                    kodi_sel = chaguo.split(" - ")[0]
                    row = df_stock[df_stock["kodi"] == kodi_sel].iloc[0]
                    st.info(f"{T['price']}: {float(row['bei_kuuzia']):,.0f} | {T['avail']}: {row['idadi_stock']}")
                    idadi = st.number_input(T["qty"], min_value=1, max_value=int(row["idadi_stock"]), step=1)
                    jumla = hesabuJumlaBei(float(row["bei_kuuzia"]), int(idadi))
                    faida = hesabuFaida(float(row["bei_kuuzia"]), float(row["bei_kununua"]), int(idadi))
                    st.subheader(f"{T['total']}: {jumla:,.0f}")
                    mteja = st.text_input(T["cust"])
                    simu = st.text_input(T["phone"])
                    aina = st.radio(T["pay_type"], [T["full_pay"], T["part_pay"]])
                    if aina == T["full_pay"]:
                        lipwa, tarehe_deni = jumla, "None"
                    else:
                        lipwa = soma_kiasi(st.text_input(T["amt_paid"]))
                        tarehe_deni = st.text_input(T["due_dt"])

                    if st.button(T["btn_sale"]):
                        if lipwa > jumla:
                            st.error(T["overpay"])
                        else:
                            jina_mteja_safi = mteja.strip() if mteja.strip() else "Customer"
                            deni = hesabuDeni(jumla, lipwa)
                            hali = "PAID" if deni == 0 else ("PARTIAL PAID" if lipwa > 0 else "UNPAID")
                            risiti = f"INV-{uid}-{datetime.now(timezone(timedelta(hours=3))).strftime('%y%m%d%H%M%S')}"
                            cur.execute(
                                "INSERT INTO miamala (user_id, risiti, siku, tarehe, muda, jina_mteja, simu_mteja, jina_bidhaa, idadi, jumla_bei, faida_halisi, kiasi_kilicholipwa, deni_lililobaki, hali_ya_mteja, tarehe_kulipa_deni) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                                (uid, risiti, siku_leo, tarehe_leo, muda_kamili, jina_mteja_safi, simu, row["jina"], idadi, jumla, faida, lipwa, deni, hali, tarehe_deni)
                            )
                            cur.execute(
                                "UPDATE stock SET idadi_stock = idadi_stock - %s WHERE user_id = %s AND kodi = %s",
                                (idadi, uid, kodi_sel)
                            )
                            conn.commit()
                            st.success(f"{T['sale_ok']} | {risiti} | {hali} | {muda_kamili}")
                            sms_text = f"{jina_mteja_safi}: {lipwa:,.0f} ({row['jina']}) - {st.session_state.jina_duka} ({muda_kamili}). {hali}. {T['rem_debt']}: {deni:,.0f}"
                            st.text_area("📲 SMS:", sms_text, height=85)
                            wa_link = tengeneza_link_whatsapp(simu, sms_text)
                            if wa_link:
                                st.link_button(f"📲 WhatsApp -> {jina_mteja_safi}", wa_link)
                            pdf_bytes = tengeneza_risiti_pdf(st.session_state.jina_duka, risiti, muda_kamili, jina_mteja_safi, simu, row["jina"], idadi, jumla, lipwa, deni, hali)
                            st.download_button(T["dl_pdf"], data=pdf_bytes, file_name=f"{risiti}.pdf", mime="application/pdf")

            # --- MENU 2: ADD NEW PRODUCT OR RESTOCK ---
            elif menu_idx == 1:
                st.header(T["menus"][1])
                aina_stock = st.radio(T["stk_act"], [T["new_p"], T["restk"]])
                if aina_stock == T["new_p"]:
                    jina = st.text_input(T["p_name"])
                    nunua = soma_kiasi(st.text_input(T["buy_p"]))
                    uza = soma_kiasi(st.text_input(T["sell_p"]))
                    idadi = st.number_input(T["init_q"], min_value=1, step=1)
                    if st.button(T["save_p"]):
                        if not jina.strip() or uza <= 0:
                            st.warning(T["fill_all"])
                        else:
                            cur.execute("SELECT COALESCE(MAX(id), 0) FROM stock")
                            kodi = f"PRD-{uid}-{101 + cur.fetchone()[0]}"
                            cur.execute(
                                "INSERT INTO stock (user_id, kodi, jina, bei_kununua, bei_kuuzia, idadi_stock, opening_stock, added_stock) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                                (uid, kodi, jina.strip(), nunua, uza, idadi, 0, idadi)
                            )
                            conn.commit()
                            st.success(f"✅ {jina.strip()} ({kodi}) | {nunua * idadi:,.0f}")
                else:
                    df_old = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s ORDER BY id", (uid,))
                    if df_old.empty:
                        st.info(T["no_stock"])
                    else:
                        chaguo_old = st.selectbox(T["sel_prod"], df_old["kodi"] + " - " + df_old["jina"])
                        kodi_old = chaguo_old.split(" - ")[0]
                        r_old = df_old[df_old["kodi"] == kodi_old].iloc[0]
                        stock_zamani = int(r_old["idadi_stock"])
                        st.info(f"{T['avail']}: **{stock_zamani}** | {T['buy_p']}: **{float(r_old['bei_kununua']):,.0f}**")
                        mzigo_mpya = st.number_input(T["add_q"], min_value=1, step=1)
                        bei_mpya_txt = st.text_input(T["new_buy"], placeholder=f"{float(r_old['bei_kununua']):,.0f}")
                        if st.button(T["save_rstk"]):
                            bei_zamani = float(r_old["bei_kununua"])
                            if bei_mpya_txt.strip():
                                bei_ingizo = soma_kiasi(bei_mpya_txt)
                                jumla_idadi = stock_zamani + mzigo_mpya
                                bei_mpya = ((stock_zamani * bei_zamani) + (mzigo_mpya * bei_ingizo)) / jumla_idadi
                            else:
                                bei_mpya = bei_zamani
                            cur.execute(
                                "UPDATE stock SET opening_stock = %s, added_stock = %s, idadi_stock = idadi_stock + %s, bei_kununua = %s WHERE user_id = %s AND kodi = %s",
                                (stock_zamani, mzigo_mpya, mzigo_mpya, bei_mpya, uid, kodi_old)
                            )
                            conn.commit()
                            st.success(f"✅ {stock_zamani} + {mzigo_mpya} = {stock_zamani + mzigo_mpya}")
            # --- MENU 3: STOCK & CAPITAL VALUATION ---
            elif menu_idx == 2:
                st.header(T["menus"][2])
                df = soma_jedwali(
                    cur,
                    "SELECT kodi AS Code, jina AS Product, bei_kununua AS Unit_Cost, bei_kuuzia AS Sell_Price, COALESCE(opening_stock, 0) AS Old_Stock, COALESCE(added_stock, 0) AS New_Stock, idadi_stock AS Current_Stock FROM stock WHERE user_id = %s ORDER BY id",
                    (uid,)
                )
                if df.empty:
                    st.info(T["no_stock"])
                else:
                    df["Capital_Value"] = df["unit_cost"].astype(float) * df["current_stock"].astype(int)
                    df["Expected_Profit"] = (df["sell_price"].astype(float) - df["unit_cost"].astype(float)) * df["current_stock"].astype(int)
                    c1, c2 = st.columns(2)
                    c1.metric(T["cur_stk"], f"{df['Capital_Value'].sum():,.0f}")
                    c2.metric(T["td_prof"], f"{df['Expected_Profit'].sum():,.0f}")
                    st.dataframe(df, use_container_width=True, hide_index=True)
                    st.download_button(T["dl_xl"], data=badili_kuwa_excel(df), file_name="Stock_Capital_Report.xlsx")

            # --- MENU 4: CUSTOMERS, DEBTS & PAYMENT LOGS ---
            elif menu_idx == 3:
                st.header(T["menus"][3])
                df = soma_jedwali(
                    cur,
                    "SELECT risiti AS Receipt, COALESCE(muda, tarehe) AS Payment_Time, jina_mteja AS Customer, simu_mteja AS Phone, jina_bidhaa AS Item, jumla_bei AS Total, kiasi_kilicholipwa AS Paid, deni_lililobaki AS Balance, hali_ya_mteja AS Status FROM miamala WHERE user_id = %s ORDER BY id DESC",
                    (uid,)
                )
                if df.empty:
                    st.info(T["no_debt"])
                else:
                    st.dataframe(df, use_container_width=True, hide_index=True)
                    st.error(f"{T['rem_debt']}: {float(df['balance'].astype(float).sum()):,.0f}")
                    st.download_button(T["dl_xl"], data=badili_kuwa_excel(df), file_name="Customer_Ledger.xlsx")
            # --- MENU 5: PAY DEBT & SEND SMS ---
            elif menu_idx == 4:
                st.header(T["menus"][4])
                df_w = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0", (uid,))
                if df_w.empty:
                    st.info(T["no_debt"])
                else:
                    chaguo = st.selectbox(T["sel_rec"], df_w["risiti"] + " - " + df_w["jina_mteja"])
                    r_sel = chaguo.split(" - ")[0]
                    row = df_w[df_w["risiti"] == r_sel].iloc[0]
                    deni_sasa = float(row["deni_lililobaki"])
                    st.info(f"{T['cust']}: **{row['jina_mteja']}** ({row['simu_mteja']}) | {T['rem_debt']}: **{deni_sasa:,.0f}**")
                    lipa_sasa = soma_kiasi(st.text_input(T["amt_paid"], placeholder=f"{deni_sasa:,.0f}"))
                    if st.button(T["pay_debt"]):
                        if lipa_sasa <= 0 or lipa_sasa > deni_sasa:
                            st.error(T["overpay"])
                        else:
                            deni_jipya = hesabuDeni(deni_sasa, lipa_sasa)
                            hali_mpya = "PAID" if deni_jipya == 0 else "PARTIAL PAID"
                            cur.execute(
                                "UPDATE miamala SET kiasi_kilicholipwa = kiasi_kilicholipwa + %s, deni_lililobaki = %s, hali_ya_mteja = %s, muda = %s, tarehe = %s, siku = %s WHERE user_id = %s AND risiti = %s",
                                (lipa_sasa, deni_jipya, hali_mpya, muda_kamili, tarehe_leo, siku_leo, uid, r_sel)
                            )
                            conn.commit()
                            st.success(f"✅ {lipa_sasa:,.0f} | **{hali_mpya}** | **{muda_kamili}**")
                            sms_confirm = f"{row['jina_mteja']}: {lipa_sasa:,.0f} ({r_sel}) - {st.session_state.jina_duka} ({muda_kamili}). {hali_mpya}. {T['rem_debt']}: {deni_jipya:,.0f}"
                            st.text_area("📲 SMS:", sms_confirm, height=90)
                            wa_link = tengeneza_link_whatsapp(row["simu_mteja"], sms_confirm)
                            if wa_link:
                                st.link_button(f"📲 WhatsApp -> {row['jina_mteja']}", wa_link)

            # --- MENU 6: SMS REMINDERS ---
            elif menu_idx == 5:
                st.header(T["menus"][5])
                df_w = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0", (uid,))
                if df_w.empty:
                    st.info(T["no_debt"])
                else:
                    for _, r in df_w.iterrows():
                        msg = f"{r['jina_mteja']}: {T['rem_debt']} {float(r['deni_lililobaki']):,.0f} ({r['risiti']}) - {r['tarehe_kulipa_deni']} ({st.session_state.jina_duka})"
                        st.text_area(f"{r['jina_mteja']} ({r['simu_mteja']})", msg, height=80)
                        wa_link = tengeneza_link_whatsapp(r["simu_mteja"], msg)
                        if wa_link:
                            st.link_button(f"📲 WhatsApp -> {r['jina_mteja']}", wa_link)

            # --- MENU 7: DAILY EXPENSES ---
            elif menu_idx == 6:
                st.header(T["menus"][6])
                maelezo = st.text_input(T["exp_desc"])
                kiasi = soma_kiasi(st.text_input(T["exp_amt"]))
                if st.button(T["save_exp"]):
                    if not maelezo.strip() or kiasi <= 0:
                        st.warning(T["fill_all"])
                    else:
                        vocha = f"EXP-{random.randint(100, 999)}"
                        cur.execute(
                            "INSERT INTO matumizi (user_id, vocha, siku, tarehe, muda, maelezo, kiasi) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                            (uid, vocha, siku_leo, tarehe_leo, muda_kamili, maelezo.strip(), kiasi)
                        )
                        conn.commit()
                        st.success(f"✅ {muda_kamili}!")

                st.subheader(T["rec_exp"])
                df_exp = soma_jedwali(
                    cur,
                    "SELECT vocha AS Voucher, COALESCE(muda, tarehe) AS Time, maelezo AS Description, kiasi AS Amount FROM matumizi WHERE user_id = %s ORDER BY id DESC",
                    (uid,)
                )
                if not df_exp.empty:
                    st.dataframe(df_exp, use_container_width=True, hide_index=True)

            # --- MENU 8: CAPITAL, DAILY PROFIT & PRODUCT COST REPORT ---
            elif menu_idx == 7:
                st.header(T["menus"][7])
                df_m = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s ORDER BY id DESC", (uid,))
                df_e = soma_jedwali(cur, "SELECT * FROM matumizi WHERE user_id = %s ORDER BY id DESC", (uid,))
                df_s = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s", (uid,))

                mtaji_stock_sasa = float((df_s["bei_kununua"].astype(float) * df_s["idadi_stock"].astype(int)).sum()) if not df_s.empty else 0.0
                gharama_bidhaa_zilizouzwa = float((df_m["jumla_bei"].astype(float) - df_m["faida_halisi"].astype(float)).sum()) if not df_m.empty else 0.0
                mtaji_wote_uliowekwa = mtaji_stock_sasa + gharama_bidhaa_zilizouzwa

                df_m_leo = df_m[df_m["tarehe"] == tarehe_leo] if not df_m.empty else pd.DataFrame()
                df_e_leo = df_e[df_e["tarehe"] == tarehe_leo] if not df_e.empty else pd.DataFrame()

                mauzo_leo = float(df_m_leo["jumla_bei"].astype(float).sum()) if not df_m_leo.empty else 0.0
                gharama_bidhaa_leo = float((df_m_leo["jumla_bei"].astype(float) - df_m_leo["faida_halisi"].astype(float)).sum()) if not df_m_leo.empty else 0.0
                matumizi_leo = float(df_e_leo["kiasi"].astype(float).sum()) if not df_e_leo.empty else 0.0
                faida_leo = hesabuFaidaKuu(float(df_m_leo["faida_halisi"].astype(float).sum()) if not df_m_leo.empty else 0.0, matumizi_leo)

                st.subheader(T["cap_ov"])
                c1, c2, c3 = st.columns(3)
                c1.metric(T["tot_cap"], f"{mtaji_wote_uliowekwa:,.0f}")
                c2.metric(T["cur_stk"], f"{mtaji_stock_sasa:,.0f}")
                c3.metric(T["cogs"], f"{gharama_bidhaa_zilizouzwa:,.0f}")

                t1, t2, t3, t4 = st.columns(4)
                t1.metric(T["td_sales"], f"{mauzo_leo:,.0f}")
                t2.metric(T["td_cogs"], f"{gharama_bidhaa_leo:,.0f}")
                t3.metric(T["td_exp"], f"{matumizi_leo:,.0f}")
                t4.metric(T["td_prof"], f"{faida_leo:,.0f}")

                st.divider()
                st.subheader(T["d_prod"])
                if not df_m.empty:
                    df_m["idadi"] = df_m["idadi"].astype(int)
                    df_m["jumla_bei"] = df_m["jumla_bei"].astype(float)
                    df_m["faida_halisi"] = df_m["faida_halisi"].astype(float)
                    df_m["Product_Cost"] = df_m["jumla_bei"] - df_m["faida_halisi"]

                    prod_daily = df_m.groupby(["tarehe", "jina_bidhaa"], as_index=False).agg(
                        Qty_Sold=("idadi", "sum"),
                        Purchase_Cost=("Product_Cost", "sum"),
                        Total_Sales=("jumla_bei", "sum"),
                        Product_Profit=("faida_halisi", "sum")
                    )
                    st.dataframe(prod_daily, use_container_width=True, hide_index=True)
                    st.download_button(T["dl_xl"], data=badili_kuwa_excel(prod_daily), file_name="Product_Daily_Profit.xlsx")

            # --- MENU 9: AI MARKET PREDICTION ---
            elif menu_idx == 8:
                st.header(T["menus"][8])
                df_m = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s ORDER BY id ASC", (uid,))
                if df_m.empty:
                    st.info(T["no_stock"])
                else:
                    df_m["idadi"] = df_m["idadi"].astype(int)
                    df_m["jumla_bei"] = df_m["jumla_bei"].astype(float)
                    df_m["faida_halisi"] = df_m["faida_halisi"].astype(float)
                    st.subheader(T["top_p"])
                    top_df = df_m.groupby("jina_bidhaa", as_index=False).agg(
                        Units_Sold=("idadi", "sum"),
                        Revenue=("jumla_bei", "sum"),
                        Profit=("faida_halisi", "sum")
                    ).sort_values(by="Units_Sold", ascending=False)
                    st.bar_chart(top_df.set_index("jina_bidhaa")["Units_Sold"])
                    st.dataframe(top_df, use_container_width=True, hide_index=True)
                    st.divider()
                    st.subheader(T["fcast"])
                    mauzo_siku = df_m.groupby("tarehe", sort=False)["jumla_bei"].sum().values
                    faida_siku = df_m.groupby("tarehe", sort=False)["faida_halisi"].sum().values
                    siku_z = len(mauzo_siku)

                    if siku_z >= 3:
                        x = np.arange(siku_z)
                        m_slope, m_intercept = np.polyfit(x, mauzo_siku, 1)
                        f_slope, f_intercept = np.polyfit(x, faida_siku, 1)
                        siku_7_zijazo = np.arange(siku_z, siku_z + 7)
                        siku_30_zijazo = np.arange(siku_z, siku_z + 30)
                        utabiri_7 = max(0.0, float(np.sum(m_slope * siku_7_zijazo + m_intercept)))
                        utabiri_30 = max(0.0, float(np.sum(m_slope * siku_30_zijazo + m_intercept)))
                        faida_30 = max(0.0, float(np.sum(f_slope * siku_30_zijazo + f_intercept)))
                    else:
                        utabiri_7 = (df_m["jumla_bei"].sum() / max(siku_z, 1)) * 7
                        utabiri_30 = (df_m["jumla_bei"].sum() / max(siku_z, 1)) * 30
                        faida_30 = (df_m["faida_halisi"].sum() / max(siku_z, 1)) * 30

                    p1, p2, p3 = st.columns(3)
                    p1.metric(T["n7"], f"{utabiri_7:,.0f}")
                    p2.metric(T["n30"], f"{utabiri_30:,.0f}")
                    p3.metric(T["n30_p"], f"{faida_30:,.0f}")
                    st.divider()
                    st.subheader(T["sig"])
                    if len(df_m) >= 2:
                        nusu = len(df_m) // 2
                        f_awali = df_m.iloc[:nusu]["faida_halisi"].mean()
                        f_sasa = df_m.iloc[nusu:]["faida_halisi"].mean()
                        pct = ((f_sasa - f_awali) / max(f_awali, 1)) * 100
                        if pct > 5:
                            st.success(f"🟢 +{pct:.1f}%")
                        elif pct < -5:
                            st.error(f"🔴 {pct:.1f}%")
                        else:
                            st.info(f"🟡 {pct:+.1f}%")
                        st.line_chart(df_m["faida_halisi"].reset_index(drop=True))
        finally:
            cur.close()
            conn.close()
