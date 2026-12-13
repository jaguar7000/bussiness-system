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
@st.cache_data(ttl=120, show_spinner=False)
def pata_stock_haraka(uid):
    conn = get_conn()
    try:
        cur = conn.cursor()
        df = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s AND idadi_stock > 0 ORDER BY jina ASC", (uid,))
        return df
    finally:
        cur.close()
        conn.close()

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
def weka_mkato_df(df, safu_pesa):
    df_copy = df.copy()
    for col in safu_pesa:
        if col in df_copy.columns:
            df_copy[col] = df_copy[col].apply(lambda x: f"{float(x):,.0f}" if pd.notnull(x) and str(x) != "" else "0")
    return df_copy

def hakikisha_jedwali_bei():
    try:
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS historia_bei (
                id SERIAL PRIMARY KEY,
                user_id INTEGER,
                kodi VARCHAR(50),
                jina_bidhaa VARCHAR(150),
                aina_tukio VARCHAR(80),
                bei_kununua_zamani NUMERIC(15,2),
                bei_kununua_mpya NUMERIC(15,2),
                bei_kuuzia_zamani NUMERIC(15,2),
                bei_kuuzia_mpya NUMERIC(15,2),
                tarehe VARCHAR(30),
                muda VARCHAR(60)
            )
        """)
        conn.commit()
        cur.close()
        conn.close()
    except Exception:
        pass

        cur.close()
        conn.close()
    except Exception:
        pass

if "db_checked" not in st.session_state:
    hakikisha_jedwali_bei()
    st.session_state.db_checked = True
if "sale_form_id" not in st.session_state:
    st.session_state.sale_form_id = 0


LANG = {
    "English": {
        "btn_reg": "📝 Register (New User)", "btn_log": "🔐 Sign In (Already have an account)",
        "reset_tab": "🔑 Forgot Password (OTP)", "user": "Username", "pass": "Password", "login_btn": "Sign In",
        "shop_name": "Business / Shop Name", "email": "Email Address", "conf_pass": "Confirm Password",
        "signup_btn": "Create Account", "reg_ok": "✅ Account created successfully! Please Sign In now.",
        "login_err": "Invalid Username or Password!", "fill_all": "Please fill in all fields!",
        "pass_err": "Passwords do not match!", "logout": "🚪 Logout", "menu_suf": "NAVIGATION MENU",
        "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "time_w": "Time",
        "themes": ["🌙 Dark Theme", "☀️ White Theme", "📱 Device Theme"],
        "help_btn": "❓ Help & Guide", "help_title": "📖 Jaguar System TZ - Complete User Guide",
        "help_intro": "Below is a complete guide on how every button and menu works:",
        "help_items": [
            ("1. Make a Sale & PDF Receipt", "Select product, enter quantity & customer details, choose Full/Partial payment, and download PDF receipt or send WhatsApp SMS."),
            ("2. Add / Restock Product", "Register new products with buying/selling prices or add new stock to existing products."),
            ("3. Stock & Capital Valuation", "View inventory table with old vs. new stock, capital value, and expected profit."),
            ("4. Customers, Debts & Payment Logs", "View customer ledger table with dates, paid amounts, and balances, and export to Excel."),
            ("5. Pay Customer Debt & Send SMS", "Record debt repayments and send instant confirmation via SMS or WhatsApp."),
            ("6. Debt Reminder SMS", "View debtors table with due dates and send WhatsApp reminders."),
            ("7. Record Daily Expenses", "Log daily expenses with dates so they are deducted from gross profit."),
            ("8. Capital, Daily Profit & Cost Report", "View complete financial summary table by date, capital, sales, costs, and net profit."),
            ("9. AI Market Prediction & Signals", "View daily sales/profit table, top products chart, and 7-day / 30-day AI forecast.")
        ],
        "tour_btn": "🧭 Guiding Tour",
        "tour_title": "🎉 Guiding Tour - Button & Menu Pointers",
               "tour_steps": [
            ("🧭 POINTER 1: Navigation Menu (Left on PC / Top on Mobile)", "Look at the Navigation Menu (on the left column on PC, or at the top on mobile phones). Click any button 1–9 to open Sales, Stock, Debts, Expenses, Reports, or AI Predictions. Your selected menu turns Light Blue!"),
            ("↗️ POINTER 2: Language & Theme Switcher (Top Right Corner)", "Look at the top-right corner. Use the dropdown arrows there to switch among 6 languages or change between Dark, White, and Device themes."),
            ("⬇️ POINTER 3: Add Products First (Menu 2 Button)", "Click '2. Add / Restock Product' first to enter your shop items, buying cost, and selling price before making your first sale."),
            ("📌 POINTER 4: Help, Guiding Tour & Logout (Bottom of Navigation Menu)", "Look above the 'Logout' button at the bottom of the Navigation Menu to open 'Help & Guide' or 'Guiding Tour' anytime you need instructions.")
        ],

        "tour_next": "Next ➡️", "tour_prev": "⬅️ Back", "tour_done": "✅ Finish Tour", "tour_skip": "Close Tour",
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
        "rec_exp": "📋 Recent Daily Expenses", "cap_ov": "💼 Capital & Daily Financial Summary Table",
        "tot_cap": "Total Invested Capital", "cur_stk": "Current Stock Value", "cogs": "Sold Goods Cost (COGS)",
        "td_sales": "Sales", "td_cogs": "Goods Cost", "td_exp": "Expenses", "td_prof": "Net Profit",
        "d_prod": "📦 Daily Cost & Profit Per Product (Table)", "top_p": "🔥 Top Selling Products",
        "fcast": "🔮 Next 30 Days Market Forecast", "n7": "Next 7 Days Sales", "n30": "Next 30 Days Sales",
        "n30_p": "Next 30 Days Profit", "sig": "📈 Profit Trend Signals & Daily Records"
    },
    "Kiswahili": {
        "btn_reg": "📝 Jisajili (Mtumiaji Mpya)", "btn_log": "🔐 Ingia (Tayari una akaunti)",
        "reset_tab": "🔑 Sahau Password (OTP)", "user": "Username", "pass": "Password", "login_btn": "Ingia Kwenye Akaunti",
        "shop_name": "Jina la Biashara / Duka", "email": "Barua Pepe (Email)", "conf_pass": "Thibitisha Password",
        "signup_btn": "Fungua Akaunti", "reg_ok": "✅ Akaunti imefunguliwa kikamilifu! Tafadhali ingia sasa.",
        "login_err": "Username au Password si sahihi!", "fill_all": "Tafadhali jaza nafasi zote!",
        "pass_err": "Password hazifanani!", "logout": "🚪 Toka (Logout)", "menu_suf": "ORODHA YA MENU",
        "days": ["Jumatatu", "Jumanne", "Jumatano", "Alhamisi", "Ijumaa", "Jumamosi", "Jumapili"], "time_w": "Saa",
        "themes": ["🌙 Dark Theme (Giza)", "☀️ White Theme (Nyeupe)", "📱 Theme ya Kifaa (Device)"],
        "help_btn": "❓ Msaada (Help)", "help_title": "📖 Jaguar System TZ - Mwongozo Kamili wa Matumizi",
        "help_intro": "Hapa chini ni maelekezo ya kina ya kazi ya kila kitufe na kila menu:",
        "help_items": [
            ("1. Fanya Mauzo & Risiti ya PDF", "Chagua bidhaa, jaza idadi na taarifa za mteja, chagua malipo kamili/mkopo, kisha pakua risiti ya PDF au tuma WhatsApp."),
            ("2. Ongeza Bidhaa / Stock Mpya", "Sajili bidhaa mpya na bei zake, au ongeza mzigo mpya kwenye bidhaa zilizopo."),
            ("3. Mtaji & Stock (Ya Zamani vs Mpya)", "Ona jedwali (table) la thamani ya mzigo uliopo, mzigo wa zamani dhidi ya mpya, na faida tarajiwa."),
            ("4. Wateja, Madeni & Muda wa Malipo", "Ona jedwali la wateja wote, tarehe, kiasi walicholipa na madeni yaliyobaki, na pakua Excel."),
            ("5. Lipa Deni la Mteja & Tuma SMS", "Pokea marejesho ya madeni na utume uthibitisho wa SMS au WhatsApp papo hapo."),
            ("6. SMS za Ukumbusho", "Ona jedwali la wadaiwa wote na tarehe zao za kulipa, kisha utume ukumbusho WhatsApp."),
            ("7. Rekodi Matumizi ya Kila Siku", "Andika matumizi ya duka na tarehe zake ili yakatwe kwenye faida."),
            ("8. Ripoti ya Mtaji, Faida & Gharama", "Ona jedwali (table) kamili la mtaji, mauzo, gharama, matumizi na faida ya kila tarehe."),
            ("9. Utabiri wa Soko & Dalili za Faida", "Ona jedwali la mauzo kwa tarehe, chati za bidhaa bora, na utabiri wa AI wa siku 7 na 30.")
        ],
        "tour_btn": "🧭 Guiding Tour",
        "tour_title": "🎉 Mwongozo wa Mishale - Kazi za Kila Kitufe",
        "tour_steps": [
            ("🧭 MSHALE 1: Navigation Menu (Kushoto Kwenye PC / Juu Kwenye Simu)", "Angalia orodha ya Navigation Menu (upande wa kushoto kwenye kompyuta, au juu kwenye simu). Bofya kitufe chochote 1–9 kufungua Mauzo, Stock, Madeni, Matumizi, au Ripoti. Menu uliyoichagua itabadilika rangi kuwa Light Blue!"),
            ("↗️ MSHALE 2: Lugha na Theme (Kona ya Juu Kulia)", "Angalia kona ya juu kulia. Tumia vimshale vya kuchagua kubadili kati ya lugha 6 au kubadili Dark, White, na Theme ya kifaa chako."),
            ("⬇️ MSHALE 3: Anza na Menu 2 (Ongeza Bidhaa)", "Bofya '2. Ongeza Bidhaa / Stock Mpya' kwanza ili uweke bidhaa zako na bei zake kabla ya kuanza kuuza."),
            ("📌 MSHALE 4: Help, Guiding Tour & Logout (Chini ya Navigation Menu)", "Angalia juu ya kitufe cha 'Toka (Logout)' chini ya Navigation Menu kubofya 'Msaada (Help)' au 'Guiding Tour' muda wowote.")
        ],

        "tour_next": "Mbele ➡️", "tour_prev": "⬅️ Nyuma", "tour_done": "✅ Maliza Mwongozo", "tour_skip": "Funga",
        "send_otp": "📩 Tuma OTP", "otp_sent": "OTP imetumwa kwenye email yako!", "reset_btn": "✅ Badili Password",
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
        "rec_exp": "📋 Matumizi ya Hivi Karibuni", "cap_ov": "💼 Jedwali la Mtaji na Fedha Kwa Tarehe",
        "tot_cap": "Mtaji Wote Uliowekwa", "cur_stk": "Thamani ya Stock Iliyopo", "cogs": "Gharama ya Bidhaa Zilizouzwa",
        "td_sales": "Mauzo", "td_cogs": "Gharama ya Bidhaa", "td_exp": "Matumizi", "td_prof": "Faida Halisi",
        "d_prod": "📦 Jedwali la Gharama na Faida ya Kila Bidhaa Kwa Tarehe", "top_p": "🔥 Bidhaa Zinazouzika Zaidi",
        "fcast": "🔮 Utabiri wa Soko Kwa Siku 30 Zijazo", "n7": "Mauzo Siku 7 Zijazo", "n30": "Mauzo Siku 30 Zijazo",
        "n30_p": "Faida Siku 30 Zijazo", "sig": "📈 Dalili za Mwelekeo wa Faida & Rekodi za Kila Siku"
    },
    "हिन्दी (Hindi)": {
        "btn_reg": "📝 नया खाता बनाएं (नया उपयोगकर्ता)", "btn_log": "🔐 लॉगिन (पहले से खाता है)",
        "reset_tab": "🔑 पासवर्ड रीसेट (OTP)", "user": "यूज़रनेम", "pass": "पासवर्ड", "login_btn": "लॉगिन करें",
        "shop_name": "दुकान का नाम", "email": "ईमेल", "conf_pass": "पासवर्ड की पुष्टि करें",
        "signup_btn": "खाता बनाएं", "reg_ok": "✅ खाता सफलतापूर्वक बन गया! कृपया अब लॉगिन करें।",
        "login_err": "अमान्य यूज़रनेम या पासवर्ड!", "fill_all": "कृपया सभी फ़ील्ड भरें!",
        "pass_err": "पासवर्ड मेल नहीं खाते!", "logout": "🚪 लॉगआउट", "menu_suf": "मुख्य मेनू",
        "days": ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"], "time_w": "समय",
        "themes": ["🌙 डार्क थीम", "☀️ व्हाइट थीम", "📱 डिवाइस थीम"],
        "help_btn": "❓ सहायता और गाइड (Help)", "help_title": "📖 Jaguar System TZ - पूर्ण उपयोगकर्ता मार्गदर्शिका",
        "help_intro": "नीचे प्रत्येक बटन और मेनू के काम करने का पूरा तरीका दिया गया है:",
        "help_items": [
            ("1. बिक्री और PDF रसीद", "उत्पाद चुनें, मात्रा और ग्राहक विवरण दर्ज करें, पूर्ण/आंशिक भुगतान चुनें, और PDF रसीद या WhatsApp संदेश भेजें।"),
            ("2. नया स्टॉक जोड़ें", "खरीद और बिक्री मूल्य के साथ नए उत्पाद जोड़ें या मौजूदा उत्पादों में नया स्टॉक जोड़ें।"),
            ("3. पूंजी और स्टॉक मूल्यांकन", "पुराने बनाम नए स्टॉक, पूंजी मूल्य और अपेक्षित लाभ की तालिका देखें।"),
            ("4. ग्राहक और उधार विवरण", "तिथियों, भुगतान की गई राशि और शेष उधार की ग्राहक खाता तालिका देखें और Excel में डाउनलोड करें।"),
            ("5. उधार चुकाएं और SMS", "उधार भुगतान दर्ज करें और SMS या WhatsApp द्वारा तुरंत पुष्टि भेजें।"),
            ("6. उधार SMS रिमाइंडर", "देय तिथियों के साथ उधारकर्ताओं की तालिका देखें और WhatsApp रिमाइंडर भेजें।"),
            ("7. दैनिक खर्च दर्ज करें", "तिथियों के साथ दैनिक खर्च दर्ज करें ताकि उन्हें सकल लाभ से घटाया जा सके।"),
            ("8. पूंजी, दैनिक लाभ और लागत रिपोर्ट", "तिथि के अनुसार पूरी वित्तीय सारांश तालिका, पूंजी, बिक्री, लागत और शुद्ध लाभ देखें।"),
            ("9. AI बाजार भविष्यवाणी", "दैनिक बिक्री/लाभ तालिका, शीर्ष उत्पाद चार्ट और 7-दिन / 30-दिन का AI पूर्वानुमान देखें।")
        ],
        "tour_btn": "🧭 गाइडिंग टूर",
        "tour_title": "🎉 गाइडिंग टूर - बटन और मेनू संकेतक",
        "tour_steps": [
            ("⬅️ संकेतक 1: नेविगेशन मेनू (बायां कॉलम)", "बाईं ओर मेनू कॉलम देखें। बिक्री, स्टॉक, उधार, खर्च या रिपोर्ट खोलने के लिए किसी भी बटन 1–9 पर क्लिक करें।"),
            ("↗️ संकेतक 2: भाषा और थीम स्विचर (ऊपरी दायां कोना)", "मुख्य बॉक्स के बाहर ऊपरी-दाएं कोने को देखें। 6 भाषाओं के बीच स्विच करने या डार्क, व्हाइट और डिवाइस थीम बदलने के लिए वहां दिए गए तीरों का उपयोग करें।"),
            ("⬇️ संकेतक 3: पहले उत्पाद जोड़ें (मेनू 2 बटन)", "अपनी पहली बिक्री करने से पहले अपनी दुकान के आइटम, खरीद लागत और बिक्री मूल्य दर्ज करने के लिए पहले '2. नया स्टॉक जोड़ें' पर क्लिक करें।"),
            ("↙️ संकेतक 4: सहायता, गाइडिंग टूर और लॉगआउट (नीचे बाएं)", "निर्देशों की आवश्यकता होने पर किसी भी समय 'सहायता और गाइड' या 'गाइडिंग टूर' खोलने के लिए बाईं ओर 'लॉगआउट' बटन के ऊपर देखें।")
        ],
        "tour_next": "आगे ➡️", "tour_prev": "⬅️ पीछे", "tour_done": "✅ टूर पूरा करें", "tour_skip": "बंद करें",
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
        "rec_exp": "📋 हाल के दैनिक खर्च", "cap_ov": "💼 पूंजी और दैनिक वित्तीय सारांश तालिका",
        "tot_cap": "कुल निवेशित पूंजी", "cur_stk": "वर्तमान स्टॉक मूल्य", "cogs": "बेचे गए माल की लागत (COGS)",
        "td_sales": "बिक्री", "td_cogs": "माल की लागत", "td_exp": "खर्च", "td_prof": "शुद्ध लाभ",
        "d_prod": "📦 प्रति उत्पाद दैनिक लागत और लाभ (तालिका)", "top_p": "🔥 सर्वाधिक बिकने वाले उत्पाद",
        "fcast": "🔮 अगले 30 दिनों का बाजार पूर्वानुमान", "n7": "अगले 7 दिनों की बिक्री", "n30": "अगले 30 दिनों की बिक्री",
        "n30_p": "अगले 30 दिनों का लाभ", "sig": "📈 लाभ प्रवृत्ति संकेत और दैनिक रिकॉर्ड"
    },
    "العربية (Arabic)": {
        "btn_reg": "📝 إنشاء حساب (مستخدم جديد)", "btn_log": "🔐 تسجيل الدخول (لديك حساب بالفعل)",
        "reset_tab": "🔑 استعادة كلمة المرور (OTP)", "user": "اسم المستخدم", "pass": "كلمة المرور", "login_btn": "تسجيل الدخول",
        "shop_name": "اسم المتجر", "email": "البريد الإلكتروني", "conf_pass": "تأكيد كلمة المرور",
        "signup_btn": "إنشاء حساب", "reg_ok": "✅ تم إنشاء الحساب بنجاح! يرجى تسجيل الدخول الآن.",
        "login_err": "اسم المستخدم أو كلمة المرور غير صحيحة!", "fill_all": "يرجى ملء جميع الحقول!",
        "pass_err": "كلمات المرور غير متطابقة!", "logout": "🚪 خروج", "menu_suf": "القائمة الرئيسية",
        "days": ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"], "time_w": "الوقت",
        "themes": ["🌙 المظهر الداكن", "☀️ المظهر الفاتح", "📱 مظهر الجهاز"],
        "help_btn": "❓ المساعدة والدليل", "help_title": "📖 Jaguar System TZ - دليل المستخدم الكامل",
        "help_intro": "فيما يلي شرح كامل لكيفية عمل كل زر وقائمة في النظام:",
        "help_items": [
            ("1. المبيعات وإيصال PDF", "اختر المنتج، وأدخل الكمية وبيانات العميل، واختر الدفع الكامل أو الجزئي، وقم بتنزيل إيصال PDF أو إرسال رسالة واتساب."),
            ("2. إضافة أو تجديد المخزون", "سجّل منتجات جديدة بأسعار الشراء والبيع أو أضف مخزونًا جديدًا للمنتجات الحالية."),
            ("3. رأس المال والمخزون", "اعرض جدول المخزون بالكمية القديمة والجديدة وقيمة رأس المال والربح المتوقع."),
            ("4. العملاء وسجل الدفعات", "اعرض جدول سجل العملاء بالتواريخ والمبالغ المدفوعة والديون المتبقية، وقم بالتصدير إلى Excel."),
            ("5. سداد دين وإرسال SMS", "سجّل مدفوعات الديون وأرسل تأكيدًا فوريًا عبر الرسائل القصيرة أو واتساب."),
            ("6. رسائل تذكير الديون", "اعرض جدول المدينين وتواريخ الاستحقاق وأرسل تذكيرات الدفع عبر واتساب."),
            ("7. المصروفات اليومية", "سجّل المصروفات اليومية بالتواريخ ليتم خصمها من إجمالي الربح."),
            ("8. تقرير رأس المال والأرباح والتكلفة", "اعرض جدول الملخص المالي الكامل حسب التاريخ ورأس المال والمبيعات والتكاليف وصافي الربح."),
            ("9. توقعات السوق والربح", "اعرض جدول المبيعات والأرباح اليومية، ومخطط المنتجات الأكثر مبيعًا، وتوقعات 7 و30 يومًا.")
        ],
        "tour_btn": "🧭 الجولة الإرشادية",
        "tour_title": "🎉 الجولة الإرشادية - مؤشرات الأزرار والقوائم",
        "tour_steps": [
            ("⬅️ المؤشر 1: قائمة التنقل (العمود الأيسر)", "انظر إلى عمود القائمة على اليسار. انقر فوق أي زر 1–9 لفتح المبيعات أو المخزون أو الديون أو المصروفات أو التقارير."),
            ("↗️ المؤشر 2: مبدل اللغة والمظهر (الزاوية العلوية اليمنى)", "انظر إلى الزاوية العلوية اليمنى خارج الصندوق الرئيسي. استخدم الأسهم المنسدلة للتبديل بين 6 لغات أو التغيير بين المظهر الداكن والفاتح ومظهر الجهاز."),
            ("⬇️ المؤشر 3: أضف المنتجات أولاً (زر القائمة 2)", "انقر فوق '2. إضافة أو تجديد المخزون' أولاً لإدخال منتجات متجرك وسعر الشراء وسعر البيع قبل إجراء أول عملية بيع."),
            ("↙️ المؤشر 4: المساعدة والجولة والخروج (أسفل اليسار)", "انظر فوق زر 'خروج' في العمود الأيسر لفتح 'المساعدة والدليل' أو 'الجولة الإرشادية' في أي وقت تحتاج فيه إلى تعليمات.")
        ],
        "tour_next": "التالي ➡️", "tour_prev": "⬅️ السابق", "tour_done": "✅ إنهاء الجولة", "tour_skip": "إغلاق",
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
        "rec_exp": "📋 المصروفات اليومية الأخيرة", "cap_ov": "💼 جدول الملخص المالي ورأس المال حسب التاريخ",
        "tot_cap": "إجمالي رأس المال المستثمر", "cur_stk": "قيمة المخزون الحالي", "cogs": "تكلفة البضائع المباعة",
        "td_sales": "المبيعات", "td_cogs": "تكلفة البضائع", "td_exp": "المصروفات", "td_prof": "صافي الربح",
        "d_prod": "📦 جدول التكلفة والربح اليومي لكل منتج", "top_p": "🔥 المنتجات الأكثر مبيعًا",
        "fcast": "🔮 توقعات السوق لـ 30 يومًا القادمة", "n7": "مبيعات 7 أيام القادمة", "n30": "مبيعات 30 يومًا القادمة",
        "n30_p": "أرباح 30 يومًا القادمة", "sig": "📈 إشارات اتجاه الربح والسجلات اليومية"
    },
    "中文 (Chinese)": {
        "btn_reg": "📝 注册（新用户）", "btn_log": "🔐 登录（已有账号）",
        "reset_tab": "🔑 重置密码 (OTP)", "user": "用户名", "pass": "密码", "login_btn": "登录系统",
        "shop_name": "商店名称", "email": "电子邮箱", "conf_pass": "确认密码",
        "signup_btn": "创建账号", "reg_ok": "✅ 账号创建成功！请立即登录。",
        "login_err": "用户名或密码错误！", "fill_all": "请填写所有字段！",
        "pass_err": "两次输入的密码不一致！", "logout": "🚪 退出登录", "menu_suf": "功能菜单",
        "days": ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"], "time_w": "时间",
        "themes": ["🌙 深色主题", "☀️ 浅色主题", "📱 跟随设备主题"],
        "help_btn": "❓ 帮助与指南", "help_title": "📖 Jaguar System TZ - 完整使用指南",
        "help_intro": "以下是每个按钮和菜单功能的完整说明：",
        "help_items": [
            ("1. 销售与PDF小票", "选择商品，输入数量和客户信息，选择全额或部分付款，下载PDF小票或发送WhatsApp短信。"),
            ("2. 添加新商品/补货", "录入新商品的进价和售价，或为现有商品补充新库存。"),
            ("3. 资本与库存评估", "查看新旧库存对比、资本价值和预期利润表格。"),
            ("4. 客户欠款与付款记录", "查看包含日期、已付金额和余额的客户账目表格，并导出为Excel。"),
            ("5. 客户还款与短信", "记录客户还款并立即通过短信或WhatsApp发送确认。"),
            ("6. 催款短信提醒", "查看包含还款日期的欠款人表格并发送WhatsApp提醒。"),
            ("7. 记录每日支出", "记录带日期的每日开支，以便从毛利润中扣除。"),
            ("8. 资本、每日利润与成本报表", "按日期查看完整的财务汇总表、资本、销售额、成本和净利润。"),
            ("9. AI市场与利润预测", "查看每日销售/利润表、热销商品图表以及7天/30天AI预测。")
        ],

        "tour_btn": "🧭 新手引导",
        "tour_title": "🎉 新手引导 - 按钮与菜单指示",
        "tour_steps": [
            ("⬅️ 指示 1：导航菜单（左侧栏）", "请看左侧的菜单栏。点击任意按钮 1–9 即可打开销售、库存、欠款、支出或报表。"),
            ("↗️ 指示 2：语言与主题切换（右上角）", "请看主框外部的右上角。使用下拉箭头在6种语言之间切换，或更改深色、浅色和设备主题。"),
            ("⬇️ 指示 3：先添加商品（菜单 2 按钮）", "在进行第一笔销售前，请先点击“2. 添加新商品/补货”录入您的商品、进价和售价。"),
            ("↙️ 指示 4：帮助、引导与退出（左下角）", "随时需要帮助时，请看左侧栏“退出登录”按钮上方点击“帮助与指南”或“新手引导”。")
        ],
        "tour_next": "下一步 ➡️", "tour_prev": "⬅️ 上一步", "tour_done": "✅ 完成引导", "tour_skip": "关闭",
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
        "rec_exp": "📋 近期每日支出", "cap_ov": "💼 按日期汇总的资本与财务表格",
        "tot_cap": "总投入资本", "cur_stk": "当前库存价值", "cogs": "已售商品成本 (COGS)",
        "td_sales": "销售额", "td_cogs": "商品成本", "td_exp": "支出", "td_prof": "净利润",
        "d_prod": "📦 每日各商品成本与利润（表格）", "top_p": "🔥 热销商品排行",
        "fcast": "🔮 未来30天市场预测", "n7": "未来7天预计销售额", "n30": "未来30天预计销售额",
        "n30_p": "未来30天预计利润", "sig": "📈 利润趋势信号与每日记录"
    },
    "Français (French)": {
        "btn_reg": "📝 S'inscrire (Nouvel utilisateur)", "btn_log": "🔐 Connexion (Déjà un compte)",
        "reset_tab": "🔑 Mot de passe oublié (OTP)", "user": "Utilisateur", "pass": "Mot de passe", "login_btn": "Se connecter",
        "shop_name": "Nom de la Boutique", "email": "Email", "conf_pass": "Confirmer le mot de passe",
        "signup_btn": "Créer un compte", "reg_ok": "✅ Compte créé avec succès ! Veuillez vous connecter.",
        "login_err": "Nom d'utilisateur ou mot de passe invalide !", "fill_all": "Veuillez remplir tous les champs !",
        "pass_err": "Les mots de passe ne correspondent pas !", "logout": "🚪 Déconnexion", "menu_suf": "MENU PRINCIPAL",
        "days": ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"], "time_w": "Heure",
        "themes": ["🌙 Thème Sombre", "☀️ Thème Clair", "📱 Thème de l'appareil"],
        "help_btn": "❓ Aide & Guide", "help_title": "📖 Jaguar System TZ - Guide Complet d'Utilisation",
        "help_intro": "Voici un guide complet sur le fonctionnement de chaque bouton et menu :",
        "help_items": [
            ("1. Vente & Reçu PDF", "Sélectionnez le produit, entrez la quantité et le client, choisissez le paiement intégral/partiel, et téléchargez le reçu PDF ou envoyez un SMS WhatsApp."),
            ("2. Ajouter / Réapprovisionner Stock", "Enregistrez de nouveaux produits avec prix d'achat/vente ou ajoutez du stock aux produits existants."),
            ("3. Capital & Stock", "Consultez le tableau d'inventaire avec l'ancien vs le nouveau stock, la valeur du capital et le bénéfice attendu."),
            ("4. Clients, Dettes & Horodatage", "Consultez le tableau du grand livre client avec dates, montants payés et soldes, et exportez vers Excel."),
            ("5. Payer Dette & Envoyer SMS", "Enregistrez les remboursements de dettes et envoyez une confirmation instantanée par SMS ou WhatsApp."),
            ("6. SMS Rappel", "Consultez le tableau des débiteurs avec les dates d'échéance et envoyez des rappels WhatsApp."),
            ("7. Dépenses Quotidiennes", "Enregistrez les dépenses quotidiennes avec dates afin qu'elles soient déduites du bénéfice brut."),
            ("8. Rapport Capital, Profits & Coûts", "Consultez le tableau récapitulatif financier complet par date, capital, ventes, coûts et bénéfice net."),
            ("9. Prédiction Marché IA", "Consultez le tableau des ventes/profits quotidiens, le graphique des meilleurs produits et les prévisions IA à 7 et 30 jours.")
        ],
        "tour_btn": "🧭 Visite Guidée",
        "tour_title": "🎉 Visite Guidée - Indicateurs des Boutons et Menus",
        "tour_steps": [
            ("⬅️ INDICATEUR 1 : Menu de Navigation (Colonne Gauche)", "Regardez la colonne de menu à gauche. Cliquez sur n'importe quel bouton 1–9 pour ouvrir Ventes, Stock, Dettes, Dépenses ou Rapports."),
            ("↗️ INDICATEUR 2 : Sélecteur de Langue et Thème (Coin Supérieur Droit)", "Regardez dans le coin supérieur droit en dehors de la boîte principale. Utilisez les flèches déroulantes pour changer parmi 6 langues ou entre les thèmes Sombre, Clair et Appareil."),
            ("⬇️ INDICATEUR 3 : Ajoutez d'Abord des Produits (Bouton Menu 2)", "Cliquez d'abord sur '2. Ajouter / Réapprovisionner Stock' pour saisir les articles de votre boutique, le prix d'achat et le prix de vente avant votre première vente."),
            ("↙️ INDICATEUR 4 : Aide, Visite Guidée & Déconnexion (Bas Gauche)", "Regardez au-dessus du bouton 'Déconnexion' dans la colonne de gauche pour ouvrir 'Aide & Guide' ou 'Visite Guidée' à tout moment.")
        ],
        "tour_next": "Suivant ➡️", "tour_prev": "⬅️ Retour", "tour_done": "✅ Terminer", "tour_skip": "Fermer",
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
        "rec_exp": "📋 Dépenses quotidiennes récentes", "cap_ov": "💼 Tableau Récapitulatif du Capital et des Finances par Date",
        "tot_cap": "Capital total investi", "cur_stk": "Valeur du stock actuel", "cogs": "Coût des marchandises vendues",
        "td_sales": "Ventes", "td_cogs": "Coût des marchandises", "td_exp": "Dépenses", "td_prof": "Bénéfice net",
        "d_prod": "📦 Tableau des Coûts et Bénéfices Quotidiens par Produit", "top_p": "🔥 Produits les plus vendus",
        "fcast": "🔮 Prévisions du marché sur 30 jours", "n7": "Ventes prévues (7 jours)", "n30": "Ventes prévues (30 jours)",
        "n30_p": "Bénéfice prévu (30 jours)", "sig": "📈 Signaux de tendance des bénéfices et registres quotidiens"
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
    st.session_state.active_menu = None
if "show_help" not in st.session_state:
    st.session_state.show_help = False
if "show_tour" not in st.session_state:
    st.session_state.show_tour = False
if "tour_step" not in st.session_state:
    st.session_state.tour_step = 0
if "is_new_account" not in st.session_state:
    st.session_state.is_new_account = False
if "flash_msg" not in st.session_state:
    st.session_state.flash_msg = None
if "flash_df" not in st.session_state:
    st.session_state.flash_df = None
    st.session_state.is_new_account = False
if "mob_view" not in st.session_state:
    st.session_state.mob_view = "nav"


T = LANG[st.session_state.lang]

def pata_wakati_tz():
    tz_eat = timezone(timedelta(hours=3))
    sasa = datetime.now(tz_eat)
    siku = T["days"][sasa.weekday()]
    tarehe = sasa.strftime("%d/%m/%Y")
    saa = sasa.strftime("%H:%M:%S")
    return siku, tarehe, f"{siku}, {tarehe} | {T['time_w']} {saa}"

siku_leo, tarehe_leo, muda_kamili = pata_wakati_tz()

dark_vars = """
    --bg-app: linear-gradient(135deg, #0F172A 0%, #1E293B 50%, #334155 100%);
    --bg-card: #000000;
    --bg-sidebar: #090D16;
    --bg-btn: #000000;
    --txt-btn: #FFD700;
    --border-btn: #FFD700;
    --arrow-col: #FFD700;
    --text-main: #FFFFFF;
    --border-card: #FFD700;
    --accent: #F59E0B;
    --gold-txt: #FFD700;
    --input-bg: #000000;
    --hover-bg: #1E293B;
    --pby-bg: #000000;
    --pby-border: #F59E0B;
    --pby-sub: #CBD5E1;
"""

light_vars = """
    --bg-app: linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 50%, #BFDBFE 100%);
    --bg-card: #FFFFFF;
    --bg-sidebar: #F8FAFC;
    --bg-btn: #FFFFFF;
    --txt-btn: #1E3A8A;
    --border-btn: #2563EB;
    --arrow-col: #1D4ED8;
    --text-main: #0F172A;
    --border-card: #2563EB;
    --accent: #2563EB;
    --gold-txt: #1D4ED8;
    --input-bg: #FFFFFF;
    --hover-bg: #EFF6FF;
    --pby-bg: linear-gradient(135deg, #FFFFFF 0%, #EFF6FF 60%, #DBEAFE 100%);
    --pby-border: #60A5FA;
    --pby-sub: #1E40AF;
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
mob_view = st.session_state.mob_view
mob_flow_css = """
    @media (max-width: 768px) {
        [data-testid="stSidebar"] {
            position: relative !important;
            width: 100% !important;
            min-width: 100% !important;
            max-width: 100% !important;
            height: auto !important;
            transform: none !important;
            visibility: visible !important;
            display: block !important;
            margin-bottom: 10px !important;
            z-index: 30 !important;
        }
        [data-testid="stSidebar"][aria-expanded="false"] {
            margin-left: 0 !important;
            transform: none !important;
            display: block !important;
        }
        [data-testid="stMain"], section.main {
            display: none !important;
        }
    }
""" if (st.session_state.user_id is not None and mob_view == "nav") else """
    @media (max-width: 768px) {
        [data-testid="stSidebar"] {
            display: none !important;
        }
        [data-testid="stMain"], section.main {
            width: 100% !important;
            max-width: 100% !important;
            margin: 0 auto !important;
            padding: 0.4rem !important;
            display: block !important;
        }
        section.main .block-container,
        [data-testid="stMainBlockContainer"],
        .stMainBlockContainer {
            width: 98% !important;
            max-width: 98% !important;
            margin: 0.3rem auto !important;
            padding: 1rem 0.85rem !important;
        }
    }
"""
st.markdown(f"""
<style>
    {theme_css}
    @keyframes wakaZima {{
        0%, 100% {{ opacity: 1; text-shadow: 0 0 6px currentColor; }}
        50%      {{ opacity: 0.55; text-shadow: none; }}
    }}
    @keyframes rangiTofauti {{
        0%   {{ color: #FF3B30; }}
        16%  {{ color: #F59E0B; }}
        33%  {{ color: #10B981; }}
        50%  {{ color: #06B6D4; }}
        66%  {{ color: #3B82F6; }}
        83%  {{ color: #EC4899; }}
        100% {{ color: #8B5CF6; }}
    }}
    @keyframes tembeaBannerSafi {{
        0%   {{ transform: translateX(0%); }}
        100% {{ transform: translateX(-50%); }}
    }}
    @keyframes tembeaBgWall {{
        0%   {{ transform: translateX(0%); }}
        100% {{ transform: translateX(-50%); }}
    }}
    .jgr-let {{
        display: inline-block; font-size: 13px; font-weight: 900; letter-spacing: 1px;
        animation: wakaZima 1.6s infinite ease-in-out;
    }}
    .stApp {{
        background: var(--bg-app) !important;
        color: var(--text-main) !important;
    }}
    [data-testid="stDecoration"], [data-testid="stToolbar"], .stAppDeployButton, #MainMenu {{
        display: none !important;
    }}
    [data-testid="stHeader"] {{
        background: transparent !important;
        z-index: 20 !important;
    }}
    [data-testid="stSidebar"], [data-testid="stSidebarContent"], [data-testid="stSidebarUserContent"] {{
        background-color: var(--bg-sidebar) !important;
        background: var(--bg-sidebar) !important;
        border-right: 2px solid var(--border-card) !important;
        z-index: 35 !important;
    }}
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] div,
    [data-testid="stSidebar"] label {{
        color: var(--text-main) !important;
        background-color: transparent !important;
    }}
    [data-testid="stSidebar"] button,
    [data-testid="stSidebar"] button[kind="primary"],
    [data-testid="stSidebar"] button[kind="secondary"] {{
        background-color: var(--bg-btn) !important;
        background: var(--bg-btn) !important;
        color: var(--txt-btn) !important;
        border: 1.5px solid var(--border-btn) !important;
        border-radius: 8px !important;
        font-weight: 800 !important;
        opacity: 1 !important;
    }}
    [data-testid="stSidebar"] button * {{
        color: var(--txt-btn) !important;
        background: transparent !important;
    }}
        /* MENU ILIYOGUSWA / KUCHAGULIWA IWE LIGHT BLUE (#0284C7) NA MAANDISHI MEUPE (#FFFFFF) */
    [data-testid="stSidebar"] button[kind="primary"],
    section[data-testid="stSidebar"] button[kind="primary"],
    [data-testid="stSidebar"] [data-testid="baseButton-primary"] {{
        background-color: #0284C7 !important;
        background: #0284C7 !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        border: 2.5px solid #38BDF8 !important;
        box-shadow: 0 0 12px rgba(56, 189, 248, 0.7) !important;
        font-weight: 900 !important;
        opacity: 1 !important;
    }}
    [data-testid="stSidebar"] button[kind="primary"] *,
    section[data-testid="stSidebar"] button[kind="primary"] *,
    [data-testid="stSidebar"] [data-testid="baseButton-primary"] * {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-weight: 900 !important;
    }}
    section.main .block-container,
    [data-testid="stMainBlockContainer"],
    .stMainBlockContainer,
    [data-testid="stVerticalBlockBorderWrapper"] {{
        max-width: 960px !important;
        margin: 0.5rem auto !important;
        background-color: var(--bg-card) !important;
        background: var(--bg-card) !important;
        opacity: 1 !important;
        border: 2px solid var(--border-card) !important;
        border-radius: 18px !important;
        padding: 1.4rem 1.5rem !important;
        position: relative !important;
        z-index: 20 !important;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.65) !important;
    }}
    [data-testid="stMainBlockContainer"] * {{
        color: var(--text-main) !important;
    }}
    {mob_flow_css}
    .stButton > button,
    [data-testid="stFormSubmitButton"] > button,
    [data-testid="stDownloadButton"] > button,
    [data-testid="stLinkButton"] > a {{
        background-color: var(--bg-btn) !important;
        background: var(--bg-btn) !important;
        color: var(--txt-btn) !important;
        border: 1.5px solid var(--border-btn) !important;
        border-radius: 8px !important;
        font-weight: 800 !important;
    }}
    .stButton > button *,
    [data-testid="stFormSubmitButton"] > button *,
    [data-testid="stDownloadButton"] > button * {{
        color: var(--txt-btn) !important;
    }}
    div[data-baseweb="select"] > div,
    div[data-baseweb="select"] > div > div {{
        background-color: var(--input-bg) !important;
        color: var(--text-main) !important;
        border: 1.5px solid var(--border-btn) !important;
        border-radius: 8px !important;
    }}
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] div {{
        color: var(--text-main) !important;
    }}
    div[data-baseweb="select"] svg {{
        fill: var(--arrow-col) !important;
        color: var(--arrow-col) !important;
        width: 22px !important;
        height: 22px !important;
    }}
    ul[data-baseweb="menu"],
    ul[data-baseweb="menu"] li {{
        background-color: var(--bg-card) !important;
        color: var(--text-main) !important;
    }}
    ul[data-baseweb="menu"] li:hover {{
        background-color: var(--hover-bg) !important;
        color: var(--txt-btn) !important;
    }}
    input, textarea {{
        background-color: var(--input-bg) !important;
        color: var(--text-main) !important;
        border: 1.5px solid var(--border-btn) !important;
    }}
    [data-testid="stNumberInput"] button,
    [data-testid="stTextInput"] button {{
        background-color: var(--bg-btn) !important;
        color: var(--arrow-col) !important;
        border: 1px solid var(--border-btn) !important;
        border-radius: 6px !important;
    }}
    [data-testid="stNumberInput"] button svg,
    [data-testid="stTextInput"] button svg {{
        fill: var(--arrow-col) !important;
        color: var(--arrow-col) !important;
    }}
    [data-testid="stAlert"],
    [data-testid="stAlert"] > div,
    div[role="alert"] {{
        background-color: var(--bg-card) !important;
        background: var(--bg-card) !important;
        border: 1.5px solid var(--border-btn) !important;
        border-radius: 10px !important;
        opacity: 1 !important;
    }}
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span,
    [data-testid="stAlert"] div,
    div[role="alert"] * {{
        color: var(--txt-btn) !important;
        font-weight: 800 !important;
    }}
       
    
    section.main .block-container,
    [data-testid="stMainBlockContainer"],
    .stMainBlockContainer,
    [data-testid="stVerticalBlockBorderWrapper"] {{
        max-width: 960px !important;
        margin: 0.5rem auto !important;
        background-color: var(--bg-card) !important;
        background: var(--bg-card) !important;
        opacity: 1 !important;
        backdrop-filter: none !important;
        border: 3px solid #FFD700 !important;
        border-radius: 18px !important;
        padding: 1.4rem 1.5rem !important;
        position: relative !important;
        z-index: 20 !important;
        
    }}
         /* SHEETS / TABLES ZOTE: DARK BLUE (#0F172A), MAANDISHI MEUPE, BILA VIBOKSI NDANI */
    [data-testid="stTable"], [data-testid="stDataFrame"],
    [data-testid="stDataFrame"] > div {{
        background-color: #0F172A !important;
        background: #0F172A !important;
        opacity: 1 !important;
        border: 2px solid #10B981 !important;
        border-radius: 10px !important;
        overflow: hidden !important;
    }}
    [data-testid="stMainBlockContainer"] [data-testid="stTable"] table,
    [data-testid="stMainBlockContainer"] table {{
        border-collapse: collapse !important;
        width: 100% !important;
        background-color: #0F172A !important;
    }}
    [data-testid="stMainBlockContainer"] [data-testid="stTable"] td,
    [data-testid="stMainBlockContainer"] table td {{
        background-color: #0F172A !important;
        color: #FFFFFF !important;
        border: 1px solid #3B82F6 !important;
        font-weight: 700 !important;
        padding: 8px 10px !important;
    }}
    [data-testid="stMainBlockContainer"] [data-testid="stTable"] th,
    [data-testid="stMainBlockContainer"] table th {{
        background-color: #1E3A8A !important;
        color: #FFD700 !important;
        font-weight: 900 !important;
        border: 1px solid #3B82F6 !important;
        border-bottom: 2px solid #FFD700 !important;
        padding: 8px 10px !important;
    }}
    [data-testid="stMainBlockContainer"] [data-testid="stTable"] td *,
    [data-testid="stMainBlockContainer"] [data-testid="stTable"] th *,
    [data-testid="stMainBlockContainer"] table td *,
    [data-testid="stMainBlockContainer"] table th * {{
        border: none !important;
        box-shadow: none !important;
        background: transparent !important;
        padding: 0 !important;
        margin: 0 !important;
    }}



    .bg-wall {{
        position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
        overflow: hidden; pointer-events: none; z-index: 0 !important;
        display: flex; flex-direction: column; justify-content: space-around;
    }}
    .bg-row {{
        white-space: nowrap; font-size: 32px; font-weight: 900; letter-spacing: 5px;
        opacity: 0.25;
        animation: tembeaBgWall 26s linear infinite, rangiTofauti 8s infinite alternate;
    }}
    .shop-center-banner {{
        width: 100%; overflow: hidden; white-space: nowrap;
        background-color: var(--bg-card) !important;
        border: 2px solid var(--border-card);
        border-radius: 12px; padding: 12px 0; margin-bottom: 16px;
    }}
    .shop-center-text {{
        display: inline-block; font-size: 22px; font-weight: 900; letter-spacing: 2px;
        animation: tembeaBannerSafi 18s linear infinite, rangiTofauti 4s infinite alternate !important;
    }}
    .pby-box {{
        display: inline-flex; align-items: center; gap: 6px; padding: 6px 12px;
        border-radius: 10px; background: var(--pby-bg) !important;
        border: 1.5px solid var(--pby-border) !important; margin-bottom: 8px;
    }}
    .pby-sub {{
        font-size: 9px; color: var(--pby-sub) !important; font-weight: 800; letter-spacing: 1px;
    }}
       .mob-back-wrap {{
        display: block !important;
        margin-bottom: 12px !important;
    }}

        /* LAZIMISHA PAGE YA KATI IWE SOLID 100% (ISIPITISHE MAANDISHI YA NYUMA) */
    section.main .block-container,
    [data-testid="stMainBlockContainer"],
    .stMainBlockContainer,
    [data-testid="stMain"] > div:first-child,
    section[data-testid="stMain"] .block-container {{
        background-color: var(--bg-card) !important;
        background: var(--bg-card) !important;
        opacity: 1 !important;
        backdrop-filter: none !important;
        -webkit-backdrop-filter: none !important;
        position: relative !important;
        z-index: 25 !important;
        isolation: isolate !important;
    }}
    .bg-wall {{
        z-index: 0 !important;
    }}
    /* LAZIMISHA MAANDISHI YA SHEETS (TABLES) YAWE MEUPE (#FFFFFF) KWENYE THEME ZOTE */
    [data-testid="stMainBlockContainer"] [data-testid="stTable"],
    [data-testid="stMainBlockContainer"] .stTable,
    [data-testid="stMainBlockContainer"] table {{
        background-color: #0F172A !important;
        color: #FFFFFF !important;
    }}
    [data-testid="stMainBlockContainer"] [data-testid="stTable"] td,
    [data-testid="stMainBlockContainer"] [data-testid="stTable"] td *,
    [data-testid="stMainBlockContainer"] .stTable td,
    [data-testid="stMainBlockContainer"] .stTable td *,
    [data-testid="stMainBlockContainer"] table td,
    [data-testid="stMainBlockContainer"] table td *,
    [data-testid="stMainBlockContainer"] table tbody th,
    [data-testid="stMainBlockContainer"] table tbody th * {{
        background-color: #0F172A !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }}
    [data-testid="stMainBlockContainer"] [data-testid="stTable"] thead th,
    [data-testid="stMainBlockContainer"] [data-testid="stTable"] thead th *,
    [data-testid="stMainBlockContainer"] .stTable thead th,
    [data-testid="stMainBlockContainer"] .stTable thead th *,
    [data-testid="stMainBlockContainer"] table thead th,
    [data-testid="stMainBlockContainer"] table thead th * {{
        background-color: #1E3A8A !important;
        color: #FFD700 !important;
        -webkit-text-fill-color: #FFD700 !important;
    }}
        /* LAZIMISHA PAGE YA KATI IWE SOLID 100% (ISIPITISHE MAANDISHI YA NYUMA) */
    section.main .block-container,
    [data-testid="stMainBlockContainer"],
    .stMainBlockContainer,
    section[data-testid="stMain"] > div:first-child,
    section[data-testid="stMain"] .block-container,
    section[data-testid="stMain"] .block-container > div:first-child {{
        background-color: var(--bg-card) !important;
        background: var(--bg-card) !important;
        opacity: 1 !important;
        backdrop-filter: none !important;
        -webkit-backdrop-filter: none !important;
        position: relative !important;
        z-index: 30 !important;
        isolation: isolate !important;
    }}
    .bg-wall {{
        z-index: 0 !important;
        pointer-events: none !important;
    }}
        /* LAZIMISHA BACKGROUND YA MAIN PAGE NZIMA IWE SOLID 100% (ISIPITISHE UWAZI WOWOTE) */
    html, body, .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stAppViewContainer"] > .main,
    section.main,
    [data-testid="stMain"],
    [data-testid="stHeader"] {{
        background-color: #0F172A !important;
        background: #0F172A !important;
        opacity: 1 !important;
    }}
    /* SANDUKU LA KATI LA KAZI LIWE SOLID NYEUSI (#000000) AU NYEUPE (#FFFFFF) KUTOKANA NA THEME */
    section.main .block-container,
    [data-testid="stMainBlockContainer"],
    .stMainBlockContainer {{
        background-color: var(--bg-card) !important;
        background: var(--bg-card) !important;
        opacity: 1 !important;
        z-index: 30 !important;
    }}
    /* ONDOA UKUNGU MWEUPE KWENYE KALENDA YA DUE DATE (MENU 1) ILI TAREHE ZIONEKANE WAZI */
    [data-testid="stDateInput"] > div,
    [data-testid="stDateInput"] > div > div,
    [data-testid="stDateInput"] input {{
        background-color: var(--input-bg) !important;
        color: var(--text-main) !important;
        -webkit-text-fill-color: var(--text-main) !important;
        border: 1.5px solid var(--border-btn) !important;
        opacity: 1 !important;
    }}
    div[data-baseweb="calendar"],
    div[data-baseweb="calendar"] > div,
    div[data-baseweb="datepicker"],
    div[data-baseweb="popover"] > div {{
        background-color: #0F172A !important;
        color: #FFFFFF !important;
        border: 2px solid #FFD700 !important;
        border-radius: 12px !important;
        opacity: 1 !important;
        backdrop-filter: none !important;
    }}
    div[data-baseweb="calendar"] button,
    div[data-baseweb="calendar"] div,
    div[data-baseweb="calendar"] span,
    div[data-baseweb="calendar"] th {{
        background-color: transparent !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-weight: 800 !important;
    }}
    div[data-baseweb="calendar"] button:hover {{
        background-color: #0284C7 !important;
        color: #FFFFFF !important;
        border-radius: 50% !important;
    }}
    div[data-baseweb="calendar"] [aria-selected="true"] {{
        background-color: #FFD700 !important;
        color: #0F172A !important;
        -webkit-text-fill-color: #0F172A !important;
        border-radius: 50% !important;
    }}
    div[data-baseweb="calendar"] svg {{
        fill: #FFD700 !important;
        color: #FFD700 !important;
    }}
    /* DROPDOWN MENUS ZOTE (CHAGUA BIDHAA, RISITI, LUGHA, THEME) & KALENDA ZIWE NA BACKGROUND YA DARK BLUE (#0F172A) SAWA NA SHEETS */
    div[data-baseweb="popover"],
    div[data-baseweb="popover"] > div,
    ul[data-baseweb="menu"],
    ul[data-baseweb="menu"] > div,
    [role="listbox"],
    [role="listbox"] > div {{
        background-color: #0F172A !important;
        background: #0F172A !important;
        border: 2px solid #10B981 !important;
        border-radius: 10px !important;
        opacity: 1 !important;
        backdrop-filter: none !important;
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.85) !important;
    }}
    ul[data-baseweb="menu"] li,
    ul[data-baseweb="menu"] li *,
    [role="option"],
    [role="option"] * {{
        background-color: #0F172A !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-weight: 800 !important;
        opacity: 1 !important;
    }}
    ul[data-baseweb="menu"] li:hover,
    ul[data-baseweb="menu"] li:hover *,
    [role="option"]:hover,
    [role="option"]:hover *,
    [role="option"][aria-selected="true"],
    [role="option"][aria-selected="true"] * {{
        background-color: #1E3A8A !important;
        color: #FFD700 !important;
        -webkit-text-fill-color: #FFD700 !important;
    }}
    /* SEHEMU YA KUCHAGUA BIDHAA (SELECTBOX) & KALENDA ZIWE DARK BLUE (#0F172A) */
    [data-testid="stMainBlockContainer"] div[data-baseweb="select"] > div,
    [data-testid="stMainBlockContainer"] div[data-baseweb="select"] > div > div,
    [data-testid="stMainBlockContainer"] [data-testid="stDateInput"] > div,
    [data-testid="stMainBlockContainer"] [data-testid="stDateInput"] > div > div,
    [data-testid="stMainBlockContainer"] [data-testid="stDateInput"] input {{
        background-color: #0F172A !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        border: 2px solid #3B82F6 !important;
        opacity: 1 !important;
    }}
    [data-testid="stMainBlockContainer"] div[data-baseweb="select"] span,
    [data-testid="stMainBlockContainer"] div[data-baseweb="select"] div {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }}
    [data-testid="stMainBlockContainer"] div[data-baseweb="select"] svg,
    [data-testid="stMainBlockContainer"] [data-testid="stDateInput"] svg {{
        fill: #FFD700 !important;
        color: #FFD700 !important;
    }}
    /* KALENDA YA TAREHE IWE DARK BLUE (#0F172A) & HEADER YAKE (#1E3A8A) SAWA NA SHEETS */
    div[data-baseweb="calendar"],
    div[data-baseweb="calendar"] > div,
    div[data-baseweb="datepicker"] {{
        background-color: #0F172A !important;
        background: #0F172A !important;
        border: 2px solid #10B981 !important;
        border-radius: 10px !important;
        opacity: 1 !important;
    }}
    div[data-baseweb="calendar"] [data-baseweb="calendar-header"] {{
        background-color: #1E3A8A !important;
    }}
    /* ONDOA UKUNGU KWENYE LUGHA, THEME, PASSWORD NA SELECT CUSTOMER RECEIPT KWENYE THEME ZOTE */
    div[data-baseweb="select"],
    div[data-baseweb="select"] > div,
    div[data-baseweb="select"] > div > div,
    div[data-baseweb="select"] [data-baseweb="tag"],
    [data-testid="stSelectbox"] > div > div,
    [data-testid="stSelectbox"] div[data-baseweb="select"] > div {{
        background-color: #0F172A !important;
        background: #0F172A !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        border: 2px solid #FFD700 !important;
        border-radius: 8px !important;
        opacity: 1 !important;
        backdrop-filter: none !important;
        -webkit-backdrop-filter: none !important;
    }}
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] div,
    div[data-baseweb="select"] input,
    [data-testid="stSelectbox"] span,
    [data-testid="stSelectbox"] div {{
        background-color: transparent !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-weight: 800 !important;
        opacity: 1 !important;
    }}
    div[data-baseweb="select"] svg,
    [data-testid="stSelectbox"] svg {{
        fill: #FFD700 !important;
        color: #FFD700 !important;
        opacity: 1 !important;
    }}
    /* VISANDUKU VYA PASSWORD NA TEXT INPUTS (PAMOJA NA JICHO LA PASSWORD) BILA UKUNGU */
    div[data-baseweb="input"],
    div[data-baseweb="input"] > div,
    div[data-baseweb="base-input"],
    [data-testid="stTextInput"] > div > div,
    [data-testid="stTextInput"] input,
    input[type="password"],
    input[type="text"] {{
        background-color: #0F172A !important;
        background: #0F172A !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        border: 2px solid #3B82F6 !important;
        border-radius: 8px !important;
        opacity: 1 !important;
        backdrop-filter: none !important;
    }}
    [data-testid="stTextInput"] button,
    div[data-baseweb="input"] button {{
        background-color: #1E3A8A !important;
        color: #FFD700 !important;
        border: 1.5px solid #FFD700 !important;
        border-radius: 6px !important;
        opacity: 1 !important;
    }}
    [data-testid="stTextInput"] button svg,
    div[data-baseweb="input"] button svg {{
        fill: #FFD700 !important;
        color: #FFD700 !important;
        opacity: 1 !important;
    }}
    /* KILA HERUFI YA JINA LA BIASHARA JUU IBADILIKE RANGI YAKE HUKU IKITEMBEA */
    .shop-char {{
        display: inline-block;
        font-size: 22px;
        font-weight: 900;
        letter-spacing: 1px;
        animation: rangiTofauti 3.5s infinite linear !important;
        -webkit-text-fill-color: unset !important;
    }}
    .shop-center-text {{
        display: inline-block;
        white-space: nowrap;
        animation: tembeaBannerSafi 22s linear infinite !important;
    }}
    /* 1. RUHUSU MAIN BACKGROUND WALL IONYESHE JINA LA BIASHARA LINALOTEMBEA NYUMA */
    [data-testid="stAppViewContainer"],
    [data-testid="stAppViewContainer"] > .main,
    section.main,
    [data-testid="stMain"] {{
        background: transparent !important;
        background-color: transparent !important;
    }}
    .bg-wall {{
        position: fixed !important;
        top: 0 !important;
        left: 0 !important;
        width: 100vw !important;
        height: 100vh !important;
        overflow: hidden !important;
        pointer-events: none !important;
        z-index: 1 !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: space-around !important;
    }}
    .bg-row {{
        white-space: nowrap !important;
        display: inline-block !important;
        opacity: 0.45 !important;
        animation: tembeaBgWall 24s linear infinite !important;
    }}
    .bg-char {{
        display: inline-block !important;
        font-size: 30px !important;
        font-weight: 900 !important;
        letter-spacing: 3px !important;
        animation: rangiTofauti 3.5s infinite linear !important;
        -webkit-text-fill-color: unset !important;
    }}

    /* 2. PAGE YA KATI IWE SOLID 100% (ISIPITISHE MAANDISHI YA NYUMA) */
    section.main .block-container,
    [data-testid="stMainBlockContainer"],
    .stMainBlockContainer,
    section[data-testid="stMain"] .block-container > div:first-child {{
        background-color: var(--bg-card) !important;
        background: var(--bg-card) !important;
        opacity: 1 !important;
        position: relative !important;
        z-index: 30 !important;
        isolation: isolate !important;
    }}

    /* 3. KISANDUKU CHA NAVIGATION MENU (SIDEBAR) KIWE BACKGROUND GREEN (#064E3B) NA MAANDISHI GOLD (#FFD700) */
    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div,
    [data-testid="stSidebarContent"],
    [data-testid="stSidebarUserContent"],
    section[data-testid="stSidebar"] {{
        background-color: #064E3B !important;
        background: #064E3B !important;
        border-right: 2.5px solid #FFD700 !important;
        opacity: 1 !important;
        z-index: 50 !important;
    }}
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] div,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {{
        color: #FFD700 !important;
        -webkit-text-fill-color: #FFD700 !important;
    }}
    [data-testid="stSidebar"] button[kind="secondary"],
    section[data-testid="stSidebar"] button[kind="secondary"],
    [data-testid="stSidebar"] [data-testid="baseButton-secondary"] {{
        background-color: #047857 !important;
        background: #047857 !important;
        color: #FFD700 !important;
        -webkit-text-fill-color: #FFD700 !important;
        border: 1.5px solid #FFD700 !important;
        opacity: 1 !important;
    }}
    [data-testid="stSidebar"] button[kind="secondary"] *,
    section[data-testid="stSidebar"] button[kind="secondary"] *,
    [data-testid="stSidebar"] [data-testid="baseButton-secondary"] * {{
        color: #FFD700 !important;
        -webkit-text-fill-color: #FFD700 !important;
    }}

    /* FOMU ZOTE (IKIWA NI PAMOJA NA MENU 2: PRODUCT NAME, BUYING & SELLING PRICE) ZIWE NA BORDER YA GOLD */
    [data-testid="stForm"],
    section.main [data-testid="stForm"],
    [data-testid="stMainBlockContainer"] [data-testid="stForm"] {{
        border: 2.5px solid #FFD700 !important;
        border-radius: 14px !important;
        padding: 1.2rem !important;
        background-color: var(--bg-card) !important;
        box-shadow: 0 0 12px rgba(255, 215, 0, 0.35) !important;
    }}
    /* 1. KISANDUKU CHA NAVIGATION MENU NDANI YA PAGE YA KATI (mob-back-wrap) KIWE GREEN (#065F46) NA MAANDISHI GOLD (#FFD700) */
    .mob-back-wrap,
    .mob-back-wrap button,
    .mob-back-wrap [data-testid="stButton"] > button {{
        background-color: #065F46 !important;
        background: #065F46 !important;
        color: #FFD700 !important;
        -webkit-text-fill-color: #FFD700 !important;
        border: 2px solid #FFD700 !important;
        border-radius: 10px !important;
        font-weight: 900 !important;
        opacity: 1 !important;
    }}
    .mob-back-wrap button *,
    .mob-back-wrap [data-testid="stButton"] > button * {{
        color: #FFD700 !important;
        -webkit-text-fill-color: #FFD700 !important;
    }}

    /* 2. MAIN BACKGROUND YA NYUMA: JINA LA BIASHARA LITEMBEE KWA KUJIRUDIA NA KUBADILIKA RANGI */
    .stApp {{
        background: var(--bg-app) !important;
    }}
    [data-testid="stAppViewContainer"],
    section.main,
    [data-testid="stMain"] {{
        background: transparent !important;
        background-color: transparent !important;
    }}
    .bg-wall {{
        position: fixed !important;
        top: 0 !important;
        left: 0 !important;
        width: 100vw !important;
        height: 100vh !important;
        overflow: hidden !important;
        pointer-events: none !important;
        z-index: 2 !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: space-around !important;
    }}
    .bg-row {{
        white-space: nowrap !important;
        display: inline-block !important;
        opacity: 0.55 !important;
        animation: tembeaBgWall 22s linear infinite !important;
    }}
    .bg-char {{
        display: inline-block !important;
        font-size: 32px !important;
        font-weight: 900 !important;
        letter-spacing: 3px !important;
        animation: rangiTofauti 3.5s infinite linear !important;
        -webkit-text-fill-color: unset !important;
    }}

    /* 3. PAGE YA KATI INAYODISPLAY TAARIFA IWE SOLID 100% (ISIPITISHE MAANDISHI YA NYUMA) */
    section.main .block-container,
    [data-testid="stMainBlockContainer"],
    .stMainBlockContainer {{
        background-color: var(--bg-card) !important;
        background: var(--bg-card) !important;
        opacity: 1 !important;
        backdrop-filter: none !important;
        -webkit-backdrop-filter: none !important;
        position: relative !important;
        z-index: 40 !important;
        isolation: isolate !important;
    }}
    /* 1. ONDOA UKUNGU MWEUPE WA BROWSER AUTOFILL KWENYE USERNAME NA INPUTS (WHITE THEME FIX) */
    input:-webkit-autofill,
    input:-webkit-autofill:hover,
    input:-webkit-autofill:focus,
    input:-webkit-autofill:active {{
        -webkit-box-shadow: 0 0 0px 1000px #0F172A inset !important;
        box-shadow: 0 0 0px 1000px #0F172A inset !important;
        -webkit-text-fill-color: #FFFFFF !important;
        caret-color: #FFFFFF !important;
        transition: background-color 5000s ease-in-out 0s !important;
    }}

    /* 2. UKUBWA WA MAANDISHI UWE MKUBWA NA WAZI KWENYE THEME ZOTE (WHITE & DARK) */
    section.main .block-container p,
    section.main .block-container label,
    section.main .block-container li,
    section.main .block-container span,
    [data-testid="stMainBlockContainer"] p,
    [data-testid="stMainBlockContainer"] label {{
        font-size: 16px !important;
        line-height: 1.55 !important;
    }}

    /* 3. ONDOA UKUNGU MWEUPE KWENYE HELP & GUIDE (st.expander) KWENYE DARK THEME */
    [data-testid="stExpander"],
    [data-testid="stExpander"] > details,
    [data-testid="stExpander"] summary,
    [data-testid="stExpanderDetails"] {{
        background-color: #0F172A !important;
        background: #0F172A !important;
        border: 2px solid #3B82F6 !important;
        border-radius: 10px !important;
        opacity: 1 !important;
        margin-bottom: 8px !important;
    }}
    [data-testid="stExpander"] summary {{
        background-color: #1E3A8A !important;
        padding: 10px 14px !important;
        border-bottom: 1.5px solid #FFD700 !important;
    }}
    [data-testid="stExpander"] summary *,
    [data-testid="stExpander"] summary p {{
        color: #FFD700 !important;
        -webkit-text-fill-color: #FFD700 !important;
        font-weight: 900 !important;
        font-size: 16px !important;
    }}
    [data-testid="stExpanderDetails"] *,
    [data-testid="stExpanderDetails"] p {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        font-size: 15.5px !important;
        font-weight: 600 !important;
    }}

    /* 4. BANNER YA JINA LA BIASHARA JUU KATIKATI IWE SOLID 100% (ISIPITISHE UWAZI) */
    .shop-center-banner {{
        background-color: #0F172A !important;
        background: #0F172A !important;
        opacity: 1 !important;
        border: 2.5px solid #FFD700 !important;
        border-radius: 12px !important;
        padding: 12px 0 !important;
        margin-bottom: 16px !important;
        position: relative !important;
        z-index: 45 !important;
    }}

    /* 5. COLUMN YA KUSHOTO (SIDEBAR) IWE BACKGROUND BLUE (#1E3A8A) NA MAANDISHI GOLD (#FFD700) */
    [data-testid="stSidebar"],
    [data-testid="stSidebar"] > div,
    [data-testid="stSidebarContent"],
    [data-testid="stSidebarUserContent"],
    section[data-testid="stSidebar"] {{
        background-color: #1E3A8A !important;
        background: #1E3A8A !important;
        border-right: 2.5px solid #FFD700 !important;
        opacity: 1 !important;
        z-index: 50 !important;
    }}
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] div,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {{
        color: #FFD700 !important;
        -webkit-text-fill-color: #FFD700 !important;
    }}
    [data-testid="stSidebar"] button[kind="secondary"],
    section[data-testid="stSidebar"] button[kind="secondary"],
    [data-testid="stSidebar"] [data-testid="baseButton-secondary"] {{
        background-color: #0F172A !important;
        background: #0F172A !important;
        color: #FFD700 !important;
        -webkit-text-fill-color: #FFD700 !important;
        border: 1.5px solid #FFD700 !important;
        opacity: 1 !important;
    }}
    [data-testid="stSidebar"] button[kind="secondary"] *,
    section[data-testid="stSidebar"] button[kind="secondary"] *,
    [data-testid="stSidebar"] [data-testid="baseButton-secondary"] * {{
        color: #FFD700 !important;
        -webkit-text-fill-color: #FFD700 !important;
    }}
    /* 1. LAZIMISHA COLUMN YA KUSHOTO (SIDEBAR) IONAKANE MUDA WOTE KWENYE PC BILA KUJIKUNJA */
    @media (min-width: 769px) {{
        [data-testid="stSidebar"],
        section[data-testid="stSidebar"],
        [data-testid="stSidebar"][aria-expanded="false"],
        [data-testid="stSidebar"][aria-expanded="true"] {{
            display: block !important;
            visibility: visible !important;
            width: 275px !important;
            min-width: 275px !important;
            max-width: 275px !important;
            margin-left: 0px !important;
            transform: translateX(0px) !important;
            position: relative !important;
            background-color: #1E3A8A !important;
            border-right: 2.5px solid #FFD700 !important;
            z-index: 50 !important;
        }}
        [data-testid="stSidebarCollapsedControl"] {{
            display: none !important;
        }}
    }}

    /* 2. PAGE YA KATI (INAYODISPLAY MENU 1-9, GUIDING TOUR & HELP) IWE SOLID 100% — SI TRANSPARENT */
    [data-testid="stAppViewBlockContainer"],
    [data-testid="stMainBlockContainer"],
    section.main .block-container,
    .stMainBlockContainer,
    section[data-testid="stMain"] .block-container > div[data-testid="stVerticalBlock"] {{
        background-color: var(--bg-card) !important;
        background: var(--bg-card) !important;
        opacity: 1 !important;
        backdrop-filter: none !important;
        -webkit-backdrop-filter: none !important;
        border: 2.5px solid var(--border-card) !important;
        border-radius: 16px !important;
        padding: 1.3rem 1.4rem !important;
        position: relative !important;
        z-index: 40 !important;
        box-shadow: 0 15px 40px rgba(0, 0, 0, 0.75) !important;
    }}

    /* 3. BANNER YA JINA LA BIASHARA JUU KATIKATI IONAKANE WAZI, ITEMBEE NA KUBADILIKA RANGI */
    .shop-center-banner {{
        width: 100% !important;
        overflow: hidden !important;
        white-space: nowrap !important;
        background-color: #0F172A !important;
        background: #0F172A !important;
        opacity: 1 !important;
        border: 2.5px solid #FFD700 !important;
        border-radius: 12px !important;
        padding: 12px 0 !important;
        margin-bottom: 16px !important;
        display: block !important;
    }}
    .shop-center-text {{
        display: inline-block !important;
        white-space: nowrap !important;
        animation: tembeaBannerSafi 20s linear infinite !important;
    }}
    .shop-char {{
        display: inline-block !important;
        font-size: 22px !important;
        font-weight: 900 !important;
        letter-spacing: 1.5px !important;
        animation: rangiTofauti 3s infinite linear !important;
        -webkit-text-fill-color: currentColor !important;
    }}
    /* 1. FANYA 'ATOSHA LTD' INAYOTEMBEA NYUMA (.bg-wall) IBADILIKE RANGI HERUFI KWA HERUFI */
    @keyframes rangiRainbow {{
        0%   {{ color: #FF3B30 !important; -webkit-text-fill-color: #FF3B30 !important; }}
        20%  {{ color: #F59E0B !important; -webkit-text-fill-color: #F59E0B !important; }}
        40%  {{ color: #10B981 !important; -webkit-text-fill-color: #10B981 !important; }}
        60%  {{ color: #06B6D4 !important; -webkit-text-fill-color: #06B6D4 !important; }}
        80%  {{ color: #EC4899 !important; -webkit-text-fill-color: #EC4899 !important; }}
        100% {{ color: #8B5CF6 !important; -webkit-text-fill-color: #8B5CF6 !important; }}
    }}
    .bg-wall {{
        position: fixed !important;
        top: 0 !important;
        left: 0 !important;
        width: 100vw !important;
        height: 100vh !important;
        overflow: hidden !important;
        pointer-events: none !important;
        z-index: 1 !important;
    }}
    .bg-wall .bg-row {{
        opacity: 0.75 !important;
        animation: tembeaBgWall 22s linear infinite !important;
    }}
    .bg-wall .bg-char,
    .bg-wall span {{
        display: inline-block !important;
        font-size: 30px !important;
        font-weight: 900 !important;
        letter-spacing: 3px !important;
        animation: rangiRainbow 3s infinite linear !important;
    }}

    /* 2. FANYA UKURASA WA MAUDHUI (MENU 1-9, HELP & GUIDING TOUR) UWE SOLID 100% — USIPITISHE 'ATOSHA LTD' */
    [data-testid="stAppViewBlockContainer"],
    [data-testid="stMainBlockContainer"],
    section.main .block-container,
    .stMainBlockContainer,
    section[data-testid="stMain"] .block-container,
    section[data-testid="stMain"] [data-testid="stVerticalBlock"],
    [data-testid="stMainBlockContainer"] > div,
    [data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] {{
        background-color: var(--bg-card) !important;
        background: var(--bg-card) !important;
        opacity: 1 !important;
        backdrop-filter: none !important;
        -webkit-backdrop-filter: none !important;
        position: relative !important;
        z-index: 50 !important;
    }}

    /* BANNER YA JUU KATIKATI: JINA LA BIASHARA LITEMBEE NA KUBADILIKA RANGI HERUFI KWA HERUFI */
    .shop-center-banner {{
        width: 100% !important;
        overflow: hidden !important;
        white-space: nowrap !important;
        background-color: #0F172A !important;
        background: #0F172A !important;
        border: 2.5px solid #FFD700 !important;
        border-radius: 12px !important;
        padding: 12px 0 !important;
        margin-bottom: 16px !important;
        display: block !important;
        position: relative !important;
        z-index: 60 !important;
    }}
    .shop-center-text {{
        display: inline-block !important;
        white-space: nowrap !important;
        animation: tembeaBannerSafi 20s linear infinite !important;
    }}
    .shop-center-banner .shop-char,
    .shop-center-text span {{
        display: inline-block !important;
        font-size: 24px !important;
        font-weight: 900 !important;
        letter-spacing: 2px !important;
        animation: rangiRainbow 3s infinite linear !important;
    }}
    /* 1. JINA LA BIASHARA JUU KATIKATI: GOLD INAYOTEMBEA KWA KUJIRUDIA NA KUBLINK */
    @keyframes goldBlink {{
        0%, 100% {{ opacity: 1; text-shadow: 0 0 10px #FFD700, 0 0 20px #F59E0B; }}
        50%      {{ opacity: 0.35; text-shadow: none; }}
    }}
    .shop-gold-box {{
        width: 100% !important;
        overflow: hidden !important;
        white-space: nowrap !important;
        background-color: #0F172A !important;
        background: linear-gradient(90deg, #000000 0%, #1E293B 50%, #000000 100%) !important;
        border: 2.5px solid #FFD700 !important;
        border-radius: 12px !important;
        padding: 12px 0 !important;
        margin-bottom: 16px !important;
        display: block !important;
    }}
    .shop-gold-track {{
        display: inline-block !important;
        white-space: nowrap !important;
        font-size: 22px !important;
        font-weight: 900 !important;
        letter-spacing: 2.5px !important;
        color: #FFD700 !important;
        -webkit-text-fill-color: #FFD700 !important;
        animation: tembeaBannerSafi 18s linear infinite, goldBlink 1.5s infinite ease-in-out !important;
    }}

    /* 2. POWERED BY JAGUAR SYSTEM TZ: BACKGROUND NYEUSI & GREY + MAANDISHI YA GOLD YANAYOTEMBEA (KWENYE THEME ZOTE) */
    .pby-black-grey-box {{
        width: 100% !important;
        max-width: 260px !important;
        overflow: hidden !important;
        white-space: nowrap !important;
        background: linear-gradient(135deg, #000000 0%, #374151 55%, #111827 100%) !important;
        background-color: #111827 !important;
        border: 2px solid #FFD700 !important;
        border-radius: 10px !important;
        padding: 8px 10px !important;
        margin-bottom: 10px !important;
        display: block !important;
        opacity: 1 !important;
    }}
    .pby-sub-gold {{
        font-size: 9px !important;
        font-weight: 900 !important;
        letter-spacing: 1.5px !important;
        color: #D1D5DB !important;
        -webkit-text-fill-color: #D1D5DB !important;
        margin-bottom: 2px !important;
    }}
    .pby-gold-track {{
        display: inline-block !important;
        white-space: nowrap !important;
        font-size: 14px !important;
        font-weight: 900 !important;
        letter-spacing: 1.5px !important;
        color: #FFD700 !important;
        -webkit-text-fill-color: #FFD700 !important;
        animation: tembeaBannerSafi 12s linear infinite !important;
    }}
    /* 1. JINA LA BIASHARA JUU: LINAWAKAWAKA + KILA HERUFI INABADILIKA RANGI + LINACOP NA THEME */
    @keyframes wakaNaRangi {{
        0%   {{ color: #FF3B30; -webkit-text-fill-color: #FF3B30; text-shadow: 0 0 10px #FF3B30; opacity: 1; }}
        20%  {{ color: #F59E0B; -webkit-text-fill-color: #F59E0B; text-shadow: 0 0 12px #F59E0B; opacity: 0.7; }}
        40%  {{ color: #10B981; -webkit-text-fill-color: #10B981; text-shadow: 0 0 10px #10B981; opacity: 1; }}
        60%  {{ color: #06B6D4; -webkit-text-fill-color: #06B6D4; text-shadow: 0 0 12px #06B6D4; opacity: 0.7; }}
        80%  {{ color: #EC4899; -webkit-text-fill-color: #EC4899; text-shadow: 0 0 10px #EC4899; opacity: 1; }}
        100% {{ color: #8B5CF6; -webkit-text-fill-color: #8B5CF6; text-shadow: 0 0 12px #8B5CF6; opacity: 0.85; }}
    }}
    .shop-theme-banner {{
        width: 100% !important;
        text-align: center !important;
        background: var(--bg-card) !important;
        background-color: var(--bg-card) !important;
        border: 2.5px solid var(--border-card) !important;
        border-radius: 12px !important;
        padding: 14px 10px !important;
        margin-bottom: 16px !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.25) !important;
    }}
    .shop-rainbow-char {{
        display: inline-block !important;
        font-size: 24px !important;
        font-weight: 900 !important;
        letter-spacing: 2px !important;
        animation: wakaNaRangi 2.8s infinite ease-in-out !important;
    }}

    /* 2. POWERED BY JAGUAR SYSTEM TZ (CHINI YA LOGOUT): INATEMBEA, INABADILIKA RANGI & INACOP NA THEME */
    .pby-theme-box {{
        width: 100% !important;
        overflow: hidden !important;
        white-space: nowrap !important;
        background: var(--pby-bg) !important;
        border: 2px solid var(--pby-border) !important;
        border-radius: 10px !important;
        padding: 9px 10px !important;
        margin-top: 24px !important;
        margin-bottom: 10px !important;
        display: block !important;
    }}
    .pby-theme-sub {{
        font-size: 9px !important;
        font-weight: 900 !important;
        letter-spacing: 1.5px !important;
        color: var(--pby-sub) !important;
        -webkit-text-fill-color: var(--pby-sub) !important;
        margin-bottom: 3px !important;
    }}
    .pby-rainbow-track {{
        display: inline-block !important;
        white-space: nowrap !important;
        animation: tembeaBannerSafi 14s linear infinite !important;
    }}
    .pby-rainbow-char {{
        display: inline-block !important;
        font-size: 14px !important;
        font-weight: 900 !important;
        letter-spacing: 1.2px !important;
        animation: wakaNaRangi 3s infinite linear !important;
    }}
    /* 1. JINA LA BIASHARA JUU: LINAWAKAWAKA + KILA HERUFI INABADILIKA RANGI + LINACOP NA THEME */
    @keyframes wakaNaRangi {{
        0%   {{ color: #FF3B30; -webkit-text-fill-color: #FF3B30; text-shadow: 0 0 10px #FF3B30; opacity: 1; }}
        20%  {{ color: #F59E0B; -webkit-text-fill-color: #F59E0B; text-shadow: 0 0 12px #F59E0B; opacity: 0.7; }}
        40%  {{ color: #10B981; -webkit-text-fill-color: #10B981; text-shadow: 0 0 10px #10B981; opacity: 1; }}
        60%  {{ color: #06B6D4; -webkit-text-fill-color: #06B6D4; text-shadow: 0 0 12px #06B6D4; opacity: 0.7; }}
        80%  {{ color: #EC4899; -webkit-text-fill-color: #EC4899; text-shadow: 0 0 10px #EC4899; opacity: 1; }}
        100% {{ color: #8B5CF6; -webkit-text-fill-color: #8B5CF6; text-shadow: 0 0 12px #8B5CF6; opacity: 0.85; }}
    }}
    .shop-theme-banner {{
        width: 100% !important;
        text-align: center !important;
        background: var(--bg-card) !important;
        background-color: var(--bg-card) !important;
        border: 2.5px solid var(--border-card) !important;
        border-radius: 12px !important;
        padding: 14px 10px !important;
        margin-bottom: 16px !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.25) !important;
    }}
    .shop-rainbow-char {{
        display: inline-block !important;
        font-size: 24px !important;
        font-weight: 900 !important;
        letter-spacing: 2px !important;
        animation: wakaNaRangi 2.8s infinite ease-in-out !important;
    }}

    /* 2. POWERED BY JAGUAR SYSTEM TZ (CHINI YA LOGOUT): INATEMBEA, INABADILIKA RANGI & INACOP NA THEME */
    .pby-theme-box {{
        width: 100% !important;
        overflow: hidden !important;
        white-space: nowrap !important;
        background: var(--pby-bg) !important;
        border: 2px solid var(--pby-border) !important;
        border-radius: 10px !important;
        padding: 9px 10px !important;
        margin-top: 24px !important;
        margin-bottom: 10px !important;
        display: block !important;
    }}
    .pby-theme-sub {{
        font-size: 9px !important;
        font-weight: 900 !important;
        letter-spacing: 1.5px !important;
        color: var(--pby-sub) !important;
        -webkit-text-fill-color: var(--pby-sub) !important;
        margin-bottom: 3px !important;
    }}
    .pby-rainbow-track {{
        display: inline-block !important;
        white-space: nowrap !important;
        animation: tembeaBannerSafi 14s linear infinite !important;
    }}
    .pby-rainbow-char {{
        display: inline-block !important;
        font-size: 14px !important;
        font-weight: 900 !important;
        letter-spacing: 1.2px !important;
        animation: wakaNaRangi 3s infinite linear !important;
    }}
/* 1. JINA LA BIASHARA JUU: LINAWAKAWAKA + KILA HERUFI INABADILIKA RANGI + LINACOP NA THEME */
    @keyframes wakaNaRangi {{
        0%   {{ color: #FF3B30; -webkit-text-fill-color: #FF3B30; text-shadow: 0 0 10px #FF3B30; opacity: 1; }}
        20%  {{ color: #F59E0B; -webkit-text-fill-color: #F59E0B; text-shadow: 0 0 12px #F59E0B; opacity: 0.7; }}
        40%  {{ color: #10B981; -webkit-text-fill-color: #10B981; text-shadow: 0 0 10px #10B981; opacity: 1; }}
        60%  {{ color: #06B6D4; -webkit-text-fill-color: #06B6D4; text-shadow: 0 0 12px #06B6D4; opacity: 0.7; }}
        80%  {{ color: #EC4899; -webkit-text-fill-color: #EC4899; text-shadow: 0 0 10px #EC4899; opacity: 1; }}
        100% {{ color: #8B5CF6; -webkit-text-fill-color: #8B5CF6; text-shadow: 0 0 12px #8B5CF6; opacity: 0.85; }}
    }}
    
    .shop-theme-banner {{
        width: 100% !important;
        text-align: center !important;
        background: var(--bg-card) !important;
        background-color: var(--bg-card) !important;
        border: 2.5px solid var(--border-card) !important;
        border-radius: 12px !important;
        padding: 14px 10px !important;
        margin-bottom: 16px !important;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.25) !important;
    }}
    .shop-rainbow-char {{
        display: inline-block !important;
        font-size: 24px !important;
        font-weight: 900 !important;
        letter-spacing: 2px !important;
        animation: wakaNaRangi 2.8s infinite ease-in-out !important;
    }}

    /* 2. POWERED BY JAGUAR SYSTEM TZ (CHINI YA LOGOUT): INATEMBEA, INABADILIKA RANGI & INACOP NA THEME */
    .pby-theme-box {{
        width: 100% !important;
        overflow: hidden !important;
        white-space: nowrap !important;
        background: var(--pby-bg) !important;
        border: 2px solid var(--pby-border) !important;
        border-radius: 10px !important;
        padding: 9px 10px !important;
        margin-top: 24px !important;
        margin-bottom: 10px !important;
        display: block !important;
    }}
    .pby-theme-sub {{
        font-size: 9px !important;
        font-weight: 900 !important;
        letter-spacing: 1.5px !important;
        color: var(--pby-sub) !important;
        -webkit-text-fill-color: var(--pby-sub) !important;
        margin-bottom: 3px !important;
    }}
    .pby-rainbow-track {{
        display: inline-block !important;
        white-space: nowrap !important;
        animation: tembeaBannerSafi 14s linear infinite !important;
    }}
    .pby-rainbow-char {{
        display: inline-block !important;
        font-size: 14px !important;
        font-weight: 900 !important;
        letter-spacing: 1.2px !important;
        animation: wakaNaRangi 3s infinite linear !important;
    }}
    @keyframes goldShimmer {{
        0%, 100% {{
            color: #FFD700 !important;
            -webkit-text-fill-color: #FFD700 !important;
            text-shadow: 0 0 6px #FFD700, 0 0 14px #F59E0B;
            opacity: 1;
        }}
        50% {{
            color: #FFF3A1 !important;
            -webkit-text-fill-color: #FFF3A1 !important;
            text-shadow: 0 0 12px #FFE55C, 0 0 22px #FFD700;
            opacity: 0.85;
        }}
    }}
    .pby-theme-box {{
        width: 100% !important;
        overflow: hidden !important;
        white-space: nowrap !important;
        background: #000000 !important;
        background-color: #000000 !important;
        border: 2px solid #FFD700 !important;
        border-radius: 10px !important;
        padding: 9px 10px !important;
        margin-top: 28px !important;
        margin-bottom: 6px !important;
        display: block !important;
    }}
    .pby-theme-sub {{
        font-size: 9px !important;
        font-weight: 900 !important;
        letter-spacing: 1.5px !important;
        color: #FFD700 !important;
        -webkit-text-fill-color: #FFD700 !important;
        margin-bottom: 3px !important;
    }}
    .pby-gold-marquee {{
        display: inline-block !important;
        white-space: nowrap !important;
        font-size: 13px !important;
        font-weight: 900 !important;
        letter-spacing: 1.5px !important;
        animation: tembeaBannerSafi 12s linear infinite, goldShimmer 1.6s infinite ease-in-out !important;
    }}
    .shop-theme-banner {{
        width: 100% !important;
        overflow: hidden !important;
        white-space: nowrap !important;
        text-align: left !important;
        background: var(--bg-card) !important;
        background-color: var(--bg-card) !important;
        border: 2.5px solid var(--border-card) !important;
        border-radius: 12px !important;
        padding: 12px 0 !important;
        margin-bottom: 16px !important;
    }}
    .shop-marquee-track {{
        display: inline-block !important;
        white-space: nowrap !important;
        animation: tembeaBannerSafi 18s linear infinite !important;
    }}
    @keyframes goldShimmer {{
        0%, 100% {{
            color: #FFD700 !important;
            -webkit-text-fill-color: #FFD700 !important;
            text-shadow: 0 0 6px #FFD700, 0 0 14px #F59E0B;
            opacity: 1;
        }}
        50% {{
            color: #FFF3A1 !important;
            -webkit-text-fill-color: #FFF3A1 !important;
            text-shadow: 0 0 12px #FFE55C, 0 0 22px #FFD700;
            opacity: 0.85;
        }}
    }}
    [data-testid="stSidebar"] .pby-theme-box,
    .pby-theme-box {{
        width: 100% !important;
        overflow: hidden !important;
        white-space: nowrap !important;
        background: #000000 !important;
        background-color: #000000 !important;
        border: 2px solid #FFD700 !important;
        border-radius: 10px !important;
        padding: 9px 10px !important;
        margin-top: 28px !important;
        margin-bottom: 6px !important;
        display: block !important;
    }}
    [data-testid="stSidebar"] .pby-theme-sub,
    .pby-theme-sub {{
        font-size: 9px !important;
        font-weight: 900 !important;
        letter-spacing: 1.5px !important;
        color: #FFD700 !important;
        -webkit-text-fill-color: #FFD700 !important;
        margin-bottom: 3px !important;
    }}
    [data-testid="stSidebar"] .pby-gold-marquee,
    .pby-gold-marquee {{
        display: inline-block !important;
        white-space: nowrap !important;
        font-size: 13px !important;
        font-weight: 900 !important;
        letter-spacing: 1.5px !important;
        color: #FFD700 !important;
        -webkit-text-fill-color: #FFD700 !important;
        animation: tembeaBannerSafi 12s linear infinite, goldShimmer 1.6s infinite ease-in-out !important;
    }}
    [data-testid="stSidebar"] button:active,
    section[data-testid="stSidebar"] button:active {{
        background-color: #0284C7 !important;
        background: #0284C7 !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        border: 2.5px solid #38BDF8 !important;
    }}

</style>

""", unsafe_allow_html=True)
def onyesha_powered_by():
    mstari_jgr = "🐆 JAGUAR SYSTEM TZ   •   " * 8
    st.markdown(f"""
    <div class="pby-theme-box">
        <div class="pby-theme-sub">POWERED BY</div>
        <div class="pby-gold-marquee">{mstari_jgr}</div>
    </div>
    """, unsafe_allow_html=True)

UI_EXTRA = {
    "English": {
        "lang_lbl": "🌐 Language",
        "theme_lbl": "🎨 Theme",
        "powered": "POWERED BY",
        "auto_lock": "Auto-Locked",
        "new_sell_lbl": "New Selling Price (leave blank if unchanged)",
        "capital_lbl": "Capital",
        "audit_title": "🛡️ Price Change History & Audit Table",
        "unpaid_title": "🚨 3. Unpaid Customers (0 Paid)",
        "dl_unpaid": "📥 Excel (Unpaid Customers)",
        "chart_key": "Key: Sales per Product",
        "chart_x": "Product",
        "chart_y": "Sales (TZS)",
        "cols": {
            "Receipt": "Receipt", "Day": "Day", "Date": "Date", "Time": "Time",
            "Payment_Time": "Payment Time", "Customer": "Customer", "Phone": "Phone",
            "Item": "Item", "Product": "Product", "Code": "Code", "Qty": "Qty",
            "Total": "Total", "Paid": "Paid", "Balance": "Balance",
            "Due_Date": "Due Date", "Status": "Status", "Buy_Price": "Buying Price",
            "Buying_Price": "Buying Price", "Sell_Price": "Selling Price",
            "Selling_Price": "Selling Price", "Stock": "Stock", "Old_Stock": "Old Stock",
            "New_Stock": "New Stock", "Current_Stock": "Current Stock",
            "Capital_Value": "Capital Value", "Expected_Profit": "Expected Profit",
            "Action": "Action", "Old_Buy": "Old Buy", "New_Buy": "New Buy",
            "Old_Sell": "Old Sell", "New_Sell": "New Sell", "Voucher": "Voucher",
            "Description": "Description", "Amount": "Amount", "Qty_Sold": "Qty Sold",
            "Purchase_Cost": "Purchase Cost", "Total_Sales": "Total Sales",
            "Product_Profit": "Product Profit", "Units_Sold": "Units Sold",
            "Revenue": "Revenue", "Profit": "Profit", "Forecast_Date": "Forecast Date",
            "Transactions": "Transactions", "Net_Profit": "Net Profit"
        }
    },
    "Kiswahili": {
        "lang_lbl": "🌐 Lugha",
        "theme_lbl": "🎨 Mandhari",
        "powered": "IMETENGENEZWA NA",
        "auto_lock": "Imefungwa Kiotomatiki",
        "new_sell_lbl": "Bei Mpya ya Kuuzia (acha wazi kama haijabadilika)",
        "capital_lbl": "Mtaji",
        "audit_title": "🛡️ Historia ya Mabadiliko ya Bei",
        "unpaid_title": "🚨 3. Wateja Ambao Hawajalipa Kabisa (0)",
        "dl_unpaid": "📥 Excel (Hawajalipa)",
        "chart_key": "Ufunguo: Mauzo ya Kila Bidhaa",
        "chart_x": "Bidhaa",
        "chart_y": "Mauzo (TZS)",
        "cols": {
            "Receipt": "Risiti", "Day": "Siku", "Date": "Tarehe", "Time": "Muda",
            "Payment_Time": "Muda wa Malipo", "Customer": "Mteja", "Phone": "Simu",
            "Item": "Bidhaa", "Product": "Bidhaa", "Code": "Kodi", "Qty": "Idadi",
            "Total": "Jumla", "Paid": "Imelipwa", "Balance": "Deni",
            "Due_Date": "Tarehe ya Kulipa", "Status": "Hali", "Buy_Price": "Bei ya Kununua",
            "Buying_Price": "Bei ya Kununua", "Sell_Price": "Bei ya Kuuzia",
            "Selling_Price": "Bei ya Kuuzia", "Stock": "Stoo", "Old_Stock": "Stoo ya Zamani",
            "New_Stock": "Stoo Mpya", "Current_Stock": "Stoo ya Sasa",
            "Capital_Value": "Thamani ya Mtaji", "Expected_Profit": "Faida Tarajiwa",
            "Action": "Tukio", "Old_Buy": "Kununua Zamani", "New_Buy": "Kununua Mpya",
            "Old_Sell": "Kuuzia Zamani", "New_Sell": "Kuuzia Mpya", "Voucher": "Vocha",
            "Description": "Maelezo", "Amount": "Kiasi", "Qty_Sold": "Idadi Iliyouzwa",
            "Purchase_Cost": "Gharama ya Manunuzi", "Total_Sales": "Jumla ya Mauzo",
            "Product_Profit": "Faida ya Bidhaa", "Units_Sold": "Idadi Iliyouzwa",
            "Revenue": "Mapato", "Profit": "Faida", "Forecast_Date": "Tarehe ya Utabiri",
            "Transactions": "Miamala", "Net_Profit": "Faida Halisi"
        }
    },
    "हिन्दी (Hindi)": {
        "lang_lbl": "🌐 भाषा",
        "theme_lbl": "🎨 थीम",
        "powered": "संचालित",
        "auto_lock": "स्वतः लॉक",
        "new_sell_lbl": "नया विक्रय मूल्य (न बदलने पर खाली छोड़ें)",
        "capital_lbl": "पूंजी",
        "audit_title": "🛡️ मूल्य परिवर्तन इतिहास तालिका",
        "unpaid_title": "🚨 3. अवैतनिक ग्राहक (0 भुगतान)",
        "dl_unpaid": "📥 एक्सेल (अवैतनिक ग्राहक)",
        "chart_key": "कुंजी: प्रति उत्पाद बिक्री",
        "chart_x": "उत्पाद",
        "chart_y": "बिक्री (TZS)",
        "cols": {
            "Receipt": "रसीद", "Day": "दिन", "Date": "तारीख", "Time": "समय",
            "Payment_Time": "भुगतान समय", "Customer": "ग्राहक", "Phone": "फ़ोन",
            "Item": "वस्तु", "Product": "उत्पाद", "Code": "कोड", "Qty": "मात्रा",
            "Total": "कुल", "Paid": "भुगतान", "Balance": "बकाया",
            "Due_Date": "देय तिथि", "Status": "स्थिति", "Buy_Price": "खरीद मूल्य",
            "Buying_Price": "खरीद मूल्य", "Sell_Price": "विक्रय मूल्य",
            "Selling_Price": "विक्रय मूल्य", "Stock": "स्टॉक", "Old_Stock": "पुराना स्टॉक",
            "New_Stock": "नया स्टॉक", "Current_Stock": "वर्तमान स्टॉक",
            "Capital_Value": "पूंजी मूल्य", "Expected_Profit": "अपेक्षित लाभ",
            "Action": "कार्य", "Old_Buy": "पुरानी खरीद", "New_Buy": "नई खरीद",
            "Old_Sell": "पुरानी बिक्री", "New_Sell": "नई बिक्री", "Voucher": "वाउचर",
            "Description": "विवरण", "Amount": "राशि", "Qty_Sold": "बेची गई मात्रा",
            "Purchase_Cost": "खरीद लागत", "Total_Sales": "कुल बिक्री",
            "Product_Profit": "उत्पाद लाभ", "Units_Sold": "बेची गई इकाइयां",
            "Revenue": "राजस्व", "Profit": "लाभ", "Forecast_Date": "पूर्वानुमान तिथि",
            "Transactions": "लेनदेन", "Net_Profit": "शुद्ध लाभ"
        }
    },
    "العربية (Arabic)": {
        "lang_lbl": "🌐 اللغة",
        "theme_lbl": "🎨 المظهر",
        "powered": "بدعم من",
        "auto_lock": "مقفل تلقائياً",
        "new_sell_lbl": "سعر البيع الجديد (اتركه فارغاً إذا لم يتغير)",
        "capital_lbl": "رأس المال",
        "audit_title": "🛡️ سجل تغيّر الأسعار",
        "unpaid_title": "🚨 3. العملاء غير المسددين (0 مدفوع)",
        "dl_unpaid": "📥 إكسل (غير المسددين)",
        "chart_key": "المفتاح: مبيعات كل منتج",
        "chart_x": "المنتج",
        "chart_y": "المبيعات (TZS)",
        "cols": {
            "Receipt": "الإيصال", "Day": "اليوم", "Date": "التاريخ", "Time": "الوقت",
            "Payment_Time": "وقت الدفع", "Customer": "العميل", "Phone": "الهاتف",
            "Item": "الصنف", "Product": "المنتج", "Code": "الرمز", "Qty": "الكمية",
            "Total": "الإجمالي", "Paid": "المدفوع", "Balance": "المتبقي",
            "Due_Date": "تاريخ الاستحقاق", "Status": "الحالة", "Buy_Price": "سعر الشراء",
            "Buying_Price": "سعر الشراء", "Sell_Price": "سعر البيع",
            "Selling_Price": "سعر البيع", "Stock": "المخزون", "Old_Stock": "المخزون السابق",
            "New_Stock": "المخزون المضاف", "Current_Stock": "المخزون الحالي",
            "Capital_Value": "قيمة رأس المال", "Expected_Profit": "الربح المتوقع",
            "Action": "الإجراء", "Old_Buy": "شراء سابق", "New_Buy": "شراء جديد",
            "Old_Sell": "بيع سابق", "New_Sell": "بيع جديد", "Voucher": "السند",
            "Description": "الوصف", "Amount": "المبلغ", "Qty_Sold": "الكمية المباعة",
            "Purchase_Cost": "تكلفة الشراء", "Total_Sales": "إجمالي المبيعات",
            "Product_Profit": "ربح المنتج", "Units_Sold": "الوحدات المباعة",
            "Revenue": "الإيرادات", "Profit": "الربح", "Forecast_Date": "تاريخ التوقع",
            "Transactions": "المعاملات", "Net_Profit": "صافي الربح"
        }
    },
    "中文 (Chinese)": {
        "lang_lbl": "🌐 语言",
        "theme_lbl": "🎨 主题",
        "powered": "技术支持",
        "auto_lock": "自动锁定",
        "new_sell_lbl": "新售价（未更改请留空）",
        "capital_lbl": "本金",
        "audit_title": "🛡️ 价格变更记录表",
        "unpaid_title": "🚨 3. 未付款客户（已付 0）",
        "dl_unpaid": "📥 导出表格（未付款客户）",
        "chart_key": "图例：各商品销售额",
        "chart_x": "商品",
        "chart_y": "销售额 (TZS)",
        "cols": {
            "Receipt": "单号", "Day": "星期", "Date": "日期", "Time": "时间",
            "Payment_Time": "付款时间", "Customer": "客户", "Phone": "电话",
            "Item": "商品", "Product": "商品", "Code": "编号", "Qty": "数量",
            "Total": "总计", "Paid": "已付", "Balance": "欠款",
            "Due_Date": "到期日", "Status": "状态", "Buy_Price": "进价",
            "Buying_Price": "进价", "Sell_Price": "售价",
            "Selling_Price": "售价", "Stock": "库存", "Old_Stock": "原库存",
            "New_Stock": "新增库存", "Current_Stock": "当前库存",
            "Capital_Value": "库存本金", "Expected_Profit": "预计利润",
            "Action": "操作", "Old_Buy": "原进价", "New_Buy": "新进价",
            "Old_Sell": "原售价", "New_Sell": "新售价", "Voucher": "凭证号",
            "Description": "说明", "Amount": "金额", "Qty_Sold": "已售数量",
            "Purchase_Cost": "进货成本", "Total_Sales": "总销售额",
            "Product_Profit": "单品利润", "Units_Sold": "销量",
            "Revenue": "销售额", "Profit": "利润", "Forecast_Date": "预测日期",
            "Transactions": "笔数", "Net_Profit": "净利润"
        }
    },
    "Français (French)": {
        "lang_lbl": "🌐 Langue",
        "theme_lbl": "🎨 Thème",
        "powered": "PROPULSÉ PAR",
        "auto_lock": "Verrouillé automatiquement",
        "new_sell_lbl": "Nouveau prix de vente (laisser vide si inchangé)",
        "capital_lbl": "Capital",
        "audit_title": "🛡️ Historique des changements de prix",
        "unpaid_title": "🚨 3. Clients impayés (0 payé)",
        "dl_unpaid": "📥 Excel (Clients impayés)",
        "chart_key": "Légende : Ventes par produit",
        "chart_x": "Produit",
        "chart_y": "Ventes (TZS)",
        "cols": {
            "Receipt": "Reçu", "Day": "Jour", "Date": "Date", "Time": "Heure",
            "Payment_Time": "Heure de paiement", "Customer": "Client", "Phone": "Téléphone",
            "Item": "Article", "Product": "Produit", "Code": "Code", "Qty": "Qté",
            "Total": "Total", "Paid": "Payé", "Balance": "Solde",
            "Due_Date": "Échéance", "Status": "Statut", "Buy_Price": "Prix d'achat",
            "Buying_Price": "Prix d'achat", "Sell_Price": "Prix de vente",
            "Selling_Price": "Prix de vente", "Stock": "Stock", "Old_Stock": "Ancien stock",
            "New_Stock": "Nouveau stock", "Current_Stock": "Stock actuel",
            "Capital_Value": "Valeur du capital", "Expected_Profit": "Bénéfice prévu",
            "Action": "Action", "Old_Buy": "Ancien achat", "New_Buy": "Nouvel achat",
            "Old_Sell": "Ancienne vente", "New_Sell": "Nouvelle vente", "Voucher": "Bon",
            "Description": "Description", "Amount": "Montant", "Qty_Sold": "Qté vendue",
            "Purchase_Cost": "Coût d'achat", "Total_Sales": "Ventes totales",
            "Product_Profit": "Bénéfice produit", "Units_Sold": "Unités vendues",
            "Revenue": "Revenus", "Profit": "Bénéfice", "Forecast_Date": "Date prévue",
            "Transactions": "Transactions", "Net_Profit": "Bénéfice net"
        }
    }
}
def tafsiri_safu(df):
    
    mapa = UI_EXTRA[st.session_state.lang]["cols"]
    return df.rename(columns={c: mapa.get(c, mapa.get(c.title(), c)) for c in df.columns})

_orig_st_table = st.table
def _st_table_translated(data=None, *args, **kwargs):
    if isinstance(data, pd.DataFrame):
        data = tafsiri_safu(data)
    return _orig_st_table(data, *args, **kwargs)
st.table = _st_table_translated

def onyesha_lugha_na_theme(prefix="top"):
    col_l, col_t = st.columns(2)
    with col_l:
        sel_lang = st.selectbox(
            "🌐 Language / Lugha",
            list(LANG.keys()),
            index=list(LANG.keys()).index(st.session_state.lang),
            key=f"{prefix}_lang_box"
        )
        if sel_lang != st.session_state.lang:
            st.session_state.lang = sel_lang
            st.rerun()
    with col_t:
        sel_theme = st.selectbox(
            "🎨 Theme / Mandhari",
            range(len(T["themes"])),
            index=st.session_state.theme_idx,
            format_func=lambda i: T["themes"][i],
            key=f"{prefix}_theme_box"
        )
        if sel_theme != st.session_state.theme_idx:
            st.session_state.theme_idx = sel_theme
            st.rerun()

if st.session_state.user_id is not None:
    onyesha_lugha_na_theme("logged")

T = LANG[st.session_state.lang]

if st.session_state.user_id is None:
    onyesha_lugha_na_theme("auth")
    st.divider()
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
                    st.session_state.active_menu = None
                    st.session_state.show_tour = True
                    st.session_state.tour_step = 0
                    st.session_state.mob_view = "page"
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

    with st.sidebar:
        st.caption(f"🕒 {muda_kamili}")
        st.markdown(f"**📌 {T['menu_suf']}**")
        for i, m_label in enumerate(T["menus"]):
            is_menu_active = (
                not st.session_state.show_help
                and not st.session_state.show_tour
                and st.session_state.active_menu == i
            )
            btn_type = "primary" if is_menu_active else "secondary"
            if st.button(m_label, key=f"nav_btn_{i}", use_container_width=True, type=btn_type):
                st.session_state.active_menu = i
                st.session_state.show_help = False
                st.session_state.show_tour = False
                st.session_state.mob_view = "page"
                st.rerun()

        st.divider()
        help_type = "primary" if st.session_state.show_help else "secondary"
        if st.button(T["help_btn"], key="nav_help_btn", use_container_width=True, type=help_type):
            st.session_state.show_help = True
            st.session_state.show_tour = False
            st.session_state.mob_view = "page"
            st.rerun()

        tour_type = "primary" if st.session_state.show_tour else "secondary"
        if st.button(T["tour_btn"], key="nav_tour_btn", use_container_width=True, type=tour_type):
            st.session_state.show_tour = True
            st.session_state.show_help = False
            st.session_state.tour_step = 0
            st.session_state.mob_view = "page"
            st.rerun()

        logout_type = "primary" if st.session_state.get("logout_active") else "secondary"
        if st.button(T["logout"], key="nav_logout_btn", use_container_width=True, type=logout_type):
            st.session_state.logout_active = True
            st.session_state.user_id = None
            st.session_state.jina_duka = ""
            st.session_state.username = ""
            st.session_state.auth_page = None
            st.session_state.active_menu = None
            st.session_state.show_help = False
            st.session_state.show_tour = False
            st.session_state.logout_active = False
            st.session_state.mob_view = "nav"
            st.rerun()
        

            st.write("")
            onyesha_powered_by()

    st.markdown('<div class="mob-back-wrap">', unsafe_allow_html=True)
    if st.button(f"⬅️ {T['menu_suf']}", key="mob_back_nav_btn", use_container_width=True):
        st.session_state.mob_view = "nav"
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    paleti_duka = ["#FF3B30", "#F59E0B", "#10B981", "#06B6D4", "#3B82F6", "#EC4899", "#8B5CF6", "#EAB308"]
    duka_herufi = "".join(
        f'<span class="shop-rainbow-char" style="color:{paleti_duka[idx % len(paleti_duka)]}; animation-delay:{(idx % 8) * 0.20:.2f}s;">{"&nbsp;" if ch == " " else ch}</span>'
        for idx, ch in enumerate(f"🏪 {st.session_state.jina_duka.upper()}   •   ")
    )
    st.markdown(f"""
    <div class="shop-theme-banner">
        <div class="shop-marquee-track">{duka_herufi * 8}</div>
    </div>
    """, unsafe_allow_html=True)


    if st.session_state.show_tour:
        steps = T["tour_steps"]
        curr = st.session_state.tour_step
        st.markdown(f"""
        <div style="background:#0F172A; border:2.5px solid #FFD700; border-radius:12px; padding:16px; margin-bottom:12px;">
            <div style="color:#FFFFFF; -webkit-text-fill-color:#FFFFFF; font-size:18px; font-weight:900; margin-bottom:8px;">
                {T['tour_title']}
            </div>
            <div style="color:#38BDF8; -webkit-text-fill-color:#38BDF8; font-size:16px; font-weight:900; margin-bottom:8px;">
                {steps[curr][0]}
            </div>
            <div style="color:#FFD700; -webkit-text-fill-color:#FFD700; font-size:16px; font-weight:800; line-height:1.6;">
                {steps[curr][1]}
            </div>
        </div>
        """, unsafe_allow_html=True)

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
                    if st.session_state.active_menu is None:
                        st.session_state.mob_view = "nav"
                    st.rerun()
        with tc3:
            if st.button(T["tour_skip"], use_container_width=True):
                st.session_state.show_tour = False
                if st.session_state.active_menu is None:
                    st.session_state.mob_view = "nav"
                st.rerun()
        st.divider()

    if st.session_state.show_help:
        st.header(T["help_title"])
        st.write(T["help_intro"])
        for title_h, desc_h in T["help_items"]:
            st.markdown(f"""
            <div style="background:#0F172A; border:2px solid #3B82F6; border-radius:10px; margin-bottom:12px; overflow:hidden;">
                <div style="background:#1E3A8A; color:#FFD700; -webkit-text-fill-color:#FFD700; padding:10px 14px; font-size:16px; font-weight:900; border-bottom:1.5px solid #FFD700;">
                    {title_h}
                </div>
                <div style="background:#0F172A; color:#FFFFFF; -webkit-text-fill-color:#FFFFFF; padding:12px 14px; font-size:15.5px; font-weight:600; line-height:1.6;">
                    {desc_h}
                </div>
            </div>
            """, unsafe_allow_html=True)
        

    elif st.session_state.active_menu is not None:
        menu_idx = st.session_state.active_menu
        conn = get_conn()
        try:
            cur = conn.cursor()

                        # --- MENU 1: INSTANT CALCULATOR + BLANK RESET AFTER SAVE ---
            if menu_idx == 0:
                st.header(T["menus"][0])

                if st.session_state.get("last_sale_data"):
                    lsd = st.session_state.last_sale_data
                    st.success(lsd["msg"])
                    st.table(lsd["tbl"])
                    st.text_area("📲 SMS:", lsd["sms"], height=80)
                    wa_link = tengeneza_link_whatsapp(lsd["simu"], lsd["sms"])
                    if wa_link:
                        st.link_button(f"📲 WhatsApp -> {lsd['mteja']}", wa_link)
                    st.download_button(T["dl_pdf"], data=lsd["pdf"], file_name=f"{lsd['risiti']}.pdf", mime="application/pdf")
                    st.session_state.last_sale_data = None
                    st.divider()

                df_stock = pata_stock_haraka(uid)
                if df_stock.empty:
                    st.info(T["no_stock"])
                else:
                    fid = st.session_state.sale_form_id
                    options_list = ["-- " + T["sel_prod"] + " --"] + (df_stock["kodi"] + " - " + df_stock["jina"]).tolist()
                    chaguo = st.selectbox(T["sel_prod"], options_list, key=f"sel_prod_{fid}")

                    if chaguo != options_list[0]:
                        kodi_sel = chaguo.split(" - ")[0]
                        row = df_stock[df_stock["kodi"] == kodi_sel].iloc[0]
                        bei_nunua_unit = float(row["bei_kununua"])
                        bei_uza_unit = float(row["bei_kuuzia"])

                        # KIKOKOTOO CHA PAPO HAPO (ZERO-LAG INSTANT CALCULATION)
                        idadi = st.number_input(T["qty"], min_value=1, max_value=int(row["idadi_stock"]), step=1, key=f"qty_calc_{fid}")
                        jumla = hesabuJumlaBei(bei_uza_unit, int(idadi))
                        faida = hesabuFaida(bei_uza_unit, bei_nunua_unit, int(idadi))

                        calc_df = pd.DataFrame([{
                            T["avail"]: f"{int(row['idadi_stock']):,}",
                            T["price"]: f"{bei_uza_unit:,.0f}",
                            T["qty"]: f"{int(idadi):,}",
                            T["total"]: f"{jumla:,.0f}",
                            T["td_prof"]: f"{faida:,.0f}"
                        }])
                        st.table(calc_df)
                        st.success(f"💰 {T['total']} ({int(idadi):,} x {bei_uza_unit:,.0f}): **{jumla:,.0f} TZS**")

                        st.info(f"📅 **{siku_leo}, {tarehe_leo}** | 🕒 **{muda_kamili.split('|')[-1].strip()}** (Auto-Locked)")

                        with st.form(f"form_mauzo_{fid}", clear_on_submit=True):
                            mteja = st.text_input(T["cust"])
                            simu = st.text_input(T["phone"])
                            aina = st.radio(T["pay_type"], [T["full_pay"], T["part_pay"]])
                            lipwa_txt = st.text_input(T["amt_paid"])
                            tarehe_deni_in = st.date_input(
                                T["due_dt"],
                                value=datetime.now(timezone(timedelta(hours=3))).date() + timedelta(days=7)
                            )
                            submitted_sale = st.form_submit_button(T["btn_sale"], use_container_width=True)

                        if submitted_sale:
                            siku_sasa, tarehe_sasa, muda_sasa = pata_wakati_tz()

                            if aina == T["full_pay"]:
                                lipwa = jumla
                                tarehe_deni = "None"
                            else:
                                lipwa = soma_kiasi(lipwa_txt)
                                tarehe_deni = tarehe_deni_in.strftime("%d/%m/%Y")

                            if lipwa > jumla:
                                st.error(T["overpay"])
                            else:
                                jina_mteja_safi = mteja.strip() if mteja.strip() else "Customer"
                                deni = hesabuDeni(jumla, lipwa)
                                hali = "PAID" if deni == 0 else ("PARTIAL PAID" if lipwa > 0 else "UNPAID")
                                risiti = f"INV-{uid}-{datetime.now(timezone(timedelta(hours=3))).strftime('%y%m%d%H%M%S')}"
                                cur.execute(
                                    "INSERT INTO miamala (user_id, risiti, siku, tarehe, muda, jina_mteja, simu_mteja, jina_bidhaa, idadi, jumla_bei, faida_halisi, kiasi_kilicholipwa, deni_lililobaki, hali_ya_mteja, tarehe_kulipa_deni) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                                    (uid, risiti, siku_sasa, tarehe_sasa, muda_sasa, jina_mteja_safi, simu, row["jina"], idadi, jumla, faida, lipwa, deni, hali, tarehe_deni)
                                )
                                cur.execute(
                                    "UPDATE stock SET idadi_stock = idadi_stock - %s WHERE user_id = %s AND kodi = %s",
                                    (idadi, uid, kodi_sel)
                                )
                                conn.commit()
                                st.cache_data.clear()
                                sale_tbl = pd.DataFrame([{
                                    "Receipt": risiti, "Day": siku_sasa, "Date": tarehe_sasa,
                                    "Customer": jina_mteja_safi, "Product": row["jina"],
                                    "Qty": f"{int(idadi):,}", "Total": f"{jumla:,.0f}",
                                    "Paid": f"{lipwa:,.0f}", "Balance": f"{deni:,.0f}",
                                    "Due_Date": tarehe_deni, "Status": hali
                                }])
                                st.session_state.last_sale_data = {
                                    "msg": f"✅ {T['sale_ok']} | {risiti} | {hali} | {muda_sasa}",
                                    "tbl": sale_tbl,
                                    "sms": f"{jina_mteja_safi}: {lipwa:,.0f} ({row['jina']}) - {st.session_state.jina_duka} ({muda_sasa}). {hali}. {T['rem_debt']}: {deni:,.0f} ({T['due_dt']}: {tarehe_deni})",
                                    "simu": simu, "mteja": jina_mteja_safi,
                                    "pdf": tengeneza_risiti_pdf(st.session_state.jina_duka, risiti, muda_sasa, jina_mteja_safi, simu, row["jina"], idadi, jumla, lipwa, deni, hali),
                                    "risiti": risiti
                                }
                                st.session_state.sale_form_id += 1
                                st.rerun()



            # --- MENU 2: ADD / RESTOCK + PRICE CHANGE AUDIT LOG ---
            elif menu_idx == 1:
                st.header(T["menus"][1])
                if st.session_state.flash_msg:
                    st.success(st.session_state.flash_msg)
                    if st.session_state.flash_df is not None:
                        st.table(st.session_state.flash_df)
                    st.session_state.flash_msg = None
                    st.session_state.flash_df = None

                aina_stock = st.radio(T["stk_act"], [T["new_p"], T["restk"]])
                if aina_stock == T["new_p"]:
                    with st.form("form_bidhaa_mpya", clear_on_submit=True):
                        jina = st.text_input(T["p_name"])
                        nunua_txt = st.text_input(T["buy_p"])
                        uza_txt = st.text_input(T["sell_p"])
                        idadi = st.number_input(T["init_q"], min_value=1, step=1)
                        save_new = st.form_submit_button(T["save_p"], use_container_width=True)

                    if save_new:
                        nunua = soma_kiasi(nunua_txt)
                        uza = soma_kiasi(uza_txt)
                        if not jina.strip() or uza <= 0:
                            st.warning(T["fill_all"])
                        else:
                            cur.execute("SELECT COALESCE(MAX(id), 0) FROM stock")
                            kodi = f"PRD-{uid}-{101 + cur.fetchone()[0]}"
                            cur.execute(
                                "INSERT INTO stock (user_id, kodi, jina, bei_kununua, bei_kuuzia, idadi_stock, opening_stock, added_stock) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                                (uid, kodi, jina.strip(), nunua, uza, idadi, 0, idadi)
                            )
                            cur.execute(
                                "INSERT INTO historia_bei (user_id, kodi, jina_bidhaa, aina_tukio, bei_kununua_zamani, bei_kununua_mpya, bei_kuuzia_zamani, bei_kuuzia_mpya, tarehe, muda) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                                (uid, kodi, jina.strip(), "INITIAL PRICE", nunua, nunua, uza, uza, tarehe_leo, muda_kamili)
                            )
                            conn.commit()
                            df_s_now = weka_mkato_df(
                                soma_jedwali(cur, "SELECT kodi AS Code, jina AS Product, bei_kununua AS Buy_Price, bei_kuuzia AS Sell_Price, idadi_stock AS Stock FROM stock WHERE user_id = %s ORDER BY id DESC", (uid,)),
                                ["buy_price", "sell_price", "stock"]
                            )
                            st.session_state.flash_msg = f"✅ {jina.strip()} ({kodi}) | Capital: {nunua * idadi:,.0f}"
                            st.session_state.flash_df = df_s_now
                            st.rerun()
                else:
                    df_old = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s ORDER BY id", (uid,))
                    if df_old.empty:
                        st.info(T["no_stock"])
                    else:
                        chaguo_old = st.selectbox(T["sel_prod"], df_old["kodi"] + " - " + df_old["jina"])
                        kodi_old = chaguo_old.split(" - ")[0]
                        r_old = df_old[df_old["kodi"] == kodi_old].iloc[0]
                        stock_zamani = int(r_old["idadi_stock"])
                        bei_nunua_zamani = float(r_old["bei_kununua"])
                        bei_uza_zamani = float(r_old["bei_kuuzia"])
                        st.info(f"{T['avail']}: **{stock_zamani:,}** | {T['buy_p']}: **{bei_nunua_zamani:,.0f}** | {T['sell_p']}: **{bei_uza_zamani:,.0f}**")

                        with st.form("form_restock_mpya", clear_on_submit=True):
                            mzigo_mpya = st.number_input(T["add_q"], min_value=0, step=1)
                            bei_mpya_txt = st.text_input(T["new_buy"], placeholder=f"{bei_nunua_zamani:,.0f}")
                            bei_uza_mpya_txt = st.text_input(f"New {T['sell_p']} (leave blank if unchanged)", placeholder=f"{bei_uza_zamani:,.0f}")
                            save_rstk = st.form_submit_button(T["save_rstk"], use_container_width=True)

                        if save_rstk:
                            bei_nunua_mpya = soma_kiasi(bei_mpya_txt) if bei_mpya_txt.strip() else bei_nunua_zamani
                            bei_uza_mpya = soma_kiasi(bei_uza_mpya_txt) if bei_uza_mpya_txt.strip() else bei_uza_zamani
                            cur.execute(
                                "UPDATE stock SET opening_stock = %s, added_stock = %s, idadi_stock = idadi_stock + %s, bei_kununua = %s, bei_kuuzia = %s WHERE user_id = %s AND kodi = %s",
                                (stock_zamani, mzigo_mpya, mzigo_mpya, bei_nunua_mpya, bei_uza_mpya, uid, kodi_old)
                            )
                            tukio = "PRICE CHANGED" if (bei_nunua_mpya != bei_nunua_zamani or bei_uza_mpya != bei_uza_zamani) else "RESTOCK (SAME PRICE)"
                            cur.execute(
                                "INSERT INTO historia_bei (user_id, kodi, jina_bidhaa, aina_tukio, bei_kununua_zamani, bei_kununua_mpya, bei_kuuzia_zamani, bei_kuuzia_mpya, tarehe, muda) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                                (uid, kodi_old, r_old["jina"], tukio, bei_nunua_zamani, bei_nunua_mpya, bei_uza_zamani, bei_uza_mpya, tarehe_leo, muda_kamili)
                            )
                            conn.commit()
                            df_s_now = weka_mkato_df(
                                soma_jedwali(cur, "SELECT kodi AS Code, jina AS Product, bei_kununua AS Buy_Price, bei_kuuzia AS Sell_Price, idadi_stock AS Stock FROM stock WHERE user_id = %s ORDER BY id DESC", (uid,)),
                                ["buy_price", "sell_price", "stock"]
                            )
                            st.session_state.flash_msg = f"✅ {r_old['jina']}: {stock_zamani:,} + {mzigo_mpya:,} = {stock_zamani + mzigo_mpya:,}"
                            st.session_state.flash_df = df_s_now
                            st.rerun()

                st.divider()
                st.subheader("🛡️ Price Change History & Audit Table")
                df_hist = soma_jedwali(
                    cur,
                    "SELECT tarehe AS Date, muda AS Time, kodi AS Code, jina_bidhaa AS Product, aina_tukio AS Action, bei_kununua_zamani AS Old_Buy, bei_kununua_mpya AS New_Buy, bei_kuuzia_zamani AS Old_Sell, bei_kuuzia_mpya AS New_Sell FROM historia_bei WHERE user_id = %s ORDER BY id DESC",
                    (uid,)
                )
                if not df_hist.empty:
                    df_hist_fmt = weka_mkato_df(df_hist, ["old_buy", "new_buy", "old_sell", "new_sell"])
                    st.table(df_hist_fmt)
                    st.download_button(T["dl_xl"], data=badili_kuwa_excel(df_hist_fmt), file_name="Price_Change_Audit.xlsx", key="dl_price_hist")
            # --- MENU 3: STOCK & CAPITAL VALUATION (TABLE WITH MKATO) ---
            elif menu_idx == 2:
                st.header(T["menus"][2])
                df = soma_jedwali(
                    cur,
                    "SELECT kodi AS Code, jina AS Product, bei_kununua AS Buying_Price, bei_kuuzia AS Selling_Price, COALESCE(opening_stock, 0) AS Old_Stock, COALESCE(added_stock, 0) AS New_Stock, idadi_stock AS Current_Stock FROM stock WHERE user_id = %s ORDER BY id",
                    (uid,)
                )
                if df.empty:
                    st.info(T["no_stock"])
                else:
                    df["Capital_Value"] = df["buying_price"].astype(float) * df["current_stock"].astype(int)
                    df["Expected_Profit"] = (df["selling_price"].astype(float) - df["buying_price"].astype(float)) * df["current_stock"].astype(int)
                    summary_df = pd.DataFrame([{
                        T["cur_stk"]: f"{df['Capital_Value'].sum():,.0f}",
                        T["td_prof"]: f"{df['Expected_Profit'].sum():,.0f}"
                    }])
                    st.table(summary_df)
                    df_fmt = weka_mkato_df(df, ["buying_price", "selling_price", "old_stock", "new_stock", "current_stock", "Capital_Value", "Expected_Profit"])
                    st.table(df_fmt)
                    st.download_button(T["dl_xl"], data=badili_kuwa_excel(df_fmt), file_name="Stock_Capital_Report.xlsx")

            # --- MENU 4: CUSTOMERS, DEBTS & PAYMENT LOGS (3 INDEPENDENT TABLES) ---
            elif menu_idx == 3:
                st.header(T["menus"][3])
                df = soma_jedwali(
                    cur,
                    "SELECT risiti AS Receipt, siku AS Day, tarehe AS Date, COALESCE(muda, tarehe) AS Payment_Time, jina_mteja AS Customer, simu_mteja AS Phone, jina_bidhaa AS Item, idadi AS Qty, jumla_bei AS Total, kiasi_kilicholipwa AS Paid, deni_lililobaki AS Balance, tarehe_kulipa_deni AS Due_Date, hali_ya_mteja AS Status FROM miamala WHERE user_id = %s ORDER BY id DESC",
                    (uid,)
                )
                if df.empty:
                    st.info(T["no_debt"])
                else:
                    df["total_num"] = df["total"].astype(float)
                    df["paid_num"] = df["paid"].astype(float)
                    df["bal_num"] = df["balance"].astype(float)

                    st.subheader(f"✅ 1. {T['full_pay']} (PAID)")
                    df_full = df[df["bal_num"] == 0].drop(columns=["total_num", "paid_num", "bal_num"])
                    if df_full.empty:
                        st.info("—")
                    else:
                        df_full_fmt = weka_mkato_df(df_full, ["qty", "total", "paid", "balance"])
                        st.table(df_full_fmt)
                        st.download_button(f"📥 Excel ({T['full_pay']})", data=badili_kuwa_excel(df_full_fmt), file_name="Full_Paid_Customers.xlsx", key="dl_m4_full")

                    st.divider()

                    st.subheader(f"⏳ 2. {T['part_pay']} (PARTIAL PAID)")
                    df_part = df[(df["bal_num"] > 0) & (df["paid_num"] > 0)].drop(columns=["total_num", "paid_num", "bal_num"])
                    if df_part.empty:
                        st.info("—")
                    else:
                        df_part_fmt = weka_mkato_df(df_part, ["qty", "total", "paid", "balance"])
                        st.table(df_part_fmt)
                        st.download_button(f"📥 Excel ({T['part_pay']})", data=badili_kuwa_excel(df_part_fmt), file_name="Partial_Paid_Customers.xlsx", key="dl_m4_part")

                    st.divider()

                    st.subheader("🚨 3. Unpaid Customers (UNPAID - 0 Paid)")
                    df_unpaid = df[(df["bal_num"] > 0) & (df["paid_num"] == 0)].drop(columns=["total_num", "paid_num", "bal_num"])
                    if df_unpaid.empty:
                        st.info("—")
                    else:
                        df_unpaid_fmt = weka_mkato_df(df_unpaid, ["qty", "total", "paid", "balance"])
                        st.table(df_unpaid_fmt)
                        st.download_button("📥 Excel (Unpaid Customers)", data=badili_kuwa_excel(df_unpaid_fmt), file_name="Unpaid_Customers.xlsx", key="dl_m4_unpaid")
            # --- MENU 5: PAY DEBT & SEND SMS (TABLE WITH MKATO) ---
            elif menu_idx == 4:
                st.header(T["menus"][4])
                df_w = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0 ORDER BY id DESC", (uid,))
                if df_w.empty:
                    st.info(T["no_debt"])
                else:
                    df_w_tbl = weka_mkato_df(
                        df_w[["risiti", "siku", "tarehe", "jina_mteja", "simu_mteja", "jina_bidhaa", "jumla_bei", "kiasi_kilicholipwa", "deni_lililobaki", "tarehe_kulipa_deni"]],
                        ["jumla_bei", "kiasi_kilicholipwa", "deni_lililobaki"]
                    )
                    st.table(df_w_tbl)
                    chaguo = st.selectbox(T["sel_rec"], df_w["risiti"] + " - " + df_w["jina_mteja"])
                    r_sel = chaguo.split(" - ")[0]
                    row = df_w[df_w["risiti"] == r_sel].iloc[0]
                    deni_sasa = float(row["deni_lililobaki"])
                    st.info(f"{T['cust']}: **{row['jina_mteja']}** ({row['simu_mteja']}) | {T['rem_debt']}: **{deni_sasa:,.0f}**")

                    with st.form("form_lipa_deni", clear_on_submit=True):
                        lipa_sasa_txt = st.text_input(T["amt_paid"], placeholder=f"{deni_sasa:,.0f}")
                        btn_lipa = st.form_submit_button(T["pay_debt"], use_container_width=True)

                    if btn_lipa:
                        lipa_sasa = soma_kiasi(lipa_sasa_txt)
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
                            sms_confirm = f"{row['jina_mteja']}: {lipa_sasa:,.0f} ({r_sel}) - {st.session_state.jina_duka} ({muda_kamili}). {hali_mpya}. {T['rem_debt']}: {deni_jipya:,.0f}"
                            st.session_state.last_debt_sms = {
                                "msg": f"✅ {lipa_sasa:,.0f} | **{hali_mpya}** | **{muda_kamili}**",
                                "sms": sms_confirm,
                                "simu": row["simu_mteja"],
                                "mteja": row["jina_mteja"]
                            }
                            st.rerun()

                if st.session_state.get("last_debt_sms"):
                    lds = st.session_state.last_debt_sms
                    st.success(lds["msg"])
                    st.text_area("📲 SMS:", lds["sms"], height=90)
                    wa_link = tengeneza_link_whatsapp(lds["simu"], lds["sms"])
                    if wa_link:
                        st.link_button(f"📲 WhatsApp -> {lds['mteja']}", wa_link)
                    st.session_state.last_debt_sms = None

            # --- MENU 6: SMS REMINDERS (TABLE WITH MKATO + WHATSAPP) ---
            elif menu_idx == 5:
                st.header(T["menus"][5])
                df_w = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0 ORDER BY id DESC", (uid,))
                if df_w.empty:
                    st.info(T["no_debt"])
                else:
                    df_w_rem = weka_mkato_df(
                        df_w[["risiti", "siku", "tarehe", "jina_mteja", "simu_mteja", "jina_bidhaa", "deni_lililobaki", "tarehe_kulipa_deni"]],
                        ["deni_lililobaki"]
                    )
                    st.table(df_w_rem)
                    st.divider()
                    for _, r in df_w.iterrows():
                        msg = f"{r['jina_mteja']}: {T['rem_debt']} {float(r['deni_lililobaki']):,.0f} ({r['risiti']}) - {r['tarehe_kulipa_deni']} ({st.session_state.jina_duka})"
                        st.text_area(f"{r['jina_mteja']} ({r['simu_mteja']}) - {r['tarehe']}", msg, height=75)
                        wa_link = tengeneza_link_whatsapp(r["simu_mteja"], msg)
                        if wa_link:
                            st.link_button(f"📲 WhatsApp -> {r['jina_mteja']}", wa_link)
            # --- MENU 7: DAILY EXPENSES (AUTO-CLEAR FORM + TABLE WITH MKATO) ---
            elif menu_idx == 6:
                st.header(T["menus"][6])
                if st.session_state.flash_msg:
                    st.success(st.session_state.flash_msg)
                    st.session_state.flash_msg = None

                with st.form("form_matumizi_mpya", clear_on_submit=True):
                    maelezo = st.text_input(T["exp_desc"])
                    kiasi_txt = st.text_input(T["exp_amt"])
                    save_exp = st.form_submit_button(T["save_exp"], use_container_width=True)

                if save_exp:
                    kiasi = soma_kiasi(kiasi_txt)
                    if not maelezo.strip() or kiasi <= 0:
                        st.warning(T["fill_all"])
                    else:
                        vocha = f"EXP-{random.randint(100, 999)}"
                        cur.execute(
                            "INSERT INTO matumizi (user_id, vocha, siku, tarehe, muda, maelezo, kiasi) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                            (uid, vocha, siku_leo, tarehe_leo, muda_kamili, maelezo.strip(), kiasi)
                        )
                        conn.commit()
                        st.session_state.flash_msg = f"✅ {maelezo.strip()}: {kiasi:,.0f} ({muda_kamili})"
                        st.rerun()

                st.subheader(T["rec_exp"])
                df_exp = soma_jedwali(
                    cur,
                    "SELECT vocha AS Voucher, siku AS Day, tarehe AS Date, COALESCE(muda, tarehe) AS Time, maelezo AS Description, kiasi AS Amount FROM matumizi WHERE user_id = %s ORDER BY id DESC",
                    (uid,)
                )
                if not df_exp.empty:
                    df_exp_fmt = weka_mkato_df(df_exp, ["amount"])
                    st.table(df_exp_fmt)
                    st.download_button(T["dl_xl"], data=badili_kuwa_excel(df_exp_fmt), file_name="Daily_Expenses.xlsx")
            # --- MENU 8: CAPITAL, DAILY PROFIT & PRODUCT COST REPORT (WITH DAY + DATE + MKATO) ---
            elif menu_idx == 7:
                st.header(T["menus"][7])
                df_m = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s ORDER BY id DESC", (uid,))
                df_e = soma_jedwali(cur, "SELECT * FROM matumizi WHERE user_id = %s ORDER BY id DESC", (uid,))
                df_s = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s", (uid,))

                mtaji_stock_sasa = float((df_s["bei_kununua"].astype(float) * df_s["idadi_stock"].astype(int)).sum()) if not df_s.empty else 0.0
                gharama_bidhaa_zilizouzwa = float((df_m["jumla_bei"].astype(float) - df_m["faida_halisi"].astype(float)).sum()) if not df_m.empty else 0.0
                mtaji_wote_uliowekwa = mtaji_stock_sasa + gharama_bidhaa_zilizouzwa

                st.subheader(T["cap_ov"])
                cap_table = pd.DataFrame([{
                    "Day": siku_leo,
                    "Date": tarehe_leo,
                    T["tot_cap"]: f"{mtaji_wote_uliowekwa:,.0f}",
                    T["cur_stk"]: f"{mtaji_stock_sasa:,.0f}",
                    T["cogs"]: f"{gharama_bidhaa_zilizouzwa:,.0f}"
                }])
                st.table(cap_table)

                tarehe_zote = sorted(
                    list(set((df_m["tarehe"].tolist() if not df_m.empty else []) + (df_e["tarehe"].tolist() if not df_e.empty else []))),
                    reverse=True
                )
                if tarehe_zote:
                    rows_daily = []
                    for t_day in tarehe_zote:
                        m_day = df_m[df_m["tarehe"] == t_day] if not df_m.empty else pd.DataFrame()
                        e_day = df_e[df_e["tarehe"] == t_day] if not df_e.empty else pd.DataFrame()
                        siku_husika = m_day["siku"].iloc[0] if (not m_day.empty and "siku" in m_day.columns) else (e_day["siku"].iloc[0] if (not e_day.empty and "siku" in e_day.columns) else siku_leo)
                        s_val = float(m_day["jumla_bei"].astype(float).sum()) if not m_day.empty else 0.0
                        c_val = float((m_day["jumla_bei"].astype(float) - m_day["faida_halisi"].astype(float)).sum()) if not m_day.empty else 0.0
                        e_val = float(e_day["kiasi"].astype(float).sum()) if not e_day.empty else 0.0
                        p_val = hesabuFaidaKuu(float(m_day["faida_halisi"].astype(float).sum()) if not m_day.empty else 0.0, e_val)
                        rows_daily.append({
                            "Day": siku_husika,
                            "Date": t_day,
                            T["td_sales"]: f"{s_val:,.0f}",
                            T["td_cogs"]: f"{c_val:,.0f}",
                            T["td_exp"]: f"{e_val:,.0f}",
                            T["td_prof"]: f"{p_val:,.0f}"
                        })
                    df_daily_summary = pd.DataFrame(rows_daily)
                    st.table(df_daily_summary)
                    st.download_button(T["dl_xl"], data=badili_kuwa_excel(df_daily_summary), file_name="Daily_Financial_Summary.xlsx", key="dl_m8_sum")

                st.divider()
                st.subheader(T["d_prod"])
                if not df_m.empty:
                    df_m["idadi"] = df_m["idadi"].astype(int)
                    df_m["jumla_bei"] = df_m["jumla_bei"].astype(float)
                    df_m["faida_halisi"] = df_m["faida_halisi"].astype(float)
                    df_m["Product_Cost"] = df_m["jumla_bei"] - df_m["faida_halisi"]
                    if "siku" not in df_m.columns:
                        df_m["siku"] = siku_leo

                    prod_daily = df_m.groupby(["siku", "tarehe", "jina_bidhaa"], as_index=False).agg(
                        Qty_Sold=("idadi", "sum"),
                        Purchase_Cost=("Product_Cost", "sum"),
                        Total_Sales=("jumla_bei", "sum"),
                        Product_Profit=("faida_halisi", "sum")
                    ).rename(columns={"siku": "Day", "tarehe": "Date", "jina_bidhaa": "Product"})
                    prod_daily_fmt = weka_mkato_df(prod_daily, ["Qty_Sold", "Purchase_Cost", "Total_Sales", "Product_Profit"])
                    st.table(prod_daily_fmt)
                    st.download_button(T["dl_xl"], data=badili_kuwa_excel(prod_daily_fmt), file_name="Product_Daily_Profit.xlsx", key="dl_m8_prod")

            
            # --- MENU 9: AI MARKET PREDICTION (HISTOGRAM ONLY, BLACK BG, GOLD TEXT, PURE LANGUAGE) ---
            elif menu_idx == 8:
                st.header(T["menus"][8])
                ux = UI_EXTRA[st.session_state.lang]
                cols_m = ux["cols"]
                df_m = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s ORDER BY id ASC", (uid,))
                if df_m.empty:
                    st.info(T["no_stock"])
                else:
                    import altair as alt
                    df_m["idadi"] = df_m["idadi"].astype(int)
                    df_m["jumla_bei"] = df_m["jumla_bei"].astype(float)
                    df_m["faida_halisi"] = df_m["faida_halisi"].astype(float)

                    paleti_bar = [
                        "#FF3B30", "#10B981", "#3B82F6", "#EC4899", "#06B6D4",
                        "#8B5CF6", "#F97316", "#84CC16", "#14B8A6", "#E11D48",
                        "#6366F1", "#22D3EE", "#A855F7", "#FB7185", "#4ADE80",
                        "#F43F5E", "#38BDF8", "#C084FC", "#FACC15", "#FB923C"
                    ]

                    st.subheader(T["top_p"])
                    top_df = df_m.groupby("jina_bidhaa", as_index=False).agg(
                        Units_Sold=("idadi", "sum"),
                        Revenue=("jumla_bei", "sum"),
                        Profit=("faida_halisi", "sum")
                    ).sort_values(by="Revenue", ascending=False).rename(columns={"jina_bidhaa": "Product"})

                    top_df["Key_Label"] = top_df.apply(
                        lambda r: f"{r['Product']} — {r['Revenue']:,.0f} TZS ({int(r['Units_Sold']):,})",
                        axis=1
                    )
                    domain_keys = top_df["Key_Label"].tolist()
                    range_colors = [paleti_bar[i % len(paleti_bar)] for i in range(len(domain_keys))]

                    hist_prod = (
                        alt.Chart(top_df)
                        .mark_bar(stroke="#FFD700", strokeWidth=1)
                        .encode(
                            x=alt.X("Product:N", sort=top_df["Product"].tolist(), title=ux["chart_x"], scale=alt.Scale(paddingInner=0.0, paddingOuter=0.05)),
                            y=alt.Y("Revenue:Q", title=ux["chart_y"]),
                            color=alt.Color(
                                "Key_Label:N",
                                scale=alt.Scale(domain=domain_keys, range=range_colors),
                                legend=alt.Legend(
                                    title=ux["chart_key"],
                                    orient="bottom",
                                    columns=2,
                                    labelLimit=320,
                                    labelColor="#FFD700",
                                    titleColor="#FFD700"
                                )
                            ),
                            tooltip=[
                                alt.Tooltip("Product:N", title=cols_m["Product"]),
                                alt.Tooltip("Units_Sold:Q", title=cols_m["Units_Sold"], format=",.0f"),
                                alt.Tooltip("Revenue:Q", title=cols_m["Revenue"], format=",.0f"),
                                alt.Tooltip("Profit:Q", title=cols_m["Profit"], format=",.0f")
                            ]
                        )
                        .properties(height=360, background="#000000")
                        .configure_view(fill="#000000", stroke="#FFD700", strokeWidth=1.5)
                        .configure_axis(labelColor="#FFD700", titleColor="#FFD700", gridColor="#333300", domainColor="#FFD700", tickColor="#FFD700")
                        .configure_legend(fillColor="#000000", labelColor="#FFD700", titleColor="#FFD700")
                    )
                    st.altair_chart(hist_prod, use_container_width=True)
                    top_df_fmt = weka_mkato_df(top_df.drop(columns=["Key_Label"]), ["Units_Sold", "Revenue", "Profit"])
                    st.table(top_df_fmt)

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

                    fcast_table = pd.DataFrame([{
                        "Forecast_Date": tarehe_leo,
                        T["n7"]: f"{utabiri_7:,.0f}",
                        T["n30"]: f"{utabiri_30:,.0f}",
                        T["n30_p"]: f"{faida_30:,.0f}"
                    }])
                    st.table(fcast_table)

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

                    daily_ai_df = df_m.groupby("tarehe", as_index=False).agg(
                        Transactions=("id", "count"),
                        Units_Sold=("idadi", "sum"),
                        Total_Sales=("jumla_bei", "sum"),
                        Net_Profit=("faida_halisi", "sum")
                    ).rename(columns={"tarehe": "Date"})

                    daily_dates = daily_ai_df["Date"].tolist()
                    daily_colors = [paleti_bar[(i + 3) % len(paleti_bar)] for i in range(len(daily_dates))]
                    hist_daily = (
                        alt.Chart(daily_ai_df)
                        .mark_bar(stroke="#FFD700", strokeWidth=1)
                        .encode(
                            x=alt.X("Date:N", sort=daily_dates, title=cols_m["Date"], scale=alt.Scale(paddingInner=0.0, paddingOuter=0.05)),
                            y=alt.Y("Total_Sales:Q", title=cols_m["Total_Sales"]),
                            color=alt.Color(
                                "Date:N",
                                scale=alt.Scale(domain=daily_dates, range=daily_colors),
                                legend=alt.Legend(title=cols_m["Date"], orient="bottom", labelColor="#FFD700", titleColor="#FFD700")
                            ),
                            tooltip=[
                                alt.Tooltip("Date:N", title=cols_m["Date"]),
                                alt.Tooltip("Transactions:Q", title=cols_m["Transactions"], format=",.0f"),
                                alt.Tooltip("Units_Sold:Q", title=cols_m["Units_Sold"], format=",.0f"),
                                alt.Tooltip("Total_Sales:Q", title=cols_m["Total_Sales"], format=",.0f"),
                                alt.Tooltip("Net_Profit:Q", title=cols_m["Net_Profit"], format=",.0f")
                            ]
                        )
                        .properties(height=320, background="#000000")
                        .configure_view(fill="#000000", stroke="#FFD700", strokeWidth=1.5)
                        .configure_axis(labelColor="#FFD700", titleColor="#FFD700", gridColor="#333300", domainColor="#FFD700", tickColor="#FFD700")
                        .configure_legend(fillColor="#000000", labelColor="#FFD700", titleColor="#FFD700")
                    )
                    st.altair_chart(hist_daily, use_container_width=True)
                    daily_ai_fmt = weka_mkato_df(daily_ai_df, ["Transactions", "Units_Sold", "Total_Sales", "Net_Profit"])
                    st.table(daily_ai_fmt)
                    st.download_button(T["dl_xl"], data=badili_kuwa_excel(daily_ai_fmt), file_name="AI_Market_Forecast_Data.xlsx", key="dl_m9")
                        
        finally:
            cur.close()
            conn.close()
            