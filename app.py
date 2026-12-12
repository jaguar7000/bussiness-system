import hashlib
import io
import os
import random
import smtplib
import urllib.parse
from datetime import datetime, timedelta, timezone
from email.mime.text import MIMEText

import pandas as pd
import psycopg2
import streamlit as st
from fpdf import FPDF

st.set_page_config(page_title="Jaguar System TZ", page_icon="🐆", layout="wide")


def pata_siri(jina):
    val = os.environ.get(jina)
    if val:
        return val
    try:
        return st.secrets[jina]
    except Exception:
        return ""


DATABASE_URL = pata_siri("DATABASE_URL")
SENDER_EMAIL = pata_siri("SENDER_EMAIL")
SENDER_PASSWORD = pata_siri("SENDER_PASSWORD")


def get_conn():
    return psycopg2.connect(DATABASE_URL, connect_timeout=10)


def soma_jedwali(cur, query, params=()):
    cur.execute(query, params)
    safu = [desc[0] for desc in cur.description]
    return pd.DataFrame(cur.fetchall(), columns=safu)


def onyesha_jedwali(df):
    html = df.to_html(index=False, classes="gold-tbl", border=0)
    st.markdown(f"<div style='overflow-x:auto;'>{html}</div>", unsafe_allow_html=True)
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
        msg = MIMEText(f"Jaguar System TZ OTP: {otp_code}\n\nUse this code to reset your password.")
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
    pdf.cell(0, 10, str(duka).upper().encode("latin1", "replace").decode("latin1"), ln=True, align="C")
    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 8, f"Receipt: {risiti} | {muda_kamili}".encode("latin1", "replace").decode("latin1"), ln=True, align="C")
    pdf.ln(5)
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, f"Customer: {mteja} ({simu})".encode("latin1", "replace").decode("latin1"), ln=True)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(90, 8, "Product", 1)
    pdf.cell(30, 8, "Qty", 1)
    pdf.cell(70, 8, "Total", 1, ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.cell(90, 8, str(bidhaa).encode("latin1", "replace").decode("latin1"), 1)
    pdf.cell(30, 8, str(idadi), 1)
    pdf.cell(70, 8, f"{jumla:,.0f}", 1, ln=True)
    pdf.ln(5)
    pdf.cell(0, 8, f"Paid: {lipwa:,.0f} | Balance: {deni:,.0f}", ln=True)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, f"Status: {hali}", ln=True)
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


def hesabuJumlaBei(beiKuuzia, idadi):
    return float(beiKuuzia * idadi)


def hesabuFaida(beiKuuzia, beiKununua, idadi):
    return float((beiKuuzia - beiKununua) * idadi)


def hesabuDeni(jumlaBei, kiasiKilicholipwa):
    d = round(float(jumlaBei) - float(kiasiKilicholipwa), 2)
    return 0.0 if d <= 0 else float(d)


def hesabuFaidaKuu(faidaGhafi, jumlaMatumizi):
    return float(faidaGhafi - jumlaMatumizi)
LANG = {
    "English": {
        "btn_reg": "📝 Register (New User)",
        "btn_log": "🔐 Sign In (Already have an account)",
        "reset_tab": "🔑 Forgot Password (OTP)",
        "user": "Username",
        "pass": "Password",
        "login_btn": "Sign In",
        "shop_name": "Business / Shop Name",
        "email": "Email Address",
        "conf_pass": "Confirm Password",
        "signup_btn": "Create Account",
        "reg_ok": "✅ Account created! Please Sign In now.",
        "login_err": "Invalid Username or Password!",
        "fill_all": "Please fill in all fields!",
        "pass_err": "Passwords do not match!",
        "logout": "🚪 Logout",
        "tour_lbl": "🧭 Guiding Tour",
        "tour_txt": "1: Sale • 2: Stock/Restock • 3: Capital • 4-6: Debts • 7-8: Expenses & Profit • 9: Forecast",
        "help_lbl": "❓ Help",
        "help_txt": "Amounts accept commas (15,000). Use Menu 2 Restock to track old vs new stock.",
        "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
        "time_w": "Time",
        "menus": [
            "1. Make a Sale & PDF Receipt",
            "2. Add / Restock Product",
            "3. Stock & Capital Valuation (Old vs New)",
            "4. Customers, Debts & Payment Logs",
            "5. Pay Customer Debt & Send SMS",
            "6. Debt Reminder SMS",
            "7. Record Daily Expenses",
            "8. Capital, Daily Profit & Product Cost Report",
            "9. AI Market Prediction & Signals",
        ],
        "no_stock": "No products in stock. Add products first in Menu 2!",
        "sel_prod": "Select Product",
        "price": "Price",
        "avail": "Available",
        "qty": "Quantity",
        "total": "Total",
        "cust": "Customer Name",
        "phone": "Phone Number",
        "pay_type": "Payment Type",
        "full_pay": "Full Payment (Paid)",
        "part_pay": "Credit / Partial Payment",
        "amt_paid": "Amount Paid Now",
        "due_dt": "Due Date (DD/MM/YYYY)",
        "btn_sale": "✅ Complete Sale & Generate PDF",
        "overpay": "Amount paid cannot exceed total amount!",
        "sale_ok": "Sale Completed!",
        "dl_pdf": "📄 Download Receipt (PDF)",
        "stk_act": "Select Stock Action:",
        "new_p": "🆕 New Product",
        "restk": "🔄 Restock Existing Product",
        "p_name": "Product Name",
        "buy_p": "Buying Price (Unit Cost)",
        "sell_p": "Selling Price",
        "init_q": "Initial Stock Quantity",
        "save_p": "💾 Save New Product & Capital",
        "add_q": "Quantity to Add",
        "new_buy": "New Buying Price (leave blank if unchanged)",
        "save_rstk": "🔄 Save Restock",
        "dl_xl": "📥 Download Report (Excel)",
        "no_debt": "🎉 All customers have cleared their debts!",
        "sel_rec": "Select Customer Receipt",
        "rem_debt": "Remaining Debt",
        "pay_debt": "✅ Confirm Debt Payment & Generate SMS",
        "exp_desc": "Expense Description",
        "exp_amt": "Amount Spent",
        "save_exp": "💾 Save Daily Expense",
        "rec_exp": "📋 Recent Daily Expenses",
        "cap_ov": "💼 Capital & Today's Financial Overview",
        "tot_cap": "Total Invested Capital",
        "cur_stk": "Current Stock Value",
        "cogs": "Sold Goods Cost (COGS)",
        "td_sales": "Today's Sales",
        "td_cogs": "Today's Goods Cost",
        "td_exp": "Today's Expenses",
        "td_prof": "Today's Net Profit",
        "d_prod": "📦 Daily Cost & Profit Per Product",
        "top_p": "🔥 Top Selling Products",
        "fcast": "🔮 Next 30 Days Market Forecast",
        "n7": "Next 7 Days Sales",
        "n30": "Next 30 Days Sales",
        "n30_p": "Next 30 Days Profit",
        "sig": "📈 Profit Trend Signals",
    },
    "Kiswahili": {
        "btn_reg": "📝 Jisajili (Mtumiaji Mpya)",
        "btn_log": "🔐 Ingia (Tayari una akaunti)",
        "reset_tab": "🔑 Sahau Password (OTP)",
        "user": "Username",
        "pass": "Password",
        "login_btn": "Ingia Kwenye Akaunti",
        "shop_name": "Jina la Biashara / Duka",
        "email": "Barua Pepe (Email)",
        "conf_pass": "Thibitisha Password",
        "signup_btn": "Fungua Akaunti",
        "reg_ok": "✅ Akaunti imefunguliwa! Tafadhali ingia sasa.",
        "login_err": "Username au Password si sahihi!",
        "fill_all": "Tafadhali jaza nafasi zote!",
        "pass_err": "Password hazifanani!",
        "logout": "🚪 Toka (Logout)",
        "tour_lbl": "🧭 Mwongozo (Guiding Tour)",
        "tour_txt": "1: Mauzo • 2: Stock/Restock • 3: Mtaji • 4-6: Madeni • 7-8: Matumizi & Faida • 9: Utabiri",
        "help_lbl": "❓ Msaada (Help)",
        "help_txt": "Kiasi kinakubali koma (15,000). Tumia Menu 2 Restock kutenganisha stock ya zamani na mpya.",
        "days": ["Jumatatu", "Jumanne", "Jumatano", "Alhamisi", "Ijumaa", "Jumamosi", "Jumapili"],
        "time_w": "Saa",
        "menus": [
            "1. Mauzo & Risiti PDF",
            "2. Ongeza / Restock",
            "3. Stock & Mtaji (Zamani vs Mpya)",
            "4. Wateja, Madeni & Muda",
            "5. Lipa Deni & WhatsApp",
            "6. Ukumbusho Madeni",
            "7. Matumizi ya Siku",
            "8. Mtaji, Faida & Gharama za Bidhaa",
            "9. Utabiri wa Soko & Dalili",
        ],
        "no_stock": "Hakuna bidhaa kwenye stock. Ongeza kwanza kwenye Menu 2!",
        "sel_prod": "Chagua Bidhaa",
        "price": "Bei",
        "avail": "Zilizopo",
        "qty": "Idadi",
        "total": "Jumla",
        "cust": "Jina la Mteja",
        "phone": "Namba ya Simu",
        "pay_type": "Aina ya Malipo",
        "full_pay": "Malipo Kamili (Paid)",
        "part_pay": "Mkopo / Malipo Nusu",
        "amt_paid": "Kiasi Kilicholipwa Sasa",
        "due_dt": "Tarehe ya Kulipa (DD/MM/YYYY)",
        "btn_sale": "✅ Kamilisha Mauzo & PDF",
        "overpay": "Kiasi kilicholipwa hakiwezi kuzidi jumla!",
        "sale_ok": "Mauzo yamekamilika!",
        "dl_pdf": "📄 Pakua Risiti (PDF)",
        "stk_act": "Chagua Hatua ya Stock:",
        "new_p": "🆕 Bidhaa Mpya",
        "restk": "🔄 Ongeza Mzigo (Restock)",
        "p_name": "Jina la Bidhaa",
        "buy_p": "Bei ya Kununua (Moja)",
        "sell_p": "Bei ya Kuuzia",
        "init_q": "Idadi ya Kwanza",
        "save_p": "💾 Hifadhi Bidhaa & Mtaji",
        "add_q": "Idadi ya Kuongeza",
        "new_buy": "Bei Mpya ya Kununua (acha wazi kama haijabadilika)",
        "save_rstk": "🔄 Hifadhi Restock",
        "dl_xl": "📥 Pakua Ripoti (Excel)",
        "no_debt": "🎉 Hakuna mteja mwenye deni!",
        "sel_rec": "Chagua Risiti ya Mteja",
        "rem_debt": "Deni Lililobaki",
        "pay_debt": "✅ Thibitisha Malipo & SMS",
        "exp_desc": "Maelezo ya Matumizi",
        "exp_amt": "Kiasi Kilichotumika",
        "save_exp": "💾 Hifadhi Matumizi",
        "rec_exp": "📋 Matumizi ya Hivi Karibuni",
        "cap_ov": "💼 Mtaji & Muhtasari wa Leo",
        "tot_cap": "Mtaji Wote Uliowekwa",
        "cur_stk": "Thamani ya Stock Iliyopo",
        "cogs": "Gharama ya Bidhaa Zilizouzwa",
        "td_sales": "Mauzo ya Leo",
        "td_cogs": "Gharama ya Bidhaa Leo",
        "td_exp": "Matumizi ya Leo",
        "td_prof": "Faida Halisi ya Leo",
        "d_prod": "📦 Gharama & Faida ya Kila Bidhaa Kwa Siku",
        "top_p": "🔥 Bidhaa Zinazouzwa Zaidi",
        "fcast": "🔮 Utabiri wa Siku 30",
        "n7": "Mauzo Siku 7 Zijazo",
        "n30": "Mauzo Siku 30 Zijazo",
        "n30_p": "Faida Siku 30 Zijazo",
        "sig": "📈 Dalili za Mwenendo wa Faida",
    },
    "हिन्दी (Hindi)": {
        "btn_reg": "📝 नया खाता (नया उपयोगकर्ता)",
        "btn_log": "🔐 लॉगिन (पहले से खाता है)",
        "reset_tab": "🔑 पासवर्ड रीसेट (OTP)",
        "user": "यूज़रनेम",
        "pass": "पासवर्ड",
        "login_btn": "लॉगिन करें",
        "shop_name": "दुकान / व्यवसाय का नाम",
        "email": "ईमेल पता",
        "conf_pass": "पासवर्ड की पुष्टि करें",
        "signup_btn": "खाता बनाएं",
        "reg_ok": "✅ खाता बन गया! अब लॉगिन करें।",
        "login_err": "यूज़रनेम या पासवर्ड गलत है!",
        "fill_all": "कृपया सभी फ़ील्ड भरें!",
        "pass_err": "पासवर्ड मेल नहीं खाते!",
        "logout": "🚪 लॉगआउट",
        "tour_lbl": "🧭 गाइडिंग टूर",
        "tour_txt": "1: बिक्री • 2: स्टॉक/रीस्टॉक • 3: पूंजी • 4-6: उधार • 7-8: खर्च और लाभ • 9: पूर्वानुमान",
        "help_lbl": "❓ सहायता",
        "help_txt": "राशि में कॉमा चलेगा (15,000)। पुराने बनाम नए स्टॉक के लिए मेनू 2 रीस्टॉक चुनें।",
        "days": ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"],
        "time_w": "समय",
        "menus": [
            "1. बिक्री और PDF रसीद",
            "2. उत्पाद जोड़ें / रीस्टॉक",
            "3. स्टॉक और पूंजी (पुराना बनाम नया)",
            "4. ग्राहक, उधार और भुगतान समय",
            "5. उधार चुकाएं और SMS",
            "6. उधार अनुस्मारक SMS",
            "7. दैनिक खर्च दर्ज करें",
            "8. पूंजी, दैनिक लाभ और लागत रिपोर्ट",
            "9. AI बाजार पूर्वानुमान",
        ],
        "no_stock": "स्टॉक खाली है। पहले मेनू 2 में उत्पाद जोड़ें!",
        "sel_prod": "उत्पाद चुनें",
        "price": "कीमत",
        "avail": "उपलब्ध",
        "qty": "मात्रा",
        "total": "कुल",
        "cust": "ग्राहक का नाम",
        "phone": "फ़ोन नंबर",
        "pay_type": "भुगतान प्रकार",
        "full_pay": "पूरा भुगतान (Paid)",
        "part_pay": "उधार / आंशिक भुगतान",
        "amt_paid": "अभी चुकाई गई राशि",
        "due_dt": "देय तिथि (DD/MM/YYYY)",
        "btn_sale": "✅ बिक्री पूरी करें और PDF बनाएं",
        "overpay": "चुकाई गई राशि कुल से अधिक नहीं हो सकती!",
        "sale_ok": "बिक्री पूरी हुई!",
        "dl_pdf": "📄 रसीद डाउनलोड करें (PDF)",
        "stk_act": "स्टॉक कार्रवाई चुनें:",
        "new_p": "🆕 नया उत्पाद",
        "restk": "🔄 मौजूदा स्टॉक बढ़ाएं",
        "p_name": "उत्पाद का नाम",
        "buy_p": "खरीद मूल्य (प्रति इकाई)",
        "sell_p": "बिक्री मूल्य",
        "init_q": "शुरुआती मात्रा",
        "save_p": "💾 उत्पाद और पूंजी सहेजें",
        "add_q": "जोड़ने की मात्रा",
        "new_buy": "नया खरीद मूल्य (बदला न हो तो खाली छोड़ें)",
        "save_rstk": "🔄 रीस्टॉक सहेजें",
        "dl_xl": "📥 रिपोर्ट डाउनलोड करें (Excel)",
        "no_debt": "🎉 सभी ग्राहकों का उधार चुकता हो गया है!",
        "sel_rec": "ग्राहक रसीद चुनें",
        "rem_debt": "बकाया उधार",
        "pay_debt": "✅ भुगतान दर्ज करें और SMS बनाएं",
        "exp_desc": "खर्च का विवरण",
        "exp_amt": "खर्च की राशि",
        "save_exp": "💾 दैनिक खर्च सहेजें",
        "rec_exp": "📋 हाल के दैनिक खर्च",
        "cap_ov": "💼 पूंजी और आज का सारांश",
        "tot_cap": "कुल निवेशित पूंजी",
        "cur_stk": "मौजूदा स्टॉक मूल्य",
        "cogs": "बिके माल की लागत (COGS)",
        "td_sales": "आज की बिक्री",
        "td_cogs": "आज के माल की लागत",
        "td_exp": "आज का खर्च",
        "td_prof": "आज का शुद्ध लाभ",
        "d_prod": "📦 प्रति उत्पाद दैनिक लागत और लाभ",
        "top_p": "🔥 सबसे ज्यादा बिकने वाले उत्पाद",
        "fcast": "🔮 अगले 30 दिनों का अनुमान",
        "n7": "अगले 7 दिन की बिक्री",
        "n30": "अगले 30 दिन की बिक्री",
        "n30_p": "अगले 30 दिन का लाभ",
        "sig": "📈 लाभ रुझान संकेत",
    },
    "中文 (Chinese)": {
        "btn_reg": "📝 注册（新用户）",
        "btn_log": "🔐 登录（已有账号）",
        "reset_tab": "🔑 忘记密码 (OTP)",
        "user": "用户名",
        "pass": "密码",
        "login_btn": "登录",
        "shop_name": "店铺 / 公司名称",
        "email": "电子邮箱",
        "conf_pass": "确认密码",
        "signup_btn": "创建账号",
        "reg_ok": "✅ 注册成功！请立即登录。",
        "login_err": "用户名或密码错误！",
        "fill_all": "请填写所有字段！",
        "pass_err": "两次输入的密码不一致！",
        "logout": "🚪 退出",
        "tour_lbl": "🧭 操作引导",
        "tour_txt": "1: 销售 • 2: 新增/补货 • 3: 资本 • 4-6: 欠款 • 7-8: 支出与利润 • 9: 预测",
        "help_lbl": "❓ 帮助",
        "help_txt": "金额支持逗号 (15,000)。在菜单 2 选择补货可区分旧库存与新库存。",
        "days": ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"],
        "time_w": "时间",
        "menus": [
            "1. 销售与 PDF 小票",
            "2. 新增商品 / 补货",
            "3. 库存与资本（旧库存 vs 新库存）",
            "4. 客户、欠款与付款时间",
            "5. 客户还款与短信",
            "6. 催款短信",
            "7. 记录每日支出",
            "8. 资本、日利润与商品成本报表",
            "9. AI 市场预测与信号",
        ],
        "no_stock": "暂无库存，请先在菜单 2 添加商品！",
        "sel_prod": "选择商品",
        "price": "单价",
        "avail": "可用库存",
        "qty": "数量",
        "total": "合计",
        "cust": "客户姓名",
        "phone": "电话号码",
        "pay_type": "付款方式",
        "full_pay": "全额付款 (Paid)",
        "part_pay": "赊账 / 部分付款",
        "amt_paid": "本次实付金额",
        "due_dt": "到期日 (DD/MM/YYYY)",
        "btn_sale": "✅ 完成销售并生成 PDF",
        "overpay": "实付金额不能超过总额！",
        "sale_ok": "销售已完成！",
        "dl_pdf": "📄 下载小票 (PDF)",
        "stk_act": "选择库存操作：",
        "new_p": "🆕 新商品",
        "restk": "🔄 现有商品补货",
        "p_name": "商品名称",
        "buy_p": "进货单价",
        "sell_p": "销售单价",
        "init_q": "初始数量",
        "save_p": "💾 保存商品与资本",
        "add_q": "补货数量",
        "new_buy": "新进货价（未变请留空）",
        "save_rstk": "🔄 保存补货",
        "dl_xl": "📥 下载报表 (Excel)",
        "no_debt": "🎉 所有客户已结清欠款！",
        "sel_rec": "选择客户小票",
        "rem_debt": "剩余欠款",
        "pay_debt": "✅ 确认还款并生成短信",
        "exp_desc": "支出说明",
        "exp_amt": "支出金额",
        "save_exp": "💾 保存每日支出",
        "rec_exp": "📋 最近每日支出",
        "cap_ov": "💼 资本与今日财务概览",
        "tot_cap": "总投入资本",
        "cur_stk": "当前库存价值",
        "cogs": "已售商品成本 (COGS)",
        "td_sales": "今日销售额",
        "td_cogs": "今日商品成本",
        "td_exp": "今日支出",
        "td_prof": "今日净利润",
        "d_prod": "📦 各商品每日成本与利润",
        "top_p": "🔥 热销商品",
        "fcast": "🔮 未来 30 天市场预测",
        "n7": "未来 7 天销售额",
        "n30": "未来 30 天销售额",
        "n30_p": "未来 30 天利润",
        "sig": "📈 利润趋势信号",
    },
    "Français (French)": {
        "btn_reg": "📝 S'inscrire (nouveau)",
        "btn_log": "🔐 Connexion (déjà inscrit)",
        "reset_tab": "🔑 Mot de passe oublié (OTP)",
        "user": "Utilisateur",
        "pass": "Mot de passe",
        "login_btn": "Se connecter",
        "shop_name": "Nom de la boutique",
        "email": "Adresse e-mail",
        "conf_pass": "Confirmer le mot de passe",
        "signup_btn": "Créer un compte",
        "reg_ok": "✅ Compte créé ! Connectez-vous maintenant.",
        "login_err": "Identifiant ou mot de passe incorrect !",
        "fill_all": "Veuillez remplir tous les champs !",
        "pass_err": "Les mots de passe ne correspondent pas !",
        "logout": "🚪 Déconnexion",
        "tour_lbl": "🧭 Guide rapide",
        "tour_txt": "1: Vente • 2: Stock/Réappro • 3: Capital • 4-6: Dettes • 7-8: Dépenses & Profit • 9: Prévision",
        "help_lbl": "❓ Aide",
        "help_txt": "Les montants acceptent les virgules (15,000). Menu 2 Réappro sépare l'ancien et le nouveau stock.",
        "days": ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"],
        "time_w": "Heure",
        "menus": [
            "1. Vente & reçu PDF",
            "2. Ajouter / réapprovisionner",
            "3. Stock & capital (ancien vs nouveau)",
            "4. Clients, dettes & horaires",
            "5. Payer une dette & SMS",
            "6. SMS de rappel",
            "7. Dépenses quotidiennes",
            "8. Capital, profit & coût produit",
            "9. Prévision marché IA",
        ],
        "no_stock": "Aucun produit en stock. Ajoutez-en au menu 2 !",
        "sel_prod": "Choisir un produit",
        "price": "Prix",
        "avail": "Disponible",
        "qty": "Quantité",
        "total": "Total",
        "cust": "Nom du client",
        "phone": "Téléphone",
        "pay_type": "Type de paiement",
        "full_pay": "Paiement complet (Paid)",
        "part_pay": "Crédit / paiement partiel",
        "amt_paid": "Montant payé",
        "due_dt": "Échéance (DD/MM/YYYY)",
        "btn_sale": "✅ Valider la vente & PDF",
        "overpay": "Le montant payé dépasse le total !",
        "sale_ok": "Vente enregistrée !",
        "dl_pdf": "📄 Télécharger le reçu (PDF)",
        "stk_act": "Action de stock :",
        "new_p": "🆕 Nouveau produit",
        "restk": "🔄 Réapprovisionner",
        "p_name": "Nom du produit",
        "buy_p": "Prix d'achat (unitaire)",
        "sell_p": "Prix de vente",
        "init_q": "Quantité initiale",
        "save_p": "💾 Enregistrer produit & capital",
        "add_q": "Quantité à ajouter",
        "new_buy": "Nouveau prix d'achat (vide si inchangé)",
        "save_rstk": "🔄 Enregistrer le réapprovisionnement",
        "dl_xl": "📥 Télécharger le rapport (Excel)",
        "no_debt": "🎉 Toutes les dettes sont réglées !",
        "sel_rec": "Choisir le reçu client",
        "rem_debt": "Reste à payer",
        "pay_debt": "✅ Confirmer le paiement & SMS",
        "exp_desc": "Description de la dépense",
        "exp_amt": "Montant dépensé",
        "save_exp": "💾 Enregistrer la dépense",
        "rec_exp": "📋 Dépenses récentes",
        "cap_ov": "💼 Capital & résumé du jour",
        "tot_cap": "Capital total investi",
        "cur_stk": "Valeur du stock actuel",
        "cogs": "Coût des ventes (COGS)",
        "td_sales": "Ventes du jour",
        "td_cogs": "Coût du jour",
        "td_exp": "Dépenses du jour",
        "td_prof": "Bénéfice net du jour",
        "d_prod": "📦 Coût & profit par produit et par jour",
        "top_p": "🔥 Meilleures ventes",
        "fcast": "🔮 Prévision sur 30 jours",
        "n7": "Ventes 7 jours",
        "n30": "Ventes 30 jours",
        "n30_p": "Profit 30 jours",
        "sig": "📈 Signaux de tendance",
    },
}
for k, v in [
    ("theme_mode", "Dark"),
    ("lang", "English"),
    ("user_id", None),
    ("jina_duka", ""),
    ("username", ""),
    ("menu_idx", 0),
]:
    if k not in st.session_state:
        st.session_state[k] = v

tm = st.session_state.theme_mode
if tm == "White":
    page_bg, card_bg, txt_col, inp_bg, tbl_bg = "#F1F5F9", "#FFFFFF", "#0F172A", "#FFFFFF", "#FFFFFF"
elif tm == "Device":
    page_bg, card_bg, txt_col, inp_bg, tbl_bg = "Canvas", "Canvas", "CanvasText", "Field", "Canvas"
else:
    page_bg, card_bg, txt_col, inp_bg, tbl_bg = "#000000", "#09090B", "#FFFFFF", "#000000", "#09090B"

def pata_wakati_tz(lang_key):
    sasa = datetime.now(timezone(timedelta(hours=3)))
    days = LANG[lang_key]["days"]
    time_w = LANG[lang_key]["time_w"]
    siku = days[sasa.weekday()]
    tarehe = sasa.strftime("%d/%m/%Y")
    saa = sasa.strftime("%H:%M:%S")
    return siku, tarehe, f"{siku}, {tarehe} | {time_w} {saa}"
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
st.markdown(f"""
<style>
    @keyframes tembeaNaRangiBg {{
        0%   {{ transform: translateX(0%); color: #FFD700; text-shadow: 0 0 8px rgba(255, 215, 0, 0.6); }}
        20%  {{ color: #00E5FF; text-shadow: 0 0 8px rgba(0, 229, 255, 0.6); }}
        40%  {{ color: #00FF7F; text-shadow: 0 0 8px rgba(0, 255, 127, 0.6); }}
        60%  {{ color: #FF2E93; text-shadow: 0 0 8px rgba(255, 46, 147, 0.6); }}
        80%  {{ color: #FF8C00; text-shadow: 0 0 8px rgba(255, 140, 0, 0.6); }}
        100% {{ transform: translateX(-50%); color: #A855F7; text-shadow: 0 0 8px rgba(168, 85, 247, 0.6); }}
    }}
    @keyframes tembeaBanner {{
        0%   {{ transform: translateX(0%); color: #FACC15; text-shadow: 0 0 10px #FACC15; }}
        25%  {{ color: #38BDF8; text-shadow: 0 0 10px #38BDF8; }}
        50%  {{ color: #4ADE80; text-shadow: 0 0 10px #4ADE80; }}
        75%  {{ color: #F472B6; text-shadow: 0 0 10px #F472B6; }}
        100% {{ transform: translateX(-50%); color: #FB923C; text-shadow: 0 0 10px #FB923C; }}
    }}
    .stApp {{
        background: {page_bg} !important;
        color: {txt_col} !important;
    }}
    [data-testid="stHeader"] {{
        background-color: rgba(0, 0, 0, 0) !important;
    }}
    [data-testid="stDecoration"], [data-testid="stToolbar"], .stAppDeployButton, #MainMenu,
    [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] {{
        display: none !important;
        visibility: hidden !important;
    }}
    .bg-wall {{
        position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
        overflow: hidden; pointer-events: none; z-index: 0;
        display: flex; flex-direction: column; justify-content: space-around;
    }}
    .bg-row {{
        white-space: nowrap; font-size: 38px; font-weight: 900; letter-spacing: 6px;
        opacity: 0.75;
        animation: tembeaNaRangiBg 20s linear infinite;
    }}
    .form-top-banner {{
        overflow: hidden; white-space: nowrap;
        background: #000000; border: 1.5px solid #FFD700; border-radius: 10px;
        padding: 10px 0; margin-bottom: 12px;
        position: relative; z-index: 6;
    }}
    .form-top-text {{
        display: inline-block; font-size: 20px; font-weight: 900; letter-spacing: 2px;
        animation: tembeaBanner 18s linear infinite;
    }}
    [data-testid="stMainBlockContainer"] {{
        background-color: {card_bg} !important;
        opacity: 1 !important;
        border: 1.5px solid #334155 !important;
        border-radius: 16px !important;
        padding: 1rem !important;
        position: relative !important;
        z-index: 5 !important;
    }}
    [data-testid="stMainBlockContainer"] h1,
    [data-testid="stMainBlockContainer"] h2,
    [data-testid="stMainBlockContainer"] h3,
    [data-testid="stMainBlockContainer"] p,
    [data-testid="stMainBlockContainer"] label,
    [data-testid="stMainBlockContainer"] span {{
        color: {txt_col} !important;
    }}
    [data-testid="stMainBlockContainer"] input,
    [data-testid="stMainBlockContainer"] textarea,
    [data-testid="stNumberInput"] input,
    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea {{
        background-color: {inp_bg} !important;
        color: {txt_col} !important;
        -webkit-text-fill-color: {txt_col} !important;
        border: 1.5px solid #475569 !important;
        border-radius: 8px !important;
    }}
    div[data-baseweb="select"] > div {{
        background-color: #000000 !important;
        color: #FFFFFF !important;
        border: 1px solid #475569 !important;
        box-shadow: none !important;
        outline: none !important;
    }}
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] input {{
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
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
    .gold-tbl {{
        width: 100%;
        border-collapse: collapse;
        background-color: {tbl_bg};
        color: {txt_col};
        margin: 0.6rem 0 1rem 0;
    }}
    .gold-tbl th, .gold-tbl td {{
        border: 1.5px solid #FFD700;
        padding: 8px 10px;
        text-align: left;
        color: {txt_col};
        background-color: {tbl_bg};
    }}
    .gold-tbl th {{
        font-weight: 800;
    }}
</style>
""", unsafe_allow_html=True)
siku_leo, tarehe_leo, muda_kamili = pata_wakati_tz(st.session_state.lang)
_, r1, r2 = st.columns([2.2, 1.4, 1.2])
with r1:
    st.session_state.lang = st.selectbox(
        "Lang",
        list(LANG),
        index=list(LANG).index(st.session_state.lang),
        label_visibility="collapsed",
    )
with r2:
    new_tm = st.selectbox(
        "Theme",
        ["Dark", "White", "Device"],
        index=["Dark", "White", "Device"].index(st.session_state.theme_mode),
        label_visibility="collapsed",
    )
    if new_tm != st.session_state.theme_mode:
        st.session_state.theme_mode = new_tm
        st.rerun()

T = LANG[st.session_state.lang]

if st.session_state.user_id is None:
    onyesha_powered_by()
    st.caption(f"🕒 {muda_kamili} (EAT)")
    tab_login, tab_signup, tab_reset = st.tabs([T["btn_log"], T["btn_reg"], T["reset_tab"]])

    with tab_login:
        u_in = st.text_input(T["user"], key="l_user")
        p_in = st.text_input(T["pass"], type="password", key="l_pass")
        if st.button(T["login_btn"], type="primary", key="btn_do_login"):
            conn = get_conn()
            cur = conn.cursor()
            cur.execute(
                "SELECT id, jina_duka, username FROM watumiaji WHERE username = %s AND password_hash = %s",
                (u_in.strip(), hash_password(p_in)),
            )
            row = cur.fetchone()
            conn.close()
            if row:
                st.session_state.user_id = row[0]
                st.session_state.jina_duka = row[1]
                st.session_state.username = row[2]
                st.session_state.menu_idx = 0
                st.rerun()
            else:
                st.error(T["login_err"])
    with tab_signup:
        d_new = st.text_input(T["shop_name"], key="r_shop")
        e_new = st.text_input(T["email"], key="r_email")
        u_new = st.text_input(T["user"], key="r_user")
        p_new = st.text_input(T["pass"], type="password", key="r_pass")
        p_cnf = st.text_input(T["conf_pass"], type="password", key="r_conf")
        if st.button(T["signup_btn"], type="primary", key="btn_do_signup"):
            if not d_new.strip() or not e_new.strip() or not u_new.strip() or not p_new:
                st.warning(T["fill_all"])
            elif p_new != p_cnf:
                st.error(T["pass_err"])
            else:
                try:
                    conn = get_conn()
                    cur = conn.cursor()
                    cur.execute(
                        "INSERT INTO watumiaji (jina_duka, email, username, password_hash) VALUES (%s, %s, %s, %s) RETURNING id",
                        (d_new.strip(), e_new.strip(), u_new.strip(), hash_password(p_new)),
                    )
                    new_uid = cur.fetchone()[0]
                    conn.commit()
                    conn.close()
                    st.session_state.user_id = new_uid
                    st.session_state.jina_duka = d_new.strip()
                    st.session_state.username = u_new.strip()
                    st.session_state.menu_idx = 0
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

    with tab_reset:
        reset_email = st.text_input(T["email"], key="otp_email")
        if st.button("OTP", key="btn_send_otp"):
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("SELECT id FROM watumiaji WHERE email = %s", (reset_email.strip(),))
            found = cur.fetchone()
            if found:
                otp = str(random.randint(100000, 999999))
                cur.execute(
                    "UPDATE watumiaji SET otp_code = %s WHERE email = %s",
                    (otp, reset_email.strip()),
                )
                conn.commit()
                res = tuma_otp_email(reset_email.strip(), otp)
                if res is True:
                    st.success("OTP sent.")
                else:
                    st.warning(f"Email note ({res}). OTP: {otp}")
            else:
                st.error("Email not found.")
            conn.close()

        otp_in = st.text_input("OTP (6 digits)", key="otp_code_in")
        new_p = st.text_input(T["pass"], type="password", key="otp_new_pass")
        if st.button(T["reset_tab"], type="primary", key="btn_do_reset"):
            conn = get_conn()
            cur = conn.cursor()
            cur.execute(
                "SELECT id FROM watumiaji WHERE email = %s AND otp_code = %s",
                (reset_email.strip(), otp_in.strip()),
            )
            valid = cur.fetchone()
            if valid and new_p:
                cur.execute(
                    "UPDATE watumiaji SET password_hash = %s, otp_code = NULL WHERE email = %s",
                    (hash_password(new_p), reset_email.strip()),
                )
                conn.commit()
                st.success(T["reg_ok"])
            else:
                st.error(T["login_err"])
            conn.close()
if st.session_state.user_id is not None:
    uid = st.session_state.user_id
    duka_bg = st.session_state.jina_duka.upper()
    mstari_bg = (f"{duka_bg}  •  ") * 15
    mstari_banner = (f"🏪 {duka_bg}  •  ") * 12

    st.markdown(f"""
    <div class="bg-wall">
        <div class="bg-row">{mstari_bg}</div>
        <div class="bg-row" style="animation-duration: 28s;">{mstari_bg}</div>
        <div class="bg-row" style="animation-duration: 21s;">{mstari_bg}</div>
        <div class="bg-row" style="animation-duration: 25s;">{mstari_bg}</div>
        <div class="bg-row" style="animation-duration: 19s;">{mstari_bg}</div>
    </div>
    <div class="form-top-banner">
        <div class="form-top-text">{mstari_banner}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <style>
        div[data-testid="stHorizontalBlock"]:has(.left-rail-mark) {{
            flex-wrap: nowrap !important;
            align-items: flex-start !important;
            gap: 8px !important;
            position: relative !important;
            z-index: 6 !important;
        }}
        div[data-testid="stHorizontalBlock"]:has(.left-rail-mark) > div[data-testid="stColumn"]:first-child {{
            flex: 0 0 138px !important;
            min-width: 138px !important;
            max-width: 138px !important;
            max-height: 82vh !important;
            overflow-y: auto !important;
            background: linear-gradient(180deg, #0F172A 0%, #0F766E 100%) !important;
            border: 1.5px solid #FFD700 !important;
            border-radius: 12px !important;
            padding: 8px !important;
        }}
        div[data-testid="stHorizontalBlock"]:has(.left-rail-mark) > div[data-testid="stColumn"]:last-child {{
            flex: 1 1 0 !important;
            min-width: 0 !important;
            max-height: 82vh !important;
            overflow-y: auto !important;
            background-color: {card_bg} !important;
            opacity: 1 !important;
            border: 1.5px solid #334155 !important;
            border-radius: 12px !important;
            padding: 12px !important;
        }}
    </style>
    """, unsafe_allow_html=True)
    rangi_herufi = ["#FF3B30", "#FFD700", "#34C759", "#38BDF8", "#F472B6", "#FB923C", "#A855F7", "#2DD4BF"]
    herufi_html = "".join(
        "<span style='display:inline-block; width:6px;'></span>" if ch == " "
        else f"<span style='display:inline-block; color:{rangi_herufi[i % len(rangi_herufi)]} !important; animation: wakaZima 1.5s infinite ease-in-out {(i % 10) * 0.12}s; font-size:13px; font-weight:900; letter-spacing:1px;'>{ch}</span>"
        for i, ch in enumerate(duka_bg)
    )

    col_nav, col_page = st.columns([1, 3], gap="small")
    with col_nav:
        st.markdown("<div class='left-rail-mark'></div>", unsafe_allow_html=True)
        onyesha_powered_by()
        st.markdown(
            f"<div style='background:#000; border:1.5px solid #FFD700; border-radius:8px; padding:6px; margin-bottom:8px;'>{herufi_html}</div>",
            unsafe_allow_html=True,
        )
        for idx, label in enumerate(T["menus"]):
            if st.button(label, key=f"m_btn_{idx}", use_container_width=True):
                st.session_state.menu_idx = idx
                st.rerun()
        with st.expander(T["tour_lbl"]):
            st.write(T["tour_txt"])
        with st.expander(T["help_lbl"]):
            st.write(T["help_txt"])
        if st.button(T["logout"], key="rail_logout", use_container_width=True):
            st.session_state.user_id = None
            st.session_state.jina_duka = ""
            st.session_state.username = ""
            st.session_state.menu_idx = 0
            st.rerun()

    menu_idx = st.session_state.menu_idx

    with col_page:
        conn = get_conn()
        cur = conn.cursor()
        if menu_idx == 0:
            st.header(T["menus"][0])
            df_stock = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s AND idadi_stock > 0", (uid,))
            if df_stock.empty:
                st.info(T["no_stock"])
            else:
                chaguo = st.selectbox(T["sel_prod"], df_stock["kodi"] + " - " + df_stock["jina"])
                kodi_sel = chaguo.split(" - ")[0]
                row = df_stock[df_stock["kodi"] == kodi_sel].iloc[0]
                onyesha_jedwali(pd.DataFrame([{
                    T["sel_prod"]: row["jina"],
                    T["price"]: f"{float(row['bei_kuuzia']):,.0f}",
                    T["avail"]: int(row["idadi_stock"]),
                }]))
                idadi = st.number_input(T["qty"], min_value=1, max_value=int(row["idadi_stock"]), step=1)
                jumla = hesabuJumlaBei(float(row["bei_kuuzia"]), int(idadi))
                faida = hesabuFaida(float(row["bei_kuuzia"]), float(row["bei_kununua"]), int(idadi))
                st.subheader(f"{T['total']}: {jumla:,.0f}")
                mteja = st.text_input(T["cust"], placeholder="...")
                simu = st.text_input(T["phone"], placeholder="0712345678")
                aina = st.radio(T["pay_type"], [T["full_pay"], T["part_pay"]])
                if aina == T["full_pay"]:
                    lipwa, tarehe_deni = jumla, "None"
                else:
                    lipwa = soma_kiasi(st.text_input(T["amt_paid"], placeholder="10,000"))
                    tarehe_deni = st.text_input(T["due_dt"], placeholder="DD/MM/YYYY")
        if menu_idx == 0:
            st.header(T["menus"][0])
            df_stock = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s AND idadi_stock > 0", (uid,))
            if df_stock.empty:
                st.info(T["no_stock"])
            else:
                chaguo = st.selectbox(T["sel_prod"], df_stock["kodi"] + " - " + df_stock["jina"])
                kodi_sel = chaguo.split(" - ")[0]
                row = df_stock[df_stock["kodi"] == kodi_sel].iloc[0]
                onyesha_jedwali(pd.DataFrame([{
                    T["sel_prod"]: row["jina"],
                    T["price"]: f"{float(row['bei_kuuzia']):,.0f}",
                    T["avail"]: int(row["idadi_stock"]),
                }]))
                idadi = st.number_input(T["qty"], min_value=1, max_value=int(row["idadi_stock"]), step=1)
                jumla = hesabuJumlaBei(float(row["bei_kuuzia"]), int(idadi))
                faida = hesabuFaida(float(row["bei_kuuzia"]), float(row["bei_kununua"]), int(idadi))
                st.subheader(f"{T['total']}: {jumla:,.0f}")
                mteja = st.text_input(T["cust"], placeholder="...")
                simu = st.text_input(T["phone"], placeholder="0712345678")
                aina = st.radio(T["pay_type"], [T["full_pay"], T["part_pay"]])
                if aina == T["full_pay"]:
                    lipwa, tarehe_deni = jumla, "None"
                else:
                    lipwa = soma_kiasi(st.text_input(T["amt_paid"], placeholder="10,000"))
                    tarehe_deni = st.text_input(T["due_dt"], placeholder="DD/MM/YYYY")

                if st.button(T["btn_sale"], type="primary"):
                    if lipwa > jumla:
                        st.error(T["overpay"])
                    else:
                        jina_m = mteja.strip() or "Customer"
                        deni = hesabuDeni(jumla, lipwa)
                        hali = "PAID" if deni == 0 else ("PARTIAL PAID" if lipwa > 0 else "UNPAID")
                        cur.execute("SELECT COALESCE(MAX(id), 0) FROM miamala")
                        risiti = f"INV-{uid}-{1001 + cur.fetchone()[0]}"
                        cur.execute(
                            "INSERT INTO miamala (user_id, risiti, siku, tarehe, muda, jina_mteja, simu_mteja, jina_bidhaa, idadi, jumla_bei, faida_halisi, kiasi_kilicholipwa, deni_lililobaki, hali_ya_mteja, tarehe_kulipa_deni) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                            (uid, risiti, siku_leo, tarehe_leo, muda_kamili, jina_m, simu, row["jina"], int(idadi), jumla, faida, lipwa, deni, hali, tarehe_deni),
                        )
                        cur.execute(
                            "UPDATE stock SET idadi_stock = idadi_stock - %s WHERE user_id = %s AND kodi = %s",
                            (int(idadi), uid, kodi_sel),
                        )
                        conn.commit()
                        st.success(f"{T['sale_ok']} {risiti}")
                        onyesha_jedwali(pd.DataFrame([{
                            "Receipt": risiti,
                            T["cust"]: jina_m,
                            T["sel_prod"]: row["jina"],
                            T["qty"]: int(idadi),
                            T["total"]: f"{jumla:,.0f}",
                            T["amt_paid"]: f"{lipwa:,.0f}",
                            T["rem_debt"]: f"{deni:,.0f}",
                            "Status": hali,
                            T["time_w"]: muda_kamili,
                        }]))
                        sms_text = f"Habari {jina_m}, Tsh {lipwa:,.0f}/= ({row['jina']}) - {st.session_state.jina_duka} ({muda_kamili}). {hali}. Deni: Tsh {deni:,.0f}/=."
                        st.text_area("SMS", sms_text, height=85)
                        wa = tengeneza_link_whatsapp(simu, sms_text)
                        if wa:
                            st.link_button(f"WhatsApp -> {jina_m}", wa)
                        pdf_b = tengeneza_risiti_pdf(
                            st.session_state.jina_duka,
                            risiti,
                            muda_kamili,
                            jina_m,
                            simu,
                            row["jina"],
                            int(idadi),
                            jumla,
                            lipwa,
                            deni,
                            hali,
                        )
                        st.download_button(T["dl_pdf"], data=pdf_b, file_name=f"{risiti}.pdf", mime="application/pdf")
        elif menu_idx == 1:
            st.header(T["menus"][1])
            aina_s = st.radio(T["stk_act"], [T["new_p"], T["restk"]])
            if aina_s == T["new_p"]:
                jina = st.text_input(T["p_name"], placeholder="...")
                nunua = soma_kiasi(st.text_input(T["buy_p"], placeholder="25,000"))
                uza = soma_kiasi(st.text_input(T["sell_p"], placeholder="30,000"))
                idadi = st.number_input(T["init_q"], min_value=1, step=1)
                if st.button(T["save_p"], type="primary"):
                    if not jina.strip() or uza <= 0:
                        st.warning(T["fill_all"])
                    else:
                        cur.execute("SELECT COALESCE(MAX(id), 0) FROM stock")
                        kodi = f"PRD-{uid}-{101 + cur.fetchone()[0]}"
                        cur.execute(
                            "INSERT INTO stock (user_id, kodi, jina, bei_kununua, bei_kuuzia, idadi_stock, opening_stock, added_stock) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                            (uid, kodi, jina.strip(), nunua, uza, int(idadi), 0, int(idadi)),
                        )
                        conn.commit()
                        st.success(f"{jina.strip()} ({kodi})")
                        onyesha_jedwali(pd.DataFrame([{
                            "Code": kodi,
                            T["p_name"]: jina.strip(),
                            T["buy_p"]: f"{nunua:,.0f}",
                            T["sell_p"]: f"{uza:,.0f}",
                            T["init_q"]: int(idadi),
                            T["cur_stk"]: f"{nunua * int(idadi):,.0f}",
                        }]))
            else:
                df_old = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s ORDER BY id", (uid,))
                if df_old.empty:
                    st.info(T["no_stock"])
                else:
                    ch = st.selectbox(T["sel_prod"], df_old["kodi"] + " - " + df_old["jina"])
                    k_old = ch.split(" - ")[0]
                    r_old = df_old[df_old["kodi"] == k_old].iloc[0]
                    sz = int(r_old["idadi_stock"])
                    onyesha_jedwali(pd.DataFrame([{
                        "Code": k_old,
                        T["p_name"]: r_old["jina"],
                        T["avail"]: sz,
                        T["buy_p"]: f"{float(r_old['bei_kununua']):,.0f}",
                    }]))
                    mzigo = st.number_input(T["add_q"], min_value=1, step=1)
                    bm_txt = st.text_input(T["new_buy"], placeholder=f"{float(r_old['bei_kununua']):,.0f}")
                    if st.button(T["save_rstk"], type="primary"):
                        bm = soma_kiasi(bm_txt) if bm_txt.strip() else float(r_old["bei_kununua"])
                        cur.execute(
                            "UPDATE stock SET opening_stock=%s, added_stock=%s, idadi_stock=idadi_stock+%s, bei_kununua=%s WHERE user_id=%s AND kodi=%s",
                            (sz, int(mzigo), int(mzigo), bm, uid, k_old),
                        )
                        conn.commit()
                        st.success(f"{r_old['jina']} ({k_old})")
                        onyesha_jedwali(pd.DataFrame([{
                            "Code": k_old,
                            "Old_Stock": sz,
                            "New_Stock": int(mzigo),
                            "Current_Stock": sz + int(mzigo),
                            T["buy_p"]: f"{bm:,.0f}",
                        }]))
        elif menu_idx == 2:
            st.header(T["menus"][2])
            df = soma_jedwali(
                cur,
                "SELECT kodi AS Code, jina AS Product, bei_kununua AS Unit_Cost, bei_kuuzia AS Sell_Price, COALESCE(opening_stock,0) AS Old_Stock, COALESCE(added_stock,0) AS New_Stock, idadi_stock AS Current_Stock FROM stock WHERE user_id=%s ORDER BY id",
                (uid,),
            )
            if df.empty:
                st.info(T["no_stock"])
            else:
                df["Capital_Value"] = df["unit_cost"].astype(float) * df["current_stock"].astype(int)
                df["Expected_Profit"] = (df["sell_price"].astype(float) - df["unit_cost"].astype(float)) * df["current_stock"].astype(int)
                df["Status"] = df["current_stock"].apply(lambda x: "LOW" if int(x) <= 5 else "OK")
                onyesha_jedwali(pd.DataFrame([{
                    T["cur_stk"]: f"Tsh {df['Capital_Value'].sum():,.0f}",
                    T["n30_p"]: f"Tsh {df['Expected_Profit'].sum():,.0f}",
                }]))
                onyesha_jedwali(df)
                st.download_button(T["dl_xl"], data=badili_kuwa_excel(df), file_name="Stock_Capital_Report.xlsx")

        elif menu_idx == 3:
            st.header(T["menus"][3])
            df = soma_jedwali(
                cur,
                "SELECT risiti AS Receipt, COALESCE(muda,tarehe) AS Payment_Time, jina_mteja AS Customer, simu_mteja AS Phone, jina_bidhaa AS Item, jumla_bei AS Total, kiasi_kilicholipwa AS Paid, deni_lililobaki AS Balance, hali_ya_mteja AS Status FROM miamala WHERE user_id=%s ORDER BY id DESC",
                (uid,),
            )
            if df.empty:
                st.info(T["no_debt"])
            else:
                onyesha_jedwali(df)
                onyesha_jedwali(pd.DataFrame([{
                    T["rem_debt"]: f"Tsh {float(df['balance'].astype(float).sum()):,.0f}",
                }]))
                st.download_button(T["dl_xl"], data=badili_kuwa_excel(df), file_name="Customer_Ledger.xlsx")

        elif menu_idx == 4:
            st.header(T["menus"][4])
            df_w = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id=%s AND deni_lililobaki > 0", (uid,))
            if df_w.empty:
                st.info(T["no_debt"])
            else:
                ch = st.selectbox(T["sel_rec"], df_w["risiti"] + " - " + df_w["jina_mteja"])
                r_sel = ch.split(" - ")[0]
                row = df_w[df_w["risiti"] == r_sel].iloc[0]
                ds = float(row["deni_lililobaki"])
                onyesha_jedwali(pd.DataFrame([{
                    "Receipt": r_sel,
                    T["cust"]: row["jina_mteja"],
                    T["phone"]: row["simu_mteja"],
                    T["rem_debt"]: f"Tsh {ds:,.0f}",
                }]))
                lipa_txt = st.text_input(T["amt_paid"], placeholder=f"{ds:,.0f}")
                if st.button(T["pay_debt"], type="primary"):
                    ls = soma_kiasi(lipa_txt)
                    if ls <= 0 or ls > ds:
                        st.error(T["overpay"])
                    else:
                        dj = hesabuDeni(ds, ls)
                        hm = "PAID" if dj == 0 else "PARTIAL PAID"
                        cur.execute(
                            "UPDATE miamala SET kiasi_kilicholipwa=kiasi_kilicholipwa+%s, deni_lililobaki=%s, hali_ya_mteja=%s, muda=%s, tarehe=%s, siku=%s WHERE user_id=%s AND risiti=%s",
                            (ls, dj, hm, muda_kamili, tarehe_leo, siku_leo, uid, r_sel),
                        )
                        conn.commit()
                        st.success(f"{T['sale_ok']} {r_sel}")
                        onyesha_jedwali(pd.DataFrame([{
                            "Receipt": r_sel,
                            T["cust"]: row["jina_mteja"],
                            T["amt_paid"]: f"Tsh {ls:,.0f}",
                            T["rem_debt"]: f"Tsh {dj:,.0f}",
                            "Status": hm,
                            T["time_w"]: muda_kamili,
                        }]))
                        sms_c = f"Habari {row['jina_mteja']}, deni Tsh {ls:,.0f}/= ({r_sel}) - {st.session_state.jina_duka} ({muda_kamili}). {hm}. Baki: Tsh {dj:,.0f}/=."
                        st.text_area("SMS", sms_c, height=90)
                        wa = tengeneza_link_whatsapp(row["simu_mteja"], sms_c)
                        if wa:
                            st.link_button(f"WhatsApp -> {row['jina_mteja']}", wa)


        elif menu_idx == 5:
            st.header(T["menus"][5])
            df_w = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id=%s AND deni_lililobaki > 0", (uid,))
            if df_w.empty:
                st.info(T["no_debt"])
            else:
                onyesha_jedwali(pd.DataFrame([
                    {
                        "Receipt": r["risiti"],
                        T["cust"]: r["jina_mteja"],
                        T["phone"]: r["simu_mteja"],
                        T["rem_debt"]: f"Tsh {float(r['deni_lililobaki']):,.0f}",
                        T["due_dt"]: r["tarehe_kulipa_deni"],
                    }
                    for _, r in df_w.iterrows()
                ]))
                for _, r in df_w.iterrows():
                    msg = f"Habari {r['jina_mteja']}, kumbusho la deni Tsh {float(r['deni_lililobaki']):,.0f}/= ({r['risiti']}) kabla ya {r['tarehe_kulipa_deni']} - {st.session_state.jina_duka}."
                    st.text_area(f"{r['jina_mteja']} ({r['simu_mteja']})", msg, height=80, key=f"rem_{r['risiti']}")
                    wa = tengeneza_link_whatsapp(r["simu_mteja"], msg)
                    if wa:
                        st.link_button(f"WhatsApp -> {r['jina_mteja']}", wa)


        elif menu_idx == 6:
            st.header(T["menus"][6])
            maelezo = st.text_input(T["exp_desc"], placeholder="...")
            kiasi_txt = st.text_input(T["exp_amt"], placeholder="5,000")
            if st.button(T["save_exp"], type="primary"):
                kiasi = soma_kiasi(kiasi_txt)
                if not maelezo.strip() or kiasi <= 0:
                    st.warning(T["fill_all"])
                else:
                    vocha = f"EXP-{random.randint(100, 999)}"
                    cur.execute(
                        "INSERT INTO matumizi (user_id, vocha, siku, tarehe, muda, maelezo, kiasi) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                        (uid, vocha, siku_leo, tarehe_leo, muda_kamili, maelezo.strip(), kiasi),
                    )
                    conn.commit()
                    st.success(f"{vocha} | {muda_kamili}")
                    onyesha_jedwali(pd.DataFrame([{
                        "Voucher": vocha,
                        T["time_w"]: muda_kamili,
                        T["exp_desc"]: maelezo.strip(),
                        T["exp_amt"]: f"Tsh {kiasi:,.0f}",
                    }]))
            st.subheader(T["rec_exp"])
            df_exp = soma_jedwali(
                cur,
                "SELECT vocha AS Voucher, COALESCE(muda,tarehe) AS Time, maelezo AS Description, kiasi AS Amount FROM matumizi WHERE user_id=%s ORDER BY id DESC",
                (uid,),
            )
            if not df_exp.empty:
                onyesha_jedwali(df_exp)
        elif menu_idx == 7:
            st.header(T["menus"][7])
            df_m = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id=%s ORDER BY id DESC", (uid,))
            df_e = soma_jedwali(cur, "SELECT * FROM matumizi WHERE user_id=%s ORDER BY id DESC", (uid,))
            df_s = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id=%s", (uid,))
            mtaji_s = float((df_s["bei_kununua"].astype(float) * df_s["idadi_stock"].astype(int)).sum()) if not df_s.empty else 0.0
            cogs = float((df_m["jumla_bei"].astype(float) - df_m["faida_halisi"].astype(float)).sum()) if not df_m.empty else 0.0
            df_ml = df_m[df_m["tarehe"] == tarehe_leo] if not df_m.empty else pd.DataFrame()
            df_el = df_e[df_e["tarehe"] == tarehe_leo] if not df_e.empty else pd.DataFrame()
            mauzo_l = float(df_ml["jumla_bei"].astype(float).sum()) if not df_ml.empty else 0.0
            cogs_l = float((df_ml["jumla_bei"].astype(float) - df_ml["faida_halisi"].astype(float)).sum()) if not df_ml.empty else 0.0
            mat_l = float(df_el["kiasi"].astype(float).sum()) if not df_el.empty else 0.0
            faida_l = hesabuFaidaKuu(float(df_ml["faida_halisi"].astype(float).sum()) if not df_ml.empty else 0.0, mat_l)
            st.subheader(T["cap_ov"])
            onyesha_jedwali(pd.DataFrame([{
                T["tot_cap"]: f"Tsh {mtaji_s + cogs:,.0f}",
                T["cur_stk"]: f"Tsh {mtaji_s:,.0f}",
                T["cogs"]: f"Tsh {cogs:,.0f}",
            }]))
            onyesha_jedwali(pd.DataFrame([{
                T["td_sales"]: f"{mauzo_l:,.0f}",
                T["td_cogs"]: f"{cogs_l:,.0f}",
                T["td_exp"]: f"{mat_l:,.0f}",
                T["td_prof"]: f"{faida_l:,.0f}",
            }]))
            if not df_m.empty:
                st.subheader(T["d_prod"])
                df_m["idadi"] = df_m["idadi"].astype(int)
                df_m["jumla_bei"] = df_m["jumla_bei"].astype(float)
                df_m["faida_halisi"] = df_m["faida_halisi"].astype(float)
                df_m["Product_Cost"] = df_m["jumla_bei"] - df_m["faida_halisi"]
                pd_df = df_m.groupby(["tarehe", "jina_bidhaa"], as_index=False).agg(
                    Qty_Sold=("idadi", "sum"),
                    Purchase_Cost=("Product_Cost", "sum"),
                    Total_Sales=("jumla_bei", "sum"),
                    Product_Profit=("faida_halisi", "sum"),
                )
                onyesha_jedwali(pd_df)
                st.download_button(T["dl_xl"], data=badili_kuwa_excel(pd_df), file_name="Product_Daily_Profit.xlsx")
        elif menu_idx == 8:
            st.header(T["menus"][8])
            df_m = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id=%s ORDER BY id ASC", (uid,))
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
                    Profit=("faida_halisi", "sum"),
                ).sort_values(by="Units_Sold", ascending=False)
                st.bar_chart(top_df.set_index("jina_bidhaa")["Units_Sold"])
                onyesha_jedwali(top_df)
                st.subheader(T["fcast"])
                sz = max(df_m["tarehe"].nunique(), 1)
                onyesha_jedwali(pd.DataFrame([{
                    T["n7"]: f"{(df_m['jumla_bei'].sum() / sz) * 7:,.0f}",
                    T["n30"]: f"{(df_m['jumla_bei'].sum() / sz) * 30:,.0f}",
                    T["n30_p"]: f"{(df_m['faida_halisi'].sum() / sz) * 30:,.0f}",
                }]))
                st.subheader(T["sig"])
                if len(df_m) >= 2:
                    n = len(df_m) // 2
                    fa = df_m.iloc[:n]["faida_halisi"].mean()
                    fs = df_m.iloc[n:]["faida_halisi"].mean()
                    pct = ((fs - fa) / max(fa, 1)) * 100
                    if pct > 5:
                        st.success(f"+{pct:.1f}%")
                    elif pct < -5:
                        st.error(f"{pct:.1f}%")
                    else:
                        st.info(f"{pct:+.1f}%")
                    st.line_chart(df_m["faida_halisi"].reset_index(drop=True))

        conn.close()
