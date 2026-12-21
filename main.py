from datetime import date

import streamlit as st

from devices import Device
from maintenance_service import MaintenanceService
from reservations import ReservationService
from ui_device import render_device_page
from ui_maintenance import render_maintenance_page
from ui_user import render_user_page
from ui_reservations import render_reservation_page
# Seiteneinstellungen (muss vor main_session_state stehen)
st.set_page_config(
    page_title="Gerätemanagement",
    layout="wide",
)

import main_session_state  # noqa: E402

reservation_service: ReservationService = st.session_state["reservation_service"]
maintenance_service: MaintenanceService = st.session_state["maintenance_service"]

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
    st.title("Dashboard")
    st.write("Willkommen im Gerätemanagement.")

elif page == "Geräteverwaltung":
    render_device_page()

elif page == "Nutzerverwaltung":
    render_user_page()

elif page == "Reservierungen":
    render_reservation_page()
elif page == "Wartung":
    render_maintenance_page()