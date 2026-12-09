import json
import streamlit as st
from datetime import date, datetime, timedelta
from dateutil.relativedelta import relativedelta

# returns a list of selected account ids
def accounts_input(data: dict) -> list[str]:
    with st.container(horizontal_alignment="right", vertical_alignment="center"):
        with st.popover("Contas"):
            return [
                account["id"]
                for account in data.values()
                if st.checkbox(account["name"], value=True)
            ]


today = date.today()
TIME_PRESETS = {
    "Este mês": (today.replace(day=1), today),
    "Últimos 6 meses": (today - relativedelta(months=6), today),
    "Este ano": (today.replace(month=1, day=1), today),
    "Últimos 12 meses": (today - relativedelta(years=1), today)
}
TIME_DEFAULT = "Últimos 12 meses"
MIN_DATE, MAX_DATE = date(2025,12,1), today


def preset_change():
    new_range = st.session_state.time_preset
    if new_range in TIME_PRESETS.keys():
        st.session_state.time_range = TIME_PRESETS[new_range]

def slider_change():
    new_date_range = st.session_state.time_slider
    st.session_state.time_range = (
        new_date_range[0].replace(day=1),           # first day of the month
        new_date_range[1] + relativedelta(day=31)   # last day of the month
    )
    st.session_state.time_preset = None

def time_input(data: dict) -> tuple[date, date]:
    with st.container(horizontal=True, gap="small", vertical_alignment="center"):
        st.segmented_control(
            "Período pré-definido",
            options=TIME_PRESETS.keys(),
            on_change=preset_change,
            key="time_preset",
            label_visibility="collapsed"
        )

        with st.popover("Outro intervalo"):
            st.slider(
                "Período personalizado",
                min_value=MIN_DATE, max_value=MAX_DATE, format="MM/YYYY",
                on_change=slider_change,
                key="time_slider",
                label_visibility="collapsed"
            )

    

    return st.session_state.time_range
