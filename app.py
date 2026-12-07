import streamlit as st
import psycopg2
import pandas as pd
import io
import os
import random
import hashlib
import smtplib
import urllib.parse
from email.mime.text import MIMEText
from datetime import datetime, timezone, timedelta
from fpdf import FPDF

st.set_page_config(page_title="Jaguar System TZ", page_icon="🐆", layout="wide")

# --- 1. MIPANGILIO YA DATABASE & EMAIL OTP ---
DATABASE_URL = os.environ.get("DATABASE_URL") or st.secrets["DATABASE_URL"]
SENDER_EMAIL = os.environ.get("SENDER_EMAIL") or st.secrets["SENDER_EMAIL"]
SENDER_PASSWORD = os.environ.get("SENDER_PASSWORD") or st.secrets["SENDER_PASSWORD"]

def pata_wakati_tz():
    tz_eat = timezone(timedelta(hours=3))
    sasa = datetime.now(tz_eat)
    siku_wiki = ["Jumatatu", "Jumanne", "Jumatano", "Alhamisi", "Ijumaa", "Jumamosi", "Jumapili"]
    siku = siku_wiki[sasa.weekday()]
    tarehe = sasa.strftime("%d/%m/%Y")
    saa = sasa.strftime("%H:%M:%S")
    return siku, tarehe, f"{siku}, {tarehe} | Saa {saa}"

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

def tengeneza_risiti_pdf(duka, risiti, muda_kamili, mteja, simu, bidhaa, idadi, jumla, lipwa, deni, hali):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, f"{duka.upper()}", ln=True, align="C")
    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 8, f"Receipt No: {risiti} | {muda_kamili}", ln=True, align="C")
    pdf.ln(5)
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, f"Customer: {mteja} ({simu})", ln=True)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(90, 8, "Product", 1)
    pdf.cell(30, 8, "Qty", 1)
    pdf.cell(70, 8, "Total Amount", 1, ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.cell(90, 8, str(bidhaa), 1)
    pdf.cell(30, 8, str(idadi), 1)
    pdf.cell(70, 8, f"{jumla:,.0f}", 1, ln=True)
    pdf.ln(5)
    pdf.cell(0, 8, f"Amount Paid: {lipwa:,.0f} | Remaining Balance: {deni:,.0f}", ln=True)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, f"Payment Status: {hali}", ln=True)
    return bytes(pdf.output(dest="S").encode("latin1"))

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
        return f"https://whatsapp.com{namba}&text={urllib.parse.quote(ujumbe)}"
    return None

def hesabuJumlaBei(beiKuuzia, idadi): return float(beiKuuzia * idadi)
def hesabuFaida(beiKuuzia, beiKununua, idadi): return float((beiKuuzia - beiKununua) * idadi)
def hesabuDeni(jumlaBei, kiasiKilicholipwa):
    d = round(float(jumlaBei) - float(kiasiKilicholipwa), 2)
    return 0.0 if d <= 0 else float(d)
def hesabuFaidaKuu(faidaGhafi, jumlaMatumizi): return float(faidaGhafi - jumlaMatumizi)


if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True

def onyesha_powered_by():
    st.markdown("""
    <style>
        @keyframes wakaZima {
            0%, 100% { opacity: 1; text-shadow: 0 0 8px currentColor; }
            50%      { opacity: 0.35; text-shadow: none; }
        }
        .jgr-let {
            display: inline-block;
            font-size: 13px;
            font-weight: 900;
            letter-spacing: 1px;
            animation: wakaZima 1.6s infinite ease-in-out;
        }
    </style>
    <div style="display:inline-flex; align-items:center; gap:6px; padding:6px 12px; border-radius:10px; background:#000000; border:1px solid #f59e0b; margin-bottom:8px;">
        <span style="font-size:16px;">🐆</span>
        <div>
            <div style="font-size:9px; color:#cbd5e1; font-weight:700; letter-spacing:1px;">POWERED BY</div>
            <div>
                <span class="jgr-let" style="color:#FF3B30; animation-delay:0.0s;">J</span>
                <span class="jgr-let" style="color:#FF9500; animation-delay:0.1s;">A</span>
                <span class="jgr-let" style="color:#FFCC00; animation-delay:0.2s;">G</span>
                <span class="jgr-let" style="color:#34C759; animation-delay:0.3s;">U</span>
                <span class="jgr-let" style="color:#00C7BE; animation-delay:0.4s;">A</span>
                <span class="jgr-let" style="color:#32ADE6; animation-delay:0.5s;">R</span>
                <span style="display:inline-block; width:4px;"></span>
                <span class="jgr-let" style="color:#007AFF; animation-delay:0.6s;">S</span>
                <span class="jgr-let" style="color:#5856D6; animation-delay:0.7s;">Y</span>
                <span class="jgr-let" style="color:#AF52DE; animation-delay:0.8s;">S</span>
                <span class="jgr-let" style="color:#FF2D55; animation-delay:0.9s;">T</span>
                <span class="jgr-let" style="color:#FFD60A; animation-delay:1.0s;">E</span>
                <span class="jgr-let" style="color:#30D158; animation-delay:1.1s;">M</span>
                <span style="display:inline-block; width:4px;"></span>
                <span class="jgr-let" style="color:#38BDF8; animation-delay:1.2s;">T</span>
                <span class="jgr-let" style="color:#F472B6; animation-delay:1.3s;">Z</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

main_bg = "#000000" if st.session_state.dark_mode else "linear-gradient(135deg, #111827 0%, #374151 50%, #9ca3af 100%)"

st.markdown(f"""
<style>
    .stApp {{
        background: {main_bg} !important;
        color: #FFFFFF !important;
    }}
    [data-testid="stHeader"] {{
        background-color: rgba(0, 0, 0, 0) !important;
    }}
    [data-testid="stDecoration"], [data-testid="stToolbar"], .stAppDeployButton, #MainMenu {{
        display: none !important;
        visibility: hidden !important;
    }}
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #0F172A 0%, #0F766E 100%) !important;
        border-right: 2px solid #F59E0B !important;
    }}
    [data-testid="stSidebar"] p, [data-testid="stSidebar"] label, [data-testid="stSidebar"] span, [data-testid="stSidebar"] div {{
        color: #FFFFFF !important;
        font-weight: 500 !important;
    }}
    [data-testid="stSidebar"] button {{
        background: linear-gradient(135deg, #0F172A, #0F766E) !important;
        color: #FFFFFF !important;
        border: 1.5px solid #F59E0B !important;
        border-radius: 8px !important;
    }}
    [data-testid="stMainBlockContainer"] {{
        max-width: 880px !important;
        margin: 0.8rem auto !important;
        background-color: #050505 !important;
        border: 1.5px solid #334155 !important;
        border-radius: 18px !important;
        padding: 1.4rem 1.5rem !important;
        box-shadow: 0 15px 45px rgba(0,0,0,0.95) !important;
        position: relative !important;
        z-index: 2 !important;
    }}
    [data-testid="stMainBlockContainer"] h1, 
    [data-testid="stMainBlockContainer"] h2, 
    [data-testid="stMainBlockContainer"] h3, 
    [data-testid="stMainBlockContainer"] p, 
    [data-testid="stMainBlockContainer"] label,
    [data-testid="stMainBlockContainer"] span {{
        color: #FFFFFF !important;
    }}
    [data-testid="stMainBlockContainer"] input, 
    [data-testid="stMainBlockContainer"] textarea,
    [data-testid="stNumberInput"] input,
    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea {{
        background-color: #000000 !important;
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
        border: 1.5px solid #475569 !important;
        border-radius: 8px !important;
    }}
    [data-testid="stAlert"] {{
        background-color: #000000 !important;
        border: 1.5px solid #FFD700 !important;
        border-radius: 10px !important;
    }}
    [data-testid="stAlert"] p, [data-testid="stAlert"] div, [data-testid="stAlert"] span {{
        color: #FFD700 !important;
        font-weight: 700 !important;
    }}
    [data-testid="stDataFrame"], [data-testid="stTable"] {{
        background-color: #000000 !important;
        color: #FFFFFF !important;
        border: 1px solid #334155 !important;
        border-radius: 10px !important;
    }}
    div[data-baseweb="select"] > div {{
        background-color: #4B5563 !important;
        color: #FFFFFF !important;
        border: 1px solid #9CA3AF !important;
    }}
</style>
""", unsafe_allow_html=True)

LANG = {
    "English": {
        "login_tab": "🔐 Login", "signup_tab": "📝 Sign Up", "reset_tab": "🔑 Forgot Password (OTP)",
        "user": "Username", "pass": "Password", "login_btn": "Sign In",
        "shop_name": "Business / Shop Name", "email": "Email Address",
        "conf_pass": "Confirm Password", "signup_btn": "Create Account",
        "logout": "🚪 Logout", "menu_suf": "MENU:",
        "menus": [
            "1. Make a Sale & PDF Receipt", "2. Add / Restock Product", "3. Stock & Capital Valuation (Old vs New)",
            "4. Customers, Debts & Payment Logs", "5. Pay Customer Debt & Send SMS", "6. Debt Reminder SMS",
            "7. Record Daily Expenses", "8. Capital, Daily Profit & Product Cost Report", "9. AI Market Prediction & Signals"
        ]
    },
    "Kiswahili": {
        "login_tab": "🔐 Ingia", "signup_tab": "📝 Jisajili", "reset_tab": "🔑 Sahau Password (OTP)",
        "user": "Username", "pass": "Password", "login_btn": "Ingia Kwenye Akaunti",
        "shop_name": "Jina la Biashara / Duka", "email": "Barua Pepe (Email)",
        "conf_pass": "Thibitisha Password", "signup_btn": "Fungua Akaunti",
        "logout": "🚪 Toka (Logout)", "menu_suf": "MENU:",
        "menus": [
            "1. Fanya Mauzo & Risiti ya PDF", "2. Ongeza Bidhaa / Stock Mpya", "3. Mtaji & Stock (Ya Zamani vs Mpya)",
            "4. Wateja, Madeni & Muda wa Malipo", "5. Lipa Deni la Mteja & Tuma SMS", "6. SMS za Ukumbusho",
            "7. Rekodi Matumizi ya Kila Siku", "8. Ripoti ya Mtaji, Faida & Gharama za Bidhaa", "9. Utabiri wa Soko & Dalili za Faida"
        ]
    },
    "हिन्दी (Hindi)": {
        "login_tab": "🔐 लॉगिन", "signup_tab": "📝 नया खाता", "reset_tab": "🔑 पासवर्ड रीसेट (OTP)",
        "user": "यूज़रनेम", "pass": "पासवर्ड", "login_btn": "लॉगिन करें",
        "shop_name": "दुकान का नाम", "email": "ईमेल",
        "conf_pass": "पासवर्ड की पुष्टि करें", "signup_btn": "पंजीकृत करें",
        "logout": "🚪 लॉगआउट", "menu_suf": "मेनू:",
        "menus": [
            "1. बिक्री और PDF रसीद", "2. नया स्टॉक जोड़ें", "3. पूंजी और स्टॉक (पुराना बनाम नया)",
            "4. ग्राहक और उधार विवरण", "5. उधार चुकाएं और SMS", "6. उधार SMS",
            "7. दैनिक खर्च दर्ज करें", "8. पूंजी, दैनिक लाभ और उत्पाद लागत रिपोर्ट", "9. AI बाजार भविष्यवाणी"
        ]
    },
    "العربية (Arabic)": {
        "login_tab": "🔐 دخول", "signup_tab": "📝 حساب جديد", "reset_tab": "🔑 استعادة كلمة المرور",
        "user": "اسم المستخدم", "pass": "كلمة المرور", "login_btn": "تسجيل الدخول",
        "shop_name": "اسم المتجر", "email": "البريد الإلكتروني",
        "conf_pass": "تأكيد كلمة المرور", "signup_btn": "تسجيل",
        "logout": "🚪 خروج", "menu_suf": "القائمة:",
        "menus": [
            "1. المبيعات وإيصال PDF", "2. إضافة أو تجديد المخزون", "3. رأس المال والمخزون (القديم والجديد)",
            "4. العملاء وسجل الدفعات", "5. سداد دين وإرسال SMS", "6. رسائل تذكير",
            "7. المصروفات اليومية", "8. تقرير رأس المال والأرباح وتكلفة المنتجات", "9. توقعات السوق والربح"
        ]
    },
    "中文 (Chinese)": {
        "login_tab": "🔐 登录", "signup_tab": "📝 注册", "reset_tab": "🔑 重置密码 (OTP)",
        "user": "用户名", "pass": "密码", "login_btn": "登录系统",
        "shop_name": "商店名称", "email": "电子邮箱",
        "conf_pass": "确认密码", "signup_btn": "注册账号",
        "logout": "🚪 退出", "menu_suf": "菜单:",
        "menus": [
            "1. 销售与PDF小票", "2. 添加新商品/补货", "3. 资本与库存对比(旧库存vs新库存)",
            "4. 客户欠款与付款记录", "5. 客户还款与短信", "6. 催款短信",
            "7. 记录每日支出", "8. 资本、每日利润与商品成本报表", "9. AI市场与利润预测"
        ]
    },
    "Français (French)": {
        "login_tab": "🔐 Connexion", "signup_tab": "📝 S'inscrire", "reset_tab": "🔑 Mot de passe oublié",
        "user": "Utilisateur", "pass": "Mot de passe", "login_btn": "Se connecter",
        "shop_name": "Nom de la Boutique", "email": "Email",
        "conf_pass": "Confirmer", "signup_btn": "Créer un compte",
        "logout": "🚪 Déconnexion", "menu_suf": "MENU :",
        "menus": [
            "1. Vente & Reçu PDF", "2. Ajouter / Réapprovisionner Stock", "3. Capital & Stock (Ancien vs Nouveau)",
            "4. Clients, Dettes & Horodatage", "5. Payer Dette & Envoyer SMS", "6. SMS Rappel",
            "7. Dépenses Quotidiennes", "8. Rapport Capital, Profits & Coûts Produits", "9. Prédiction Marché IA"
        ]
    }
}
siku_leo, tarehe_leo, muda_kamili = pata_wakati_tz()
if "lang" not in st.session_state:
    st.session_state.lang = "English"
if "user_id" not in st.session_state:
    st.session_state.user_id = None
    st.session_state.jina_duka = ""
    st.session_state.username = ""

with st.sidebar:
    onyesha_powered_by()

hdr_l, hdr_r1, hdr_r2 = st.columns([2.5, 1.4, 1])
with hdr_l:
    onyesha_powered_by()
with hdr_r1:
    st.session_state.lang = st.selectbox("🌐 Language", list(LANG.keys()), index=list(LANG.keys()).index(st.session_state.lang), label_visibility="collapsed")
with hdr_r2:
    st.session_state.dark_mode = st.toggle("🌙 Theme", value=st.session_state.dark_mode)

T = LANG[st.session_state.lang]

if st.session_state.user_id is None:
    st.caption(f"🕒 {muda_kamili} (EAT)")
    tab_login, tab_signup, tab_reset = st.tabs([T["login_tab"], T["signup_tab"], T["reset_tab"]])

    with tab_login:
        u_in = st.text_input(T["user"], key="l_user", placeholder="Enter username...")
        p_in = st.text_input(T["pass"], type="password", key="l_pass", placeholder="Enter password...")
        if st.button(T["login_btn"], type="primary"):
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("SELECT id, jina_duka, username FROM watumiaji WHERE username = %s AND password_hash = %s", (u_in.strip(), hash_password(p_in)))
            row = cur.fetchone()
            conn.close()
            if row:
                st.session_state.user_id, st.session_state.jina_duka, st.session_state.username = row[0], row[1], row[2]
                st.rerun()
            else:
                st.error("Invalid Username or Password!")

    with tab_signup:
        d_new = st.text_input(T["shop_name"], placeholder="e.g. Atosha Enterprises")
        e_new = st.text_input(T["email"], placeholder="e.g. name@gmail.com")
        u_new = st.text_input(T["user"], key="r_user", placeholder="Choose username...")
        p_new = st.text_input(T["pass"], type="password", key="r_pass", placeholder="Create password...")
        p_cnf = st.text_input(T["conf_pass"], type="password", placeholder="Repeat password...")
        if st.button(T["signup_btn"], type="primary"):
            if not d_new or not e_new or not u_new or not p_new:
                st.warning("Fill in all fields!")
            elif p_new != p_cnf:
                st.error("Passwords do not match!")
            else:
                try:
                    conn = get_conn()
                    cur = conn.cursor()
                    cur.execute("INSERT INTO watumiaji (jina_duka, email, username, password_hash) VALUES (%s, %s, %s, %s)", (d_new.strip(), e_new.strip(), u_new.strip(), hash_password(p_new)))
                    conn.commit()
                    conn.close()
                    st.success("Account created! Go to Login.")
                except Exception as e:
                    st.error(f"Error: {e}")

    with tab_reset:
        st.subheader("🔑 Reset Password via Email OTP")
        reset_email = st.text_input("Enter your registered Email", placeholder="name@gmail.com")
        if st.button("📩 Send 6-Digit OTP to Email"):
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("SELECT id FROM watumiaji WHERE email = %s", (reset_email.strip(),))
            found = cur.fetchone()
            if found:
                otp = str(random.randint(100000, 999999))
                cur.execute("UPDATE watumiaji SET otp_code = %s WHERE email = %s", (otp, reset_email.strip()))
                conn.commit()
                res = tuma_otp_email(reset_email.strip(), otp)
                if res is True:
                    st.success("OTP sent! Check your email inbox/spam.")
                else:
                    st.warning(f"Email note ({res}). OTP Code: {otp}")
            else:
                st.error("Email not found!")
            conn.close()

        otp_in = st.text_input("Enter 6-Digit OTP", placeholder="123456")
        new_p = st.text_input("New Password", type="password", placeholder="New password...")
        if st.button("✅ Reset Password Now", type="primary"):
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("SELECT id FROM watumiaji WHERE email = %s AND otp_code = %s", (reset_email.strip(), otp_in.strip()))
            valid = cur.fetchone()
            if valid and new_p:
                cur.execute("UPDATE watumiaji SET password_hash = %s, otp_code = NULL WHERE email = %s", (hash_password(new_p), reset_email.strip()))
                conn.commit()
                st.success("Password updated successfully! You can now Login.")
            else:
                st.error("Invalid OTP or empty password!")
            conn.close()


else:
    uid = st.session_state.user_id
    siku_leo, tarehe_leo, muda_kamili = pata_wakati_tz()
    duka_bg = st.session_state.jina_duka.upper()
    mstari_mrefu = (f"{duka_bg}  •  ") * 12
    mstari_juu = (f"🏪 {duka_bg}  •  ") * 10

    st.markdown(f"""
    <style>
        @keyframes tembeaNaRangiBg {{
            0%   {{ transform: translateX(0%); color: rgba(250, 204, 21, 0.16); }}
            25%  {{ color: rgba(56, 189, 248, 0.16); }}
            50%  {{ color: rgba(74, 222, 128, 0.16); }}
            75%  {{ color: rgba(244, 114, 182, 0.16); }}
            100% {{ transform: translateX(-50%); color: rgba(251, 146, 60, 0.16); }}
        }}
        @keyframes tembeaBanner {{
            0%   {{ transform: translateX(0%); color: #FACC15; text-shadow: 0 0 10px #FACC15; }}
            25%  {{ color: #38BDF8; text-shadow: 0 0 10px #38BDF8; }}
            50%  {{ color: #4ADE80; text-shadow: 0 0 10px #4ADE80; }}
            75%  {{ color: #F472B6; text-shadow: 0 0 10px #F472B6; }}
            100% {{ transform: translateX(-50%); color: #FB923C; text-shadow: 0 0 10px #FB923C; }}
        }}
        .bg-wall {{
            position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
            overflow: hidden; pointer-events: none; z-index: 0;
            display: flex; flex-direction: column; justify-content: space-around;
        }}
        .bg-row {{
            white-space: nowrap; font-size: 38px; font-weight: 900; letter-spacing: 6px;
            animation: tembeaNaRangiBg 24s linear infinite;
        }}
        .form-top-banner {{
            overflow: hidden; white-space: nowrap;
            background: #000000; border: 1.5px solid #F59E0B; border-radius: 10px;
            padding: 10px 0; margin-bottom: 12px;
        }}
        .form-top-text {{
            display: inline-block; font-size: 20px; font-weight: 900; letter-spacing: 2px;
            animation: tembeaBanner 18s linear infinite;
        }}
    </style>
    <div class="bg-wall">
        <div class="bg-row">{mstari_mrefu}</div>
        <div class="bg-row" style="animation-duration: 30s;">{mstari_mrefu}</div>
        <div class="bg-row" style="animation-duration: 19s;">{mstari_mrefu}</div>
        <div class="bg-row" style="animation-duration: 27s;">{mstari_mrefu}</div>
        <div class="bg-row" style="animation-duration: 22s;">{mstari_mrefu}</div>
    </div>
    <div class="form-top-banner">
        <div class="form-top-text">{mstari_juu}</div>
    </div>
    """, unsafe_allow_html=True)

    # Herufi za Rangi Zinazo-blink Kwenye Jina la Biashara (Sidebar)
    rangi_herufi = ["#FF3B30", "#FFD700", "#34C759", "#38BDF8", "#F472B6", "#FB923C", "#A855F7", "#2DD4BF"]
    herufi_html = "".join(
        "<span style='display:inline-block; width:8px;'></span>" if ch == " "
        else f"<span style='display:inline-block; color:{rangi_herufi[i % len(rangi_herufi)]} !important; animation: wakaZima 1.5s infinite ease-in-out {(i % 10)*0.12}s; font-size:18px; font-weight:900; letter-spacing:1.2px;'>{ch}</span>"
        for i, ch in enumerate(duka_bg)
    )
    st.sidebar.markdown(f"<div style='background:#000; border:1.5px solid #FFD700; border-radius:10px; padding:10px; margin-bottom:8px;'>🏪 {herufi_html}</div>", unsafe_allow_html=True)
    st.sidebar.caption(f"🕒 {muda_kamili}")

    # MENU INAYOONEKANA KWENYE SIMU NA KOMPYUTA (BILA DESKTOP MODE)
    nav_c1, nav_c2 = st.columns([3.5, 1])
    with nav_c1:
        menu_idx = st.selectbox(f"📌 {duka_bg} {T['menu_suf']}", range(len(T["menus"])), format_func=lambda i: T["menus"][i])
    with nav_c2:
        st.write("")
        if st.button(T["logout"], use_container_width=True):
            st.session_state.user_id = None
            st.session_state.jina_duka = ""
            st.session_state.username = ""
            st.rerun()

    st.sidebar.info("💡 Unaweza kuchagua Menu 1–9 moja kwa moja juu ya ukurasa hata ukiwa kwenye simu!")
    if st.sidebar.button(T["logout"], key="side_logout", use_container_width=True):
        st.session_state.user_id = None
        st.session_state.jina_duka = ""
        st.session_state.username = ""
        st.rerun()

    conn = get_conn()
    cur = conn.cursor()

    # --- MENU 1: SALES & PDF RECEIPT ---
    if menu_idx == 0:
        st.header(T["menus"][0])
        df_stock = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s AND idadi_stock > 0", (uid,))
        if df_stock.empty:
            st.info("No products in stock. Add products first in Menu 2!")
        else:
            chaguo = st.selectbox("Select Product", df_stock["kodi"] + " - " + df_stock["jina"])
            kodi_sel = chaguo.split(" - ")[0]
            row = df_stock[df_stock["kodi"] == kodi_sel].iloc[0]
            st.info(f"Price: {float(row['bei_kuuzia']):,.0f} | Available: {row['idadi_stock']}")
            idadi = st.number_input("Quantity", min_value=1, max_value=int(row["idadi_stock"]), step=1)
            jumla = hesabuJumlaBei(float(row["bei_kuuzia"]), int(idadi))
            faida = hesabuFaida(float(row["bei_kuuzia"]), float(row["bei_kununua"]), int(idadi))
            st.subheader(f"Total: {jumla:,.0f}")
            mteja = st.text_input("Customer Name", placeholder="Andika jina la mteja...")
            simu = st.text_input("Phone Number", placeholder="mfano: 0712345678")
            aina = st.radio("Payment Type", ["Full Payment (Paid)", "Credit / Partial Payment"])
            if aina == "Full Payment (Paid)":
                lipwa, tarehe_deni = jumla, "None"
            else:
                lipwa_txt = st.text_input("Amount Paid Now", placeholder="mfano: 10,000")
                lipwa = soma_kiasi(lipwa_txt)
                tarehe_deni = st.text_input("Due Date", placeholder="DD/MM/YYYY")

            if st.button("✅ Complete Sale & Generate PDF", type="primary"):
                if lipwa > jumla:
                    st.error("Amount paid cannot exceed total amount!")
                else:
                    jina_mteja_safi = mteja.strip() if mteja.strip() else "Customer"
                    deni = hesabuDeni(jumla, lipwa)
                    hali = "PAID" if deni == 0 else ("PARTIAL PAID" if lipwa > 0 else "UNPAID")
                    cur.execute("SELECT COALESCE(MAX(id), 0) FROM miamala")
                    risiti = f"INV-{uid}-{1001 + cur.fetchone()[0]}"
                    cur.execute("INSERT INTO miamala (user_id, risiti, siku, tarehe, muda, jina_mteja, simu_mteja, jina_bidhaa, idadi, jumla_bei, faida_halisi, kiasi_kilicholipwa, deni_lililobaki, hali_ya_mteja, tarehe_kulipa_deni) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", (uid, risiti, siku_leo, tarehe_leo, muda_kamili, jina_mteja_safi, simu, row["jina"], idadi, jumla, faida, lipwa, deni, hali, tarehe_deni))
                    cur.execute("UPDATE stock SET idadi_stock = idadi_stock - %s WHERE user_id = %s AND kodi = %s", (idadi, uid, kodi_sel))
                    conn.commit()
                    st.success(f"Sale Completed! Receipt: {risiti} | Status: {hali} | Time: {muda_kamili}")
                    sms_text = f"Habari {jina_mteja_safi}, malipo yako ya Tsh {lipwa:,.0f}/= ({row['jina']}) yamepokelewa {st.session_state.jina_duka} ({muda_kamili}). Hali: {hali}. Deni lililobaki: Tsh {deni:,.0f}/=. Asante!"
                    st.text_area("📲 Customer Confirmation SMS:", sms_text, height=85)
                    wa_link = tengeneza_link_whatsapp(simu, sms_text)
                    if wa_link:
                        st.link_button(f"📲 Tuma Risiti & Ujumbe WhatsApp kwa {jina_mteja_safi}", wa_link)
                    pdf_bytes = tengeneza_risiti_pdf(st.session_state.jina_duka, risiti, muda_kamili, jina_mteja_safi, simu, row["jina"], idadi, jumla, lipwa, deni, hali)
                    st.download_button("📄 Download Receipt (PDF)", data=pdf_bytes, file_name=f"{risiti}.pdf", mime="application/pdf")


       # --- MENU 2: ADD NEW PRODUCT OR RESTOCK OLD PRODUCT ---
    elif menu_idx == 1:
        st.header(T["menus"][1])
        aina_stock = st.radio("Chagua Aina ya Stock:", ["🆕 Bidhaa Mpya Kabisa (New Product)", "🔄 Ongeza Mzigo Kwenye Bidhaa Iliyopo (Restock)"])

        if aina_stock.startswith("🆕"):
            jina = st.text_input("Product Name", placeholder="Andika jina la bidhaa mpya...")
            nunua_txt = st.text_input("Buying Price (Unit Cost)", placeholder="mfano: 25,000")
            uza_txt = st.text_input("Selling Price", placeholder="mfano: 30,000")
            idadi = st.number_input("Initial Stock Quantity", min_value=1, step=1)
            if st.button("💾 Save New Product & Capital", type="primary"):
                nunua = soma_kiasi(nunua_txt)
                uza = soma_kiasi(uza_txt)
                if not jina.strip() or uza <= 0:
                    st.warning("Tafadhali jaza jina la bidhaa na bei sahihi!")
                else:
                    cur.execute("SELECT COALESCE(MAX(id), 0) FROM stock")
                    kodi = f"PRD-{uid}-{101 + cur.fetchone()[0]}"
                    cur.execute("INSERT INTO stock (user_id, kodi, jina, bei_kununua, bei_kuuzia, idadi_stock, opening_stock, added_stock) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)", (uid, kodi, jina.strip(), nunua, uza, idadi, 0, idadi))
                    conn.commit()
                    st.success(f"Bidhaa {jina.strip()} ({kodi}) imehifadhiwa! Mtaji: Tsh {nunua * idadi:,.0f}/=")
        else:
            df_old = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s ORDER BY id", (uid,))
            if df_old.empty:
                st.info("Bado huna bidhaa za zamani. Chagua 'Bidhaa Mpya Kabisa' kwanza!")
            else:
                chaguo_old = st.selectbox("Chagua Bidhaa Iliyopo", df_old["kodi"] + " - " + df_old["jina"])
                kodi_old = chaguo_old.split(" - ")[0]
                r_old = df_old[df_old["kodi"] == kodi_old].iloc[0]
                stock_zamani = int(r_old["idadi_stock"])
                st.info(f"Stock ya Zamani Iliyobaki: **{stock_zamani}** | Bei ya Kununua: **Tsh {float(r_old['bei_kununua']):,.0f}**")
                mzigo_mpya = st.number_input("Idadi ya Stock Mpya Unayoongeza", min_value=1, step=1)
                bei_mpya_txt = st.text_input("Bei Mpya ya Kununua (acha tupu kama haijabadilika)", placeholder=f"{float(r_old['bei_kununua']):,.0f}")
                if st.button("🔄 Hifadhi Stock Mpya", type="primary"):
                    bei_mpya = soma_kiasi(bei_mpya_txt) if bei_mpya_txt.strip() else float(r_old["bei_kununua"])
                    cur.execute("""
                        UPDATE stock 
                        SET opening_stock = %s,
                            added_stock = %s,
                            idadi_stock = idadi_stock + %s,
                            bei_kununua = %s
                        WHERE user_id = %s AND kodi = %s
                    """, (stock_zamani, mzigo_mpya, mzigo_mpya, bei_mpya, uid, kodi_old))
                    conn.commit()
                    st.success(f"Stock imesasishwa! Ya Zamani: {stock_zamani} + Mpya: {mzigo_mpya} = Jumla Iliyopo: {stock_zamani + mzigo_mpya}")

    # --- MENU 3: STOCK & CAPITAL VALUATION (OLD VS NEW) ---
    elif menu_idx == 2:
        st.header(T["menus"][2])
        df = soma_jedwali(cur, "SELECT kodi AS Code, jina AS Product, bei_kununua AS Unit_Cost, bei_kuuzia AS Sell_Price, COALESCE(opening_stock, 0) AS Old_Stock, COALESCE(added_stock, 0) AS New_Stock, idadi_stock AS Current_Stock FROM stock WHERE user_id = %s ORDER BY id", (uid,))
        if df.empty:
            st.info("No products in stock yet.")
        else:
            df["Capital_Value"] = df["unit_cost"].astype(float) * df["current_stock"].astype(int)
            df["Expected_Profit"] = (df["sell_price"].astype(float) - df["unit_cost"].astype(float)) * df["current_stock"].astype(int)
            df["Status"] = df["current_stock"].apply(lambda x: "⚠️ LOW STOCK" if int(x) <= 5 else "✅ Available")

            c1, c2 = st.columns(2)
            c1.metric("💰 Total Stock Capital (Mtaji)", f"Tsh {df['Capital_Value'].sum():,.0f}")
            c2.metric("📈 Expected Profit from Stock", f"Tsh {df['Expected_Profit'].sum():,.0f}")

            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button("📥 Download Stock & Capital Report (Excel)", data=badili_kuwa_excel(df), file_name="Stock_Capital_Report.xlsx")

    # --- MENU 4: CUSTOMERS, DEBTS & TIMESTAMP LOGS ---
    elif menu_idx == 3:
        st.header(T["menus"][3])
        df = soma_jedwali(cur, "SELECT risiti AS Receipt, COALESCE(muda, tarehe) AS Payment_Time, jina_mteja AS Customer, simu_mteja AS Phone, jina_bidhaa AS Item, jumla_bei AS Total, kiasi_kilicholipwa AS Paid, deni_lililobaki AS Balance, hali_ya_mteja AS Status FROM miamala WHERE user_id = %s ORDER BY id DESC", (uid,))
        if df.empty:
            st.info("No sales or customer records yet.")
        else:
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.error(f"TOTAL UNCOLLECTED DEBTS: {float(df['balance'].astype(float).sum()):,.0f}")
            st.download_button("📥 Download Customer Ledger (Excel)", data=badili_kuwa_excel(df), file_name="Customer_Ledger.xlsx")

    # --- MENU 5: PAY DEBT & SEND SMS ---
    elif menu_idx == 4:
        st.header(T["menus"][4])
        df_w = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0", (uid,))
        if df_w.empty:
            st.info("🎉 All customers have cleared their debts!")
        else:
            chaguo = st.selectbox("Select Customer Receipt", df_w["risiti"] + " - " + df_w["jina_mteja"])
            r_sel = chaguo.split(" - ")[0]
            row = df_w[df_w["risiti"] == r_sel].iloc[0]
            deni_sasa = float(row["deni_lililobaki"])
            st.info(f"Customer: **{row['jina_mteja']}** ({row['simu_mteja']}) | Remaining Debt: **{deni_sasa:,.0f}**")
            lipa_txt = st.text_input("Amount Paid Now", placeholder=f"mfano: {deni_sasa:,.0f}")

            if st.button("✅ Confirm Debt Payment & Generate SMS", type="primary"):
                lipa_sasa = soma_kiasi(lipa_txt)
                if lipa_sasa <= 0 or lipa_sasa > deni_sasa:
                    st.error(f"Weka kiasi sahihi kati ya 1 na {deni_sasa:,.0f}!")
                else:
                    deni_jipya = hesabuDeni(deni_sasa, lipa_sasa)
                    hali_mpya = "PAID" if deni_jipya == 0 else "PARTIAL PAID"
                    cur.execute("UPDATE miamala SET kiasi_kilicholipwa = kiasi_kilicholipwa + %s, deni_lililobaki = %s, hali_ya_mteja = %s, muda = %s, tarehe = %s, siku = %s WHERE user_id = %s AND risiti = %s", (lipa_sasa, deni_jipya, hali_mpya, muda_kamili, tarehe_leo, siku_leo, uid, r_sel))
                    conn.commit()
                    st.success(f"✅ Payment of {lipa_sasa:,.0f} recorded! New Status: **{hali_mpya}** | Time: **{muda_kamili}**")
                    sms_confirm = f"Habari {row['jina_mteja']}, malipo yako ya deni Tsh {lipa_sasa:,.0f}/= (Risiti {r_sel}) yamepokelewa {st.session_state.jina_duka} tarehe {muda_kamili}. Hali: {hali_mpya}. Deni lililobaki: Tsh {deni_jipya:,.0f}/=. Asante!"
                    st.text_area("📲 SMS to Send to Customer:", sms_confirm, height=90)
                    wa_link = tengeneza_link_whatsapp(row["simu_mteja"], sms_confirm)
                    if wa_link:
                        st.link_button(f"📲 Tuma Uthibitisho WhatsApp kwa {row['jina_mteja']}", wa_link)


    # --- MENU 6: SMS REMINDERS ---
    elif menu_idx == 5:
        st.header(T["menus"][5])
        df_w = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0", (uid,))
        if df_w.empty:
            st.info("No debtors to remind!")
        else:
            for _, r in df_w.iterrows():
                msg = f"Habari {r['jina_mteja']}, tunakukumbusha kulipa deni lako la Tsh {float(r['deni_lililobaki']):,.0f}/= (Risiti {r['risiti']}) kabla ya {r['tarehe_kulipa_deni']}. Asante - {st.session_state.jina_duka}."
                st.text_area(f"To: {r['jina_mteja']} ({r['simu_mteja']})", msg, height=80)
                wa_link = tengeneza_link_whatsapp(r["simu_mteja"], msg)
                if wa_link:
                    st.link_button(f"📲 Kumbusha {r['jina_mteja']} Kupitia WhatsApp", wa_link)

    # --- MENU 7: DAILY EXPENSES ---
    elif menu_idx == 6:
        st.header(T["menus"][6])
        maelezo = st.text_input("Expense Description", placeholder="mfano: Luku, Usafiri, Chakula...")
        kiasi_txt = st.text_input("Amount Spent", placeholder="mfano: 5,000")
        if st.button("💾 Save Daily Expense", type="primary"):
            kiasi = soma_kiasi(kiasi_txt)
            if not maelezo.strip() or kiasi <= 0:
                st.warning("Tafadhali jaza maelezo na kiasi sahihi!")
            else:
                vocha = f"EXP-{random.randint(100, 999)}"
                cur.execute("INSERT INTO matumizi (user_id, vocha, siku, tarehe, muda, maelezo, kiasi) VALUES (%s,%s,%s,%s,%s,%s,%s)", (uid, vocha, siku_leo, tarehe_leo, muda_kamili, maelezo.strip(), kiasi))
                conn.commit()
                st.success(f"Expense recorded at {muda_kamili}!")

        st.subheader("📋 Recent Daily Expenses")
        df_exp = soma_jedwali(cur, "SELECT vocha AS Voucher, COALESCE(muda, tarehe) AS Time, maelezo AS Description, kiasi AS Amount FROM matumizi WHERE user_id = %s ORDER BY id DESC", (uid,))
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

        st.subheader("💼 Capital & Today's Financial Overview")
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Invested Capital", f"Tsh {mtaji_wote_uliowekwa:,.0f}")
        c2.metric("Current Stock Value", f"Tsh {mtaji_stock_sasa:,.0f}")
        c3.metric("Sold Goods Cost (COGS)", f"Tsh {gharama_bidhaa_zilizouzwa:,.0f}")

        t1, t2, t3, t4 = st.columns(4)
        t1.metric("Today's Sales", f"{mauzo_leo:,.0f}")
        t2.metric("Today's Goods Cost", f"{gharama_bidhaa_leo:,.0f}")
        t3.metric("Today's Expenses", f"{matumizi_leo:,.0f}")
        t4.metric("Today's Net Profit", f"{faida_leo:,.0f}")

        st.divider()
        st.subheader("📦 Daily Cost & Profit Per Product")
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
            st.download_button("📥 Download Product Daily Cost & Profit (Excel)", data=badili_kuwa_excel(prod_daily), file_name="Product_Daily_Profit.xlsx")

    # --- MENU 9: AI MARKET PREDICTION ---
    elif menu_idx == 8:
        st.header(T["menus"][8])
        df_m = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s ORDER BY id ASC", (uid,))
        if df_m.empty:
            st.info("Record at least 2 sales to unlock AI Market Predictions!")
        else:
            df_m["idadi"] = df_m["idadi"].astype(int)
            df_m["jumla_bei"] = df_m["jumla_bei"].astype(float)
            df_m["faida_halisi"] = df_m["faida_halisi"].astype(float)
            st.subheader("🔥 Top Selling Products")
            top_df = df_m.groupby("jina_bidhaa", as_index=False).agg(Units_Sold=("idadi", "sum"), Revenue=("jumla_bei", "sum"), Profit=("faida_halisi", "sum")).sort_values(by="Units_Sold", ascending=False)
            st.bar_chart(top_df.set_index("jina_bidhaa")["Units_Sold"])
            st.dataframe(top_df, use_container_width=True, hide_index=True)
            st.divider()
            st.subheader("🔮 Next 30 Days Market Forecast")
            siku_z = max(df_m["tarehe"].nunique(), 1)
            p1, p2, p3 = st.columns(3)
            p1.metric("Next 7 Days Sales", f"{(df_m['jumla_bei'].sum()/siku_z)*7:,.0f}")
            p2.metric("Next 30 Days Sales", f"{(df_m['jumla_bei'].sum()/siku_z)*30:,.0f}")
            p3.metric("Next 30 Days Profit", f"{(df_m['faida_halisi'].sum()/siku_z)*30:,.0f}")
            st.divider()
            st.subheader("📈 Profit Trend Signals")
            if len(df_m) >= 2:
                nusu = len(df_m) // 2
                f_awali = df_m.iloc[:nusu]["faida_halisi"].mean()
                f_sasa = df_m.iloc[nusu:]["faida_halisi"].mean()
                pct = ((f_sasa - f_awali) / max(f_awali, 1)) * 100
                if pct > 5:
                    st.success(f"🟢 PROFIT RISING (+{pct:.1f}%)")
                elif pct < -5:
                    st.error(f"🔴 PROFIT FALLING ALERT ({pct:.1f}%)")
                else:
                    st.info(f"🟡 PROFIT STABLE ({pct:+.1f}%)")
                st.line_chart(df_m["faida_halisi"].reset_index(drop=True))

    conn.close()
