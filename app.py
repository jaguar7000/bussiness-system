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
        # MABADILIKO HAPA CHINI: tumia https://gmail.com badala ya https://gmail.com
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
        # MABADILIKO HAPA CHINI: tumeongeza / baada ya wa.me
        return f"https://wa.me{namba}?text={urllib.parse.quote(ujumbe)}"
    return None

def hesabuJumlaBei(beiKuuzia, idadi): return float(beiKuuzia * idadi)
def hesabuFaida(beiKuuzia, beiKununua, idadi): return float((beiKuuzia - beiKununua) * idadi)
def hesabuDeni(jumlaBei, kiasiKilicholipwa):
    d = round(float(jumlaBei) - float(kiasiKilicholipwa), 2)
    return 0.0 if d <= 0 else float(d)
def hesabuFaidaKuu(faidaGhafi, jumlaMatumizi): return float(faidaGhafi - jumlaMatumizi)

LANG = {
    "English": {
        "btn_reg": "📝 Register (New User)", "btn_log": "🔐 Sign In (Already have an account)",
        "reset_tab": "🔑 Forgot Password (OTP)", "user": "Username", "pass": "Password", "login_btn": "Sign In",
        "shop_name": "Business / Shop Name", "email": "Email Address", "conf_pass": "Confirm Password",
        "signup_btn": "Create Account", "reg_ok": "✅ Account created successfully! Please Sign In now.",
        "login_err": "Invalid Username or Password!", "fill_all": "Please fill in all fields!",
        "pass_err": "Passwords do not match!", "logout": "🚪 Logout", "menu_suf": "MENU:",
        "nav_tip": "💡 You can select Menu 1–9 directly at the top of the page even on mobile!",
        "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "time_w": "Time",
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
        "rec_exp": "📋 Recent Daily Expenses", "cap_ov": "💼 Capital & Today's Financial Overview",
        "tot_cap": "Total Invested Capital", "cur_stk": "Current Stock Value", "cogs": "Sold Goods Cost (COGS)",
        "td_sales": "Today's Sales", "td_cogs": "Today's Goods Cost", "td_exp": "Today's Expenses", "td_prof": "Today's Net Profit",
        "d_prod": "📦 Daily Cost & Profit Per Product", "top_p": "🔥 Top Selling Products",
        "fcast": "🔮 Next 30 Days Market Forecast", "n7": "Next 7 Days Sales", "n30": "Next 30 Days Sales",
        "n30_p": "Next 30 Days Profit", "sig": "📈 Profit Trend Signals"
    },
    "Kiswahili": {
        "btn_reg": "📝 Jisajili (Mtumiaji Mpya)", "btn_log": "🔐 Ingia (Tayari una akaunti)",
        "reset_tab": "🔑 Sahau Password (OTP)", "user": "Username", "pass": "Password", "login_btn": "Ingia Kwenye Akaunti",
        "shop_name": "Jina la Biashara / Duka", "email": "Barua Pepe (Email)", "conf_pass": "Thibitisha Password",
        "signup_btn": "Fungua Akaunti", "reg_ok": "✅ Akaunti imefunguliwa kikamilifu! Tafadhali ingia sasa.",
        "login_err": "Username au Password si sahihi!", "fill_all": "Tafadhali jaza nafasi zote!",
        "pass_err": "Password hazifanani!", "logout": "🚪 Toka (Logout)", "menu_suf": "MENU:",
        "nav_tip": "💡 Unaweza kuchagua Menu 1–9 moja kwa moja juu ya ukurasa hata ukiwa kwenye simu!",
        "days": ["Jumatatu", "Jumanne", "Jumatano", "Alhamisi", "Ijumaa", "Jumamosi", "Jumapili"], "time_w": "Saa",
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
        "rec_exp": "📋 Matumizi ya Hivi Karibuni", "cap_ov": "💼 Muhtasari wa Mtaji na Fedha za Leo",
        "tot_cap": "Mtaji Wote Uliowekwa", "cur_stk": "Thamani ya Stock Iliyopo", "cogs": "Gharama ya Bidhaa Zilizouzwa",
    "हिन्दी (Hindi)": {
        "btn_reg": "📝 नया खाता बनाएं (नया उपयोगकर्ता)", "btn_log": "🔐 लॉगिन (पहले से खाता है)",
        "reset_tab": "🔑 पासवर्ड रीसेट (OTP)", "user": "यूज़रनेम", "pass": "पासवर्ड", "login_btn": "लॉगिन करें",
        "shop_name": "दुकान का नाम", "email": "ईमेल", "conf_pass": "पासवर्ड की पुष्टि करें",
        "signup_btn": "खाता बनाएं", "reg_ok": "✅ खाता सफलतापूर्वक बन गया! कृपया अब लॉगिन करें।",
        "login_err": "अमान्य यूज़रनेम या पासवर्ड!", "fill_all": "कृपया सभी फ़ील्ड भरें!",
        "pass_err": "पासवर्ड मेल नहीं खाते!", "logout": "🚪 लॉगआउट", "menu_suf": "मेनू:",
        "nav_tip": "💡 आप मोबाइल पर भी सीधे पेज के ऊपर से मेनू 1–9 चुन सकते हैं!",
        "days": ["सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार", "शनिवार", "रविवार"], "time_w": "समय",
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
        "init_q": "प्रारंभिक स्टॉक मात्रा", "save_p": "💾 नया उत्पाद सहेजें",
        "add_q": "जोड़ने के लिए मात्रा", "new_buy": "नया खरीद मूल्य (यदि अपरिवर्तित हो तो खाली छोड़ें)",
        "save_rstk": "🔄 रीस्टॉक सहेजें", "dl_xl": "📥 रिपोर्ट डाउनलोड करें (Excel)",
        "no_debt": "🎉 सभी ग्राहकों ने अपना उधार चुका दिया है!", "sel_rec": "ग्राहक रसीद चुनें",
        "rem_debt": "शेष उधार", "pay_debt": "✅ भुगतान की पुष्टि करें और SMS भेजें",
        "exp_desc": "खर्च का विवरण", "exp_amt": "खर्च की गई राशि", "save_exp": "💾 दैनिक खर्च सहेजें",
        "rec_exp": "📋 हाल के दैनिक खर्च", "cap_ov": "💼 पूंजी और आज का वित्तीय अवलोकन",
        "tot_cap": "कुल निवेशित पूंजी", "cur_stk": "वर्तमान स्टॉक मूल्य", "cogs": "बेचे गए माल की लागत",
        "td_sales": "आज की बिक्री", "td_cogs": "आज के माल की लागत", "td_exp": "आज का खर्च", "td_prof": "आज का शुद्ध लाभ",
        "d_prod": "📦 प्रति उत्पाद दैनिक लागत और लाभ", "top_p": "🔥 सर्वाधिक बिकने वाले उत्पाद",
        "fcast": "🔮 अगले 30 दिनों का बाजार पूर्वानुमान", "n7": "अगले 7 दिनों की बिक्री", "n30": "अगले 30 दिनों की बिक्री",
        "n30_p": "अगले 30 दिनों का लाभ", "sig": "📈 लाभ प्रवृत्ति संकेत"
    },
    "العربية (Arabic)": {
        "btn_reg": "📝 إنشاء حساب (مستخدم جديد)", "btn_log": "🔐 تسجيل الدخول (لديك حساب بالفعل)",
        "reset_tab": "🔑 استعادة كلمة المرور (OTP)", "user": "اسم المستخدم", "pass": "كلمة المرور", "login_btn": "تسجيل الدخول",
        "shop_name": "اسم المتجر", "email": "البريد الإلكتروني", "conf_pass": "تأكيد كلمة المرور",
        "signup_btn": "إنشاء حساب", "reg_ok": "✅ تم إنشاء الحساب بنجاح! يرجى تسجيل الدخول الآن.",
        "login_err": "اسم المستخدم أو كلمة المرور غير صحيحة!", "fill_all": "يرجى ملء جميع الحقول!",
        "pass_err": "كلمات المرور غير متطابقة!", "logout": "🚪 خروج", "menu_suf": "القائمة:",
        "nav_tip": "💡 يمكنك اختيار القائمة 1–9 مباشرة في أعلى الصفحة حتى على الهاتف!",
        "days": ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"], "time_w": "الوقت",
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
        "rec_exp": "📋 المصروفات اليومية الأخيرة", "cap_ov": "💼 نظرة عامة على رأس المال والمالية اليوم",
        "tot_cap": "إجمالي رأس المال المستثمر", "cur_stk": "قيمة المخزون الحالي", "cogs": "تكلفة البضائع المباعة",
        "td_sales": "مبيعات اليوم", "td_cogs": "تكلفة بضائع اليوم", "td_exp": "مصروفات اليوم", "td_prof": "صافي ربح اليوم",
        "d_prod": "📦 التكلفة والربح اليومي لكل منتج", "top_p": "🔥 المنتجات الأكثر مبيعًا",
        "fcast": "🔮 توقعات السوق لـ 30 يومًا القادمة", "n7": "مبيعات 7 أيام القادمة", "n30": "مبيعات 30 يومًا القادمة",
        "n30_p": "أرباح 30 يومًا القادمة", "sig": "📈 إشارات اتجاه الربح"
    },
    "中文 (Chinese)": {
        "btn_reg": "📝 注册（新用户）", "btn_log": "🔐 登录（已有账号）",
        "reset_tab": "🔑 重置密码 (OTP)", "user": "用户名", "pass": "密码", "login_btn": "登录系统",
        "shop_name": "商店名称", "email": "电子邮箱", "conf_pass": "确认密码",
        "signup_btn": "创建账号", "reg_ok": "✅ 账号创建成功！请立即登录。",
        "login_err": "用户名或密码错误！", "fill_all": "请填写所有字段！",
        "pass_err": "两次输入的密码不一致！", "logout": "🚪 退出登录", "menu_suf": "菜单:",
        "nav_tip": "💡 即使在手机上，您也可以直接在页面顶部选择菜单 1–9！",
        "days": ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"], "time_w": "时间",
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
        "rec_exp": "📋 近期每日支出", "cap_ov": "💼 资本与今日财务概览",
        "tot_cap": "总投入资本", "cur_stk": "当前库存价值", "cogs": "已售商品成本 (COGS)",
        "td_sales": "今日销售额", "td_cogs": "今日商品成本", "td_exp": "今日支出", "td_prof": "今日净利润",
        "d_prod": "📦 每日各商品成本与利润", "top_p": "🔥 热销商品排行",
        "fcast": "🔮 未来30天市场预测", "n7": "未来7天预计销售额", "n30": "未来30天预计销售额",
        "n30_p": "未来30天预计利润", "sig": "📈 利润趋势信号"
    },
    "Français (French)": {
        "btn_reg": "📝 S'inscrire (Nouvel utilisateur)", "btn_log": "🔐 Connexion (Déjà un compte)",
        "reset_tab": "🔑 Mot de passe oublié (OTP)", "user": "Utilisateur", "pass": "Mot de passe", "login_btn": "Se connecter",
        "shop_name": "Nom de la Boutique", "email": "Email", "conf_pass": "Confirmer le mot de passe",
        "signup_btn": "Créer un compte", "reg_ok": "✅ Compte créé avec succès ! Veuillez vous connecter.",
        "login_err": "Nom d'utilisateur ou mot de passe invalide !", "fill_all": "Veuillez remplir tous les champs !",
        "pass_err": "Les mots de passe ne correspondent pas !", "logout": "🚪 Déconnexion", "menu_suf": "MENU :",
        "nav_tip": "💡 Vous pouvez sélectionner le Menu 1–9 directement en haut de la page même sur mobile !",
        "days": ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"], "time_w": "Heure",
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
        "rec_exp": "📋 Dépenses quotidiennes récentes", "cap_ov": "💼 Aperçu du capital et des finances d'aujourd'hui",
        "tot_cap": "Capital total investi", "cur_stk": "Valeur du stock actuel", "cogs": "Coût des marchandises vendues",
        "td_sales": "Ventes d'aujourd'hui", "td_cogs": "Coût des marchandises aujourd'hui", "td_exp": "Dépenses d'aujourd'hui", "td_prof": "Bénéfice net d'aujourd'hui",
        "d_prod": "📦 Coût et bénéfice quotidiens par produit", "top_p": "🔥 Produits les plus vendus",
        "fcast": "🔮 Prévisions du marché sur 30 jours", "n7": "Ventes prévues (7 jours)", "n30": "Ventes prévues (30 jours)",
        "n30_p": "Bénéfice prévu (30 jours)", "sig": "📈 Signaux de tendance des bénéfices"
    }
    }
}
if "lang" not in st.session_state:
    st.session_state.lang = "English"
if "user_id" not in st.session_state:
    st.session_state.user_id = None
    st.session_state.jina_duka = ""
    st.session_state.username = ""
if "auth_page" not in st.session_state:
    st.session_state.auth_page = None

def onyesha_powered_by():
    st.markdown("""
    <style>
        @keyframes wakaZima {
            0%, 100% { opacity: 1; text-shadow: 0 0 8px currentColor; }
            50%      { opacity: 0.35; text-shadow: none; }
        }
        .jgr-let { display: inline-block; font-size: 13px; font-weight: 900; letter-spacing: 1px; animation: wakaZima 1.6s infinite ease-in-out; }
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

st.markdown("""
<style>
        /* Main Background ibaki vile vile (kijivu/giza la gradient) */
    .stApp { 
        background: linear-gradient(135deg, #111827 0%, #1F2937 50%, #374151 100%) !important; 
        color: #FFFFFF !important; 
    }
    [data-testid="stHeader"], [data-testid="stDecoration"], [data-testid="stToolbar"], .stAppDeployButton, #MainMenu { 
        display: none !important; 
    }
    [data-testid="stSidebar"] { 
        background-color: #050505 !important; 
        border-right: 2px solid #F59E0B !important; 
    }
    [data-testid="stSidebar"] * { 
        color: #FFFFFF !important; 
    }
    .stButton > button, [data-testid="stSidebar"] button, [data-testid="stDownloadButton"] > button {
        background-color: #000000 !important; 
        color: #FFFFFF !important; 
        border: 1.5px solid #F59E0B !important; 
        border-radius: 8px !important; 
        font-weight: 700 !important;
    }
    /* Ukurasa wa katikati wenye details za mtu kujaza uwe BLACK (#000000) */
    [data-testid="stMainBlockContainer"] {
        max-width: 880px !important; 
        margin: 0.8rem auto !important; 
        background-color: #000000 !important; 
        border: 1.5px solid #334155 !important; 
        border-radius: 18px !important; 
        padding: 1.4rem 1.5rem !important;
        position: relative !important;
        z-index: 2 !important;
        box-shadow: 0 15px 40px rgba(0, 0, 0, 0.9) !important;
    }
    [data-testid="stMainBlockContainer"] * { 
        color: #FFFFFF !important; 
    }
    input, textarea { 
        background-color: #000000 !important; 
        color: #FFFFFF !important; 
        border: 1.5px solid #475569 !important; 
    }
    /* Visanduku vya ujumbe (bei ya bidhaa & idadi iliyopo) viwe na background nyeusi */
    [data-testid="stAlert"], [data-testid="stAlert"] > div { 
        background-color: #000000 !important; 
        border: 1.5px solid #FFD700 !important; 
        border-radius: 10px !important;
    }
    [data-testid="stAlert"] p, [data-testid="stAlert"] span, [data-testid="stAlert"] div { 
        color: #FFD700 !important; 
        font-weight: 700 !important;
    }
    [data-testid="stDataFrame"], [data-testid="stTable"], table { 
        background-color: #000000 !important; 
        color: #FFFFFF !important; 
    }
        /* Sanduku la dropdown (Language, Menu, Product) na kimshale chake viwe Black */
    div[data-baseweb="select"] > div,
    div[data-baseweb="select"] > div > div,
    [data-testid="stSelectbox"] div[role="button"] {
        background-color: #000000 !important;
        color: #FFFFFF !important;
        border: 1.5px solid #F59E0B !important;
        border-radius: 8px !important;
    }
    /* Kimshale cha kushuka chini (Dropdown Arrow) kiwe cheupe/dhahabu kwenye black background */
    div[data-baseweb="select"] svg,
    [data-testid="stSelectbox"] svg {
        background-color: #000000 !important;
        fill: #FFD700 !important;
        color: #FFD700 !important;
        border-radius: 4px !important;
    }
    /* Orodha ikifunguka (Dropdown Menu list) nayo iwe Black */
    ul[data-baseweb="menu"],
    ul[data-baseweb="menu"] li {
        background-color: #000000 !important;
        color: #FFFFFF !important;
    }
    ul[data-baseweb="menu"] li:hover {
        background-color: #1F2937 !important;
        color: #FFD700 !important;
    }
    /* Vimishale vya kuongeza/kupunguza idadi (+ na - kwenye Quantity) viwe Black */
    [data-testid="stNumberInput"] button {
        background-color: #000000 !important;
        color: #FFD700 !important;
        border: 1px solid #F59E0B !important;
    }
    [data-testid="stNumberInput"] button svg {
        fill: #FFD700 !important;
    }

</style>
""", unsafe_allow_html=True)

with st.sidebar:
    onyesha_powered_by()

hdr_l, hdr_r1 = st.columns([3, 1.5])
with hdr_l:
    onyesha_powered_by()
with hdr_r1:
    st.session_state.lang = st.selectbox("🌐 Language", list(LANG.keys()), index=list(LANG.keys()).index(st.session_state.lang), label_visibility="collapsed")

T = LANG[st.session_state.lang]

def pata_wakati_tz():
    tz_eat = timezone(timedelta(hours=3))
    sasa = datetime.now(tz_eat)
    siku = T["days"][sasa.weekday()]
    tarehe = sasa.strftime("%d/%m/%Y")
    saa = sasa.strftime("%H:%M:%S")
    return siku, tarehe, f"{siku}, {tarehe} | {T['time_w']} {saa}"

siku_leo, tarehe_leo, muda_kamili = pata_wakati_tz()

if st.session_state.user_id is None:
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
                    cur.execute("INSERT INTO watumiaji (jina_duka, email, username, password_hash) VALUES (%s, %s, %s, %s)", (d_new.strip(), e_new.strip(), u_new.strip(), hash_password(p_new)))
                    conn.commit()
                    conn.close()
                    st.session_state.reg_ok = True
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
            cur = conn.cursor()
            cur.execute("SELECT id, jina_duka, username FROM watumiaji WHERE username = %s AND password_hash = %s", (u_in.strip(), hash_password(p_in)))
            row = cur.fetchone()
            conn.close()
            if row:
                st.session_state.user_id, st.session_state.jina_duka, st.session_state.username = row[0], row[1], row[2]
                st.rerun()
            else:
                st.error(T["login_err"])

    elif st.session_state.auth_page == "Reset":
        if st.button(T["btn_log"]):
            st.session_state.auth_page = "Sign In"
            st.rerun()
        st.subheader(T["reset_tab"])
        reset_email = st.text_input(T["email"])
        if st.button("📩 Send OTP"):
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("SELECT id FROM watumiaji WHERE email = %s", (reset_email.strip(),))
            if cur.fetchone():
                otp = str(random.randint(100000, 999999))
                cur.execute("UPDATE watumiaji SET otp_code = %s WHERE email = %s", (otp, reset_email.strip()))
                conn.commit()
                res = tuma_otp_email(reset_email.strip(), otp)
                st.success("OTP Sent!") if res is True else st.warning(f"OTP: {otp}")
            else:
                st.error(T["login_err"])
            conn.close()
        otp_in = st.text_input("OTP")
        new_p = st.text_input(T["pass"], type="password")
        if st.button("✅ Reset"):
            conn = get_conn()
            cur = conn.cursor()
            cur.execute("SELECT id FROM watumiaji WHERE email = %s AND otp_code = %s", (reset_email.strip(), otp_in.strip()))
            if cur.fetchone() and new_p:
                cur.execute("UPDATE watumiaji SET password_hash = %s, otp_code = NULL WHERE email = %s", (hash_password(new_p), reset_email.strip()))
                conn.commit()
                st.session_state.reg_ok = True
                st.session_state.auth_page = "Sign In"
                st.rerun()
            else:
                st.error(T["login_err"])
            conn.close()
if st.session_state.user_id is not None:
    uid = st.session_state.user_id
    duka_bg = st.session_state.jina_duka.upper()
    mstari_mrefu = (f"{duka_bg}  •  ") * 12
    st.markdown(f"""
        <style>
        @keyframes rangiBlurBg {{
            0%   {{ transform: translateX(0%); color: #FACC15; }}
            25%  {{ color: #38BDF8; }}
            50%  {{ color: #4ADE80; }}
            75%  {{ color: #F472B6; }}
            100% {{ transform: translateX(-50%); color: #FB923C; }}
        }}
        .bg-wall {{
            position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
            overflow: hidden; pointer-events: none; z-index: 0;
            display: flex; flex-direction: column; justify-content: space-around;
        }}
        .bg-row {{
            white-space: nowrap; font-size: 40px; font-weight: 900; letter-spacing: 6px;
            opacity: 0.25;
            filter: blur(2.5px);
            -webkit-filter: blur(2.5px);
            animation: rangiBlurBg 22s linear infinite;
        }}
    </style>
    <div class="bg-wall">
        <div class="bg-row">{mstari_mrefu}</div>
        <div class="bg-row" style="animation-duration: 28s;">{mstari_mrefu}</div>
        <div class="bg-row" style="animation-duration: 20s;">{mstari_mrefu}</div>
        <div class="bg-row" style="animation-duration: 26s;">{mstari_mrefu}</div>
        <div class="bg-row" style="animation-duration: 24s;">{mstari_mrefu}</div>
    </div>
    """, unsafe_allow_html=True)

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

    rangi_herufi = ["#FF3B30", "#FFD700", "#34C759", "#38BDF8", "#F472B6", "#FB923C", "#A855F7", "#2DD4BF"]
    herufi_html = "".join(
        "<span style='display:inline-block; width:8px;'></span>" if ch == " "
        else f"<span style='display:inline-block; color:{rangi_herufi[i % len(rangi_herufi)]} !important; animation: wakaZima 1.5s infinite ease-in-out {(i % 10)*0.12}s; font-size:18px; font-weight:900; letter-spacing:1.2px;'>{ch}</span>"
        for i, ch in enumerate(duka_bg)
    )
    st.sidebar.markdown(f"<div style='background:#000; border:1.5px solid #FFD700; border-radius:10px; padding:10px; margin-bottom:8px;'>🏪 {herufi_html}</div>", unsafe_allow_html=True)
    st.sidebar.caption(f"🕒 {muda_kamili}")

    nav_c1, nav_c2 = st.columns([3.5, 1])
    with nav_c1:
        menu_idx = st.selectbox(f"📌 {duka_bg} {T['menu_suf']}", range(len(T["menus"])), format_func=lambda i: T["menus"][i])
    with nav_c2:
        st.write("")
        if st.button(T["logout"], use_container_width=True):
            st.session_state.user_id = None
            st.session_state.jina_duka = ""
            st.session_state.username = ""
            st.session_state.auth_page = None
            st.rerun()

        if st.sidebar.button(T["logout"], key="side_logout", use_container_width=True):
            st.session_state.user_id = None
            st.session_state.jina_duka = ""
            st.session_state.username = ""
            st.session_state.auth_page = None
            st.rerun()

    conn = get_conn()
    cur = conn.cursor()

    # --- MENU 1: SALES & PDF RECEIPT ---
    if menu_idx == 0:
        st.header(T["menus"][0])
        df_stock = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s AND idadi_stock > 0", (uid,))
        if df_stock.empty:
            st.info(T["no_stock"])
        else:
            chaguo = st.selectbox(T["sel_prod"], df_stock["kodi"] + " - " + df_stock["jina"])
            kodi_sel = chaguo.split(" - ")[0]
            row = df_stock[df_stock["kodi"] == kodi_sel].iloc[0]
            st.info(f"{T['price']}: {float(row['bei_kuuzia']):,.0f} | {T['avail']}: {row['idadi_stock']}")
            idadi = st.number_input(T["qty"], min_value=1, max_value=int(row["idadi_stock"]), step=1)
            jumla = hesabuJumlaBei(float(row["bei_kuuzia"]), int(idadi))
            faida = hesabuFaida(float(row["bei_kuuzia"]), float(row["bei_kununua"]), int(idadi))
            st.subheader(f"{T['total']}: {jumla:,.0f}")
            mteja = st.text_input(T["cust"])
            simu = st.text_input(T["phone"])
            aina = st.radio(T["pay_type"], [T["full_pay"], T["part_pay"]])
            if aina == T["full_pay"]:
                lipwa, tarehe_deni = jumla, "None"
            else:
                lipwa = soma_kiasi(st.text_input(T["amt_paid"]))
                tarehe_deni = st.text_input(T["due_dt"])

            if st.button(T["btn_sale"]):
                if lipwa > jumla:
                    st.error(T["overpay"])
                else:
                    jina_mteja_safi = mteja.strip() if mteja.strip() else "Customer"
                    deni = hesabuDeni(jumla, lipwa)
                    hali = "PAID" if deni == 0 else ("PARTIAL PAID" if lipwa > 0 else "UNPAID")
                    cur.execute("SELECT COALESCE(MAX(id), 0) FROM miamala")
                    risiti = f"INV-{uid}-{1001 + cur.fetchone()[0]}"
                    cur.execute("INSERT INTO miamala (user_id, risiti, siku, tarehe, muda, jina_mteja, simu_mteja, jina_bidhaa, idadi, jumla_bei, faida_halisi, kiasi_kilicholipwa, deni_lililobaki, hali_ya_mteja, tarehe_kulipa_deni) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)", (uid, risiti, siku_leo, tarehe_leo, muda_kamili, jina_mteja_safi, simu, row["jina"], idadi, jumla, faida, lipwa, deni, hali, tarehe_deni))
                    cur.execute("UPDATE stock SET idadi_stock = idadi_stock - %s WHERE user_id = %s AND kodi = %s", (idadi, uid, kodi_sel))
                    conn.commit()
                    st.success(f"{T['sale_ok']} | {risiti} | {hali} | {muda_kamili}")
                    sms_text = f"{jina_mteja_safi}: {lipwa:,.0f} ({row['jina']}) - {st.session_state.jina_duka} ({muda_kamili}). {hali}. {T['rem_debt']}: {deni:,.0f}"
                    st.text_area("📲 SMS:", sms_text, height=85)
                    wa_link = tengeneza_link_whatsapp(simu, sms_text)
                    if wa_link:
                        st.link_button(f"📲 WhatsApp -> {jina_mteja_safi}", wa_link)
                    pdf_bytes = tengeneza_risiti_pdf(st.session_state.jina_duka, risiti, muda_kamili, jina_mteja_safi, simu, row["jina"], idadi, jumla, lipwa, deni, hali)
                    st.download_button(T["dl_pdf"], data=pdf_bytes, file_name=f"{risiti}.pdf", mime="application/pdf")

    # --- MENU 2: ADD NEW PRODUCT OR RESTOCK ---
    elif menu_idx == 1:
        st.header(T["menus"][1])
        aina_stock = st.radio(T["stk_act"], [T["new_p"], T["restk"]])
        if aina_stock == T["new_p"]:
            jina = st.text_input(T["p_name"])
            nunua = soma_kiasi(st.text_input(T["buy_p"]))
            uza = soma_kiasi(st.text_input(T["sell_p"]))
            idadi = st.number_input(T["init_q"], min_value=1, step=1)
            if st.button(T["save_p"]):
                if not jina.strip() or uza <= 0:
                    st.warning(T["fill_all"])
                else:
                    cur.execute("SELECT COALESCE(MAX(id), 0) FROM stock")
                    kodi = f"PRD-{uid}-{101 + cur.fetchone()[0]}"
                    cur.execute("INSERT INTO stock (user_id, kodi, jina, bei_kununua, bei_kuuzia, idadi_stock, opening_stock, added_stock) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)", (uid, kodi, jina.strip(), nunua, uza, idadi, 0, idadi))
                    conn.commit()
                    st.success(f"✅ {jina.strip()} ({kodi}) | {nunua * idadi:,.0f}")
        else:
            df_old = soma_jedwali(cur, "SELECT * FROM stock WHERE user_id = %s ORDER BY id", (uid,))
            if df_old.empty:
                st.info(T["no_stock"])
            else:
                chaguo_old = st.selectbox(T["sel_prod"], df_old["kodi"] + " - " + df_old["jina"])
                kodi_old = chaguo_old.split(" - ")[0]
                r_old = df_old[df_old["kodi"] == kodi_old].iloc[0]
                stock_zamani = int(r_old["idadi_stock"])
                st.info(f"{T['avail']}: **{stock_zamani}** | {T['buy_p']}: **{float(r_old['bei_kununua']):,.0f}**")
                mzigo_mpya = st.number_input(T["add_q"], min_value=1, step=1)
                bei_mpya_txt = st.text_input(T["new_buy"], placeholder=f"{float(r_old['bei_kununua']):,.0f}")
                if st.button(T["save_rstk"]):
                    bei_mpya = soma_kiasi(bei_mpya_txt) if bei_mpya_txt.strip() else float(r_old["bei_kununua"])
                    cur.execute("UPDATE stock SET opening_stock = %s, added_stock = %s, idadi_stock = idadi_stock + %s, bei_kununua = %s WHERE user_id = %s AND kodi = %s", (stock_zamani, mzigo_mpya, mzigo_mpya, bei_mpya, uid, kodi_old))
                    conn.commit()
                    st.success(f"✅ {stock_zamani} + {mzigo_mpya} = {stock_zamani + mzigo_mpya}")

        # --- MENU 3: STOCK & CAPITAL VALUATION ---
    elif menu_idx == 2:
        st.header(T["menus"][2])
        df = soma_jedwali(cur, "SELECT kodi AS Code, jina AS Product, bei_kununua AS Unit_Cost, bei_kuuzia AS Sell_Price, COALESCE(opening_stock, 0) AS Old_Stock, COALESCE(added_stock, 0) AS New_Stock, idadi_stock AS Current_Stock FROM stock WHERE user_id = %s ORDER BY id", (uid,))
        if df.empty:
            st.info(T["no_stock"])
        else:
            df["Capital_Value"] = df["unit_cost"].astype(float) * df["current_stock"].astype(int)
            df["Expected_Profit"] = (df["sell_price"].astype(float) - df["unit_cost"].astype(float)) * df["current_stock"].astype(int)
            c1, c2 = st.columns(2)
            c1.metric(T["cur_stk"], f"{df['Capital_Value'].sum():,.0f}")
            c2.metric(T["td_prof"], f"{df['Expected_Profit'].sum():,.0f}")
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button(T["dl_xl"], data=badili_kuwa_excel(df), file_name="Stock_Capital_Report.xlsx")

    # --- MENU 4: CUSTOMERS, DEBTS & PAYMENT LOGS ---
    elif menu_idx == 3:
        st.header(T["menus"][3])
        df = soma_jedwali(cur, "SELECT risiti AS Receipt, COALESCE(muda, tarehe) AS Payment_Time, jina_mteja AS Customer, simu_mteja AS Phone, jina_bidhaa AS Item, jumla_bei AS Total, kiasi_kilicholipwa AS Paid, deni_lililobaki AS Balance, hali_ya_mteja AS Status FROM miamala WHERE user_id = %s ORDER BY id DESC", (uid,))
        if df.empty:
            st.info(T["no_debt"])
        else:
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.error(f"{T['rem_debt']}: {float(df['balance'].astype(float).sum()):,.0f}")
            st.download_button(T["dl_xl"], data=badili_kuwa_excel(df), file_name="Customer_Ledger.xlsx")
    # --- MENU 5: PAY DEBT & SEND SMS ---
    elif menu_idx == 4:
        st.header(T["menus"][4])
        df_w = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0", (uid,))
        if df_w.empty:
            st.info(T["no_debt"])
        else:
            chaguo = st.selectbox(T["sel_rec"], df_w["risiti"] + " - " + df_w["jina_mteja"])
            r_sel = chaguo.split(" - ")[0]
            row = df_w[df_w["risiti"] == r_sel].iloc[0]
            deni_sasa = float(row["deni_lililobaki"])
            st.info(f"{T['cust']}: **{row['jina_mteja']}** ({row['simu_mteja']}) | {T['rem_debt']}: **{deni_sasa:,.0f}**")
            lipa_sasa = soma_kiasi(st.text_input(T["amt_paid"], placeholder=f"{deni_sasa:,.0f}"))
            if st.button(T["pay_debt"]):
                if lipa_sasa <= 0 or lipa_sasa > deni_sasa:
                    st.error(T["overpay"])
                else:
                    deni_jipya = hesabuDeni(deni_sasa, lipa_sasa)
                    hali_mpya = "PAID" if deni_jipya == 0 else "PARTIAL PAID"
                    cur.execute("UPDATE miamala SET kiasi_kilicholipwa = kiasi_kilicholipwa + %s, deni_lililobaki = %s, hali_ya_mteja = %s, muda = %s, tarehe = %s, siku = %s WHERE user_id = %s AND risiti = %s", (lipa_sasa, deni_jipya, hali_mpya, muda_kamili, tarehe_leo, siku_leo, uid, r_sel))
                    conn.commit()
                    st.success(f"✅ {lipa_sasa:,.0f} | **{hali_mpya}** | **{muda_kamili}**")
                    sms_confirm = f"{row['jina_mteja']}: {lipa_sasa:,.0f} ({r_sel}) - {st.session_state.jina_duka} ({muda_kamili}). {hali_mpya}. {T['rem_debt']}: {deni_jipya:,.0f}"
                    st.text_area("📲 SMS:", sms_confirm, height=90)
                    wa_link = tengeneza_link_whatsapp(row["simu_mteja"], sms_confirm)
                    if wa_link:
                        st.link_button(f"📲 WhatsApp -> {row['jina_mteja']}", wa_link)

    # --- MENU 6: SMS REMINDERS ---
    elif menu_idx == 5:
        st.header(T["menus"][5])
        df_w = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s AND deni_lililobaki > 0", (uid,))
        if df_w.empty:
            st.info(T["no_debt"])
        else:
            for _, r in df_w.iterrows():
                msg = f"{r['jina_mteja']}: {T['rem_debt']} {float(r['deni_lililobaki']):,.0f} ({r['risiti']}) - {r['tarehe_kulipa_deni']} ({st.session_state.jina_duka})"
                st.text_area(f"{r['jina_mteja']} ({r['simu_mteja']})", msg, height=80)
                wa_link = tengeneza_link_whatsapp(r["simu_mteja"], msg)
                if wa_link:
                    st.link_button(f"📲 WhatsApp -> {r['jina_mteja']}", wa_link)

    # --- MENU 7: DAILY EXPENSES ---
    elif menu_idx == 6:
        st.header(T["menus"][6])
        maelezo = st.text_input(T["exp_desc"])
        kiasi = soma_kiasi(st.text_input(T["exp_amt"]))
        if st.button(T["save_exp"]):
            if not maelezo.strip() or kiasi <= 0:
                st.warning(T["fill_all"])
            else:
                vocha = f"EXP-{random.randint(100, 999)}"
                cur.execute("INSERT INTO matumizi (user_id, vocha, siku, tarehe, muda, maelezo, kiasi) VALUES (%s,%s,%s,%s,%s,%s,%s)", (uid, vocha, siku_leo, tarehe_leo, muda_kamili, maelezo.strip(), kiasi))
                conn.commit()
                st.success(f"✅ {muda_kamili}!")

        st.subheader(T["rec_exp"])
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

        st.subheader(T["cap_ov"])
        c1, c2, c3 = st.columns(3)
        c1.metric(T["tot_cap"], f"{mtaji_wote_uliowekwa:,.0f}")
        c2.metric(T["cur_stk"], f"{mtaji_stock_sasa:,.0f}")
        c3.metric(T["cogs"], f"{gharama_bidhaa_zilizouzwa:,.0f}")

        t1, t2, t3, t4 = st.columns(4)
        t1.metric(T["td_sales"], f"{mauzo_leo:,.0f}")
        t2.metric(T["td_cogs"], f"{gharama_bidhaa_leo:,.0f}")
        t3.metric(T["td_exp"], f"{matumizi_leo:,.0f}")
        t4.metric(T["td_prof"], f"{faida_leo:,.0f}")

        st.divider()
        st.subheader(T["d_prod"])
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
            st.download_button(T["dl_xl"], data=badili_kuwa_excel(prod_daily), file_name="Product_Daily_Profit.xlsx")

    # --- MENU 9: AI MARKET PREDICTION ---
    elif menu_idx == 8:
        st.header(T["menus"][8])
        df_m = soma_jedwali(cur, "SELECT * FROM miamala WHERE user_id = %s ORDER BY id ASC", (uid,))
        if df_m.empty:
            st.info(T["no_stock"])
        else:
            df_m["idadi"] = df_m["idadi"].astype(int)
            df_m["jumla_bei"] = df_m["jumla_bei"].astype(float)
            df_m["faida_halisi"] = df_m["faida_halisi"].astype(float)
            st.subheader(T["top_p"])
            top_df = df_m.groupby("jina_bidhaa", as_index=False).agg(Units_Sold=("idadi", "sum"), Revenue=("jumla_bei", "sum"), Profit=("faida_halisi", "sum")).sort_values(by="Units_Sold", ascending=False)
            st.bar_chart(top_df.set_index("jina_bidhaa")["Units_Sold"])
            st.dataframe(top_df, use_container_width=True, hide_index=True)
            st.divider()
            st.subheader(T["fcast"])
            siku_z = max(df_m["tarehe"].nunique(), 1)
            p1, p2, p3 = st.columns(3)
            p1.metric(T["n7"], f"{(df_m['jumla_bei'].sum()/siku_z)*7:,.0f}")
            p2.metric(T["n30"], f"{(df_m['jumla_bei'].sum()/siku_z)*30:,.0f}")
            p3.metric(T["n30_p"], f"{(df_m['faida_halisi'].sum()/siku_z)*30:,.0f}")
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
                st.line_chart(df_m["faida_halisi"].reset_index(drop=True))

    conn.close()

