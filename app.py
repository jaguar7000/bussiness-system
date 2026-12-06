import streamlit as st
import psycopg2
import pandas as pd
import os
import random
import hashlib
from datetime import datetime

st.set_page_config(page_title="Business Pro AI", page_icon="🏪", layout="wide")

# --- 1. INJINI YA MAHESABU ---
def hesabuJumlaBei(beiKuuzia, idadi):
    return float(beiKuuzia * idadi)

def hesabuFaida(beiKuuzia, beiKununua, idadi):
    return float((beiKuuzia - beiKununua) * idadi)

def hesabuDeni(jumlaBei, kiasiKilicholipwa):
    deni = jumlaBei - kiasiKilicholipwa
    return 0.0 if deni < 0 else float(deni)

def hesabuFaidaKuu(faidaGhafi, jumlaMatumizi):
    return float(faidaGhafi - jumlaMatumizi)

# --- 2. SUPABASE CONNECTION ---
DATABASE_URL = "postgresql://postgres.hccrencibaijkeaxxncs:biashara2026@aws-0-eu-west-1.pooler.supabase.com:5432/postgres"

def get_conn():
    return psycopg2.connect(DATABASE_URL, connect_timeout=10)

def soma_jedwali(cur, query, params=()):
    cur.execute(query, params)
    safu = [desc[0] for desc in cur.description]
    data = cur.fetchall()
    return pd.DataFrame(data, columns=safu)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# --- 3. KAMUSI YA LUGHA 6 (ENGLISH DEFAULT) ---
LANG = {
    "English": {
        "title": "BUSINESS, STOCK & AI ANALYTICS PRO",
        "login_tab": "🔐 Login", "signup_tab": "📝 Create Account (Sign Up)",
        "user": "Username", "pass": "Password", "login_btn": "Sign In",
        "shop_name": "Business / Shop Name", "email": "Email Address",
        "conf_pass": "Confirm Password", "signup_btn": "Register Business",
        "logout": "🚪 Logout", "menu_title": "MAIN MENU:",
        "menus": [
            "1. Make a Sale (Cash / Credit)",
            "2. Add New Product to Stock",
            "3. View Available Stock",
            "4. Customers & Debts",
            "5. Pay Customer Debt",
            "6. Debt Reminder SMS",
            "7. Record Expenses",
            "8. Profit & Loss Report",
            "9. AI Market Prediction & Profit Signals"
        ],
        "top_prod": "🔥 Top Selling Products",
        "mkt_pred": "🔮 Future Market Forecast (Next 30 Days)",
        "profit_sig": "📈 Profit Trend & Health Signals",
        "rising": "🟢 PROFIT RISING: Your profit margin is growing steadily!",
        "falling": "🔴 PROFIT FALLING ALERT: Profit is declining! Check expenses or debts.",
        "stable": "🟡 PROFIT STABLE: Performance is steady."
    },
    "Kiswahili": {
        "title": "MFUMO WA BIASHARA, STOCK & AI ANALYTICS",
        "login_tab": "🔐 Ingia (Login)", "signup_tab": "📝 Fungua Akaunti (Sign Up)",
        "user": "Username", "pass": "Password", "login_btn": "Ingia Kwenye Akaunti",
        "shop_name": "Jina la Biashara / Duka", "email": "Barua Pepe (Email)",
        "conf_pass": "Thibitisha Password", "signup_btn": "Sajili Biashara",
        "logout": "🚪 Toka (Logout)", "menu_title": "MENU KUU:",
        "menus": [
            "1. Fanya Mauzo (Cash / Mkopo)",
            "2. Ongeza Bidhaa Kwenye Stock",
            "3. Angalia Stock Iliyopo",
            "4. Wateja na Madeni",
            "5. Lipa Deni la Mteja",
            "6. SMS za Ukumbusho (Wadaiwa)",
            "7. Rekodi Matumizi",
            "8. Ripoti ya Faida na Hasara",
            "9. Utabiri wa Soko & Dalili za Faida (AI)"
        ],
        "top_prod": "🔥 Bidhaa Zinazouzika Zaidi",
        "mkt_pred": "🔮 Utabiri wa Soko Lijalo (Siku 30 Zijazo)",
        "profit_sig": "📈 Dalili za Kupanda au Kushuka Kwa Faida",
        "rising": "🟢 FAIDA INAPANDA: Mwenendo wa faida yako unakua vizuri!",
        "falling": "🔴 TAHADHARI FAIDA INASHUKA: Faida inapungua! Kagua matumizi au madeni.",
        "stable": "🟡 FAIDA IMETULIA: Biashara ipo imara."
    },
    "हिन्दी (Hindi)": {
        "title": "व्यापार, स्टॉक और एआई एनालिटिक्स प्रो",
        "login_tab": "🔐 लॉगिन", "signup_tab": "📝 नया खाता बनाएं",
        "user": "यूज़रनेम", "pass": "पासवर्ड", "login_btn": "लॉगिन करें",
        "shop_name": "दुकान का नाम", "email": "ईमेल",
        "conf_pass": "पासवर्ड की पुष्टि करें", "signup_btn": "पंजीकृत करें",
        "logout": "🚪 लॉगआउट", "menu_title": "मुख्य मेनू:",
        "menus": [
            "1. बिक्री करें", "2. स्टॉक में नया उत्पाद जोड़ें", "3. उपलब्ध स्टॉक देखें",
            "4. ग्राहक और उधार", "5. उधार चुकाएं", "6. उधार एसएमएस",
            "7. खर्च दर्ज करें", "8. लाभ और हानि रिपोर्ट", "9. बाजार भविष्यवाणी और लाभ संकेत (AI)"
        ],
        "top_prod": "🔥 सबसे ज्यादा बिकने वाले उत्पाद",
        "mkt_pred": "🔮 अगले 30 दिनों का बाजार पूर्वानुमान",
        "profit_sig": "📈 लाभ के बढ़ने या घटने के संकेत",
        "rising": "🟢 लाभ बढ़ रहा है!", "falling": "🔴 लाभ गिरने की चेतावनी!", "stable": "🟡 लाभ स्थिर है।"
    },
    "العربية (Arabic)": {
        "title": "نظام إدارة الأعمال والمخزون والذكاء الاصطناعي",
        "login_tab": "🔐 تسجيل الدخول", "signup_tab": "📝 إنشاء حساب جديد",
        "user": "اسم المستخدم", "pass": "كلمة المرور", "login_btn": "دخول",
        "shop_name": "اسم المتجر", "email": "البريد الإلكتروني",
        "conf_pass": "تأكيد كلمة المرور", "signup_btn": "تسجيل",
        "logout": "🚪 خروج", "menu_title": "القائمة الرئيسية:",
        "menus": [
            "1. إجراء عملية بيع", "2. إضافة منتج للمخزون", "3. عرض المخزون",
            "4. العملاء والديون", "5. سداد دين عميل", "6. رسائل تذكير",
            "7. تسجيل المصروفات", "8. تقرير الأرباح والخسائر", "9. توقعات السوق ومؤشرات الربح"
        ],
        "top_prod": "🔥 المنتجات الأكثر مبيعاً",
        "mkt_pred": "🔮 توقعات السوق (30 يوماً)",
        "profit_sig": "📈 مؤشرات ارتفاع أو انخفاض الأرباح",
        "rising": "🟢 الأرباح في ارتفاع!", "falling": "🔴 تنبيه انخفاض الأرباح!", "stable": "🟡 الأرباح مستقرة."
    },
    "中文 (Chinese)": {
        "title": "商业、库存与AI市场预测系统",
        "login_tab": "🔐 登录", "signup_tab": "📝 注册新账号",
        "user": "用户名", "pass": "密码", "login_btn": "登录",
        "shop_name": "商店名称", "email": "电子邮箱",
        "conf_pass": "确认密码", "signup_btn": "注册",
        "logout": "🚪 退出", "menu_title": "主菜单:",
        "menus": [
            "1. 销售开单", "2. 添加新商品", "3. 查看库存",
            "4. 客户与欠款", "5. 客户还款", "6. 催款短信",
            "7. 记录支出", "8. 盈亏报表", "9. 市场销量预测与利润趋势"
        ],
        "top_prod": "🔥 最畅销商品", "mkt_pred": "🔮 未来30天市场预测",
        "profit_sig": "📈 利润上升与下降预警", "rising": "🟢 利润上升！",
        "falling": "🔴 利润下降预警！", "stable": "🟡 利润平稳。"
    },
    "Français (French)": {
        "title": "SYSTÈME DE GESTION, STOCK & PRÉDICTION IA",
        "login_tab": "🔐 Connexion", "signup_tab": "📝 Créer un Compte",
        "user": "Utilisateur", "pass": "Mot de passe", "login_btn": "Se connecter",
        "shop_name": "Nom de la Boutique", "email": "Email",
        "conf_pass": "Confirmer", "signup_btn": "Enregistrer",
        "logout": "🚪 Déconnexion", "menu_title": "MENU PRINCIPAL :",
        "menus": [
            "1. Effectuer une Vente", "2. Ajouter un Produit", "3. Voir le Stock",
            "4. Clients & Dettes", "5. Payer une Dette", "6. SMS de Rappel",
            "7. Enregistrer Dépenses", "8. Rapport Profits & Pertes", "9. Prédiction Marché & Profits"
        ],
        "top_prod": "🔥 Produits les Plus Vendus", "mkt_pred": "🔮 Prévisions du Marché (30 Jours)",
        "profit_sig": "📈 Signaux de Hausse ou Baisse des Profits", "rising": "🟢 PROFIT EN HAUSSE !",
        "falling": "🔴 ALERTE BAISSE DE PROFIT !", "stable": "🟡 PROFIT STABLE."
    }
}

sasa = datetime.now()
siku_leo, tarehe_leo = sasa.strftime("%A"), sasa.strftime("%d/%m/%Y")

if "lang" not in st.session_state:
    st.session_state.lang = "English"
if "user_id" not in st.session_state:
    st.session_state.user_id = None
    st.session_state.jina_duka = ""

if st.session_state.user_id is None:
    st.session_state.lang = st.selectbox("🌐 Language", list(LANG.keys()), index=list(LANG.keys()).index(st.session_state.lang))
    T = LANG[st.session_state.lang]
    st.title(f"🏪 {T['title']}")
    st.caption(f"📅 {siku_leo}, {tarehe_leo}")

    tab_login, tab_signup = st.tabs([T["login_tab"], T["signup_tab"]])
    with tab_login:
        username_in = st.text_input(T["user"], key="login_user")
        password_in = st.text_input(T["pass"], type="password", key="login_pass")
        if st.button(T["login_btn"], type="primary"):
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("SELECT id, jina_duka FROM watumiaji WHERE username = %s AND password_hash = %s", (username_in.strip(), hash_password(password_in)))
            user_row = cur.fetchone()
            conn.close()
            if user_row:
                st.session_state.user_id = user_row[0]
                st.session_state.jina_duka = user_row[1]
                st.rerun()
            else:
                st.error("Invalid Username or Password!")

    with tab_signup:
        jina_duka_new = st.text_input(T["shop_name"])
        email_new = st.text_input(T["email"])
        user_new = st.text_input(T["user"], key="reg_user")
        pass_new = st.text_input(T["pass"], type="password", key="reg_pass")
        pass_conf = st.text_input(T["conf_pass"], type="password")
        if st.button(T["signup_btn"], type="primary"):
            if not jina_duka_new or not email_new or not user_new or not pass_new:
                st.warning("Please fill in all fields!")
            elif pass_new != pass_conf:
                st.error("Passwords do not match!")
            else:
                try:
                    conn = get_conn()
                    cur = conn.cursor()
                    cur.execute("INSERT INTO watumiaji (jina_duka, email, username, password_hash) VALUES (%s, %s, %s, %s)", (jina_duka_new.strip(), email_new.strip(), user_new.strip(), hash_password(pass_new)))
                    conn.commit()
                    conn.close()
                    st.success("Account created! Switch to Login.")
                except Exception as e:
                    st.error(f"Error: {e}")


else:
    uid = st.session_state.user_id
    st.session_state.lang = st.sidebar.selectbox("🌐 Language", list(LANG.keys()), index=list(LANG.keys()).index(st.session_state.lang))
    T = LANG[st.session_state.lang]
    st.sidebar.title(f"🏪 {st.session_state.jina_duka}")
    st.sidebar.caption(f"📅 {siku_leo}, {tarehe_leo}")

    menu_idx = st.sidebar.radio(T["menu_title"], range(len(T["menus"])), format_func=lambda i: T["menus"][i])
    if st.sidebar.button(T["logout"]):
        st.session_state.user_id = None
        st.session_state.jina_duka = ""
        st.rerun()

    conn = get_conn()
    cur = conn.cursor()

    # --- MENU 1: FANYA MAUZO (SALES) ---
    if menu_idx == 0:
        st.header(T["menus"][0])
        df_stock = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s AND idadi_stock > 0", (uid,))
        if df_stock.empty:
            st.info("No products in stock. Add products first in Menu 2!")
        else:
            chaguo_bidhaa = st.selectbox("Select Product", df_stock["kodi"] + " - " + df_stock["jina"])
            kodi_chaguliwa = chaguo_bidhaa.split(" - ")[0]
            row = df_stock[df_stock["kodi"] == kodi_chaguliwa].iloc[0]
            st.info(f"Price: {float(row['bei_kuuzia']):,.0f} | Stock: {row['idadi_stock']}")
            idadi = st.number_input("Quantity", min_value=1, max_value=int(row["idadi_stock"]), step=1)
            jumla_bei = hesabuJumlaBei(float(row["bei_kuuzia"]), int(idadi))
            faida = hesabuFaida(float(row["bei_kuuzia"]), float(row["bei_kununua"]), int(idadi))
            st.subheader(f"Total: {jumla_bei:,.0f}")
            mteja = st.text_input("Customer Name")
            simu = st.text_input("Phone Number")
            aina = st.radio("Payment Type", ["Full Payment", "Credit / Partial"])
            if aina == "Full Payment":
                lipwa, tarehe_kulipa = jumla_bei, "None"
            else:
                lipwa = st.number_input("Amount Paid Now", min_value=0.0, max_value=jumla_bei)
                tarehe_kulipa = st.text_input("Due Date")
            if st.button("✅ Complete Sale", type="primary"):
                deni = hesabuDeni(jumla_bei, lipwa)
                hali = "PAID" if deni == 0 else "UNPAID"
                cur.execute("SELECT COUNT(*) FROM miamala WHERE user_id = %s", (uid,))
                risiti = f"INV-{1001 + cur.fetchone()[0]}"
                cur.execute("INSERT INTO miamala (user_id, risiti, siku, tarehe, jina_mteja, simu_mteja, jina_bidhaa, idadi, jumla_bei, faida_halisi, kiasi_kilicholipwa, deni_lililobaki, hali_ya_mteja, tarehe_kulipa_deni) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", (uid, risiti, siku_leo, tarehe_leo, mteja, simu, row["jina"], idadi, jumla_bei, faida, lipwa, deni, hali, tarehe_kulipa))
                cur.execute("UPDATE stock SET idadi_stock = idadi_stock - %s WHERE user_id = %s AND kodi = %s", (idadi, uid, kodi_chaguliwa))
                conn.commit()
                st.success(f"Sale completed! Receipt: {risiti}")

    # --- MENU 2: ONGEZA BIDHAA (ADD STOCK) ---
    elif menu_idx == 1:
        st.header(T["menus"][1])
        jina = st.text_input("Product Name")
        nunua = st.number_input("Buying Price", min_value=0.0)
        uza = st.number_input("Selling Price", min_value=0.0)
        idadi = st.number_input("Stock Quantity", min_value=1, step=1)
        if st.button("💾 Save Product", type="primary"):
            cur.execute("SELECT COUNT(*) FROM stock WHERE user_id = %s", (uid,))
            kodi = f"PRD-{101 + cur.fetchone()[0]}"
            cur.execute("INSERT INTO stock (user_id, kodi, jina, bei_kununua, bei_kuuzia, idadi_stock) VALUES (%s,%s,%s,%s,%s,%s)", (uid, kodi, jina, nunua, uza, idadi))
            conn.commit()
            st.success(f"Product {jina} ({kodi}) added!")

    # --- MENU 3: ANGALIA STOCK (VIEW STOCK) ---
    elif menu_idx == 2:
        st.header(T["menus"][2])
        df = soma_jedwali(cur, "SELECT kodi, jina, bei_kununua, bei_kuuzia, idadi_stock FROM stock WHERE user_id = %s ORDER BY id", (uid,))
        if df.empty:
            st.info("No products added yet.")
        else:
            df["Status"] = df["idadi_stock"].apply(lambda x: "LOW STOCK!" if int(x) <= 5 else "Good")
            st.dataframe(df, use_container_width=True)

    # --- MENU 4: WATEJA NA MADENI (CUSTOMERS & DEBTS) ---
    elif menu_idx == 3:
        st.header(T["menus"][3])
        df = soma_jedwali(cur, "SELECT risiti, tarehe, jina_mteja, simu_mteja, deni_lililobaki, hali_ya_mteja, tarehe_kulipa_deni FROM miamala WHERE user_id = %s ORDER BY id DESC", (uid,))
        if df.empty:
            st.info("No sales records yet.")
        else:
            st.dataframe(df, use_container_width=True)
            st.error(f"TOTAL DEBTS: {float(df['deni_lililobaki'].astype(float).sum()):,.0f}")

    # --- MENU 5: LIPA DENI (PAY DEBT) ---
    elif menu_idx == 4:
        st.header(T["menus"][4])
        df_wadaiwa = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0", (uid,))
        if df_wadaiwa.empty:
            st.info("No pending debts.")
        else:
            chaguo = st.selectbox("Select Debtor", df_wadaiwa["risiti"] + " - " + df_wadaiwa["jina_mteja"])
            risiti_sel = chaguo.split(" - ")[0]
            row = df_wadaiwa[df_wadaiwa["risiti"] == risiti_sel].iloc[0]
            deni_sasa = float(row["deni_lililobaki"])
            st.write(f"Remaining Debt: **{deni_sasa:,.0f}**")
            lipa_sasa = st.number_input("Amount Paid Now", min_value=1.0, max_value=deni_sasa)
            if st.button("✅ Receive Payment", type="primary"):
                deni_jipya = hesabuDeni(deni_sasa, lipa_sasa)
                hali_mpya = "PAID" if deni_jipya == 0 else "UNPAID"
                cur.execute("UPDATE miamala SET kiasi_kilicholipwa = kiasi_kilicholipwa + %s, deni_lililobaki = %s, hali_ya_mteja = %s WHERE user_id = %s AND risiti = %s", (lipa_sasa, deni_jipya, hali_mpya, uid, risiti_sel))
                conn.commit()
                st.success(f"Payment received! Status: {hali_mpya}")

    # --- MENU 6: SMS ZA UKUMBUSHO (DEBT REMINDER SMS) ---
    elif menu_idx == 5:
        st.header(T["menus"][5])
        df_wadaiwa = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0", (uid,))
        if df_wadaiwa.empty:
            st.info("No debtors to remind!")
        else:
            for _, r in df_wadaiwa.iterrows():
                st.text_area(f"To: {r['jina_mteja']} ({r['simu_mteja']})", f"Hello {r['jina_mteja']}, please clear your debt of {float(r['deni_lililobaki']):,.0f} before {r['tarehe_kulipa_deni']}. Thank you.", height=80)

    # --- MENU 7: REKODI MATUMIZI (EXPENSES) ---
    elif menu_idx == 6:
        st.header(T["menus"][6])
        maelezo = st.text_input("Expense Description")
        kiasi = st.number_input("Amount Spent", min_value=0.0)
        if st.button("💾 Save Expense", type="primary"):
            vocha = f"EXP-{random.randint(100, 999)}"
            cur.execute("INSERT INTO matumizi (user_id, vocha, siku, tarehe, maelezo, kiasi) VALUES (%s,%s,%s,%s,%s,%s)", (uid, vocha, siku_leo, tarehe_leo, maelezo, kiasi))
            conn.commit()
            st.success("Expense recorded!")

    # --- MENU 8: RIPOTI YA FAIDA NA HASARA (PROFIT & LOSS) ---
    elif menu_idx == 7:
        st.header(T["menus"][7])
        df_m = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s", (uid,))
        df_e = soma_jedwali(cur, "SELECT * FROM matumizi WHERE user_id = %s", (uid,))
        mauzo_yote = float(df_m["jumla_bei"].astype(float).sum()) if not df_m.empty else 0.0
        pesa_mkononi = float(df_m["kiasi_kilicholipwa"].astype(float).sum()) if not df_m.empty else 0.0
        madeni = float(df_m["deni_lililobaki"].astype(float).sum()) if not df_m.empty else 0.0
        faida_ghafi = float(df_m["faida_halisi"].astype(float).sum()) if not df_m.empty else 0.0
        matumizi_yote = float(df_e["kiasi"].astype(float).sum()) if not df_e.empty else 0.0
        faida_halisi = hesabuFaidaKuu(faida_ghafi, matumizi_yote)
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Sales", f"{mauzo_yote:,.0f}")
        col2.metric("Cash Collected", f"{pesa_mkononi:,.0f}")
        col3.metric("Customer Debts", f"{madeni:,.0f}")
        st.divider()
        st.write(f"**Gross Profit:** {faida_ghafi:,.0f} | **Expenses:** -{matumizi_yote:,.0f}")
        if faida_halisi >= 0:
            st.success(f"NET PROFIT = +{faida_halisi:,.0f}")
        else:
            st.error(f"NET LOSS = {faida_halisi:,.0f}")

    # --- MENU 9: AI MARKET PREDICTION & PROFIT SIGNALS ---
    elif menu_idx == 8:
        st.header(T["menus"][8])
        df_m = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s ORDER BY id ASC", (uid,))
        if df_m.empty:
            st.info("Record at least 2 sales first to unlock AI Market Predictions!")
        else:
            df_m["idadi"] = df_m["idadi"].astype(int)
            df_m["jumla_bei"] = df_m["jumla_bei"].astype(float)
            df_m["faida_halisi"] = df_m["faida_halisi"].astype(float)
            st.subheader(T["top_prod"])
            top_df = df_m.groupby("jina_bidhaa", as_index=False).agg({"idadi": "sum", "jumla_bei": "sum", "faida_halisi": "sum"}).sort_values(by="idadi", ascending=False)
            st.bar_chart(top_df.set_index("jina_bidhaa")["idadi"])
            st.dataframe(top_df, use_container_width=True)
            st.divider()
            st.subheader(T["mkt_pred"])
            siku_zilizouzwa = max(df_m["tarehe"].nunique(), 1)
            wastani_mauzo = df_m["jumla_bei"].sum() / siku_zilizouzwa
            wastani_faida = df_m["faida_halisi"].sum() / siku_zilizouzwa
            p1, p2, p3 = st.columns(3)
            p1.metric("Next 7 Days Sales", f"{wastani_mauzo * 7:,.0f}")
            p2.metric("Next 30 Days Sales", f"{wastani_mauzo * 30:,.0f}")
            p3.metric("Next 30 Days Profit", f"{wastani_faida * 30:,.0f}")
