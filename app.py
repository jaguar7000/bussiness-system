import streamlit as st
import psycopg2
import pandas as pd
import io
import random
import hashlib
import smtplib
from email.mime.text import MIMEText
from datetime import datetime
from fpdf import FPDF

st.set_page_config(page_title="Jaguar System Pro", page_icon="🐆", layout="wide")

# --- 1. MIPANGILIO YA DATABASE & EMAIL OTP ---
DATABASE_URL = "postgresql://postgres.hccrencibaijkeaxxncs:biashara2026@aws-0-eu-west-1.pooler.supabase.com:5432/postgres"
SENDER_EMAIL = "munguatosha580@gmail.com"
SENDER_PASSWORD = "xlwixovzojqwrhps"

def get_conn():
    return psycopg2.connect(DATABASE_URL, connect_timeout=10)

def soma_jedwali(cur, query, params=()):
    cur.execute(query, params)
    safu = [desc[0] for desc in cur.description]
    data = cur.fetchall()
    return pd.DataFrame(data, columns=safu)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def tuma_otp_email(recipient_email, otp_code):
    try:
        msg = MIMEText(f"Jaguar System Security Code (OTP): {otp_code}\n\nUse this code to reset your password.")
        msg["Subject"] = "Jaguar System - Password Reset OTP"
        msg["From"] = SENDER_EMAIL
        msg["To"] = recipient_email
        with smtplib.SMTP_SSL("https://gmail.com", 465) as server:
            server.login(SENDER_EMAIL, SENDER_PASSWORD.replace(" ", ""))
            server.sendmail(SENDER_EMAIL, recipient_email, msg.as_string())
        return True
    except Exception as e:
        return str(e)

def tengeneza_risiti_pdf(duka, risiti, tarehe, mteja, simu, bidhaa, idadi, jumla, lipwa, deni, hali):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 10, f"JAGUAR SYSTEM - {duka.upper()}", ln=True, align="C")
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, f"Receipt No: {risiti} | Date: {tarehe}", ln=True, align="C")
    pdf.ln(5)
    pdf.cell(0, 8, f"Customer: {mteja} ({simu})", ln=True)
    pdf.cell(90, 8, "Product", 1)
    pdf.cell(30, 8, "Qty", 1)
    pdf.cell(70, 8, "Total", 1, ln=True)
    pdf.cell(90, 8, str(bidhaa), 1)
    pdf.cell(30, 8, str(idadi), 1)
    pdf.cell(70, 8, f"{jumla:,.0f}", 1, ln=True)
    pdf.ln(5)
    pdf.cell(0, 8, f"Paid: {lipwa:,.0f} | Balance: {deni:,.0f} | Status: {hali}", ln=True)
    return bytes(pdf.output(dest="S").encode("latin1"))

def badili_kuwa_excel(df):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Jaguar_Report")
    return output.getvalue()

def hesabuJumlaBei(beiKuuzia, idadi): return float(beiKuuzia * idadi)
def hesabuFaida(beiKuuzia, beiKununua, idadi): return float((beiKuuzia - beiKununua) * idadi)
def hesabuDeni(jumlaBei, kiasiKilicholipwa):
    d = jumlaBei - kiasiKilicholipwa
    return 0.0 if d < 0 else float(d)
def hesabuFaidaKuu(faidaGhafi, jumlaMatumizi): return float(faidaGhafi - jumlaMatumizi)


if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True

def onyesha_logo_jaguar():
    st.markdown("""
    <div style="display:flex; align-items:center; gap:12px; padding:10px 16px; border-radius:12px; background:linear-gradient(135deg, #0f172a, #1e293b); border:1px solid #f59e0b; margin-bottom:12px;">
        <div style="font-size:34px;">🐆</div>
        <div>
            <div style="font-size:22px; font-weight:800; color:#f59e0b; letter-spacing:1.5px;">JAGUAR SYSTEM</div>
            <div style="font-size:11px; color:#cbd5e1; letter-spacing:0.8px;">ENTERPRISE POS • STOCK • AI ANALYTICS</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

if st.session_state.dark_mode:
    st.markdown("<style>.stApp {background-color: #0B1120; color: #F8FAFC;} [data-testid='stSidebar'] {background-color: #111827;}</style>", unsafe_allow_html=True)
else:
    st.markdown("<style>.stApp {background-color: #F8FAFC; color: #0F172A;} [data-testid='stSidebar'] {background-color: #E2E8F0;}</style>", unsafe_allow_html=True)

LANG = {
    "English": {
        "login_tab": "🔐 Login", "signup_tab": "📝 Sign Up", "reset_tab": "🔑 Forgot Password (OTP)",
        "user": "Username", "pass": "Password", "login_btn": "Sign In to Jaguar System",
        "shop_name": "Business / Shop Name", "email": "Email Address",
        "conf_pass": "Confirm Password", "signup_btn": "Create Jaguar Account",
        "logout": "🚪 Logout", "menu_title": "JAGUAR NAVIGATION:",
        "menus": [
            "1. Make a Sale & PDF Receipt", "2. Add Product to Stock", "3. View Stock & Excel Export",
            "4. Customers & Debts", "5. Pay Customer Debt", "6. Debt Reminder SMS",
            "7. Record Expenses", "8. Profit & Loss Report (Excel)", "9. AI Market Prediction & Signals",
            "10. 👑 Jaguar Owner Admin Dashboard"
        ]
    },
    "Kiswahili": {
        "login_tab": "🔐 Ingia", "signup_tab": "📝 Jisajili", "reset_tab": "🔑 Sahau Password (OTP)",
        "user": "Username", "pass": "Password", "login_btn": "Ingia Jaguar System",
        "shop_name": "Jina la Biashara / Duka", "email": "Barua Pepe (Email)",
        "conf_pass": "Thibitisha Password", "signup_btn": "Fungua Akaunti",
        "logout": "🚪 Toka", "menu_title": "MENU YA JAGUAR:",
        "menus": [
            "1. Fanya Mauzo & Risiti ya PDF", "2. Ongeza Bidhaa Kwenye Stock", "3. Angalia Stock & Pakua Excel",
            "4. Wateja na Madeni", "5. Lipa Deni la Mteja", "6. SMS za Ukumbusho",
            "7. Rekodi Matumizi", "8. Ripoti ya Faida & Hasara (Excel)", "9. Utabiri wa Soko & Dalili za Faida",
            "10. 👑 Jaguar Owner Admin Dashboard"
        ]
    },
    "हिन्दी (Hindi)": {
        "login_tab": "🔐 लॉगिन", "signup_tab": "📝 नया खाता", "reset_tab": "🔑 पासवर्ड रीसेट (OTP)",
        "user": "यूज़रनेम", "pass": "पासवर्ड", "login_btn": "लॉगिन करें",
        "shop_name": "दुकान का नाम", "email": "ईमेल",
        "conf_pass": "पासवर्ड की पुष्टि करें", "signup_btn": "पंजीकृत करें",
        "logout": "🚪 लॉगआउट", "menu_title": "मुख्य मेनू:",
        "menus": [
            "1. बिक्री और PDF रसीद", "2. स्टॉक जोड़ें", "3. स्टॉक और Excel रिपोर्ट",
            "4. ग्राहक और उधार", "5. उधार चुकाएं", "6. उधार SMS",
            "7. खर्च दर्ज करें", "8. लाभ और हानि (Excel)", "9. AI बाजार भविष्यवाणी",
            "10. 👑 एडमिन डैशबोर्ड"
        ]
    },
    "العربية (Arabic)": {
        "login_tab": "🔐 دخول", "signup_tab": "📝 حساب جديد", "reset_tab": "🔑 استعادة كلمة المرور",
        "user": "اسم المستخدم", "pass": "كلمة المرور", "login_btn": "تسجيل الدخول",
        "shop_name": "اسم المتجر", "email": "البريد الإلكتروني",
        "conf_pass": "تأكيد كلمة المرور", "signup_btn": "تسجيل",
        "logout": "🚪 خروج", "menu_title": "القائمة الرئيسية:",
        "menus": [
            "1. المبيعات وإيصال PDF", "2. إضافة منتج", "3. المخزون وتصدير Excel",
            "4. العملاء والديون", "5. سداد دين", "6. رسائل تذكير",
            "7. المصروفات", "8. الأرباح والخسائر (Excel)", "9. توقعات السوق والربح",
            "10. 👑 لوحة تحكم الإدارة"
        ]
    },
    "中文 (Chinese)": {
        "login_tab": "🔐 登录", "signup_tab": "📝 注册", "reset_tab": "🔑 重置密码 (OTP)",
        "user": "用户名", "pass": "密码", "login_btn": "登录系统",
        "shop_name": "商店名称", "email": "电子邮箱",
        "conf_pass": "确认密码", "signup_btn": "注册账号",
        "logout": "🚪 退出", "menu_title": "主菜单:",
        "menus": [
            "1. 销售与PDF小票", "2. 添加商品", "3. 库存与Excel导出",
            "4. 客户与欠款", "5. 客户还款", "6. 催款短信",
            "7. 记录支出", "8. 盈亏报表 (Excel)", "9. AI市场与利润预测",
            "10. 👑 管理员总控台"
        ]
    },
    "Français (French)": {
        "login_tab": "🔐 Connexion", "signup_tab": "📝 S'inscrire", "reset_tab": "🔑 Mot de passe oublié",
        "user": "Utilisateur", "pass": "Mot de passe", "login_btn": "Se connecter",
        "shop_name": "Nom de la Boutique", "email": "Email",
        "conf_pass": "Confirmer", "signup_btn": "Créer un compte",
        "logout": "🚪 Déconnexion", "menu_title": "MENU PRINCIPAL :",
        "menus": [
            "1. Vente & Reçu PDF", "2. Ajouter Produit", "3. Stock & Export Excel",
            "4. Clients & Dettes", "5. Payer une Dette", "6. SMS Rappel",
            "7. Dépenses", "8. Profits & Pertes (Excel)", "9. Prédiction Marché IA",
            "10. 👑 Tableau de Bord Admin"
        ]
    }
}

sasa = datetime.now()
siku_leo, tarehe_leo = sasa.strftime("%A"), sasa.strftime("%d/%m/%Y")
if "lang" not in st.session_state: st.session_state.lang = "English"
if "user_id" not in st.session_state:
    st.session_state.user_id = None
    st.session_state.jina_duka = ""
    st.session_state.username = ""


if st.session_state.user_id is None:
    top_c1, top_c2 = st.columns([3, 1])
    with top_c1:
        st.session_state.lang = st.selectbox("🌐 Language", list(LANG.keys()), index=list(LANG.keys()).index(st.session_state.lang))
    with top_c2:
        st.session_state.dark_mode = st.toggle("🌙 Dark Theme", value=st.session_state.dark_mode)

    T = LANG[st.session_state.lang]
    onyesha_logo_jaguar()

    tab_login, tab_signup, tab_reset = st.tabs([T["login_tab"], T["signup_tab"], T["reset_tab"]])

    with tab_login:
        u_in = st.text_input(T["user"], key="l_user")
        p_in = st.text_input(T["pass"], type="password", key="l_pass")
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
        d_new = st.text_input(T["shop_name"])
        e_new = st.text_input(T["email"])
        u_new = st.text_input(T["user"], key="r_user")
        p_new = st.text_input(T["pass"], type="password", key="r_pass")
        p_cnf = st.text_input(T["conf_pass"], type="password")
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
                    st.success("Jaguar System account created! Go to Login.")
                except Exception as e:
                    st.error(f"Error: {e}")

    with tab_reset:
        st.subheader("🔑 Reset Password via Email OTP")
        reset_email = st.text_input("Enter your registered Email")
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
                    st.warning(f"Email server note ({res}). OTP Code: {otp}")
            else:
                st.error("Email not found in Jaguar System!")
            conn.close()

        otp_in = st.text_input("Enter 6-Digit OTP")
        new_p = st.text_input("New Password", type="password")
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
    onyesha_logo_jaguar()

    st.sidebar.title(f"🏪 {st.session_state.jina_duka}")
    st.session_state.lang = st.sidebar.selectbox("🌐 Language", list(LANG.keys()), index=list(LANG.keys()).index(st.session_state.lang))
    st.session_state.dark_mode = st.sidebar.toggle("🌙 Dark Theme", value=st.session_state.dark_mode)
    T = LANG[st.session_state.lang]

    is_owner = (st.session_state.username.upper() == "JAGUAR_ADMIN")
    visible_menus = T["menus"] if is_owner else T["menus"][:9]
    menu_idx = st.sidebar.radio(T["menu_title"], range(len(visible_menus)), format_func=lambda i: visible_menus[i])

    if st.sidebar.button(T["logout"]):
        st.session_state.user_id = None
        st.session_state.jina_duka = ""
        st.session_state.username = ""
        st.rerun()

    conn = get_conn()
    cur = conn.cursor()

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
            mteja = st.text_input("Customer Name", value="Walk-in Customer")
            simu = st.text_input("Phone Number")
            aina = st.radio("Payment", ["Full Payment", "Credit / Partial"])
            if aina == "Full Payment":
                lipwa, tarehe_deni = jumla, "None"
            else:
                lipwa = st.number_input("Amount Paid Now", min_value=0.0, max_value=jumla)
                tarehe_deni = st.text_input("Due Date")

            if st.button("✅ Complete Sale & Generate PDF", type="primary"):
                deni = hesabuDeni(jumla, lipwa)
                hali = "PAID" if deni == 0 else "UNPAID"
                cur.execute("SELECT COUNT(*) FROM miamala WHERE user_id = %s", (uid,))
                risiti = f"JGR-{1001 + cur.fetchone()[0]}"
                cur.execute("INSERT INTO miamala (user_id, risiti, siku, tarehe, jina_mteja, simu_mteja, jina_bidhaa, idadi, jumla_bei, faida_halisi, kiasi_kilicholipwa, deni_lililobaki, hali_ya_mteja, tarehe_kulipa_deni) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", (uid, risiti, siku_leo, tarehe_leo, mteja, simu, row["jina"], idadi, jumla, faida, lipwa, deni, hali, tarehe_deni))
                cur.execute("UPDATE stock SET idadi_stock = idadi_stock - %s WHERE user_id = %s AND kodi = %s", (idadi, uid, kodi_sel))
                conn.commit()
                st.success(f"Sale Completed! Receipt: {risiti}")
                pdf_bytes = tengeneza_risiti_pdf(st.session_state.jina_duka, risiti, tarehe_leo, mteja, simu, row["jina"], idadi, jumla, lipwa, deni, hali)
                st.download_button("📄 Download Customer Receipt (PDF)", data=pdf_bytes, file_name=f"{risiti}.pdf", mime="application/pdf")

    elif menu_idx == 1:
        st.header(T["menus"][1])
        jina = st.text_input("Product Name")
        nunua = st.number_input("Buying Price", min_value=0.0)
        uza = st.number_input("Selling Price", min_value=0.0)
        idadi = st.number_input("Quantity", min_value=1, step=1)
        if st.button("💾 Save Product", type="primary"):
            cur.execute("SELECT COUNT(*) FROM stock WHERE user_id = %s", (uid,))
            kodi = f"PRD-{101 + cur.fetchone()[0]}"
            cur.execute("INSERT INTO stock (user_id, kodi, jina, bei_kununua, bei_kuuzia, idadi_stock) VALUES (%s,%s,%s,%s,%s,%s)", (uid, kodi, jina, nunua, uza, idadi))
            conn.commit()
            st.success(f"Product {jina} ({kodi}) saved!")

    elif menu_idx == 2:
        st.header(T["menus"][2])
        df = soma_jedwali(cur, "SELECT kodi, jina, bei_kununua, bei_kuuzia, idadi_stock FROM stock WHERE user_id = %s ORDER BY id", (uid,))
        if df.empty:
            st.info("No products in stock yet.")
        else:
            df["Status"] = df["idadi_stock"].apply(lambda x: "LOW STOCK!" if int(x) <= 5 else "Good")
            st.dataframe(df, use_container_width=True)
            st.download_button("📥 Download Stock Report (Excel)", data=badili_kuwa_excel(df), file_name="Jaguar_Stock_Report.xlsx")

    elif menu_idx == 3:
        st.header(T["menus"][3])
        df = soma_jedwali(cur, "SELECT risiti, tarehe, jina_mteja, simu_mteja, deni_lililobaki, hali_ya_mteja, tarehe_kulipa_deni FROM miamala WHERE user_id = %s ORDER BY id DESC", (uid,))
        if df.empty:
            st.info("No sales records yet.")
        else:
            st.dataframe(df, use_container_width=True)
            st.error(f"TOTAL DEBTS: {float(df['deni_lililobaki'].astype(float).sum()):,.0f}")
            st.download_button("📥 Download Debts List (Excel)", data=badili_kuwa_excel(df), file_name="Jaguar_Debts_Report.xlsx")

    elif menu_idx == 4:
        st.header(T["menus"][4])
        df_w = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0", (uid,))
        if df_w.empty:
            st.info("No pending debts.")
        else:
            chaguo = st.selectbox("Select Debtor", df_w["risiti"] + " - " + df_w["jina_mteja"])
            r_sel = chaguo.split(" - ")[0]
            row = df_w[df_w["risiti"] == r_sel].iloc[0]
            deni_sasa = float(row["deni_lililobaki"])
            st.write(f"Remaining Debt: **{deni_sasa:,.0f}**")
            lipa_sasa = st.number_input("Amount Paid Now", min_value=1.0, max_value=deni_sasa)
            if st.button("✅ Receive Payment", type="primary"):
                deni_jipya = hesabuDeni(deni_sasa, lipa_sasa)
                hali_mpya = "PAID" if deni_jipya == 0 else "UNPAID"
                cur.execute("UPDATE miamala SET kiasi_kilicholipwa = kiasi_kilicholipwa + %s, deni_lililobaki = %s, hali_ya_mteja = %s WHERE user_id = %s AND risiti = %s", (lipa_sasa, deni_jipya, hali_mpya, uid, r_sel))
                conn.commit()
                st.success(f"Payment recorded! Status: {hali_mpya}")

    elif menu_idx == 5:
        st.header(T["menus"][5])
        df_w = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0", (uid,))
        if df_w.empty:
            st.info("No debtors to remind!")
        else:
            for _, r in df_w.iterrows():
                st.text_area(f"To: {r['jina_mteja']} ({r['simu_mteja']})", f"Hello {r['jina_mteja']}, please clear your debt of {float(r['deni_lililobaki']):,.0f} before {r['tarehe_kulipa_deni']}. Thank you.", height=80)

    elif menu_idx == 6:
        st.header(T["menus"][6])
        maelezo = st.text_input("Expense Description")
        kiasi = st.number_input("Amount", min_value=0.0)
        if st.button("💾 Save Expense", type="primary"):
            vocha = f"EXP-{random.randint(100, 999)}"
            cur.execute("INSERT INTO matumizi (user_id, vocha, siku, tarehe, maelezo, kiasi) VALUES (%s,%s,%s,%s,%s,%s)", (uid, vocha, siku_leo, tarehe_leo, maelezo, kiasi))
            conn.commit()
            st.success("Expense recorded!")

    elif menu_idx == 7:
        st.header(T["menus"][7])
        df_m = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s", (uid,))
        df_e = soma_jedwali(cur, "SELECT * FROM matumizi WHERE user_id = %s", (uid,))
        mauzo = float(df_m["jumla_bei"].astype(float).sum()) if not df_m.empty else 0.0
        pesa = float(df_m["kiasi_kilicholipwa"].astype(float).sum()) if not df_m.empty else 0.0
        madeni = float(df_m["deni_lililobaki"].astype(float).sum()) if not df_m.empty else 0.0
        faida_g = float(df_m["faida_halisi"].astype(float).sum()) if not df_m.empty else 0.0
        matumizi = float(df_e["kiasi"].astype(float).sum()) if not df_e.empty else 0.0
        faida_h = hesabuFaidaKuu(faida_g, matumizi)

        c1, c2, c3 = st.columns(3)
        c1.metric("Total Sales", f"{mauzo:,.0f}")
        c2.metric("Cash Collected", f"{pesa:,.0f}")
        c3.metric("Customer Debts", f"{madeni:,.0f}")
        st.divider()
        st.write(f"**Gross Profit:** {faida_g:,.0f} | **Expenses:** -{matumizi:,.0f}")
        if faida_h >= 0:
            st.success(f"NET PROFIT = +{faida_h:,.0f}")
        else:
            st.error(f"NET LOSS = {faida_h:,.0f}")

        if not df_m.empty:
            st.download_button("📥 Download Full Sales & Profit Report (Excel)", data=badili_kuwa_excel(df_m), file_name="Jaguar_Sales_Profit.xlsx")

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
            top_df = df_m.groupby("jina_bidhaa", as_index=False).agg({"idadi": "sum", "jumla_bei": "sum", "faida_halisi": "sum"}).sort_values(by="idadi", ascending=False)
            st.bar_chart(top_df.set_index("jina_bidhaa")["idadi"])
            st.dataframe(top_df, use_container_width=True)
            st.divider()
            st.subheader("🔮 Next 30 Days Market Forecast")
            siku_z = max(df_m["tarehe"].nunique(), 1)
            p1, p2, p3 = st.columns(3)
