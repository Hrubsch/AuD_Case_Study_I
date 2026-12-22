import streamlit as st

from main_session_state import init_session_state
from ui_dashboard import render_dashboard_page
from ui_device import render_device_page
from ui_maintenance import render_maintenance_page
from ui_reservations import render_reservation_page
from ui_user import render_user_page

# Seiteneinstellungen müssen vor der Session-State-Initialisierung laufen.
st.set_page_config(
    page_title="Gerätemanagement",
    layout="wide",
)

init_session_state()

# Navigation
st.sidebar.title("Gerätemanagement")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Geräteverwaltung",
        "Nutzerverwaltung",
        "Reservierungen",
        "Wartung",
    ],
)

# Seiten anzeigen
if page == "Dashboard":
    render_dashboard_page()

elif page == "Geräteverwaltung":
    render_device_page()

elif page == "Nutzerverwaltung":
    render_user_page()

elif page == "Reservierungen":
    render_reservation_page()

elif page == "Wartung":
    render_maintenance_page()