import streamlit as st
import psycopg2
import pandas as pd
import ctypes
import os
import random
import hashlib
from datetime import datetime

# --- 1. INJINI YA MAHESABU (C++ MTANDAONI / PYTHON WINDOWS) ---
if os.name != "nt" and os.path.exists("injini.cpp") and not os.path.exists("injini.so"):
    os.system("g++ -shared -fPIC -o injini.so injini.cpp")

if os.path.exists("injini.so") or os.path.exists("injini.dll"):
    lib_name = "injini.dll" if os.name == "nt" else "./injini.so"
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

# --- 2. UNGANISHA NA SUPABASE (POSTGRESQL) ---
# WEKA LINK YAKO YA SUPABASE YENYE PASSWORD YAKO HAPA CHINI:
DATABASE_URL = "postgresql://postgres.hccrencibaijkeaxxncs:biashara2026@aws-0-eu-west-1.pooler.supabase.com:5432/postgres"

def get_conn():
    return psycopg2.connect(DATABASE_URL)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def pata_siku_na_tarehe():
    siku_wiki = ["Jumatatu", "Jumanne", "Jumatano", "Alhamisi", "Ijumaa", "Jumamosi", "Jumapili"]
    sasa = datetime.now()
    return siku_wiki[sasa.weekday()], sasa.strftime("%d/%m/%Y")

# --- 3. MPANGILIO WA UKURASA & CSS YA BUTTONS ---
st.set_page_config(page_title="Mfumo wa Biashara Pro", page_icon="🏪", layout="wide")

st.markdown("""
    <style>
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
        padding: 0.5rem 1.2rem;
    }
    </style>
""", unsafe_allow_html=True)

siku_leo, tarehe_leo = pata_siku_na_tarehe()

if "user_id" not in st.session_state:
    st.session_state.user_id = None
    st.session_state.jina_duka = ""

# --- 4. UKURASA WA LOGIN NA USAJILI (SIGN UP) ---
if st.session_state.user_id is None:
    col_l, col_c, col_r = st.columns([1, 2, 1])
    with col_c:
        if os.path.exists("logo.png"):
            st.image("logo.png", width=130)
        st.title("🏪 MFUMO WA BIASHARA & STOCK")
        st.caption(f"Leo ni: {siku_leo}, Tarehe: {tarehe_leo}")

        tab_login, tab_signup = st.tabs(["🔐 Ingia (Login)", "📝 Fungua Akaunti Mpya (Sign Up)"])

        with tab_login:
            username_in = st.text_input("Username", key="login_user")
            password_in = st.text_input("Password", type="password", key="login_pass")
            if st.button("Ingia Kwenye Akaunti", type="primary", use_container_width=True):
                conn = get_conn()
                cur = conn.cursor()
                cur.execute(
                    "SELECT id, jina_duka FROM watumiaji WHERE username = %s AND password_hash = %s",
                    (username_in.strip(), hash_password(password_in))
                )
                user_row = cur.fetchone()
                conn.close()
                if user_row:
                    st.session_state.user_id = user_row[0]
                    st.session_state.jina_duka = user_row[1]
                    st.rerun()
                else:
                    st.error("Username au Password si sahihi!")

        with tab_signup:
            jina_duka_new = st.text_input("Jina la Biashara / Duka Lako")
            email_new = st.text_input("Barua Pepe (Email)")
            user_new = st.text_input("Chagua Username (kwa ajili ya kuingia)")
            pass_new = st.text_input("Weka Password", type="password")
            pass_conf = st.text_input("Thibitisha Password", type="password")

            if st.button("Sajili Biashara Yangu", type="primary", use_container_width=True):
                if not jina_duka_new or not email_new or not user_new or not pass_new:
                    st.warning("Tafadhali jaza nafasi zote!")
                elif pass_new != pass_conf:
                    st.error("Password hazifanani!")
                else:
                    try:
                        conn = get_conn()
                        cur = conn.cursor()
                        cur.execute(
                            "INSERT INTO watumiaji (jina_duka, email, username, password_hash) VALUES (%s, %s, %s, %s)",
                            (jina_duka_new.strip(), email_new.strip(), user_new.strip(), hash_password(pass_new))
                        )
                        conn.commit()
                        conn.close()
                        st.success("Hongera! Akaunti yako imetengenezwa. Nenda kwenye tab ya 'Ingia (Login)' uanze kutumia.")
                    except Exception:
                        st.error("Username au Email hiyo tayari imeshatumika na mtu mwingine!")

# --- 5. NDANI YA MFUMO WA MTEJA (DATA ZAKE PEKEE) ---
else:
    uid = st.session_state.user_id
    if os.path.exists("logo.png"):
        st.sidebar.image("logo.png", width=120)
    st.sidebar.title(f"🏪 {st.session_state.jina_duka}")
    st.sidebar.caption(f"📅 {siku_leo}, {tarehe_leo}")

    menu = st.sidebar.radio("MENU KUU:", [
        "1. Fanya Mauzo (Cash / Mkopo)",
        "2. Ongeza Bidhaa Kwenye Stock",
        "3. Angalia Stock Iliyopo",
        "4. Wateja na Madeni",
        "5. Lipa Deni la Mteja",
        "6. SMS za Ukumbusho (Wadaiwa)",
        "7. Rekodi Matumizi",
        "8. Ripoti ya Faida na Hasara"
    ])

    st.sidebar.divider()
    if st.sidebar.button("🚪 Toka (Logout)", use_container_width=True):
        st.session_state.user_id = None
        st.session_state.jina_duka = ""
        st.rerun()

    conn = get_conn()
    cur = conn.cursor()

    # --- MENU 1: FANYA MAUZO ---
    if menu == "1. Fanya Mauzo (Cash / Mkopo)":
        st.header("🛒 Fanya Mauzo")
        df_stock = pd.read_sql("SELECT * FROM stock WHERE user_id = %s AND idadi_stock > 0", conn, params=(uid,))
        if df_stock.empty:
            st.warning("Hakuna bidhaa kwenye stock yako. Ongeza bidhaa kwanza kwenye Menu 2!")
        else:
            chaguo_bidhaa = st.selectbox("Chagua Bidhaa", df_stock["kodi"] + " - " + df_stock["jina"])
            kodi_chaguliwa = chaguo_bidhaa.split(" - ")[0]
            row = df_stock[df_stock["kodi"] == kodi_chaguliwa].iloc[0]

            st.info(f"Bei ya Kuuzia: Tsh {row['bei_kuuzia']:,.0f}/= | Zilizopo Stoo: {row['idadi_stock']}")
            idadi = st.number_input("Idadi unayouza", min_value=1, max_value=int(row["idadi_stock"]), step=1)
            
            jumla_bei = hesabuJumlaBei(float(row["bei_kuuzia"]), int(idadi))
            faida = hesabuFaida(float(row["bei_kuuzia"]), float(row["bei_kununua"]), int(idadi))
            st.subheader(f"Jumla ya Kulipa: Tsh {jumla_bei:,.0f}/=")

            mteja = st.text_input("Jina la Mteja")
            simu = st.text_input("Namba ya Simu (mfano 0712345678)")
            aina = st.radio("Aina ya Malipo", ["Analipa Yote (Cash/Simu)", "Anakopa / Analipa Nusu"])

            if aina == "Analipa Yote (Cash/Simu)":
                lipwa = jumla_bei
                tarehe_kulipa = "Hakuna"
            else:
                lipwa = st.number_input("Kiasi alichotanguliza (Tsh)", min_value=0.0, max_value=jumla_bei)
                tarehe_kulipa = st.text_input("Tarehe ya Kulipa Deni (mfano 30/12/2026)")

            if st.button("✅ Kamilisha Mauzo", type="primary"):
                deni = hesabuDeni(jumla_bei, lipwa)
                hali = "HADAIWI" if deni == 0 else "ANADAIWA (BADO)"
                cur.execute("SELECT COUNT(*) FROM miamala WHERE user_id = %s", (uid,))
                risiti = f"INV-{1001 + cur.fetchone()[0]}"

                cur.execute("""
                    INSERT INTO miamala (user_id, risiti, siku, tarehe, jina_mteja, simu_mteja, jina_bidhaa, idadi, 
                    jumla_bei, faida_halisi, kiasi_kilicholipwa, deni_lililobaki, hali_ya_mteja, tarehe_kulipa_deni)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """, (uid, risiti, siku_leo, tarehe_leo, mteja, simu, row["jina"], idadi, jumla_bei, faida, lipwa, deni, hali, tarehe_kulipa))

                cur.execute("UPDATE stock SET idadi_stock = idadi_stock - %s WHERE user_id = %s AND kodi = %s", (idadi, uid, kodi_chaguliwa))
                conn.commit()
                st.success(f"Mauzo yamekamilika! Risiti: {risiti}")
                if deni > 0:
                    st.warning(f"SMS KWA {simu}: Habari {mteja}, unadaiwa Tsh {deni:,.0f}/= kwa ununuzi wa {row['jina']}. Lipa kabla ya {tarehe_kulipa}.")

    # --- MENU 2: ONGEZA BIDHAA ---
    elif menu == "2. Ongeza Bidhaa Kwenye Stock":
        st.header("📦 Ongeza Bidhaa Mpya")
        jina = st.text_input("Jina la Bidhaa")
        nunua = st.number_input("Bei ya Kununua (Tsh)", min_value=0.0)
        uza = st.number_input("Bei ya Kuuzia (Tsh)", min_value=0.0)
        idadi = st.number_input("Idadi Stoo", min_value=1, step=1)
        if st.button("💾 Hifadhi Bidhaa", type="primary"):
            cur.execute("SELECT COUNT(*) FROM stock WHERE user_id = %s", (uid,))
            kodi = f"PRD-{101 + cur.fetchone()[0]}"
            cur.execute(
                "INSERT INTO stock (user_id, kodi, jina, bei_kununua, bei_kuuzia, idadi_stock) VALUES (%s,%s,%s,%s,%s,%s)",
                (uid, kodi, jina, nunua, uza, idadi)
            )
            conn.commit()
            st.success(f"Bidhaa {jina} ({kodi}) imeongezwa kwenye stock yako!")
