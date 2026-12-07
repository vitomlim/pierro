import json
import streamlit as st
from datetime import *
from collections import defaultdict

def initialize():
    if "data" not in st.session_state:
        with open("data.json") as f:
            st.session_state["data"] = json.load(f)


def get_month(date_str: str) -> date:
    return (
        datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        .astimezone()
        .date()
        .replace(day=1)
    )


def normalize_amount(transaction: dict, account_type: str) -> float:
    amount = transaction["amount"]
    if account_type == "CREDIT":
        # paying the card bill should not be counted as neither spending nor income
        if transaction.get("operationType") == "PAGAMENTO_FATURA":
            return 0.0
        # pluggy counts amounts in reverse for credit accounts
        return -amount
    return amount


def get_monthly_totals(data: dict, selected_account_ids: list) -> tuple[float, float]:
    income = defaultdict(float)
    expenses = defaultdict(float)

    for account_id in selected_account_ids:
        account = data[account_id]
        for transaction in account["transactions"]:
            month = get_month(transaction["date"])
            amount = normalize_amount(transaction, account["type"])
            if amount >= 0:
                income[month] += amount
            else:
                expenses[month] -= amount
    return income, expenses


def cashflow_chart(data: dict):
    st.title("cashflow")

    type_column, accounts_column = st.columns(2)
    with type_column:
        chart_type = st.segmented_control(
            "", ["bars", "lines"], default="bars", key="cashflow_type"
        )
    with accounts_column:
        with st.popover("accounts"):
            selected_account_ids = [
                account["id"]
                for account in data.values()
                if st.checkbox(account["name"], value=True, key=account["id"])
            ]

    income, expenses = get_monthly_totals(data, selected_account_ids)
    months = sorted(set(income) | set(expenses))

    if not months:
        st.info("no transactions for the selected accounts")
        return
    if len(months) > 1:
        start, end = st.select_slider(
            "time period",
            options=months,
            value=(months[0], months[-1]),
            format_func=lambda m: m.strftime("%b %Y")
        )
    else:
        start = end = months[0]
    
    visible_months = [month for month in months if start <= month <= end]
    chart_data = {
        "month": [month.strftime("%Y-%m") for month in visible_months],
        "income": [income[month] for month in visible_months],
        "expenses": [expenses[month] for month in visible_months]
    }

    if chart_type == "lines":
        st.line_chart(chart_data,
        x="month", y=["income", "expenses"], color=["#2e9e5b", "#d64545"]
        )
    else:
        st.bar_chart(chart_data,
        x="month", y=["income", "expenses"], color=["#2e9e5b", "#d64545"], stack=False
        )


def main():

    initialize()
    cashflow_chart(st.session_state["data"])



if __name__ == "__main__":
    main()