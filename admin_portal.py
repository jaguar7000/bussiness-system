import streamlit as st
import psycopg2
import pandas as pd
import io
import hashlib
from datetime import datetime, timezone, timedelta

st.set_page_config(page_title="Jaguar Owner Admin Portal", page_icon="👑", layout="wide")

# --- MIPANGILIO YA ADMIN PORTAL ---
DATABASE_URL = "postgresql://postgres.hccrencibaijkeaxxncs:biashara2026@aws-0-eu-west-1.pooler.supabase.com:5432/postgres"
ADMIN_MASTER_PASSWORD = "Kisura9172@@"

def get_conn():
    return psycopg2.connect(DATABASE_URL, connect_timeout=10)

def soma_jedwali(cur, query, params=()):
    cur.execute(query, params)
    safu = [desc[0] for desc in cur.description]
    data = cur.fetchall()
    return pd.DataFrame(data, columns=safu)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def badili_kuwa_excel(df):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Jaguar_Admin_Report")
    return output.getvalue()

st.markdown("""
<style>
    .stApp { background-color: #09090B; color: #F8FAFC; }
    [data-testid="stMetricValue"] { color: #F59E0B !important; }
</style>
""", unsafe_allow_html=True)

if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False

# --- UKURASA WA KUINGIA ADMIN PEKEE ---
if not st.session_state.admin_authenticated:
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.title("👑 JAGUAR SYSTEM TZ")
        st.subheader("Private Owner Control & Repair Portal")
        pass_in = st.text_input("Enter Owner Master Password", type="password")
        if st.button("🔐 Unlock Admin Portal", type="primary", use_container_width=True):
            if pass_in == ADMIN_MASTER_PASSWORD:
                st.session_state.admin_authenticated = True
                st.rerun()
            else:
                st.error("Access Denied! Wrong Master Password.")

# --- NDANI YA ADMIN PORTAL ---
else:
    top1, top2 = st.columns([4, 1])
    with top1:
        st.title("👑 Jaguar System TZ — Owner Command Center")
    with top2:
        if st.button("🚪 Lock & Logout"):
            st.session_state.admin_authenticated = False
            st.rerun()

    conn = get_conn()
    cur = conn.cursor()

    df_users = soma_jedwali(cur, "SELECT id, jina_duka AS Shop_Name, email AS Email, username AS Username, tarehe_kujiunga AS Joined FROM watumiaji ORDER BY id DESC")
    df_sales = soma_jedwali(cur, "SELECT COUNT(*) AS miamala, COALESCE(SUM(jumla_bei),0) AS jumla_mauzo, COALESCE(SUM(faida_halisi),0) AS jumla_faida FROM miamala")
    df_stock = soma_jedwali(cur, "SELECT COUNT(*) AS bidhaa FROM stock")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Registered Shops", len(df_users))
    m2.metric("Total Products Tracked", int(df_stock.iloc[0]["bidhaa"]))
    m3.metric("Total Transactions", int(df_sales.iloc[0]["miamala"]))
    m4.metric("System Sales Volume", f"Tsh {float(df_sales.iloc[0]['jumla_mauzo']):,.0f}")

    st.divider()
    tab_shops, tab_fix, tab_health = st.tabs(["🏢 All Registered Businesses", "🛠️ Fix & Support Customer Accounts", "🩺 System Health & Database"])

    with tab_shops:
        st.dataframe(df_users, use_container_width=True, hide_index=True)
        if not df_users.empty:
            st.download_button("📥 Export All Businesses (Excel)", data=badili_kuwa_excel(df_users), file_name="Jaguar_Registered_Businesses.xlsx")

    with tab_fix:
        if df_users.empty:
            st.info("No businesses registered yet.")
        else:
            chagua = st.selectbox("Select Business Account to Manage/Fix", df_users["id"].astype(str) + " - " + df_users["shop_name"] + " (" + df_users["username"] + ")")
            target_id = int(chagua.split(" - ")[0])

            c1, c2 = st.columns(2)
            with c1:
                new_shop = st.text_input("Rename / Fix Shop Name", placeholder="Andika jina sahihi la biashara...")
                if st.button("✏️ Update Business Name"):
                    if new_shop.strip():
                        cur.execute("UPDATE watumiaji SET jina_duka = %s WHERE id = %s", (new_shop.strip(), target_id))
                        conn.commit()
                        st.success("Business name updated!")
                        st.rerun()

            with c2:
                new_pass = st.text_input("Reset Customer Password", type="password", placeholder="Weka password mpya...")
                if st.button("🔑 Force Reset Password"):
                    if new_pass.strip():
                        cur.execute("UPDATE watumiaji SET password_hash = %s, otp_code = NULL WHERE id = %s", (hash_password(new_pass.strip()), target_id))
                        conn.commit()
                        st.success("Password reset successfully!")

            st.divider()
            st.warning("⚠️ Danger Zone: Only delete test or broken accounts.")
            if st.button("🗑️ Delete Selected Business Account", type="primary"):
                cur.execute("DELETE FROM stock WHERE user_id = %s", (target_id,))
                cur.execute("DELETE FROM miamala WHERE user_id = %s", (target_id,))
                cur.execute("DELETE FROM matumizi WHERE user_id = %s", (target_id,))
                cur.execute("DELETE FROM watumiaji WHERE id = %s", (target_id,))
                conn.commit()
                st.success("Account and all associated data deleted.")
                st.rerun()

    with tab_health:
        st.success("✅ Database Connection (Supabase PostgreSQL): ONLINE")
        st.info(f"🕒 Server Time (UTC): {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}")
        if st.button("🧹 Clean Idle Database Connections"):
            cur.execute("SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname = 'postgres' AND pid <> pg_backend_pid() AND state = 'idle in transaction';")
            conn.commit()
            st.success("Idle connections cleaned!")

    conn.close()
