import streamlit as st

from ui_device import render_device_page
from ui_user import render_user_page


# Seiteneinstellungen
st.set_page_config(
    page_title="Gerätemanagement",
    layout="wide"
)

# Navigation
st.sidebar.title("Gerätemanagement")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Geräteverwaltung",
        "Nutzerverwaltung"
    ]
)

# Seiten anzeigen
if page == "Dashboard":
    st.title("Dashboard")
    st.write("Willkommen im Gerätemanagement.")

elif page == "Geräteverwaltung":
    render_device_page()

elif page == "Nutzerverwaltung":
    render_user_page()
