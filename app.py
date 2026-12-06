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

def pata_siku_na_tarehe():
    siku_wiki = ["Jumatatu", "Jumanne", "Jumatano", "Alhamisi", "Ijumaa", "Jumamosi", "Jumapili"]
    sasa = datetime.now()
    return siku_wiki[sasa.weekday()], sasa.strftime("%d/%m/%Y")

# --- 3. UI & LOGIN ---
st.set_page_config(page_title="Mfumo wa Biashara Pro", page_icon="🏪", layout="wide")
siku_leo, tarehe_leo = pata_siku_na_tarehe()

if "user_id" not in st.session_state:
    st.session_state.user_id = None
    st.session_state.jina_duka = ""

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
            user_new = st.text_input("Chagua Username")
            pass_new = st.text_input("Weka Password", type="password")
            pass_conf = st.text_input("Thibitisha Password", type="password")

            if st.button("Sajili Biashara Yangu", type="primary", use_container_width=True):
                if not jina_duka_new or not email_new or not user_new or not pass_new:
                    st.warning("Jaza nafasi zote!")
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
                        st.success("Hongera! Akaunti imetengenezwa. Nenda kwenye 'Ingia (Login)'.")
                    except Exception as e:
                        st.error(f"Imeshindikana: {e}")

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

    if menu == "1. Fanya Mauzo (Cash / Mkopo)":
        st.header("🛒 Fanya Mauzo")
        df_stock = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s AND idadi_stock > 0", (uid,))
        if df_stock.empty:
            st.info("Hakuna bidhaa kwenye stock. Ongeza kwanza kwenye Menu 2!")
        else:
            chaguo_bidhaa = st.selectbox("Chagua Bidhaa", df_stock["kodi"] + " - " + df_stock["jina"])
            kodi_chaguliwa = chaguo_bidhaa.split(" - ")[0]
            row = df_stock[df_stock["kodi"] == kodi_chaguliwa].iloc[0]

            st.info(f"Bei: Tsh {float(row['bei_kuuzia']):,.0f}/= | Stoo: {row['idadi_stock']}")
            idadi = st.number_input("Idadi unayouza", min_value=1, max_value=int(row["idadi_stock"]), step=1)
            jumla_bei = hesabuJumlaBei(float(row["bei_kuuzia"]), int(idadi))
            faida = hesabuFaida(float(row["bei_kuuzia"]), float(row["bei_kununua"]), int(idadi))
            st.subheader(f"Jumla: Tsh {jumla_bei:,.0f}/=")

            mteja = st.text_input("Jina la Mteja")
            simu = st.text_input("Namba ya Simu")
            aina = st.radio("Malipo", ["Analipa Yote (Cash/Simu)", "Anakopa / Analipa Nusu"])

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
                cur.execute(
                    "INSERT INTO miamala (user_id, risiti, siku, tarehe, jina_mteja, simu_mteja, jina_bidhaa, idadi, jumla_bei, faida_halisi, kiasi_kilicholipwa, deni_lililobaki, hali_ya_mteja, tarehe_kulipa_deni) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                    (uid, risiti, siku_leo, tarehe_leo, mteja, simu, row["jina"], idadi, jumla_bei, faida, lipwa, deni, hali, tarehe_kulipa)
                )
                cur.execute("UPDATE stock SET idadi_stock = idadi_stock - %s WHERE user_id = %s AND kodi = %s", (idadi, uid, kodi_chaguliwa))
                conn.commit()
                st.success(f"Mauzo yamekamilika! Risiti: {risiti}")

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
            st.success(f"Bidhaa {jina} ({kodi}) imeongezwa!")

    elif menu == "3. Angalia Stock Iliyopo":
        st.header("📊 Stock Iliyopo")
        df = soma_jedwali(cur, "SELECT kodi, jina, bei_kununua, bei_kuuzia, idadi_stock FROM stock WHERE user_id = %s ORDER BY id", (uid,))
        if df.empty:
            st.info("Bado hujaongeza bidhaa yoyote.")
        else:
            df["Hali"] = df["idadi_stock"].apply(lambda x: "INAKWISHA!" if int(x) <= 5 else "Nzuri")
            st.dataframe(df, use_container_width=True)

    elif menu == "4. Wateja na Madeni":
        st.header("👥 Orodha ya Wateja na Madeni")
        df = soma_jedwali(cur, "SELECT risiti, tarehe, jina_mteja, simu_mteja, deni_lililobaki, hali_ya_mteja, tarehe_kulipa_deni FROM miamala WHERE user_id = %s ORDER BY id DESC", (uid,))
        if df.empty:
            st.info("Hakuna kumbukumbu za mauzo bado.")
        else:
            st.dataframe(df, use_container_width=True)
            st.error(f"JUMLA YA MADENI NJE: Tsh {float(df['deni_lililobaki'].astype(float).sum()):,.0f}/=")

    elif menu == "5. Lipa Deni la Mteja":
        st.header("💵 Lipa Deni la Mteja")
        df_wadaiwa = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0", (uid,))
        if df_wadaiwa.empty:
            st.info("Hakuna mteja anayedaiwa.")
        else:
            chaguo = st.selectbox("Chagua Risiti ya Mdaiwa", df_wadaiwa["risiti"] + " - " + df_wadaiwa["jina_mteja"])
            risiti_sel = chaguo.split(" - ")[0]
            row = df_wadaiwa[df_wadaiwa["risiti"] == risiti_sel].iloc[0]
            deni_sasa = float(row["deni_lililobaki"])
            st.write(f"Deni Lililobaki: **Tsh {deni_sasa:,.0f}/=**")
            lipa_sasa = st.number_input("Kiasi anacholipa sasa (Tsh)", min_value=1.0, max_value=deni_sasa)
            if st.button("✅ Pokea Malipo", type="primary"):
                deni_jipya = hesabuDeni(deni_sasa, lipa_sasa)
                hali_mpya = "AMELIPA DENI" if deni_jipya == 0 else "ANADAIWA (BADO)"
                cur.execute("UPDATE miamala SET kiasi_kilicholipwa = kiasi_kilicholipwa + %s, deni_lililobaki = %s, hali_ya_mteja = %s WHERE user_id = %s AND risiti = %s", (lipa_sasa, deni_jipya, hali_mpya, uid, risiti_sel))
                conn.commit()
                st.success(f"Malipo yamepokelewa! Hali: {hali_mpya}")

    elif menu == "6. SMS za Ukumbusho (Wadaiwa)":
        st.header("📲 SMS za Ukumbusho Kwa Wadaiwa")
        df_wadaiwa = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0", (uid,))
        if df_wadaiwa.empty:
            st.info("Hakuna wadaiwa!")
        else:
            for _, r in df_wadaiwa.iterrows():
                st.text_area(f"Kwenda: {r['jina_mteja']} ({r['simu_mteja']})", f"Habari {r['jina_mteja']}, kumbuka kulipa deni lako la Tsh {float(r['deni_lililobaki']):,.0f}/= kabla ya {r['tarehe_kulipa_deni']}. Asante.", height=80)

    elif menu == "7. Rekodi Matumizi":
        st.header("💸 Rekodi Matumizi")
        maelezo = st.text_input("Maelezo ya Matumizi")
        kiasi = st.number_input("Kiasi (Tsh)", min_value=0.0)
        if st.button("💾 Hifadhi Matumizi", type="primary"):
            vocha = f"EXP-{random.randint(100, 999)}"
            cur.execute("INSERT INTO matumizi (user_id, vocha, siku, tarehe, maelezo, kiasi) VALUES (%s,%s,%s,%s,%s,%s)", (uid, vocha, siku_leo, tarehe_leo, maelezo, kiasi))
            conn.commit()
            st.success("Matumizi yamerekodiwa!")

    elif menu == "8. Ripoti ya Faida na Hasara":
        st.header("📈 Taarifa Kuu ya Biashara")
        df_m = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s", (uid,))
        df_e = soma_jedwali(cur, "SELECT * FROM matumizi WHERE user_id = %s", (uid,))
        mauzo_yote = float(df_m["jumla_bei"].astype(float).sum()) if not df_m.empty else 0.0
        pesa_mkononi = float(df_m["kiasi_kilicholipwa"].astype(float).sum()) if not df_m.empty else 0.0
        madeni = float(df_m["deni_lililobaki"].astype(float).sum()) if not df_m.empty else 0.0
        faida_ghafi = float(df_m["faida_halisi"].astype(float).sum()) if not df_m.empty else 0.0
        matumizi_yote = float(df_e["kiasi"].astype(float).sum()) if not df_e.empty else 0.0
        faida_halisi = hesabuFaidaKuu(faida_ghafi, matumizi_yote)

        col1, col2, col3 = st.columns(3)
        col1.metric("Jumla ya Mauzo", f"Tsh {mauzo_yote:,.0f}")
        col2.metric("Pesa Iliyokusanywa", f"Tsh {pesa_mkononi:,.0f}")
        col3.metric("Madeni Kwa Wateja", f"Tsh {madeni:,.0f}")
        st.divider()
        st.write(f"**Faida Ghafi:** Tsh {faida_ghafi:,.0f}/= | **Matumizi:** -Tsh {matumizi_yote:,.0f}/=")
        if faida_halisi >= 0:
            st.success(f"MATOKEO: FAIDA HALISI = Tsh +{faida_halisi:,.0f}/=")
        else:
            st.error(f"MATOKEO: HASARA = Tsh {faida_halisi:,.0f}/=")

    conn.close()
