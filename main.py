import json
import streamlit as st
from datetime import date, datetime
from dateutil.relativedelta import relativedelta
from app.header import *

if "raw_data" not in st.session_state:
    with open("data.json") as f:
        st.session_state["raw_data"] = json.load(f)

if "time_range" not in st.session_state:
    st.session_state.time_range = TIME_PRESETS[TIME_DEFAULT]
    st.session_state.time_preset = TIME_DEFAULT
    st.session_state.time_slider = st.session_state.time_range


def main():

    st.set_page_config(page_title="money", layout="wide")

    raw_data = st.session_state["raw_data"]

    st.title("Dinheiro")
    time_column, accounts_column = st.columns(2)
    with accounts_column:
        selected_accounts = accounts_input(raw_data)
    with time_column:
        time_range = time_input(raw_data)




if __name__ == "__main__":
    main()