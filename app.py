import streamlit as st
import psycopg2
import pandas as pd
import ctypes
import os
import random
import hashlib
from datetime import datetime

# --- 1. INJINI YA MAHESABU ---
if os.name != "nt" and os.path.exists("injini.cpp") and not os.path.exists("/tmp/injini.so"):
    os.system("g++ -shared -fPIC -o /tmp/injini.so injini.cpp")

if os.path.exists("/tmp/injini.so") or os.path.exists("injini.dll"):
    lib_name = "injini.dll" if os.name == "nt" else "/tmp/injini.so"
    cpp_lib = ctypes.CDLL(os.path.abspath(lib_name))
    cpp_lib.hesabuJumlaBei.argtypes = [ctypes.c_double, ctypes.c_int]
    cpp_lib.hesabuJumlaBei.restype = ctypes.c_double
    cpp_lib.hesabuFaida.argtypes = [ctypes.c_double, ctypes.c_double, ctypes.c_int]
    cpp_lib.hesabuFaida.restype = ctypes.c_double
    cpp_lib.hesabuDeni.argtypes = [ctypes.c_double, ctypes.c_double]
    cpp_lib.hesabuDeni.restype = ctypes.c_double
    cpp_lib.hesabuFaidaKuu.argtypes = [ctypes.c_double, ctypes.c_double]
    cpp_lib.hesabuFaidaKuu.restype = ctypes.c_double

    hesabuJumlaBei = cpp_lib.hesabuJumlaBei
    hesabuFaida = cpp_lib.hesabuFaida
    hesabuDeni = cpp_lib.hesabuDeni
    hesabuFaidaKuu = cpp_lib.hesabuFaidaKuu
else:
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
DATABASE_URL = "BANDIKA_LINK_YAKO_YA_SUPABASE_HAPA"

def get_conn():
    return psycopg2.connect(DATABASE_URL, connect_timeout=10)

def soma_jedwali(cur, query, params=()):
    cur.execute(query, params)
    safu = [desc[0] for desc in cur.description]
    data = cur.fetchall()
    return pd.DataFrame(data, columns=safu)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def pata_siku_na_tarehe():
    sasa = datetime.now()
    return sasa.strftime("%A"), sasa.strftime("%d/%m/%Y")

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
        "falling": "🔴 PROFIT FALLING ALERT: Profit is declining! Check expenses or uncollected debts.",
        "stable": "🟡 PROFIT STABLE: Performance is steady. Focus on top-selling items to boost growth."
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
        "falling": "🔴 TAHADHARI FAIDA INASHUKA: Faida inapungua! Kagua matumizi au madeni yaliyopo nje.",
        "stable": "🟡 FAIDA IMETULIA: Biashara ipo imara. Ongeza stock ya bidhaa zinazouzika sana."
    },
    "हिन्दी (Hindi)": {
        "title": "व्यापार, स्टॉक और एआई एनालिटिक्स प्रो",
        "login_tab": "🔐 लॉगिन (Login)", "signup_tab": "📝 नया खाता बनाएं (Sign Up)",
        "user": "यूज़रनेम (Username)", "pass": "पासवर्ड (Password)", "login_btn": "लॉगिन करें",
        "shop_name": "दुकान / व्यापार का नाम", "email": "ईमेल (Email)",
        "conf_pass": "पासवर्ड की पुष्टि करें", "signup_btn": "व्यापार पंजीकृत करें",
        "logout": "🚪 लॉगआउट", "menu_title": "मुख्य मेनू:",
        "menus": [
            "1. बिक्री करें (नकद / उधार)",
            "2. स्टॉक में नया उत्पाद जोड़ें",
            "3. उपलब्ध स्टॉक देखें",
            "4. ग्राहक और बकाया उधार",
            "5. ग्राहक का उधार चुकाएं",
            "6. उधार अनुस्मारक एसएमएस",
            "7. खर्च दर्ज करें",
            "8. लाभ और हानि रिपोर्ट",
            "9. बाजार भविष्यवाणी और लाभ संकेत (AI)"
        ],
        "top_prod": "🔥 सबसे ज्यादा बिकने वाले उत्पाद",
        "mkt_pred": "🔮 अगले 30 दिनों का बाजार पूर्वानुमान",
        "profit_sig": "📈 लाभ के बढ़ने या घटने के संकेत",
        "rising": "🟢 लाभ बढ़ रहा है: आपका मुनाफा लगातार बढ़ रहा है!",
        "falling": "🔴 लाभ गिरने की चेतावनी: मुनाफा कम हो रहा है! खर्च और उधार की जांच करें।",
        "stable": "🟡 लाभ स्थिर है: व्यापार संतुलित है। अधिक बिकने वाले सामान पर ध्यान दें।"
    },
    "العربية (Arabic)": {
        "title": "نظام إدارة الأعمال والمخزون والذكاء الاصطناعي",
        "login_tab": "🔐 تسجيل الدخول", "signup_tab": "📝 إنشاء حساب جديد",
        "user": "اسم المستخدم", "pass": "كلمة المرور", "login_btn": "دخول",
        "shop_name": "اسم المتجر / الشركة", "email": "البريد الإلكتروني",
        "conf_pass": "تأكيد كلمة المرور", "signup_btn": "تسجيل النشاط التجاري",
        "logout": "🚪 تسجيل الخروج", "menu_title": "القائمة الرئيسية:",
        "menus": [
            "1. إجراء عملية بيع (نقد / آجل)",
            "2. إضافة منتج جديد للمخزون",
            "3. عرض المخزون المتوفر",
            "4. العملاء والديون",
            "5. سداد دين عميل",
            "6. رسائل تذكير بالديون",
            "7. تسجيل المصروفات",
            "8. تقرير الأرباح والخسائر",
            "9. توقعات السوق ومؤشرات الربح"
        ],
        "top_prod": "🔥 المنتجات الأكثر مبيعاً",
        "mkt_pred": "🔮 توقعات السوق القادمة (30 يوماً)",
        "profit_sig": "📈 مؤشرات ارتفاع أو انخفاض الأرباح",
        "rising": "🟢 الأرباح في ارتفاع: هامش ربحك ينمو بشكل ممتاز!",
        "falling": "🔴 تنبيه انخفاض الأرباح: الأرباح تتراجع! راجع المصروفات والديون.",
        "stable": "🟡 الأرباح مستقرة: الأداء متوازن. ركز على المنتجات الأكثر مبيعاً."
    },
    "中文 (Chinese)": {
        "title": "商业、库存与AI市场预测系统",
        "login_tab": "🔐 登录 (Login)", "signup_tab": "📝 注册新账号 (Sign Up)",
        "user": "用户名", "pass": "密码", "login_btn": "登录系统",
        "shop_name": "商店/公司名称", "email": "电子邮箱",
        "conf_pass": "确认密码", "signup_btn": "注册企业",
        "logout": "🚪 退出登录", "menu_title": "主菜单:",
        "menus": [
            "1. 销售开单 (现金/赊账)",
            "2. 添加新商品入库",
            "3. 查看当前库存",
            "4. 客户与欠款管理",
            "5. 客户还款登记",
            "6. 催款短信提醒",
            "7. 记录日常支出",
            "8. 盈亏财务报表",
            "9. 市场销量预测与利润趋势分析"
        ],
        "top_prod": "🔥 最畅销商品排行",
        "mkt_pred": "🔮 未来30天市场需求预测",
        "profit_sig": "📈 利润上升与下降预警信号",
        "rising": "🟢 利润上升：您的利润率正在稳步增长！",
        "falling": "🔴 利润下降预警：利润正在下滑！请检查支出或未收回欠款。",
        "stable": "🟡 利润平稳：经营状况稳定，建议增加畅销品备货。"
    },
    "Français (French)": {
        "title": "SYSTÈME DE GESTION, STOCK & PRÉDICTION IA",
        "login_tab": "🔐 Connexion", "signup_tab": "📝 Créer un Compte",
        "user": "Nom d'utilisateur", "pass": "Mot de passe", "login_btn": "Se connecter",
        "shop_name": "Nom de la Boutique / Entreprise", "email": "Adresse Email",
        "conf_pass": "Confirmer le mot de passe", "signup_btn": "Enregistrer l'entreprise",
        "logout": "🚪 Déconnexion", "menu_title": "MENU PRINCIPAL :",
        "menus": [
            "1. Effectuer une Vente (Cash / Crédit)",
            "2. Ajouter un Produit au Stock",
            "3. Voir le Stock Disponible",
            "4. Clients & Dettes",
            "5. Payer la Dette d'un Client",
            "6. SMS de Rappel de Dette",
            "7. Enregistrer les Dépenses",
            "8. Rapport des Profits et Pertes",
            "9. Prédiction du Marché & Signaux de Profit"
        ],
        "top_prod": "🔥 Produits les Plus Vendus",
        "mkt_pred": "🔮 Prévisions du Marché (30 Prochains Jours)",
        "profit_sig": "📈 Signaux de Hausse ou Baisse des Profits",
        "rising": "🟢 PROFIT EN HAUSSE : Votre marge bénéficiaire augmente régulièrement !",
        "falling": "🔴 ALERTE BAISSE DE PROFIT : Les profits diminuent ! Vérifiez les dépenses ou dettes.",
        "stable": "🟡 PROFIT STABLE : Performance régulière. Misez sur les produits les plus vendus."
    }
}

st.set_page_config(page_title="Business Pro AI", page_icon="🏪", layout="wide")
siku_leo, tarehe_leo = pata_siku_na_tarehe()

if "lang" not in st.session_state:
    st.session_state.lang = "English"


else:
    uid = st.session_state.user_id
    st.session_state.lang = st.sidebar.selectbox("🌐 Language", list(LANG.keys()), index=list(LANG.keys()).index(st.session_state.lang))
    T = LANG[st.session_state.lang]
    if st.session_state.lang == "العربية (Arabic)":
        st.markdown("<style>body {direction: rtl; text-align: right;}</style>", unsafe_allow_html=True)

    if os.path.exists("logo.png"):
        st.sidebar.image("logo.png", width=120)
    st.sidebar.title(f"🏪 {st.session_state.jina_duka}")
    st.sidebar.caption(f"📅 {siku_leo}, {tarehe_leo}")

    menu_idx = st.sidebar.radio(T["menu_title"], range(len(T["menus"])), format_func=lambda i: T["menus"][i])

    st.sidebar.divider()
    if st.sidebar.button(T["logout"], use_container_width=True):
        st.session_state.user_id = None
        st.session_state.jina_duka = ""
        st.rerun()

    conn = get_conn()
    cur = conn.cursor()

    # --- MENU 1: SALES ---
    if menu_idx == 0:
        st.header(T["menus"][0])
        df_stock = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s AND idadi_stock > 0", (uid,))
        if df_stock.empty:
            st.info("No products in stock. Add products first in Menu 2!")
        else:
            chaguo_bidhaa = st.selectbox("Select Product", df_stock["kodi"] + " - " + df_stock["jina"])
            kodi_chaguliwa = chaguo_bidhaa.split(" - ")[0]
            row = df_stock[df_stock["kodi"] == kodi_chaguliwa].iloc[0]

            st.info(f"Price: {float(row['bei_kuuzia']):,.0f} | Available Stock: {row['idadi_stock']}")
            idadi = st.number_input("Quantity to Sell", min_value=1, max_value=int(row["idadi_stock"]), step=1)
            jumla_bei = hesabuJumlaBei(float(row["bei_kuuzia"]), int(idadi))
            faida = hesabuFaida(float(row["bei_kuuzia"]), float(row["bei_kununua"]), int(idadi))
            st.subheader(f"Total Amount: {jumla_bei:,.0f}")

            mteja = st.text_input("Customer Name")
            simu = st.text_input("Phone Number")
            aina = st.radio("Payment Type", ["Full Payment (Cash/Mobile)", "Credit / Partial Payment"])

            if aina == "Full Payment (Cash/Mobile)":
                lipwa = jumla_bei
                tarehe_kulipa = "None"
            else:
                lipwa = st.number_input("Amount Paid Now", min_value=0.0, max_value=jumla_bei)
                tarehe_kulipa = st.text_input("Due Date (e.g. 30/12/2026)")

            if st.button("✅ Complete Sale", type="primary"):
                deni = hesabuDeni(jumla_bei, lipwa)
                hali = "PAID" if deni == 0 else "UNPAID (CREDIT)"
                cur.execute("SELECT COUNT(*) FROM miamala WHERE user_id = %s", (uid,))
                risiti = f"INV-{1001 + cur.fetchone()[0]}"
                cur.execute(
                    "INSERT INTO miamala (user_id, risiti, siku, tarehe, jina_mteja, simu_mteja, jina_bidhaa, idadi, jumla_bei, faida_halisi, kiasi_kilicholipwa, deni_lililobaki, hali_ya_mteja, tarehe_kulipa_deni) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                    (uid, risiti, siku_leo, tarehe_leo, mteja, simu, row["jina"], idadi, jumla_bei, faida, lipwa, deni, hali, tarehe_kulipa)
                )
                cur.execute("UPDATE stock SET idadi_stock = idadi_stock - %s WHERE user_id = %s AND kodi = %s", (idadi, uid, kodi_chaguliwa))
                conn.commit()
                st.success(f"Sale completed! Receipt: {risiti}")

    # --- MENU 2: ADD STOCK ---
    elif menu_idx == 1:
        st.header(T["menus"][1])
        jina = st.text_input("Product Name")
        nunua = st.number_input("Buying Price (Cost)", min_value=0.0)
        uza = st.number_input("Selling Price", min_value=0.0)
        idadi = st.number_input("Stock Quantity", min_value=1, step=1)
        if st.button("💾 Save Product", type="primary"):
            cur.execute("SELECT COUNT(*) FROM stock WHERE user_id = %s", (uid,))
            kodi = f"PRD-{101 + cur.fetchone()[0]}"
            cur.execute(
                "INSERT INTO stock (user_id, kodi, jina, bei_kununua, bei_kuuzia, idadi_stock) VALUES (%s,%s,%s,%s,%s,%s)",
                (uid, kodi, jina, nunua, uza, idadi)
            )
            conn.commit()
            st.success(f"Product {jina} ({kodi}) added successfully!")

    # --- MENU 3: VIEW STOCK ---
    elif menu_idx == 2:
        st.header(T["menus"][2])
        df = soma_jedwali(cur, "SELECT kodi, jina, bei_kununua, bei_kuuzia, idadi_stock FROM stock WHERE user_id = %s ORDER BY id", (uid,))
        if df.empty:
            st.info("No products added yet.")
        else:
            df["Status"] = df["idadi_stock"].apply(lambda x: "LOW STOCK!" if int(x) <= 5 else "Good")
            st.dataframe(df, use_container_width=True)

    # --- MENU 4: CUSTOMERS & DEBTS ---
    elif menu_idx == 3:
        st.header(T["menus"][3])
        df = soma_jedwali(cur, "SELECT risiti, tarehe, jina_mteja, simu_mteja, deni_lililobaki, hali_ya_mteja, tarehe_kulipa_deni FROM miamala WHERE user_id = %s ORDER BY id DESC", (uid,))
        if df.empty:
            st.info("No sales records yet.")
        else:
            st.dataframe(df, use_container_width=True)
            st.error(f"TOTAL UNCOLLECTED DEBTS: {float(df['deni_lililobaki'].astype(float).sum()):,.0f}")

    # --- MENU 5: PAY DEBT ---
    elif menu_idx == 4:
        st.header(T["menus"][4])
        df_wadaiwa = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0", (uid,))
        if df_wadaiwa.empty:
            st.info("No pending customer debts.")
        else:
            chaguo = st.selectbox("Select Debtor Receipt", df_wadaiwa["risiti"] + " - " + df_wadaiwa["jina_mteja"])
            risiti_sel = chaguo.split(" - ")[0]
            row = df_wadaiwa[df_wadaiwa["risiti"] == risiti_sel].iloc[0]
            deni_sasa = float(row["deni_lililobaki"])
            st.write(f"Remaining Debt: **{deni_sasa:,.0f}**")
            lipa_sasa = st.number_input("Amount Paid Now", min_value=1.0, max_value=deni_sasa)
            if st.button("✅ Receive Payment", type="primary"):
                deni_jipya = hesabuDeni(deni_sasa, lipa_sasa)
                hali_mpya = "PAID" if deni_jipya == 0 else "UNPAID (CREDIT)"
                cur.execute("UPDATE miamala SET kiasi_kilicholipwa = kiasi_kilicholipwa + %s, deni_lililobaki = %s, hali_ya_mteja = %s WHERE user_id = %s AND risiti = %s", (lipa_sasa, deni_jipya, hali_mpya, uid, risiti_sel))
                conn.commit()
                st.success(f"Payment received! Status: {hali_mpya}")

    # --- MENU 6: SMS REMINDERS ---
    elif menu_idx == 5:
        st.header(T["menus"][5])
        df_wadaiwa = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0", (uid,))
        if df_wadaiwa.empty:
            st.info("No debtors to remind!")
        else:
            for _, r in df_wadaiwa.iterrows():
                st.text_area(f"To: {r['jina_mteja']} ({r['simu_mteja']})", f"Hello {r['jina_mteja']}, please remember to clear your balance of {float(r['deni_lililobaki']):,.0f} before {r['tarehe_kulipa_deni']}. Thank you.", height=80)

    # --- MENU 7: EXPENSES ---
    elif menu_idx == 6:
        st.header(T["menus"][6])
        maelezo = st.text_input("Expense Description")
        kiasi = st.number_input("Amount Spent", min_value=0.0)
        if st.button("💾 Save Expense", type="primary"):
            vocha = f"EXP-{random.randint(100, 999)}"
            cur.execute("INSERT INTO matumizi (user_id, vocha, siku, tarehe, maelezo, kiasi) VALUES (%s,%s,%s,%s,%s,%s)", (uid, vocha, siku_leo, tarehe_leo, maelezo, kiasi))
            conn.commit()
            st.success("Expense recorded!")

    # --- MENU 8: PROFIT & LOSS ---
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
        st.write(f"**Gross Profit:** {faida_ghafi:,.0f} | **Total Expenses:** -{matumizi_yote:,.0f}")
        if faida_halisi >= 0:
            st.success(f"NET PROFIT = +{faida_halisi:,.0f}")
        else:
            st.error(f"NET LOSS = {faida_halisi:,.0f}")

    # --- MENU 9: AI MARKET PREDICTION & PROFIT SIGNALS ---
    elif menu_idx == 8:
        st.header(T["menus"][8])
        df_m = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s ORDER BY id ASC", (uid,))
        df_s = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s", (uid,))

        if df_m.empty:
            st.info("Record at least 2 sales first to unlock AI Market Predictions & Profit Signals!")
        else:
            df_m["idadi"] = df_m["idadi"].astype(int)
            df_m["jumla_bei"] = df_m["jumla_bei"].astype(float)
            df_m["faida_halisi"] = df_m["faida_halisi"].astype(float)

                       st.subheader(T["top_prod"])
            top_df = df_m.groupby("jina_bidhaa", as_index=False).agg({"idadi": "sum", "jumla_bei": "sum", "faida_halisi": "sum"}).sort_values(by="idadi", ascending=False)
            st.bar_chart(top_df.set_index("jina_bidhaa")["idadi"])
            st.dataframe(top_df.rename(columns={"jina_bidhaa": "Product", "idadi": "Units Sold", "faida_halisi": "Profit"}), use_container_width=True)

            st.divider()
            st.subheader(T["mkt_pred"])
            siku_zilizouzwa = max(df_m["tarehe"].nunique(), 1)
            wastani_mauzo_siku = df_m["jumla_bei"].sum() / siku_zilizouzwa
            wastani_faida_siku = df_m["faida_halisi"].sum() / siku_zilizouzwa

            p1, p2, p3 = st.columns(3)
            p1.metric("Predicted Sales (Next 7 Days)", f"{wastani_mauzo_siku * 7:,.0f}")
            p2.metric("Predicted Sales (Next 30 Days)", f"{wastani_mauzo_siku * 30:,.0f}")
            p3.metric("Expected Profit (Next 30 Days)", f"{wastani_faida_siku * 30:,.0f}")

            st.divider()
            st.subheader(T["profit_sig"])
            n = len(df_m)
            if n >= 2:
                nusu = n // 2
                faida_awali = df_m.iloc[:nusu]["faida_halisi"].mean()
                faida_sasa = df_m.iloc[nusu:]["faida_halisi"].mean()
                tofauti_pct = ((faida_sasa - faida_awali) / max(faida_awali, 1)) * 100

                if tofauti_pct > 5:
                    st.success(f"{T['rising']} (+{tofauti_pct:.1f}%)")
                elif tofauti_pct < -5:
                    st.error(f"{T['falling']} ({tofauti_pct:.1f}%)")
                else:
                    st.info(f"{T['stable']} ({tofauti_pct:+.1f}%)")

                st.line_chart(df_m["faida_halisi"].reset_index(drop=True))
            else:
                st.info("Add at least 2 sales transactions to calculate profit trend signals.")

    conn.close()


