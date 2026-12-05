import streamlit as st
import psycopg2
import pandas as pd
import ctypes
import os
import random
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
# postgresql://postgres.hccrencibaijkeaxxncs:biashara2026@aws-0-eu-west-1.pooler.supabase.com:5432/postgres:
DATABASE_URL = "postgresql://postgres.hccrencibaijkeaxxncs:biashara2026@aws-0-eu-west-1.pooler.supabase.com:5432/postgres"

def get_conn():
    return psycopg2.connect(DATABASE_URL)

def pata_siku_na_tarehe():
    siku_wiki = ["Jumatatu", "Jumanne", "Jumatano", "Alhamisi", "Ijumaa", "Jumamosi", "Jumapili"]
    sasa = datetime.now()
    return siku_wiki[sasa.weekday()], sasa.strftime("%d/%m/%Y")

# --- 3. MUONEKANO WA MFUMO (UI) ---
st.set_page_config(page_title="Mfumo wa Biashara v2.0", layout="wide")
siku_leo, tarehe_leo = pata_siku_na_tarehe()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.title("🔐 MFUMO WA BIASHARA, STOCK, MADENI & SMS")
    st.caption(f"Leo ni: {siku_leo}, Tarehe: {tarehe_leo}")
    user = st.text_input("Username")
    pwd = st.text_input("Password", type="password")
    if st.button("Ingia Kwenye Mfumo"):
        if user == "ADMIN" and pwd == "biashara2026":
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("Username au Password si sahihi!")
else:
    st.sidebar.title(f"📅 {siku_leo}, {tarehe_leo}")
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
    if st.sidebar.button("Toka (Logout)"):
        st.session_state.logged_in = False
        st.rerun()

    conn = get_conn()
    cur = conn.cursor()

    # --- MENU 1: FANYA MAUZO ---
    if menu == "1. Fanya Mauzo (Cash / Mkopo)":
        st.header("🛒 Fanya Mauzo")
        df_stock = pd.read_sql("SELECT * FROM stock WHERE idadi_stock > 0", conn)
        if df_stock.empty:
            st.warning("Hakuna bidhaa kwenye stock. Ongeza bidhaa kwanza!")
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

            if st.button("Kamilisha Mauzo"):
                deni = hesabuDeni(jumla_bei, lipwa)
                hali = "HADAIWI" if deni == 0 else "ANADAIWA (BADO)"
                cur.execute("SELECT COUNT(*) FROM miamala")
                risiti = f"INV-{1001 + cur.fetchone()[0]}"

                cur.execute("""
                    INSERT INTO miamala (risiti, siku, tarehe, jina_mteja, simu_mteja, jina_bidhaa, idadi, 
                    jumla_bei, faida_halisi, kiasi_kilicholipwa, deni_lililobaki, hali_ya_mteja, tarehe_kulipa_deni)
                    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                """, (risiti, siku_leo, tarehe_leo, mteja, simu, row["jina"], idadi, jumla_bei, faida, lipwa, deni, hali, tarehe_kulipa))

                cur.execute("UPDATE stock SET idadi_stock = idadi_stock - %s WHERE kodi = %s", (idadi, kodi_chaguliwa))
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
        if st.button("Hifadhi Bidhaa"):
            cur.execute("SELECT COUNT(*) FROM stock")
            kodi = f"PRD-{101 + cur.fetchone()[0]}"
            cur.execute("INSERT INTO stock (kodi, jina, bei_kununua, bei_kuuzia, idadi_stock) VALUES (%s,%s,%s,%s,%s)",
                        (kodi, jina, nunua, uza, idadi))
            conn.commit()
            st.success(f"Bidhaa {jina} ({kodi}) imeongezwa!")

    # --- MENU 3: ANGALIA STOCK ---
    elif menu == "3. Angalia Stock Iliyopo":
        st.header("📊 Stock Iliyopo")
        df = pd.read_sql("SELECT kodi, jina, bei_kununua, bei_kuuzia, idadi_stock FROM stock ORDER BY id", conn)
        if not df.empty:
            df["Hali"] = df["idadi_stock"].apply(lambda x: "INAKWISHA!" if x <= 5 else "Nzuri")
        st.dataframe(df, use_container_width=True)

    # --- MENU 4: WATEJA NA MADENI ---
    elif menu == "4. Wateja na Madeni":
        st.header("👥 Orodha ya Wateja na Madeni")
        df = pd.read_sql("SELECT risiti, tarehe, jina_mteja, simu_mteja, deni_lililobaki, hali_ya_mteja, tarehe_kulipa_deni FROM miamala ORDER BY id DESC", conn)
        st.dataframe(df, use_container_width=True)
        if not df.empty:
            st.error(f"JUMLA YA MADENI YOTE NJE: Tsh {df['deni_lililobaki'].sum():,.0f}/=")

    # --- MENU 5: LIPA DENI ---
    elif menu == "5. Lipa Deni la Mteja":
        st.header("💵 Lipa Deni la Mteja")
        df_wadaiwa = pd.read_sql("SELECT * FROM miamala WHERE deni_lililobaki > 0", conn)
        if df_wadaiwa.empty:
            st.info("Hakuna mteja anayedaiwa kwa sasa.")
        else:
            chaguo = st.selectbox("Chagua Risiti ya Mdaiwa", df_wadaiwa["risiti"] + " - " + df_wadaiwa["jina_mteja"])
            risiti_sel = chaguo.split(" - ")[0]
            row = df_wadaiwa[df_wadaiwa["risiti"] == risiti_sel].iloc[0]

            st.write(f"Deni Lililobaki: **Tsh {row['deni_lililobaki']:,.0f}/=** | Ahadi: {row['tarehe_kulipa_deni']}")
            lipa_sasa = st.number_input("Kiasi anacholipa sasa (Tsh)", min_value=1.0, max_value=float(row["deni_lililobaki"]))

            if st.button("Pokea Malipo"):
                deni_jipya = hesabuDeni(float(row["deni_lililobaki"]), lipa_sasa)
                hali_mpya = "AMELIPA DENI" if deni_jipya == 0 else "ANADAIWA (BADO)"
                cur.execute("""
                    UPDATE miamala SET kiasi_kilicholipwa = kiasi_kilicholipwa + %s, 
                    deni_lililobaki = %s, hali_ya_mteja = %s WHERE risiti = %s
                """, (lipa_sasa, deni_jipya, hali_mpya, risiti_sel))
                conn.commit()
                st.success(f"Malipo yamepokelewa! Hali sasa: {hali_mpya}")

    # --- MENU 6: SMS ZA UKUMBUSHO ---
    elif menu == "6. SMS za Ukumbusho (Wadaiwa)":
        st.header("📲 SMS za Ukumbusho Kwa Wadaiwa")
        df_wadaiwa = pd.read_sql("SELECT * FROM miamala WHERE deni_lililobaki > 0", conn)
        if df_wadaiwa.empty:
            st.info("Hakuna wadaiwa!")
        else:
            for _, r in df_wadaiwa.iterrows():
                st.text_area(f"Kwenda: {r['jina_mteja']} ({r['simu_mteja']})",
                             f"Habari {r['jina_mteja']}, tunakukumbusha kulipa deni lako la Tsh {r['deni_lililobaki']:,.0f}/= lililotokana na {r['jina_bidhaa']} kabla ya {r['tarehe_kulipa_deni']}. Asante.",
                             height=80)

    # --- MENU 7: REKODI MATUMIZI ---
    elif menu == "7. Rekodi Matumizi":
        st.header("💸 Rekodi Matumizi")
        maelezo = st.text_input("Maelezo ya Matumizi")
