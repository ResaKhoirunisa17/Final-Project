import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image

from auth import (
    register_user, 
    login_user,
    save_budget,
    get_budget,
    add_expense,
    get_total_expense,
    get_expenses,
    delete_expense,
    get_category_summary,
    get_total_transactions
)

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

logo = Image.open("logo.png")

st.set_page_config(
    page_title="SpendWise",
    page_icon=logo,
    layout="centered"
)

st.markdown("""
<style>

.stApp {
    background-color: #F5F7FB;
}
div[data-testid="stMetric"]{
    background:white;
    border-radius:15px;
    padding:18px;
    border:1px solid #E5E7EB;
    box-shadow:0px 3px 10px rgba(0,0,0,0.08);
}

div.stButton > button{
    width:100%;
    height:48px;
    background:#4F46E5;
    color:white;
    border:none;
    border-radius:12px;
    font-weight:600;
    font-size:15px;
}

div.stButton > button:hover{
    background:#4338CA;
    color:white;
}

</style>
""", unsafe_allow_html=True)

# ========================
# BELUM LOGIN
# ========================
if not st.session_state.logged_in:

    st.sidebar.title("💰 SpendWise")
    st.sidebar.caption("Weekly Finance Tracker")
    st.sidebar.divider()

    menu = st.sidebar.selectbox(
        "Menu", 
        ["Login", "Register"]
    )

    if menu == "Register":

        st.header("Create Account")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Register"):

            if register_user(username, password):
                st.success("Account created successfully!")

            else:
                st.error("Username already exists.")

    else:

        st.header("Login")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):

            user = login_user(username, password)

            if user:
                st.session_state["logged_in"] = True
                st.session_state["username"] = username
                st.rerun()

            else:
                st.error("Invalid username or password.")

# ========================
# SUDAH LOGIN
# ========================
else:

    st.sidebar.info(
        f"👤 Logged in as\n\n**{st.session_state['username']}**"
    )

    st.sidebar.divider()

    if st.sidebar.button("🚪 Logout"):
        st.session_state.clear()
        st.rerun()

   
    col_logo, col_title = st.columns([1, 4]) 

    with col_logo:
        st.image(logo, width=200) 

    with col_title:
        st.markdown("""
    <div style="margin-top: 25px;">
        <h1 style="color:#1E3A8A; font-size: 50px; margin-bottom: 0px; line-height: 1;">
            SpendWise
        </h1>
        <p style="color:#6B7280; font-size: 22px; margin-top: -5px;">
            Personal Finance Dashboard
        </h1>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    ### 📊 Dashboard Overview
    Monitor your weekly budget, expenses, and financial insights in one place.
    """)
  
    st.success(f"Welcome, {st.session_state['username']}!")
    
    saved_budget = get_budget(
        st.session_state["username"]
    )

    if saved_budget == 0:

        budget = st.number_input(
            "💰 Weekly Budget",
            min_value=0,
            step=10000
        )

        if st.button("Save Budget"):

            save_budget(
                st.session_state["username"],
                budget
            )

            st.success("Budget Saved!")
            st.rerun()

    col1, col2, col3 = st.columns(3)

    saved_budget = get_budget(st.session_state["username"])

    col1.metric(
        "💰 Weekly Budget", 
        f"Rp{saved_budget:,.0f}"
    )

    total_expense = get_total_expense(
        st.session_state["username"]
    )

    remaining = saved_budget - total_expense

    budget_used = 0

    if saved_budget > 0:
        budget_used_percent = (total_expense / saved_budget) * 100

    col2.metric(
        "💸 Expenses",
        f"Rp{total_expense:,.0f}",
        delta=f"{budget_used:.1f}% Used"
    )

    col3.metric(
        "💵 Remaining Budget",
        f"Rp{remaining:,.0f}"
    )

    budget_used = 0

    if saved_budget > 0:
        budget_used = total_expense / saved_budget

    st.subheader("📈 Budget Usage")

    progress = min(budget_used_percent / 100, 1.0)

    st.progress(progress)

    st.caption(f"{budget_used_percent:.1f}% of your weekly budget has been used.")

    st.divider()

    st.subheader("📊 Expense by Category")

    category_data = get_category_summary(
        st.session_state["username"]
    )

    if category_data:

        labels = [item[0] for item in category_data]
        values = [item[1] for item in category_data]

        fig, ax = plt.subplots(figsize=(7,3))

        ax.barh(
            labels,
            values,
            color=[
                "#4F46E5",
                "#10B981",
                "#F59E0B",
                "#EF4444",
                "#06B6D4",
                "#8B5CF6"
            ][:len(values)]
        )

        ax.set_facecolor("#F8FAFC")
        fig.patch.set_facecolor("white")

        ax.grid(axis="x", linestyle="--", alpha=0.3)

        ax.set_title("Expense by Category")
        ax.set_xlabel("Amount (Rp)")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

        plt.tight_layout()
        st.pyplot(fig)

        st.subheader("💡 Smart Financial Insight")

        transactions = get_total_transactions(
            st.session_state["username"]
        )

        biggest_category = "-"

        if category_data:
            biggest_category = max(
                category_data,
                key=lambda x: x[1]
            )[0]

        col1, col2 = st.columns(2)

        with col1:
            st.metric("🧾 Transactions", transactions)
            st.metric("🏆 Top Category", biggest_category)

        with col2:
            st.metric("📊 Budget Used", f"{budget_used_percent:.1f}%")
            st.metric("💰 Remaining Budget", f"Rp{remaining:,.0f}")

        st.divider()

    st.subheader("➕ Add Daily Expense")

    col1, col2 = st.columns(2)

    with col1:
        date = st.date_input("📅 Date")

        category = st.selectbox(
            "📂 Category",
            ["Food & Drink", "Transport", "Shopping", "Entertainment", "Bills", "Other"]
        )   

    with col2:
        amount = st.number_input(
            "💰 Amount",
            min_value=0,
            step=1000
        )

        description = st.text_input("📝 Description")

    if st.button("Add Expense"):

        add_expense(
            st.session_state["username"],
            str(date),
            category,
            description,
            amount
        )

        st.success("Expense added successfully!")
        st.rerun()

    st.divider()

    st.subheader("📋 Expense History")

    expenses = get_expenses(
        st.session_state["username"]
    )

    st.markdown("""
    | 📅 Date | 📂 Category | 📝 Description | 💰 Amount | 🗑️ |
    |:--------|:------------|:---------------|----------:|:---:|
    """)
    
    st.divider()

    for expense in expenses:

        expense_id = expense[0]
        date = expense[1]
        category = expense[2]
        description = expense[3]
        amount = expense[4]

        col1, col2, col3, col4, col5 = st.columns([2,2,3,2,1])

        col1.markdown(f"**📅 {date}**")

        if category == "Food":
            col2.markdown("🍔 **Food**")

        elif category == "Transport":
            col2.markdown("🚌 **Transport**")

        elif category == "Shopping":
            col2.markdown("🛍️ **Shopping**")

        elif category == "Entertainment":
            col2.markdown("🎮 **Entertainment**")

        elif category == "Bills":
            col2.markdown("📄 **Bills**")

        else:
            col2.markdown(f"🏷️ **{category}**")

        col3.markdown(description)

        col4.markdown(f"**Rp {amount:,.0f}**")

        if col5.button("🗑️", key=expense_id):
            delete_expense(expense_id)
            st.rerun()

        st.divider()

        st.markdown(
        "<center><small>© 2026 SpendWise | Developed by Resa Khoirunisa</small></center>",
        unsafe_allow_html=True
        )