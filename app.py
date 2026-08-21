import os
from datetime import date
import pandas as pd
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(page_title="Smart Finance Tracker", page_icon="💰", layout="wide")
st.title("💰 Smart Finance Tracker")
st.caption("Week 8 Capstone • Streamlit + FastAPI + SQLAlchemy")

def api_request(method, endpoint, **kwargs):
    try:
        return requests.request(method, f"{API_URL}{endpoint}", timeout=10, **kwargs)
    except requests.RequestException as exc:
        st.error(f"Could not connect to the API: {exc}")
        return None

def get_json(method, endpoint, **kwargs):
    response = api_request(method, endpoint, **kwargs)
    if response is not None and response.ok:
        return response.json()
    if response is not None:
        try:
            st.error(response.json().get("detail", response.text))
        except Exception:
            st.error(response.text)
    return None

if not get_json("GET", "/health"):
    st.warning("Start FastAPI first, then refresh this page.")

analytics = get_json("GET", "/analytics") or {
    "total_income": 0, "total_expense": 0, "balance": 0, "transaction_count": 0
}

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Income", f"${analytics['total_income']:,.2f}")
c2.metric("Total Expense", f"${analytics['total_expense']:,.2f}")
c3.metric("Balance", f"${analytics['balance']:,.2f}")
c4.metric("Transactions", analytics["transaction_count"])
st.divider()

tab1, tab2, tab3 = st.tabs(["📊 Dashboard", "➕ Add Transaction", "🛠️ Manage Transactions"])

with tab1:
    st.subheader("Spending Analytics")
    category_data = get_json("GET", "/analytics/by-category")
    if category_data:
        chart_df = pd.DataFrame(category_data).set_index("category")
        st.bar_chart(chart_df["total"])
    else:
        st.info("Add expense transactions to see category analytics.")

    transactions = get_json("GET", "/transactions") or []
    if transactions:
        df = pd.DataFrame(transactions)
        st.dataframe(df[["id", "title", "amount", "transaction_type", "category", "transaction_date"]],
                     use_container_width=True, hide_index=True)
    else:
        st.info("No transactions yet.")

with tab2:
    st.subheader("Add Transaction")
    with st.form("add_form", clear_on_submit=True):
        title = st.text_input("Title", placeholder="e.g. Monthly salary")
        amount = st.number_input("Amount", min_value=0.01, value=100.0, step=10.0)
        transaction_type = st.selectbox("Type", ["expense", "income"])
        category = st.selectbox("Category", [
            "Food", "Transport", "Shopping", "Bills", "Entertainment",
            "Health", "Education", "Salary", "Freelance", "Other"
        ])
        transaction_date = st.date_input("Date", value=date.today())
        notes = st.text_area("Notes", max_chars=300)
        submit = st.form_submit_button("Save Transaction", type="primary")
        if submit:
            if not title.strip():
                st.warning("Please enter a title.")
            else:
                response = api_request("POST", "/transactions", json={
                    "title": title, "amount": amount, "transaction_type": transaction_type,
                    "category": category, "transaction_date": transaction_date.isoformat(),
                    "notes": notes or None
                })
                if response is not None and response.ok:
                    st.success("Transaction added successfully.")
                    st.rerun()
                elif response is not None:
                    st.error(response.text)

with tab3:
    st.subheader("Manage Transactions")
    transactions = get_json("GET", "/transactions") or []
    if not transactions:
        st.info("No transactions available.")
    else:
        options = {f'{x["id"]} — {x["title"]}': x["id"] for x in transactions}
        selected_label = st.selectbox("Select a transaction", list(options))
        selected_id = options[selected_label]
        selected = next(x for x in transactions if x["id"] == selected_id)

        with st.form("edit_form"):
            title = st.text_input("Title", value=selected["title"])
            amount = st.number_input("Amount", min_value=0.01, value=float(selected["amount"]), step=10.0)
            typ = st.selectbox("Type", ["expense", "income"],
                               index=0 if selected["transaction_type"] == "expense" else 1)
            cats = ["Food", "Transport", "Shopping", "Bills", "Entertainment",
                    "Health", "Education", "Salary", "Freelance", "Other"]
            if selected["category"] not in cats:
                cats.append(selected["category"])
            cat = st.selectbox("Category", cats, index=cats.index(selected["category"]))
            tx_date = st.date_input("Date", value=date.fromisoformat(selected["transaction_date"]))
            notes = st.text_area("Notes", value=selected.get("notes") or "")
            save = st.form_submit_button("Update Transaction", type="primary")
            if save:
                response = api_request("PUT", f"/transactions/{selected_id}", json={
                    "title": title, "amount": amount, "transaction_type": typ,
                    "category": cat, "transaction_date": tx_date.isoformat(),
                    "notes": notes or None
                })
                if response is not None and response.ok:
                    st.success("Transaction updated.")
                    st.rerun()
                elif response is not None:
                    st.error(response.text)

        if st.button("🗑️ Delete Transaction"):
            response = api_request("DELETE", f"/transactions/{selected_id}")
            if response is not None and response.ok:
                st.success("Transaction deleted.")
                st.rerun()
            elif response is not None:
                st.error(response.text)

st.divider()
st.caption(f"FastAPI backend: {API_URL}")
