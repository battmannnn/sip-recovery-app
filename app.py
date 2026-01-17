import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

# ---------------- CONFIG ----------------
DB_NAME = "payments.db"
TOTAL_GIVEN = 1000000   # 10 lakh

# ---------------- DATABASE ----------------
conn = sqlite3.connect(DB_NAME, check_same_thread=False)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS payments(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pay_date TEXT,
    amount INTEGER,
    mode TEXT
)
""")
conn.commit()

# ---------------- INSERT OLD DATA ONLY ONCE ----------------
initial_data = [
    ("2025-01-29", 50000, "Manual"),
    ("2025-03-01", 20000, "Manual"),
    ("2025-04-03", 20000, "Manual"),
    ("2025-05-02", 20000, "Manual"),
    ("2025-06-02", 20000, "Manual"),
    ("2025-07-02", 20000, "Manual"),
    ("2025-08-02", 20000, "Manual"),
    ("2025-09-02", 20000, "Manual"),
    ("2025-10-02", 20000, "Manual"),
    ("2025-11-02", 20000, "Manual"),
    ("2025-12-02", 20000, "Manual"),
    ("2026-01-02", 20000, "Manual"),
]

cur.execute("SELECT COUNT(*) FROM payments")
if cur.fetchone()[0] == 0:
    cur.executemany(
        "INSERT INTO payments(pay_date, amount, mode) VALUES (?,?,?)",
        initial_data
    )
    conn.commit()

# ---------------- LOAD DATA ----------------
df = pd.read_sql("SELECT * FROM payments ORDER BY pay_date", conn)
total_received = df["amount"].sum()
remaining = TOTAL_GIVEN - total_received

# ---------------- UI ----------------
st.set_page_config(page_title="SIP Recovery System", layout="centered")
st.title("💰 SIP Recovery Tracker")

st.metric("Total Given", "Rs " + str(TOTAL_GIVEN))
st.metric("Total Received", "Rs " + str(total_received))
st.metric("Remaining Balance", "Rs " + str(remaining))

st.divider()

st.subheader("➕ Add New Payment")

p_date = st.date_input("Payment Date", date.today())
p_amount = st.number_input("Amount Received", min_value=0, step=1000)
p_mode = st.selectbox("Payment Mode", ["UPI", "Bank Transfer", "Cash"])

if st.button("Save Payment"):
    cur.execute(
        "INSERT INTO payments(pay_date, amount, mode) VALUES (?,?,?)",
        (str(p_date), p_amount, p_mode)
    )
    conn.commit()
    st.success("Payment Saved Successfully!")
    st.rerun()

st.divider()
st.subheader("📜 Payment History")
st.dataframe(df, use_container_width=True)

if st.button("Export Excel"):
    df.to_excel("sip_report.xlsx", index=False)
    st.success("Excel file created!")
